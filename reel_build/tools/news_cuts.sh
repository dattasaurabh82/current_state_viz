#!/bin/bash
# Cuts the short pieces out of the five news videos, picture and sound, 1920 x 1080, 30 frames a second.
# Run from the repo folder: bash reel_build/tools/news_cuts.sh
# One line per cut: name, number of the video, start in seconds, length in seconds.

SRC="$(cd "$(dirname "$0")/../.." && pwd)/reel_footage"
OUT="$(cd "$(dirname "$0")/.." && pwd)/news"
mkdir -p "$OUT"

cut_one() {
  local file
  file=$(ls "$SRC"/"$2"_*.mp4 | head -1)
  ffmpeg -v error -y -ss "$3" -i "$file" -t "$4" -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30" \
    -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 "$OUT/$1.mp4" && echo "ok   $1" || echo "FAIL $1"
}

# The flashes of section 3, form A. Half a second is used, a little more is cut.
cut_one n01_flash 01 6.5 0.8     # smoke over the city
cut_one n02_flash 02 327 0.8     # the parachutes
cut_one n03_flash 03 157 0.8     # "final comprehensive agreement"
cut_one n04_flash 04 0.8 0.8     # "special report"
cut_one n05_flash 05 2 0.8       # the election studio

# The run of section 7. Two choices per event, a and b.
cut_one n01_run_a 01 120.5 1.6   # missile launch from a ship
cut_one n01_run_b 01 54.5 1.6    # Khamenei, black ribbon
cut_one n02_run_a 02 30 1.6      # Orion and the Earth
cut_one n02_run_b 02 330 1.6     # the parachutes
cut_one n03_run_a 03 108.5 1.6   # the date card
cut_one n03_run_b 03 126.5 1.6   # the memorandum
cut_one n04_run_a 04 72.5 1.6    # police car at the school
cut_one n04_run_b 04 61 1.6      # the school sign
cut_one n05_run_a 05 1 1.6       # the election studio
cut_one n05_run_b 05 132 1.6     # the hall
