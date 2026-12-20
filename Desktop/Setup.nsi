Unicode true
RequestExecutionLevel user
ManifestDPIAware true
!include "MUI2.nsh"
!define APP "Mica Studio"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\MicaStudio"
Name "Mica Studio 0.4.1"
OutFile "..\dist\MicaStudio-Setup-0.4.1-x64.exe"
InstallDir "$LOCALAPPDATA\Programs\Mica Studio"
InstallDirRegKey HKCU "${KEY}" "InstallLocation"
SetCompressor /SOLID lzma
SetCompressorDictSize 32
VIProductVersion "0.4.1.0"
VIAddVersionKey "ProductName" "Mica Studio"
VIAddVersionKey "FileDescription" "Mica Studio Installer"
VIAddVersionKey "CompanyName" "Xunpigeon"
VIAddVersionKey "FileVersion" "0.4.1"
VIAddVersionKey "LegalCopyright" "© Xunpigeon"
!define MUI_ICON "Mica.ico"
!define MUI_UNICON "Mica.ico"
!define MUI_ABORTWARNING
!define MUI_COMPONENTSPAGE_NODESC
!define MUI_FINISHPAGE_RUN "$INSTDIR\MicaStudio.exe"
!define MUI_FINISHPAGE_RUN_TEXT "启动 Mica Studio"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "SimpChinese"
Section "Mica Studio 主程序及开始菜单" Core
 SectionIn RO
 SetShellVarContext current
 SetOutPath "$INSTDIR"
 SetOverwrite on
 File "..\dist\installed\MicaStudio.exe"
 WriteUninstaller "$INSTDIR\Uninstall-Mica.exe"
 CreateShortcut "$SMPROGRAMS\Mica Studio.lnk" "$INSTDIR\MicaStudio.exe" "" "$INSTDIR\MicaStudio.exe" 0
 WriteRegStr HKCU "${KEY}" "DisplayName" "Mica Studio"
 WriteRegStr HKCU "${KEY}" "DisplayVersion" "0.4.1"
 WriteRegStr HKCU "${KEY}" "Publisher" "Xunpigeon"
 WriteRegStr HKCU "${KEY}" "InstallLocation" "$INSTDIR"
 WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall-Mica.exe"'
 WriteRegStr HKCU "${KEY}" "DisplayIcon" '"$INSTDIR\MicaStudio.exe",0'
 WriteRegDWORD HKCU "${KEY}" "NoModify" 1
 WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
SectionEnd
Section "创建桌面快捷方式" Desktop
 CreateShortcut "$DESKTOP\Mica Studio.lnk" "$INSTDIR\MicaStudio.exe" "" "$INSTDIR\MicaStudio.exe" 0
SectionEnd
Section "Uninstall"
 SetShellVarContext current
 Delete "$DESKTOP\Mica Studio.lnk"
 Delete "$SMPROGRAMS\Mica Studio.lnk"
 Delete "$INSTDIR\MicaStudio.exe"
 Delete "$INSTDIR\Uninstall-Mica.exe"
 RMDir "$INSTDIR"
 DeleteRegKey HKCU "${KEY}"
SectionEnd
