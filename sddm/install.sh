#!/bin/bash
# Login screen.  Install: sudo bash install.sh /path/to/wallpaper.jpg     Undo: sudo bash install.sh undo
set -euo pipefail
[ "$EUID" = 0 ] || { echo "Run with sudo."; exit 1; }
src=$(dirname "$(readlink -f "$0")")
theme=/usr/share/sddm/themes/BlissAstronaut conf=/etc/sddm.conf.d/zz-blissnight.conf

if [ "${1:-}" = undo ]; then
  rm -rf "$theme" "$conf"; echo "Removed. Your old login screen is back."; exit
fi

wall=${1:-}
[ -f "$wall" ] && [[ "$(file -b --mime-type "$wall")" = image/* ]] || { echo "Usage: sudo bash install.sh /path/to/wallpaper.jpg"; exit 1; }
rm -rf "$theme"
cp -r --no-preserve=ownership,mode "$src/BlissAstronaut" "$theme"
install -Dm644 "$wall" "$theme/Backgrounds/blissnight.jpg"
mkdir -p /etc/sddm.conf.d
printf '[Theme]\nCurrent=BlissAstronaut\n' > "$conf"
echo "Done. It shows after the next log out."
# /etc/sddm.conf is read last, so a theme set there wins
if grep -s '^[[:space:]]*Current=' /etc/sddm.conf | grep -qv '=BlissAstronaut[[:space:]]*$'; then
  echo "! /etc/sddm.conf also sets a theme and wins. Change its Current= line to: Current=BlissAstronaut"
fi
