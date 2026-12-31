#!/bin/bash
# Makes qa/site_photos_index.jpg: all site photos, 300 px thumbnails, alphabetical.
set -e
cd "$(dirname "$0")/.."
export LC_ALL=C
T=$(mktemp -d)
i=0
for f in assets/site_photos/*; do
  case "$f" in *.gif|*.GIF) continue;; esac
  ffmpeg -v error -y -i "$f" -vf "scale=300:300:force_original_aspect_ratio=decrease,pad=300:300:(ow-iw)/2:(oh-ih)/2:color=gray,format=rgb24" -frames:v 1 "$T/$(printf %03d $i).png"
  echo "$i $(basename "$f") $(sips -g pixelWidth -g pixelHeight "$f" | awk '/pixel/{printf "%s ",$2}')"
  i=$((i+1))
done
R=$(( (i+5)/6 ))
ffmpeg -v error -y -framerate 1 -i "$T/%03d.png" -vf "tile=6x$R:padding=4:color=white" -frames:v 1 -q:v 3 qa/site_photos_index.jpg
rm -r "$T"
ls assets/repo
