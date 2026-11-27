; ============================================================
; 电脑零件仓库管理系统 —— Inno Setup 安装包脚本
; 由 .claude/skills/build-installer/build.py 自动调用：
;   ISCC /DMyAppVersion=1.0.0 setup.iss
;
; 几个关键设计（改之前先看懂）：
;   - AppId 是固定不变的唯一编号：同一个软件第二次安装时，安装包会自动
;     按"升级/覆盖"处理，默认沿用上次装的文件夹，data 文件夹里的数据不动。
;   - PrivilegesRequired=lowest：装到用户目录，不需要管理员权限，
;     程序才能往自己旁边的 data 文件夹写库存数据。
;   - 安装向导里用户可以把目录改成 D: 等任意位置。
; ============================================================

#define MyAppName "电脑零件仓库管理系统"
#define MyAppShortName "电脑零件仓库"
#define MyAppExeName "电脑零件仓库.exe"

; 版本号由 build.py 通过 /DMyAppVersion=... 传进来；没传就用下面的默认值
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif

[Setup]
AppId={{8F3C2A64-5B1D-4E97-A0C6-2D4E1F7B9C53}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
VersionInfoVersion={#MyAppVersion}
VersionInfoProductName={#MyAppName}
VersionInfoDescription={#MyAppName} 安装程序
DefaultDirName={localappdata}\Programs\{#MyAppShortName}
DefaultGroupName={#MyAppShortName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename={#MyAppShortName}-{#MyAppVersion}-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName={#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}
CloseApplications=yes
RestartApplications=no

; 如果 Inno Setup 自带简体中文语言文件（build.py 会检测），就启用中文安装向导
#ifdef UseChinese
[Languages]
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"
#endif

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppShortName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppShortName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

; 在 HKCU\Software 下登记版本号和安装位置（卸载时自动清掉），
; 方便以后查"装了哪个版本、装在哪"。
[Registry]
Root: HKCU; Subkey: "Software\{#MyAppShortName}"; ValueType: string; ValueName: "Version"; ValueData: "{#MyAppVersion}"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\{#MyAppShortName}"; ValueType: string; ValueName: "InstallDir"; ValueData: "{app}"; Flags: uninsdeletekey

; 装完可以勾选"立即运行"
[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppShortName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
