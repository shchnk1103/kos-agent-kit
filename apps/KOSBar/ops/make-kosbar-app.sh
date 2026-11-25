#!/usr/bin/env bash
# KOSBar .app bundle assembly (KOS-BAR-IMPL-001):
#   swift build -c release, then assemble a minimal .app bundle
#   (LSUIElement=YES, CFBundleIdentifier=dev.kos.KOSBar).
# Usage: make-kosbar-app.sh [--out /Applications/KOSBar.app]
set -euo pipefail

PKG_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_ROOT="$(cd -- "$PKG_DIR/../.." && pwd)"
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
mkdir -p "$OUT/Contents/MacOS" "$OUT/Contents/Resources/scripts"
cp "$BIN" "$OUT/Contents/MacOS/KOSBar"

# KOS-BAR-AUTODISCOVER-001 (O117): bundle the data scripts so the installed
# app works out of the box, and record the build-time repo root as a
# developer-mode fallback (Info.plist KOSKitRoot).
for script in kos_board.py kos_pm_poll.py; do
  if [[ -f "$REPO_ROOT/scripts/$script" ]]; then
    cp "$REPO_ROOT/scripts/$script" "$OUT/Contents/Resources/scripts/$script"
  else
    echo "ERROR: required script missing: $REPO_ROOT/scripts/$script" >&2
    exit 1
  fi
done

# KOS-BAR-POLISH-001: never ship __pycache__ into the signed bundle
# (runtime also sets PYTHONDONTWRITEBYTECODE=1 as belt-and-braces).
find "$OUT/Contents/Resources/scripts" -name '__pycache__' -type d -prune -exec rm -rf {} +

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

# O117: developer-mode fallback root (build-time source repo path)
/usr/libexec/PlistBuddy -c "Add :KOSKitRoot string $REPO_ROOT" "$OUT/Contents/Info.plist" 2>/dev/null \
  || /usr/libexec/PlistBuddy -c "Set :KOSKitRoot $REPO_ROOT" "$OUT/Contents/Info.plist"

# Ad-hoc sign for local run (non-fatal if skipped)
codesign --force -s - "$OUT" >/dev/null 2>&1 || echo "note: ad-hoc codesign skipped"

echo "==> Verifying bundle"
plutil -lint "$OUT/Contents/Info.plist" >/dev/null && echo "Info.plist OK"
/usr/libexec/PlistBuddy -c "Print :LSUIElement" "$OUT/Contents/Info.plist" | grep -q true && echo "LSUIElement=YES OK"
[[ -x "$OUT/Contents/MacOS/KOSBar" ]] && echo "Executable OK"
[[ -f "$OUT/Contents/Resources/scripts/kos_pm_poll.py" ]] && echo "Bundled scripts OK"
[[ -z "$(find "$OUT/Contents/Resources/scripts" -name '__pycache__' -print -quit)" ]] && echo "No __pycache__ OK"
/usr/libexec/PlistBuddy -c "Print :KOSKitRoot" "$OUT/Contents/Info.plist" >/dev/null && echo "KOSKitRoot OK"

echo "Done: $OUT (launch it, menu bar shows KOS title, no Dock icon)"
