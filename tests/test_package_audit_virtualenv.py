"""The workspace audit must ignore Python virtual environments under any name."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.package_audit import find_virtualenv_roots, iter_repository_files


def _write(path: Path, text: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class VirtualenvSkipTests(unittest.TestCase):
    """Third-party files inside a local environment are not repository files."""

    def test_custom_named_environment_is_skipped(self) -> None:
        """An environment named other than .venv/venv is detected by its pyvenv.cfg."""
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write(root / "launch_novafit.py", "print('NovaFit')\n")
            _write(root / ".venv-audit" / "pyvenv.cfg", "home = C:/Python312\n")
            _write(root / ".venv-audit" / "Lib" / "site-packages" / "certifi" / "cacert.pem")

            files = [path.relative_to(root).as_posix() for path in iter_repository_files(root)]

            self.assertEqual(files, ["launch_novafit.py"])
            self.assertEqual(find_virtualenv_roots(root), {root / ".venv-audit"})

    def test_folder_without_marker_is_still_audited(self) -> None:
        """Only real environments are skipped; an ordinary folder keeps being checked."""
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write(root / "keys" / "server.pem")

            files = [path.relative_to(root).as_posix() for path in iter_repository_files(root)]

            self.assertEqual(files, ["keys/server.pem"])
            self.assertEqual(find_virtualenv_roots(root), set())


if __name__ == "__main__":
    unittest.main()
