#!/bin/bash
# Fetches librashader (RetroArch slang shaders at run time, SnowflakePowered/librashader, MPL-2.0) into .deps/librashader/librashader.so
# for a Linux build on the Deck (tools/patch_rashader.py loads it; build.sh copies it next to the game). Source: the project's own
# openSUSE Build Service packages (xUbuntu 24.04 .deb; the GitHub releases carry Windows / macOS only). Release packages: see .github/workflows.
set -e
cd "$(dirname "$0")/.." || exit 1
URL="https://download.opensuse.org/repositories/home:/chyyran:/librashader/xUbuntu_24.04/amd64/"
echo "== librashader: looking up the newest package"
DEB=$(curl -fsSL "$URL" | grep -o 'librashader_[^"/]*_amd64\.deb' | sort -u | tail -1)
[ -n "$DEB" ] || { echo "no package found at $URL"; exit 1; }
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
echo "== download $DEB"
curl -fsSL -o "$T/p.deb" "$URL$DEB"
(cd "$T" && ar x p.deb && tar xf data.tar.*)
mkdir -p .deps/librashader
cp -f "$T"/usr/lib/x86_64-linux-gnu/librashader.so .deps/librashader/
echo "$DEB" > .deps/librashader/VERSION
echo "== done: .deps/librashader/librashader.so ($(du -h .deps/librashader/librashader.so | cut -f1))"
