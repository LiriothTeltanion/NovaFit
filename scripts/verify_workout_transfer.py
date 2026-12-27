"""Check the desktop and web JSON bridge using temporary databases and generated records."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from novafit.database import NovaFitDatabase
from novafit.io_utils import export_json, import_json
from novafit.models import HealthEntry
from novafit.workouts import WorkoutStore, generate_demo_workouts

# Exercise the real TypeScript implementation, not a second copy of the format.
# Middleware mode keeps the transform in this process with no listening socket.
WEB_TRANSFER = """
import { createServer } from 'vite';
import { readFile, writeFile } from 'node:fs/promises';

const [input, output, cacheDir] = process.argv.slice(1);
const vite = await createServer({
  configFile: false, envFile: false, cacheDir, logLevel: 'silent',
  server: { middlewareMode: true, hmr: false, watch: null },
  optimizeDeps: { noDiscovery: true, include: [] },
});
try {
  const { parseImport, exportPayload } = await vite.ssrLoadModule('/src/domain/bridge.ts');
  const result = parseImport(await readFile(input, 'utf8'));
  if (result.invalid || result.entries.length !== 1 || result.sessions.length !== 7) {
    throw new Error('The browser parser changed the sample records');
  }
  await writeFile(output, JSON.stringify(exportPayload(result.entries, result.sessions)));
} finally {
  await vite.close();
}
"""


def verify(folder: Path) -> None:
    """Send one day and seven sessions through both clients and check a second import."""
    source = NovaFitDatabase(folder / "source.db")
    source.initialize()
    source.upsert(HealthEntry.build("2026-10-18", 8000, 2.0))
    generate_demo_workouts(WorkoutStore(source), 2, end_date=date(2026, 10, 19))
    original = folder / "desktop.json"
    browser = folder / "web.json"
    restored = folder / "restored.json"
    export_json(source, original)
    subprocess.run(
        [
            "node",
            "--input-type=module",
            "--eval",
            WEB_TRANSFER,
            str(original),
            str(browser),
            str(folder / "vite"),
        ],
        cwd=ROOT / "web",
        timeout=60,
        check=True,
    )
    target = NovaFitDatabase(folder / "target.db")
    target.initialize()
    first = import_json(target, browser)
    second = import_json(target, browser)
    if first.sessions_imported != 7 or second.sessions_imported != 0 or WorkoutStore(target).count() != 7:
        raise ValueError("Expected seven sessions and no duplicates")
    export_json(target, restored)
    before = json.loads(original.read_text(encoding="utf-8"))
    after = json.loads(restored.read_text(encoding="utf-8"))
    for collection in ("health_data", "training_sessions"):
        if before[collection] != after[collection]:
            raise ValueError(f"Changed data in {collection}")
    print("Desktop to web to desktop passed. One day, seven sessions, zero duplicates.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="novafit-transfer-") as directory:
        verify(Path(directory))
