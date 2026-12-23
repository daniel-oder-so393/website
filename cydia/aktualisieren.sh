#!/bin/bash
# Neue .deb nach debs/ legen, dann dieses Skript starten (Linux/WSL, braucht dpkg-dev und bzip2).
set -e; cd "$(dirname "$0")"
dpkg-scanpackages -m debs /dev/null > Packages
gzip -9nkf Packages; bzip2 -9kf Packages
{
cat <<'R'
Origin: daniel-oder-so393
Label: daniel-oder-so393
Suite: stable
Version: 1.0
Codename: ios
Architectures: iphoneos-arm
Components: main
Description: Pakete fuer Rootful-Jailbreaks (iphoneos-arm)
R
echo "Date: $(LC_ALL=C date -Ru | sed 's/+0000/UTC/')"
for h in "MD5Sum md5sum" "SHA1 sha1sum" "SHA256 sha256sum"; do set -- $h; echo "$1:"
  for f in Packages Packages.gz Packages.bz2; do echo " $($2 $f | cut -d' ' -f1) $(stat -c%s $f) $f"; done; done
} > Release
