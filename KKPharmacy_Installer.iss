; KK Pharmacy Management System - Inno Setup Installer Script
; Compatible with Inno Setup 6.x

#define MyAppName "KK Pharmacy"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "KK Pharmacy"
#define MyAppExeName "KKPharmacy.exe"

[Setup]
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\KKPharmacy
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
OutputDir=installer_output
OutputBaseFilename=KKPharmacy_Setup
SetupIconFile=KKPharmacy_Package\applogo.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
UninstallDisplayIcon={app}\applogo.ico

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: checked

[Files]
Source: "KKPharmacy_Package\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "KKPharmacy_Package\data\pharmacy.db"; DestDir: "{userappdata}\KKPharmacy"; Flags: ignoreversion onlyifdoesntexist
Source: "KKPharmacy_Package\applogo.ico"; DestDir: "{app}"; Flags: ignoreversion

[Dirs]
Name: "{userappdata}\KKPharmacy"
Name: "{userappdata}\KKPharmacy\backups"
Name: "{userappdata}\KKPharmacy\reports"
Name: "{userappdata}\KKPharmacy\invoices"
Name: "{app}\data"

[Icons]
Name: "{autodesktop}\KK Pharmacy"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\applogo.ico"; Tasks: desktopicon
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\applogo.ico"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch KK Pharmacy"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
var
  SourceDB, DestDB, DataDir: String;
  ResultCode: Integer;
begin
  if CurStep = ssPostInstall then
  begin
    DataDir := ExpandConstant('{userappdata}\KKPharmacy');
    SourceDB := ExpandConstant('{app}\data\pharmacy.db');
    DestDB := DataDir + '\pharmacy.db';
    
    ForceDirectories(DataDir);
    ForceDirectories(DataDir + '\backups');
    ForceDirectories(DataDir + '\reports');
    ForceDirectories(DataDir + '\invoices');
    
    if FileExists(SourceDB) and (not FileExists(DestDB)) then
    begin
      FileCopy(SourceDB, DestDB, False);
    end;
    
    Exec('icacls.exe', '"' + DataDir + '" /grant Users:(OI)(CI)F /T', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  end;
end;

[Messages]
WelcomeLabel2=This will install KK Pharmacy on your computer.%n%nDefault login:%nUsername: admin%nPassword: admin123%n%nClick Next to continue.
