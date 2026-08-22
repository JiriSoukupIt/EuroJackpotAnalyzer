#define MyAppName "EuroJackpot Analyzer"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Jiri Soukup"
#define MyAppURL "https://github.com/JiriSoukupIt/EuroJackpotAnalyzer"
#define MyAppExeName "EuroJackpotAnalyzer.exe"

[Setup]
AppId={{A5D0096B-A68C-4B95-AC58-FCF0FECBE38D}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={localappdata}\Programs\{#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}
PrivilegesRequired=lowest
OutputDir=C:\Users\jsouk\PycharmProjects\EuroJackpotAnalyzer\installer_output
OutputBaseFilename=EuroJackpotAnalyzer_Setup_v1.0.0
Compression=lzma2
SolidCompression=yes
WizardStyle=modern dynamic

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "czech"; MessagesFile: "compiler:Languages\Czech.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "C:\Users\jsouk\PycharmProjects\EuroJackpotAnalyzer\dist\EuroJackpotAnalyzer\EuroJackpotAnalyzer.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "C:\Users\jsouk\PycharmProjects\EuroJackpotAnalyzer\dist\EuroJackpotAnalyzer\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "C:\Users\jsouk\PycharmProjects\EuroJackpotAnalyzer\dist\EuroJackpotAnalyzer\data\*"; DestDir: "{app}\data"; Flags: ignoreversion recursesubdirs createallsubdirs

[Dirs]
Name: "{app}\graphs"
Name: "{app}\reports"
Name: "{app}\reports\tickets"
Name: "{app}\reports\history"

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
