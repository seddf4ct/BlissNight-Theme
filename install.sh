#!/bin/bash
# Copies BlissNight into your home folder. No sudo, no downloads. Files it replaces are saved as *.before-blissnight
set -euo pipefail
src=$(dirname "$(readlink -f "$0")")
data=${XDG_DATA_HOME:-$HOME/.local/share} conf=${XDG_CONFIG_HOME:-$HOME/.config}

put() { # put SOURCE TARGET
  mkdir -p "$(dirname "$2")"
  if [ -e "$2" ] && ! diff -rq "$1" "$2" >/dev/null; then
    if [ -e "$2.before-blissnight" ]; then rm -rf "$2"; else mv "$2" "$2.before-blissnight"; fi
  fi
  cp -rT "$1" "$2"; echo "+ $2"
}

put "$src/BlissNight.colors"    "$data/color-schemes/BlissNight.colors"
put "$src/plasma/BlissNight"    "$data/plasma/desktoptheme/BlissNight"
put "$src/aurorae/BlissNight"   "$data/aurorae/themes/BlissNight"
put "$src/kvantum/BlissNight"   "$conf/Kvantum/BlissNight"
put "$src/ghostty/BlissNight"   "$conf/ghostty/themes/BlissNight"
put "$src/rofi/config.rasi"     "$conf/rofi/config.rasi"

echo
echo "Done. Now pick BlissNight in System Settings and Kvantum Manager."
echo "Icons, GTK, Zen and the login screen are separate steps: see README.md"
