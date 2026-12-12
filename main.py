"""Lanzador de la app (también será el punto de entrada para PyInstaller)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from zoom_out_infinito.app import main  # noqa: E402

if __name__ == "__main__":
    main()
