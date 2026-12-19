@echo off
cd /d "%~dp0"
python make_app.py || exit /b 1
dotnet publish Desktop -c Release -r win-x64 --self-contained true -p:MicaPortable=false -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -p:NuGetAudit=false -o dist/installed || exit /b 1
dotnet publish Desktop -c Release -r win-x64 --self-contained true -p:MicaPortable=true -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -p:NuGetAudit=false -o dist/portable || exit /b 1
python Desktop/pack.py || exit /b 1
if not defined MAKENSIS set "MAKENSIS=makensis.exe"
"%MAKENSIS%" /INPUTCHARSET UTF8 Desktop/Setup.nsi
