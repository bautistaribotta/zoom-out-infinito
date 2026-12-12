# Zoom Out Infinito

App de escritorio que genera videos con efecto "zoom out infinito" a partir de N fotos.

Cada foto se achica hasta quedar como un recuadro dentro de la foto siguiente mientras la cámara se sigue alejando. La posición del recuadro varía en cada transición. Permite superponer texto opcional y exporta a MP4.

Los recuadros esquivan las caras: cada foto pasa por el detector YuNet (incluido en OpenCV) y, para cada transición, se elige la posición que menos caras tapa en la foto que lo contiene, sin repetir la posición anterior. Desde "Acomodar recuadros" se puede ver cada recuadro sobre su foto, con las caras detectadas marcadas, y arrastrarlo a mano.

## Stack

- **Motor:** Python 3.12, OpenCV, numpy, Pillow, ffmpeg (incluido vía `imageio-ffmpeg`).
- **Caras:** modelo YuNet de [OpenCV Zoo](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet) (MIT), en `src/zoom_out_infinito/recursos/modelos/`.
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
$env:PYTHONPATH = "src"; .venv\Scripts\python.exe -m zoom_out_infinito.motor carpeta_con_fotos -o video.mp4 --texto-izquierda "my 2026" --texto-derecha "in pictures" --evitar-caras
```

Opciones: `--resolucion 1080x1920`, `--fps`, `--duracion` (segundos por transición), `--escala` (tamaño del recuadro), `--borde`, `--semilla` (cambia las posiciones de los recuadros), `--evitar-caras`, `--continuo` (sin frenar en cada foto), `--fluido` (sin cuadro a cuadro), `--texto-izquierda`, `--texto-derecha`, `--posicion-texto arriba|centro|abajo`.

## Tests

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest
```

## Empaquetado e instalador

Requiere [Inno Setup 6](https://jrsoftware.org/isinfo.php). Un solo comando compila la interfaz, genera el `.exe` portable y el instalador:

```powershell
.\empaquetado\construir.ps1
```

- `build\portable\Zoom Out Infinito.exe`: ejecutable portable (un solo archivo).
- `build\instalador\ZoomOutInfinito-Setup-<versión>.exe`: instalador. Se instala sin permisos de administrador, crea accesos en el menú Inicio y, si se elige, en el Escritorio.

La versión sale de `src/zoom_out_infinito/__init__.py`.

## Descargas

Los instaladores se publican en [Releases](https://github.com/bautistaribotta/zoom-out-infinito/releases). Para publicar una versión nueva:

```powershell
gh release create v<versión> "build\instalador\ZoomOutInfinito-Setup-<versión>.exe" --title "Zoom Out Infinito <versión>" --notes "..."
```

## Agregar componentes de shadcn

```powershell
cd frontend; npx shadcn@latest add <componente>
```
