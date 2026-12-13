#!/bin/bash
# Package test before EVERY release tag (HANDOFF section 3c; user 2026-12-01). It builds the game from the finished AppImage like a new
# player: unpacked, empty HOME, APPIMAGE unset, nothing of this computer's project folder or ~/.cache in reach. CI cannot do this (no ROM).
#   bash packaging/test_appimage.sh ROM [APPIMAGE]      (without APPIMAGE it is built first; needs about 3 GB, 5 to 25 minutes)
# 1 full build, 2 the built files, 3 start without a window, 4 second run = no new build, 5 the RecompLauncher way (GitHub #29) with the
# same build: progress lines, ready.txt, save copied into its data folder, original unchanged, start; mods in its data folder (text, song, workshop data).
# Works only on a COPY of the ROM and a made-up save, in a new folder below PF_TEST_DIR (default ~/Project-Friday-Test/lktest);
# removed when everything is ok, kept when something failed. Windows: push to the branch release-check (windows-check.yml).
set -u -o pipefail
HERE="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
[ $# -ge 1 ] && [ -f "$1" ] || { echo "usage: bash packaging/test_appimage.sh ROM [APPIMAGE]"; exit 2; }
ROM="$(readlink -f "$1")"
BASE="${PF_TEST_DIR:-$HOME/Project-Friday-Test/lktest}"
mkdir -p "$BASE" || exit 1
W="$(mktemp -d "$BASE/package_test.XXXXXX")" || exit 1
fail() { echo "FAILED: $*"; echo "Test folder kept: $W"; exit 1; }

if [ $# -ge 2 ]; then
    [ -f "$2" ] || fail "AppImage not found: $2"
    APP="$(readlink -f "$2")"
else
    echo "== 0/5 building the AppImage"
    mkdir -p "$W/dist"
    python3 "$HERE/make_appimage.py" --out "$W/dist" > "$W/package.log" 2>&1 || { tail -20 "$W/package.log"; fail "make_appimage.py"; }
    APP="$W/dist/Project-Friday-x86_64.AppImage"
fi

mkdir -p "$W/home" "$W/roms" "$W/tmp" "$W/rl"
cp "$ROM" "$W/roms/My Game.md" || fail "copy of the ROM"
head -c 65536 /dev/zero > "$W/roms/My Game.srm"
(cd "$W" && "$APP" --appimage-extract > /dev/null) || fail "unpacking the AppImage"
python3 -m json.tool "$W/squashfs-root/recomplauncher.json" > /dev/null || fail "recomplauncher.json at the root of the AppImage"
# $1 = log, then NAME=value ..., then -- and the arguments of the AppImage
run() {
    local log="$1" e=(); shift
    while [ "$1" != "--" ]; do e+=("$1"); shift; done
    shift
    (cd / && env -i PATH=/usr/bin:/bin HOME="$W/home" TMPDIR="$W/tmp" LANG=C.UTF-8 LANDSTALKER_DATA="$W/data" "${e[@]}" \
        "$W/squashfs-root/AppRun" --rom "$W/roms/My Game.md" --no-gui "$@" < /dev/null) > "$log" 2>&1
}
shortrun=(-- --headless --frames 600)

echo "== 1/5 full build from the package (5 to 25 minutes, log: $W/build.log)"
SECONDS=0
run "$W/build.log" -- --build-only || { tail -25 "$W/build.log"; fail "build"; }
echo "   ok, $((SECONDS / 60)) min $((SECONDS % 60)) s"

echo "== 2/5 built files"
set -- "$W"/data/builds/*/out
[ $# -eq 1 ] || fail "expected exactly one build, found $#"
OUT="$1"
for f in landstalker lang/index.txt roommap/layout.txt worldmap/map.bin worldmap/rooms.txt roomkit.cat; do
    [ -s "$OUT/$f" ] || fail "missing or empty: $f"
done
[ -f "$OUT/../DONE" ] || fail "DONE is missing"
echo "   ok"

echo "== 3/5 start without a window (600 frames)"
run "$W/start.log" -- "${shortrun[@]}" || { tail -25 "$W/start.log"; fail "start"; }
grep -qF "SRAM loaded from $W/roms/My Game.srm" "$W/start.log" || { tail -25 "$W/start.log"; fail "the save next to the ROM was not loaded"; }
echo "   ok"

echo "== 4/5 second run (no new build)"
touch "$W/marker"
run "$W/second.log" -- --build-only || { tail -25 "$W/second.log"; fail "second run"; }
[ -z "$(find "$OUT/landstalker" "$OUT/../DONE" -newer "$W/marker")" ] || fail "the second run built the game again"
echo "   ok"

echo "== 5/5 RecompLauncher (same build)"
RL=(RECOMPLAUNCHER=1 RECOMPLAUNCHER_DATA="$W/rl")
SAVE="$(sha1sum < "$W/roms/My Game.srm")"   # only now: the normal start in step 3 may save next to the ROM
# mods in RecompLauncher's folder (2026-12-02, user: 'muessen wir die Mods auch mit RecompLauncher pruefen?'): an own text + an own song in <data>/Mods
# must reach the build (langbuild 'texts from the mod'), the music table (musicmod.dat) and the Mod Workshop's data (modws.dat P line)
mkdir -p "$W/rl/Mods/lang" "$W/rl/Mods/music"
printf '{"ui_text": {"Display": "Bildschirm RLTEST"}}\n' > "$W/rl/Mods/lang/de.json"
printf 'OggS-test' > "$W/rl/Mods/music/rltest.ogg"; printf '{"pieces": {"16": {"file": "rltest.ogg"}}}\n' > "$W/rl/Mods/music/music.json"
run "$W/rl_prepare.log" "${RL[@]}" -- --build-only || { tail -25 "$W/rl_prepare.log"; fail "RecompLauncher setup step"; }
grep -qx "progress 1 Already built" "$W/rl_prepare.log" || fail "no 'progress 1 Already built' line"
[ -s "$W/rl/ready.txt" ] || fail "ready.txt is missing"
run "$W/rl_start.log" "${RL[@]}" -- "${shortrun[@]}" || { tail -25 "$W/rl_start.log"; fail "RecompLauncher start"; }
grep -q "SRAM loaded from $W/rl/saves/landstalker-.*\.srm" "$W/rl_start.log" || { tail -25 "$W/rl_start.log"; fail "the copied save was not loaded"; }
echo "   ok"
[ "$(sha1sum < "$W/roms/My Game.srm")" = "$SAVE" ] || fail "the RecompLauncher start changed the original save"
OL="$(find "$W/data/builds" -maxdepth 3 -type d -path "*/out/lang" | head -1)"   # (the build folder is shared with the normal start; the start's mod sync rewrote it for <data>/Mods)
[ -n "$OL" ] && [ "$(head -1 "$OL/de.modded" 2>/dev/null)" = "$W/rl/Mods/lang/de.json" ] && grep -aq "RLTEST" "$OL/de.bin" || fail "RecompLauncher: the own text in <data>/Mods was not built in ($OL)"
grep -q "$W/rl/Mods/music/rltest.ogg" "$OL/musicmod.dat" 2>/dev/null || fail "RecompLauncher: musicmod.dat does not name the song in <data>/Mods"
grep -q "^P	$W/rl/Mods\$" "$OL/modws.dat" 2>/dev/null || fail "RecompLauncher: modws.dat (Mod Workshop) does not use <data>/Mods"
echo "   mods in the RecompLauncher folder: text, song and workshop data ok"

rm -rf "$W"
echo "ALL OK: the package builds and starts like on a new player's computer."
