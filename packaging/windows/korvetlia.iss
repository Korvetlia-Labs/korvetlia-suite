; Korvetlia Suite — script Inno Setup (instalador Windows).
; O CI compila com ISCC.exe quando disponivel no runner; sem ele, o
; artefato principal continua sendo o onedir/portatil (documentado).
; __VERSION__ eh substituido pelo CI (sed/powershell) antes de compilar.
; __ARCH__ eh substituido por x64compatible ou arm64 conforme o runner.

#define MyAppName "Korvetlia Suite"
#define MyAppExeName "KorvetliaSuite.exe"
#define MyAppVersion "__VERSION__"

[Setup]
AppId={{8E7B2C4A-5F1D-4E2A-9B3C-1A2B3C4D5E6F}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher=Korvetlia Suite
DefaultDirName={autopf}\Korvetlia Suite
DefaultGroupName=Korvetlia Suite
OutputDir=..\..\dist-installer
OutputBaseFilename=korvetlia-suite-{#MyAppVersion}-windows-setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesAllowed=__ARCH__
ArchitecturesInstallIn64BitMode=__ARCH__

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na area de trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "..\..\dist\KorvetliaSuite\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Korvetlia Suite"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\Korvetlia Suite"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Iniciar Korvetlia Suite"; Flags: nowait postinstall skipifsilent
