#!/usr/bin/env bash
# Prep generated clips for the engine: frames (24 fps, native res) -> subject matte -> tracking.
# usage: bash tools/prep_clip.sh                 # every assets/clips/*.mp4
#        bash tools/prep_clip.sh lip_a dance_b    # only these clip names
# Matte: Apple Vision foreground mask via tools/matte (macOS, compiled by scaffold.sh), the free matte. Inside the budget, a Scenario
# video background removal run keyed with tools/matte_keyed.py replaces it (the skill's references/pipeline.md §5).
# Afterwards, for flat color-backdrop clips: .venv/bin/python tools/fixmatte.py <clip> [--white]
cd "$(dirname "$0")/.."
names=("$@")
if [ ${#names[@]} -eq 0 ]; then for f in assets/clips/*.mp4; do names+=("$(basename "$f" .mp4)"); done; fi
refused=0
for n in "${names[@]}"; do
  d="$(.venv/bin/python tools/clip_paths.py "$n")" || {
    refused=1
    continue
  }
  f="assets/clips/$n.mp4"
  [ -f "$f" ] || {
    echo "missing $f"
    continue
  }
  w=$(ffprobe -v error -select_streams v -show_entries stream=width -of csv=p=0 "$f")
  .venv/bin/python tools/prep_video.py "$f" "$n" --fps 24 --width "$w" 2>&1 | grep -v objc | tail -1
  if [ -x tools/matte ]; then
    ./tools/matte "$d"
    .venv/bin/python - "$d" <<'PY' 2>&1 | grep -v objc
import json,sys; p=f'{sys.argv[1]}/meta.json'; m=json.load(open(p)); m['mask']=True; json.dump(m,open(p,'w'),indent=1)
PY
  else echo "$n: no tools/matte binary, so no matte yet. Inside the budget, matte it with Scenario video background removal + tools/matte_keyed.py (the skill's references/pipeline.md §5)"; fi
  .venv/bin/python tools/track.py "$n" 2>&1 | grep -v -E "objc|INFO|WARNING|W0000|I0000" | tail -1
done
echo PREP_DONE
exit "$refused"
