#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Poprawia paczkę .deb galerii zbudowaną przez Tauri, żeby pasowała do repozytorium
# APT deb.cyryllo.pl (zasady: ~/Projekty/apt-selfhost/INSTRUKCJA-DLA-PROJEKTOW.md).
#
# Tauri nie pozwala ustawić tych rzeczy w tauri.conf.json:
#   * Package:     z productName robi „sync-local360-galeria” -> synclocal360-galeria (na zawsze),
#   * Maintainer:  lista autorów z Cargo.toml -> osoba z adresem,
#   * .desktop:    „SyncLocal360 Galeria.desktop” -> synclocal360-galeria.desktop (ta sama nazwa
#                  co okno programu i wpis, który AppImage robi w ~/.local/share/applications),
#   * ikona 256 px w katalogu „256x256@2” -> 256x256,
#   * licencja:    GPL-3.0-or-later + NOTICE.md -> /usr/share/doc/synclocal360-galeria/copyright.
#
# Użycie: tools/fix_deb.sh <wejście.deb> <wyjście.deb>
# Część projektu SyncLocal360 (Cyryl Sochacki).
set -euo pipefail

IN=$1
OUT=$2
PKG=synclocal360-galeria
ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

dpkg-deb -R "$IN" "$WORK/p"
P=$WORK/p

# Plik .desktop pod nazwą programu, z polskim i angielskim opisem.
rm -f "$P"/usr/share/applications/*.desktop
cat > "$P/usr/share/applications/$PKG.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=SyncLocal360 Galeria
GenericName=Galeria projektów CAD
GenericName[en]=CAD project gallery
Comment=Przeglądanie i porządkowanie lokalnych kopii projektów Fusion
Comment[en]=Browse and organize local copies of Autodesk Fusion projects
Exec=synclocal360-galeria %f
Icon=synclocal360-galeria
StartupWMClass=synclocal360-galeria
Terminal=false
Categories=Graphics;3DGraphics;Engineering;
Keywords=CAD;Fusion;STEP;f3d;galeria;kopia;backup;
EOF

# Ikony: 256x256@2 -> 256x256.
ICONS=$P/usr/share/icons/hicolor
if [ -d "$ICONS/256x256@2" ]; then
  mkdir -p "$ICONS/256x256"
  cp -r "$ICONS/256x256@2/." "$ICONS/256x256/"
  rm -rf "$ICONS/256x256@2"
fi
test -f "$ICONS/256x256/apps/$PKG.png"

# Licencja i autorzy (format Debiana; pełny tekst GPL jest w /usr/share/common-licenses/GPL-3).
DOC=$P/usr/share/doc/$PKG
mkdir -p "$DOC"
{
  echo 'Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/'
  echo 'Upstream-Name: SyncLocal360'
  echo 'Source: https://github.com/cyryllo/SyncLocal360'
  echo
  echo 'Files: *'
  echo 'Copyright: 2026 Cyryl Sochacki'
  echo 'License: GPL-3.0-or-later'
  echo ' This program is free software: you can redistribute it and/or modify it under'
  echo ' the terms of the GNU General Public License as published by the Free Software'
  echo ' Foundation, either version 3 of the License, or (at your option) any later version.'
  echo ' .'
  echo ' On Debian systems, the complete text of the GNU General Public License version 3'
  echo ' can be found in /usr/share/common-licenses/GPL-3.'
} > "$DOC/copyright"
cp "$ROOT/NOTICE.md" "$DOC/NOTICE.md"

# Pola control.
CTRL=$P/DEBIAN/control
sed -i \
  -e "s/^Package: .*/Package: $PKG/" \
  -e "s/^Maintainer: .*/Maintainer: Cyryl Sochacki <cyrylsochacki@gmail.com>/" \
  "$CTRL"
SIZE=$(du -sk --exclude=DEBIAN "$P" | cut -f1)
sed -i "s/^Installed-Size: .*/Installed-Size: $SIZE/" "$CTRL"

# Sumy MD5 od nowa (zmieniły się pliki).
(cd "$P" && find . -path ./DEBIAN -prune -o -type f -print | sed 's|^\./||' | sort \
  | xargs -d '\n' md5sum > DEBIAN/md5sums)

find "$P" -type d -exec chmod 755 {} +
find "$P/usr/share" -type f -exec chmod 644 {} +
dpkg-deb --root-owner-group -Zxz -b "$P" "$OUT" >/dev/null
dpkg-deb -f "$OUT" Package Version Architecture Maintainer Depends
