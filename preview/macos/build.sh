#!/usr/bin/env bash
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
if [[ $# -ne 2 ]]; then
    echo "Usage: bash preview/macos/build.sh <validated-frame-package> <new-output-dir>" >&2
    exit 2
fi
frames="$(cd "$1" && pwd)"
out="$2"
if [[ -e "$out" ]]; then echo "Choose a new output directory." >&2; exit 2; fi
mkdir -p "$out"
out="$(cd "$out" && pwd)"
app="$out/Boncuk.app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources/runtime"
cp "$frames/frames.json" "$app/Contents/Resources/runtime/"
ditto "$frames/frames" "$app/Contents/Resources/runtime/frames"
ditto "$frames/contract" "$app/Contents/Resources/runtime/contract"
cp "$repo/LICENSE" "$repo/LICENSE-ASSETS.md" "$repo/VERSION" "$app/Contents/Resources/"
cp "$repo/docs/images/boncuk-photo.jpg" "$app/Contents/Resources/"
version="$(tr -d '\r\n' < "$repo/VERSION")"
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
numeric="$version"
build="${GITHUB_RUN_NUMBER:-1}"
[[ "$build" =~ ^[1-9][0-9]*$ ]]
cat > "$app/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleExecutable</key><string>Boncuk</string>
<key>CFBundleIdentifier</key><string>com.mkaand.boncuk</string>
<key>CFBundleName</key><string>Boncuk</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>$numeric</string>
<key>CFBundleVersion</key><string>$build</string>
<key>BoncukVersion</key><string>$version</string>
<key>LSMinimumSystemVersion</key><string>13.0</string>
<key>LSUIElement</key><true/>
<key>NSHighResolutionCapable</key><true/>
</dict></plist>
EOF
plutil -lint "$app/Contents/Info.plist"
scratch="$(mktemp -d)"
trap 'rm -rf -- "$scratch"' EXIT
for arch in arm64 x86_64; do
    clang -arch "$arch" -mmacosx-version-min=13.0 -O2 -c "$repo/preview/macos/ZipInflate.c" -o "$scratch/ZipInflate-$arch.o"
    swiftc -O -target "$arch-apple-macosx13.0" -import-objc-header "$repo/preview/macos/ZipInflate.h" \
        "$repo/preview/macos/Engine.swift" "$repo/preview/macos/AmbientSaver.swift" "$repo/preview/macos/main.swift" "$scratch/ZipInflate-$arch.o" -framework IOKit -lz -o "$scratch/Boncuk-$arch"
done
lipo -create "$scratch/Boncuk-arm64" "$scratch/Boncuk-x86_64" -output "$app/Contents/MacOS/Boncuk"
lipo "$app/Contents/MacOS/Boncuk" -verify_arch arm64 x86_64
lipo -archs "$app/Contents/MacOS/Boncuk"
codesign --force --sign - "$app"
codesign --verify --strict "$app"
"$app/Contents/MacOS/Boncuk" --self-test
ditto -c -k --sequesterRsrc --keepParent "$app" "$out/Boncuk-$version-macOS-universal-preview.zip"
unzip -tq "$out/Boncuk-$version-macOS-universal-preview.zip"
cp "$repo/VERSION" "$out/VERSION"
(cd "$out" && shasum -a 256 "Boncuk-$version-macOS-universal-preview.zip" > SHA256SUMS.txt)
printf 'PASS: %s; universal binary, native-runner self-test only\n' "$version"

