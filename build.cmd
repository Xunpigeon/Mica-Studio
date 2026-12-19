@echo off
cd /d "%~dp0"
python make_app.py || exit /b 1
dotnet publish Desktop -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -o dist/windows || exit /b 1
powershell -NoProfile -Command "Compress-Archive -LiteralPath dist/windows/MicaStudio.exe -DestinationPath dist/MicaStudio-Win64.zip -Force; Compress-Archive -LiteralPath index.html -DestinationPath dist/Mica-Toy.zip -Force"
