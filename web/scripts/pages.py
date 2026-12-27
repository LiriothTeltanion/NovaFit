"""Build the offline shell and verify the exact Pages assets without requiring Node in Python CI."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
APP = ROOT.parent / "site" / "app"
LOCK = ROOT / "pages-lock.json"
STATIC = {"index.html", "manifest.webmanifest", "novafit-icon-192.png", "novafit-icon-512.png"}
CHUNK = re.compile(r"assets/index-[\w-]+\.(js|css)")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files_under(folder: Path) -> list[Path]:
    if folder.is_symlink():
        raise ValueError(f"Unexpected symlink: {folder}")
    paths = sorted(folder.rglob("*"))
    if any(p.is_symlink() for p in paths):
        raise ValueError(f"Unexpected symlink under {folder}")
    return [p for p in paths if p.is_file()]


def source_hash() -> str:
    inputs = [ROOT / item for item in (
        "package.json", "package-lock.json", "index.html", "tsconfig.json", "vite.config.mjs",
        "scripts/worker.js", "scripts/pages.py", "scripts/web_catalogue.json", "scripts/export_from_python.py",
    )]
    inputs += files_under(ROOT / "src") + files_under(ROOT / "public")
    records = {p.relative_to(ROOT).as_posix(): digest(p) for p in inputs}
    records["../site/horizon.webp"] = digest(ROOT.parent / "site/horizon.webp")
    return hashlib.sha256(json.dumps(records, sort_keys=True).encode()).hexdigest()


def public_files(folder: Path) -> dict[str, str]:
    """Keep arbitrary files, sourcemaps and stale chunks out of the published app."""
    files = {p.relative_to(folder).as_posix(): digest(p) for p in files_under(folder)}
    chunks = set(files) - STATIC - {"sw.js"}
    if not STATIC.issubset(files) or not all(CHUNK.fullmatch(name) for name in chunks):
        raise ValueError(f"Unexpected public files in {folder}: {sorted(files)}")
    index = (folder / "index.html").read_text("utf-8")
    if {Path(name).suffix for name in chunks} != {".js", ".css"} or any(name not in index for name in chunks):
        raise ValueError("Expected the CSS and JS chunks referenced by the journal.")
    return files


def worker(files: dict[str, str]) -> str:
    shell = {"./" + name: value for name, value in files.items() if name != "sw.js"}
    template = (ROOT / "scripts/worker.js").read_text("utf-8")
    version = hashlib.sha256((json.dumps(shell, sort_keys=True) + template).encode()).hexdigest()[:16]
    return template.replace("__REVISION__", version).replace("__SHELL__", json.dumps(sorted(shell), indent=2))


def snapshot(folder: Path) -> dict[str, object]:
    files = public_files(folder)
    if (folder / "sw.js").read_text("utf-8") != worker(files):
        raise ValueError("The offline shell does not match the journal assets.")
    return {"source": source_hash(), "files": files}


def stage() -> None:
    """Replace only outputs from a known, unmodified build. Never remove an unknown file."""
    new = public_files(DIST)
    old = {}
    if APP.exists():
        old = public_files(APP)
        if old != json.loads(LOCK.read_text("utf-8"))["files"]:
            raise ValueError("The staged app was edited directly. Review those changes first.")
    for name in new:
        (APP / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(DIST / name, APP / name)
    for name in old.keys() - new.keys():
        if CHUNK.fullmatch(name):
            (APP / name).unlink()
    LOCK.write_text(json.dumps(snapshot(APP), indent=2, sort_keys=True) + "\n", "utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["finalize", "stage", "check", "compare"])
    mode = parser.parse_args().mode
    if mode == "finalize":
        (DIST / "sw.js").write_text(worker(public_files(DIST)), "utf-8", newline="\n")
    elif mode == "stage":
        stage()
    elif snapshot(APP) != json.loads(LOCK.read_text("utf-8")):
        raise ValueError("The tracked app is stale. Run npm run stage in web/.")
    elif mode == "compare" and snapshot(DIST) != snapshot(APP):
        raise ValueError("The rebuild differs from the tracked web application.")
    print(f"NovaFit journal {mode} [OK]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
