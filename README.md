# Zoom Out Infinito

App de escritorio que genera videos con efecto "zoom out infinito" a partir de N fotos.

Cada foto se achica hasta quedar como un recuadro dentro de la foto siguiente mientras la cámara se sigue alejando. La posición del recuadro varía en cada transición. Permite superponer texto opcional y exporta a MP4.

## Stack

- **Motor:** Python 3.12, OpenCV, numpy, Pillow, ffmpeg (incluido vía `imageio-ffmpeg`).
- **Ventana:** pywebview (WebView2 en Windows).
- **Interfaz:** React + TypeScript + Vite, Tailwind CSS v4, shadcn/ui y tipografía Geist.

## Estructura

```
main.py                    Lanzador (y entrada para PyInstaller)
src/zoom_out_infinito/     Código Python (app.py: ventana y API expuesta a JS)
frontend/                  Interfaz React
```

## Instalación

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
cd frontend
npm install
```

## Desarrollo

Con recarga en caliente (dos terminales):

```powershell
cd frontend; npm run dev
```

```powershell
$env:ZOI_DEV = "1"; .venv\Scripts\python.exe main.py
```

Usando el build de producción:

```powershell
cd frontend; npm run build; cd ..; .venv\Scripts\python.exe main.py
```

## Motor de render desde la terminal

Las fotos van en orden: la primera arranca en pantalla completa y la última es la que queda al final.

```powershell
$env:PYTHONPATH = "src"; .venv\Scripts\python.exe -m zoom_out_infinito.motor carpeta_con_fotos -o video.mp4 --texto "my 2026\nin pictures"
```

Opciones: `--resolucion 1080x1920`, `--fps`, `--duracion` (segundos por transición), `--escala` (tamaño del recuadro), `--borde`, `--semilla` (cambia las posiciones de los recuadros), `--suave` (frena en cada foto), `--posicion-texto arriba|centro|abajo`.

## Tests

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest
```

## Empaquetado

```powershell
cd frontend; npm run build; cd ..
.venv\Scripts\pyinstaller.exe --noconfirm --clean --distpath build\dist --workpath build\work empaquetado\zoom_out_infinito.spec
```

El ejecutable queda en `build\dist\Zoom Out Infinito.exe`.

## Agregar componentes de shadcn

```powershell
cd frontend; npx shadcn@latest add <componente>
```
