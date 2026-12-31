#!/usr/bin/env bash
# Makes sections/S7.mp4 (247 frames): five events, news cut over dayline over day grid, on white.
# Also makes the contact sheet qa/S7.jpg.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
ENC=(-c:v libx264 -crf 16 -pix_fmt yuv420p -r 30 -an)

# event <n> <day> <offset> <cut:frames> [<cut:frames>]
# Each cut plays at normal speed for its frames; a short cut holds its last frame.
event() {
  local n=$1 day=$2 off=$3 total=0 i=0 chain="" labels="" part cut len
  shift 3
  local inputs=()
  for part in "$@"; do
    cut=${part%:*}; len=${part#*:}
    inputs+=(-i "news/$cut.mp4")
    chain+="[$i:v]setpts=PTS-STARTPTS,fps=30,scale=1080:608,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=3,trim=end_frame=$len,setpts=PTS-STARTPTS[c$i];"
    labels+="[c$i]"
    total=$((total + len)); i=$((i + 1))
  done
  ffmpeg -v error -y "${inputs[@]}" \
    -f lavfi -i "color=c=white:s=1080x1920:r=30" \
    -loop 1 -framerate 30 -i "assets/derived/dayline_$day.png" \
    -loop 1 -framerate 30 -i "assets/derived/grid_day_$day.png" \
    -filter_complex "${chain}${labels}concat=n=$i:v=1:a=0[n];
      [$((i + 2)):v]crop=1080:700:0:$off[g];
      [$i:v]format=yuv420p[bg];
      [bg][n]overlay=0:200[a];
      [a][$((i + 1)):v]overlay=0:880[b];
      [b][g]overlay=0:1220,format=yuv420p[v]" \
    -map "[v]" -frames:v "$total" "${ENC[@]}" "$tmp/e$n.mp4"
}

event 1 2026-03-02 0   n01_run_a:55 n01_run_b:48
event 2 2026-04-03 0   n02_run_a:22
event 3 2026-06-16 630 n03_flash:23
event 4 2026-10-17 690 n04_flash:24 n04_run_b:34
event 5 2026-11-05 0   n05_run_a:41

ffmpeg -v error -y -i "$tmp/e1.mp4" -i "$tmp/e2.mp4" -i "$tmp/e3.mp4" -i "$tmp/e4.mp4" -i "$tmp/e5.mp4" \
  -filter_complex "[0:v][1:v][2:v][3:v][4:v]concat=n=5:v=1:a=0[v]" \
  -map "[v]" -frames:v 247 "${ENC[@]}" sections/S7.mp4

sel=""
for i in $(seq 0 15); do n=$(( (i * 246 + 7) / 15 )); sel+="${sel:+ + }eq(n\\,$n)"; done
ffmpeg -v error -y -i sections/S7.mp4 -vf "select='$sel',scale=216:384,tile=8x2:padding=4:color=gray" \
  -frames:v 1 -q:v 2 qa/S7.jpg

rm "$tmp"/e[1-5].mp4
rmdir "$tmp"
ffprobe -v error -count_frames -select_streams v -show_entries stream=width,height,r_frame_rate,nb_read_frames -of csv=p=0 sections/S7.mp4
