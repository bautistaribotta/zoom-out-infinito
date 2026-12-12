# -*- mode: python ; coding: utf-8 -*-
# Empaquetado con PyInstaller. Uso (desde la raíz del repo, con el frontend ya compilado):
#   .venv\Scripts\pyinstaller.exe --noconfirm --clean empaquetado\zoom_out_infinito.spec
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files

RAIZ = Path(SPECPATH).parent

a = Analysis(
    [str(RAIZ / "main.py")],
    pathex=[str(RAIZ / "src")],
    datas=[
        (str(RAIZ / "frontend" / "dist"), "frontend/dist"),
        (str(RAIZ / "src" / "zoom_out_infinito" / "recursos"), "zoom_out_infinito/recursos"),
        # Ejecutable de ffmpeg que trae imageio-ffmpeg
        *collect_data_files("imageio_ffmpeg"),
    ],
    hiddenimports=[],
    excludes=["tkinter"],
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Zoom Out Infinito",
    console=False,
    upx=False,
)
