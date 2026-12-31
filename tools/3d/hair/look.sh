#!/bin/sh
# One picture of several views, two at a time.   look.sh OUT.png ENTITIES COLOUR SIZE ZOOM VIEW VIEW ...
out=$1; ents=$2; col=$3; size=$4; zoom=$5; shift 5
n=0; files=
for v in "$@"; do
  python view.py "$out.$v.png" "$ents" "$col" "$v" "$size" "$zoom" & files="$files $out.$v.png"; n=$((n+1))
  [ $((n % 2)) = 0 ] && wait
done; wait
python - "$out" $files <<'P'
import sys, os
from PIL import Image
im = [Image.open(f).convert("RGB") for f in sys.argv[2:]]
s = Image.new("RGB", (sum(i.width for i in im), im[0].height)); x = 0
for i in im: s.paste(i, (x, 0)); x += i.width
s.save(sys.argv[1]); [os.remove(f) for f in sys.argv[2:]]
P
