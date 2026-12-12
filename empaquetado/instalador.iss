; Instalador de Zoom Out Infinito (Inno Setup 6).
; Se compila con empaquetado\construir.ps1, que primero genera la carpeta con PyInstaller.
; La versión llega desde afuera: ISCC /DVersion=0.2.0 instalador.iss

#ifndef Version
  #define Version "0.0.0"
#endif

#define Nombre "Zoom Out Infinito"
#define Ejecutable "Zoom Out Infinito.exe"
#define Carpeta "..\build\dist\Zoom Out Infinito"

[Setup]
AppId={{6B0F4E2A-8C1D-4F57-9A3E-2D7C5B9E1F04}
AppName={#Nombre}
AppVersion={#Version}
AppVerName={#Nombre} {#Version}
AppPublisher=Bautista Ribotta
AppPublisherURL=https://github.com/bautistaribotta/zoom-out-infinito
DefaultDirName={autopf}\{#Nombre}
DefaultGroupName={#Nombre}
DisableProgramGroupPage=yes
; Se instala para el usuario actual sin pedir permisos de administrador,
; pero deja elegir instalar para todos los usuarios.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\build\instalador
OutputBaseFilename=ZoomOutInfinito-Setup-{#Version}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=..\src\zoom_out_infinito\recursos\icono.ico
UninstallDisplayIcon={app}\{#Ejecutable}
UninstallDisplayName={#Nombre}
CloseApplications=yes

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "escritorio"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#Carpeta}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#Nombre}"; Filename: "{app}\{#Ejecutable}"
Name: "{group}\{cm:UninstallProgram,{#Nombre}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#Nombre}"; Filename: "{app}\{#Ejecutable}"; Tasks: escritorio

[Run]
Filename: "{app}\{#Ejecutable}"; Description: "{cm:LaunchProgram,{#Nombre}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
