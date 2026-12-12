# Zoom Out Infinito

App de escritorio en Python que genera videos con efecto "zoom out infinito" a partir de N fotos.

Cada foto se achica hasta quedar como un recuadro dentro de la foto siguiente mientras la cámara se sigue alejando. La posición del recuadro varía en cada transición. Permite superponer texto opcional y exporta a MP4.

## Requisitos

- Python 3.12
- ffmpeg (se incluye vía `imageio-ffmpeg`)

## Instalación

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Estado

En desarrollo inicial.
