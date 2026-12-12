# Genera el .exe portable y el instalador de Inno Setup.
# Uso (desde la raíz del repo):  .\empaquetado\construir.ps1
$ErrorActionPreference = "Stop"
$raiz = Split-Path $PSScriptRoot -Parent
Set-Location $raiz

$version = (& .venv\Scripts\python.exe -c "import sys; sys.path.insert(0, 'src'); import zoom_out_infinito as z; print(z.__version__)").Trim()
Write-Host "Version $version"

Write-Host "1/4 Compilando la interfaz..."
Push-Location frontend
npm run build
if ($LASTEXITCODE) { throw "Falló el build del frontend" }
Pop-Location

if (Test-Path build) { Remove-Item -Recurse -Force build }

Write-Host "2/4 Generando el .exe portable..."
$env:ZOI_CARPETA = $null
.venv\Scripts\pyinstaller.exe --noconfirm --clean --distpath build\portable --workpath build\work-portable empaquetado\zoom_out_infinito.spec
if ($LASTEXITCODE) { throw "Falló PyInstaller (portable)" }

Write-Host "3/4 Generando la carpeta para el instalador..."
$env:ZOI_CARPETA = "1"
.venv\Scripts\pyinstaller.exe --noconfirm --clean --distpath build\dist --workpath build\work empaquetado\zoom_out_infinito.spec
if ($LASTEXITCODE) { throw "Falló PyInstaller (carpeta)" }
$env:ZOI_CARPETA = $null

Write-Host "4/4 Compilando el instalador..."
$iscc = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
& $iscc /Q "/DVersion=$version" empaquetado\instalador.iss
if ($LASTEXITCODE) { throw "Falló Inno Setup" }

Write-Host "Listo:"
Get-Item "build\portable\Zoom Out Infinito.exe", "build\instalador\ZoomOutInfinito-Setup-$version.exe" |
    Select-Object FullName, @{n = 'MB'; e = { [math]::Round($_.Length / 1MB, 1) } } | Format-Table -AutoSize
