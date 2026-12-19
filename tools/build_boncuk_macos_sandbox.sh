#!/usr/bin/env bash
# Prepare an isolated ad-hoc signed sandbox test bundle, not an App Store upload.
set -euo pipefail
if [[ $# -ne 2 ]]; then
    echo "Usage: bash tools/build_boncuk_macos_sandbox.sh <existing-Boncuk.app> <new-output-dir>" >&2
    exit 2
fi
repo="$(cd "$(dirname "$0")/.." && pwd)"
source_app="$1"
out="$2"
[[ -d "$source_app/Contents/MacOS" && -f "$source_app/Contents/Info.plist" ]] || { echo "Invalid app bundle" >&2; exit 2; }
[[ ! -e "$out" ]] || { echo "Choose a new output directory" >&2; exit 2; }
plutil -lint "$repo/preview/macos/store-sandbox.entitlements"
mkdir -p "$out"
ditto "$source_app" "$out/Boncuk.app"
codesign --force --sign - --entitlements "$repo/preview/macos/store-sandbox.entitlements" "$out/Boncuk.app"
codesign --verify --strict --verbose=2 "$out/Boncuk.app"
codesign -d --entitlements :- "$out/Boncuk.app" 2>/dev/null > "$out/actual-entitlements.plist"
test "$(/usr/libexec/PlistBuddy -c 'Print :com.apple.security.app-sandbox' "$out/actual-entitlements.plist")" = true
"$out/Boncuk.app/Contents/MacOS/Boncuk" --self-test
echo "PASS: isolated sandbox-signed self-test bundle; not a Store-signed build or GUI acceptance"
