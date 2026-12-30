#!/bin/bash
# Renders every interface picture again and writes the textures.
#
#   tools/ui_art/all.sh <folder with the bpy package> [folder for raw renders]
#
# The first argument is where `pip install --target <folder> bpy` put Blender. The raw renders
# (about 30 MB) go to the second folder, by default a new temporary one.
set -e
here="$(cd "$(dirname "$0")" && pwd)"
bpy="${1:?folder with the bpy package}"
raw="${2:-$(mktemp -d)}"
mkdir -p "$raw"
blender() {
	PYTHONPATH="$bpy" python3 -B "$here/$1" --raw "$raw" "${@:2}" > "$raw/log.txt" 2>&1 || { tail -20 "$raw/log.txt"; exit 1; }
	echo "$1 done"
}

blender sidebar.py --res 448 --samples 96
blender lamps.py
blender button.py --res 448 --samples 64
blender button.py --big --res 760 --samples 64
blender clock.py --res 720 --samples 64
blender portrait.py --res 432 --samples 64
blender room.py
python3 -B "$here/build.py" --raw "$raw"
python3 -B "$here/room.py" --raw "$raw" --build
python3 -B "$here/head.py"
python3 -B "$here/figures.py" "$here/../../gfx/interface/cwp_ui"
python3 -B "$here/poles.py" # all but the sheet of flags, see there
python3 -B "$here/bloc.py"
python3 -B "$here/nations.py" # all but the sheet of flags, see there
python3 -B "$here/sheet.py" --to "$raw"
echo "raw renders and contact sheets: $raw"
