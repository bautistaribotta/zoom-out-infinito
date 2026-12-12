# -*- mode: python ; coding: utf-8 -*-
# Empaquetado con PyInstaller (desde la raíz del repo, con el frontend ya compilado).
#
#   Un solo .exe portable:
#     .venv\Scripts\pyinstaller.exe --noconfirm --clean empaquetado\zoom_out_infinito.spec
#
#   Carpeta para el instalador de Inno Setup (abre más rápido):
#     $env:ZOI_CARPETA = "1"; .venv\Scripts\pyinstaller.exe --noconfirm --clean empaquetado\zoom_out_infinito.spec
import os
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files

RAIZ = Path(SPECPATH).parent
NOMBRE = "Zoom Out Infinito"
ICONO = str(RAIZ / "src" / "zoom_out_infinito" / "recursos" / "icono.ico")  # empaquetado\generar_icono.py
EN_CARPETA = os.environ.get("ZOI_CARPETA") == "1"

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

if EN_CARPETA:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name=NOMBRE, icon=ICONO,
              console=False, upx=False)
    coll = COLLECT(exe, a.binaries, a.datas, name=NOMBRE, upx=False)
else:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name=NOMBRE, icon=ICONO,
              console=False, upx=False)
