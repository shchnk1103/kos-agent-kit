#!/usr/bin/env bash
# KOSBar .app bundle assembly (KOS-BAR-IMPL-001):
#   swift build -c release, then assemble a minimal .app bundle
#   (LSUIElement=YES, CFBundleIdentifier=dev.kos.KOSBar).
# Usage: make-kosbar-app.sh [--out /Applications/KOSBar.app]
set -euo pipefail

PKG_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="/Applications/KOSBar.app"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --out) OUT="$2"; shift 2 ;;
    -h|--help)
      echo "Usage: make-kosbar-app.sh [--out /Applications/KOSBar.app] (default: /Applications/KOSBar.app)"
      exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

echo "==> swift build -c release ($PKG_DIR)"
swift build --package-path "$PKG_DIR" -c release

BIN="$PKG_DIR/.build/release/KOSBar"
[[ -x "$BIN" ]] || { echo "ERROR: build product not found: $BIN" >&2; exit 1; }

echo "==> Assembling bundle: $OUT"
rm -rf "$OUT"
mkdir -p "$OUT/Contents/MacOS" "$OUT/Contents/Resources"
cp "$BIN" "$OUT/Contents/MacOS/KOSBar"

cat > "$OUT/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>KOSBar</string>
    <key>CFBundleDisplayName</key>
    <string>KOSBar</string>
    <key>CFBundleIdentifier</key>
    <string>dev.kos.KOSBar</string>
    <key>CFBundleExecutable</key>
    <string>KOSBar</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0</string>
    <key>CFBundleVersion</key>
    <string>1</string>
    <key>LSMinimumSystemVersion</key>
    <string>13.0</string>
    <key>LSUIElement</key>
    <true/>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
PLIST

echo "built: $(date '+%Y-%m-%d %H:%M:%S') (swift release)" > "$OUT/Contents/Resources/BUILD.info" || true

# Ad-hoc sign for local run (non-fatal if skipped)
codesign --force -s - "$OUT" >/dev/null 2>&1 || echo "note: ad-hoc codesign skipped"

echo "==> Verifying bundle"
plutil -lint "$OUT/Contents/Info.plist" >/dev/null && echo "Info.plist OK"
/usr/libexec/PlistBuddy -c "Print :LSUIElement" "$OUT/Contents/Info.plist" | grep -q true && echo "LSUIElement=YES OK"
[[ -x "$OUT/Contents/MacOS/KOSBar" ]] && echo "Executable OK"

echo "Done: $OUT (launch it, menu bar shows KOS title, no Dock icon)"
