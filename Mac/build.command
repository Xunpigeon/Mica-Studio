#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if ! xcode-select -p >/dev/null 2>&1; then
 echo "安装 Apple Command Line Tools 后重新运行"
 xcode-select --install
 exit 1
fi
A="dist/Mica Studio.app"
mkdir -p "$A/Contents/MacOS" "$A/Contents/Resources" dist/Mica.iconset
cp ../app.html "$A/Contents/Resources/index.html"
cat > "$A/Contents/Info.plist" <<'END'
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
<key>CFBundleName</key><string>Mica Studio</string>
<key>CFBundleIdentifier</key><string>top.xunpigeon.mica</string>
<key>CFBundleExecutable</key><string>Mica</string>
<key>CFBundleIconFile</key><string>Mica</string>
<key>CFBundleVersion</key><string>3</string>
<key>CFBundleShortVersionString</key><string>0.4.3</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>NSHighResolutionCapable</key><true/>
<key>LSMinimumSystemVersion</key><string>13.0</string>
</dict></plist>
END
for s in 16 32 128 256 512; do
 sips -z "$s" "$s" mica.png --out "dist/Mica.iconset/icon_${s}x${s}.png" >/dev/null
 sips -z "$((2*s))" "$((2*s))" mica.png --out "dist/Mica.iconset/icon_${s}x${s}@2x.png" >/dev/null
done
iconutil -c icns dist/Mica.iconset -o "$A/Contents/Resources/Mica.icns"
for cpu in arm64 x86_64; do
 xcrun swiftc -swift-version 5 -O -target "$cpu-apple-macos13.0" -framework Cocoa -framework WebKit main.swift -o "dist/$cpu"
done
xcrun lipo -create dist/arm64 dist/x86_64 -output "$A/Contents/MacOS/Mica"
codesign --force --sign - "$A"
codesign --verify --strict "$A"
ditto -c -k --keepParent "$A" dist/Mica-macOS.zip
open dist