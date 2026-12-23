#!/usr/bin/env bash
# Builds the command-line tool and the desktop app for this machine into build/.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.blood/bin:$PATH"
mkdir -p build
blood build transfuse.cli.main -o build/transfuse

if [ "$(uname -s)" = Linux ]; then
  export BLOOD_CC="$PWD/scripts/linux-cc"
  blood build transfuse.desktop.main -o build/transfuse-studio
  mkdir -p build/fonts && cp desktop/fonts/* build/fonts/
  exit
fi

# macOS takes the app's name and icon from its bundle.
app=build/Transfuse.app/Contents
rm -rf build/Transfuse.app
mkdir -p "$app/MacOS" "$app/Resources"
blood build transfuse.desktop.main -o "$app/MacOS/Transfuse"
cp desktop/mac/Info.plist "$app/"
cp -R desktop/fonts "$app/Resources/Fonts"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/Transfuse.iconset"
# The site's icon, larger and with the margin macOS icons have. Transfuse converts it itself.
sed 's/<svg[^>]*>/<svg xmlns="http:\/\/www.w3.org\/2000\/svg" width="1024" height="1024" viewBox="-7.8 -7.8 79.6 79.6">/' web/host/icon.svg > "$work/icon.svg"
build/transfuse "$work/icon.svg" "$work/icon.png"
for size in 16 32 128 256 512; do
  sips -z $size $size "$work/icon.png" --out "$work/Transfuse.iconset/icon_${size}x$size.png" > /dev/null
  sips -z $((size * 2)) $((size * 2)) "$work/icon.png" --out "$work/Transfuse.iconset/icon_${size}x$size@2x.png" > /dev/null
done
iconutil -c icns "$work/Transfuse.iconset" -o "$app/Resources/Transfuse.icns"
codesign --force --sign - build/Transfuse.app
echo "ok: build/Transfuse.app"

# Install it once with --install; from then on every build refreshes that copy.
# A copy, because Spotlight and launchers often skip links to apps.
installed=/Applications/Transfuse.app
if [ "${1:-}" = --install ] || [ -d "$installed" ]; then
  rm -rf "$installed"
  ditto build/Transfuse.app "$installed"
  echo "ok: $installed"
fi
