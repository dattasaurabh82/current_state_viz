#!/bin/bash
# Makes sections/S5.mp4 ("the gaps", 305 frames, 1080x1920, 30 fps, silent)
# and qa/S5.jpg (contact sheet of 16 frames).
set -e
cd "$(dirname "$0")/.."
T=$(mktemp -d)
trap 'rm -r "$T"' EXIT
R=assets/repo
ENC="-c:v libx264 -crf 16 -pix_fmt yuv420p -r 30 -an"
n=0
LIST=()

COVER="scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=rgb24"
cover() { ffmpeg -v error -y -i "$1" -vf "${2}$COVER" -frames:v 1 "$T/still.png"; }
card() { ffmpeg -v error -y -i "$1" -filter_complex "color=white:s=1080x1920,format=rgb24[bg];[0:v]scale=1000:-2:flags=lanczos,format=rgba[c];[bg][c]overlay=(W-w)/2:(H-h)/2:format=rgb,setsar=1,format=rgb24" -frames:v 1 "$T/still.png"; }
next() { n=$((n+1)); OUT="$T/s$(printf %02d $n).mp4"; LIST+=("$OUT"); }
hold() { next; ffmpeg -v error -y -loop 1 -framerate 30 -i "$T/still.png" -frames:v $1 $ENC "$OUT"; }

# 1: frames 0-89, the three photos of the header image
for k in 0 1 2; do cover "$R/current_state_header_img.001.png" "crop=iw/3:ih:$k*iw/3:0,"; hold 30; done
# 2: frames 90-129
cover "$R/opening_fornt_panel_to_access_inners.jpg" ""; hold 40
# 3: frames 130-178
card "$R/net-reset-base-img-blink-fast.jpg"; hold 25
card "$R/net-reset-base-img-rst-btn-longpress.jpg"; hold 24
# 4: frames 179-232
card "$R/radar_embedded_RCWL-0516.jpg"; hold 27
card "$R/radar_embedded_RD-03D.jpg"; hold 27
# 5: frames 233-304, push from 1 to 2 towards 38 % / 51 %
next
ffmpeg -v error -y -i assets/derived/grid_all.png -vf "scale=2160:3840:flags=lanczos,format=rgb24,zoompan=z='1+on/71':x='(iw-iw/zoom)*0.38':y='(ih-ih/zoom)*0.51':d=72:s=1080x1920:fps=30" -frames:v 72 $ENC "$OUT"

IN=(); F=""
for i in "${!LIST[@]}"; do IN+=(-i "${LIST[$i]}"); F+="[$i:v]"; done
mkdir -p sections qa
ffmpeg -v error -y "${IN[@]}" -filter_complex "${F}concat=n=${#LIST[@]}:v=1:a=0[v]" -map "[v]" $ENC sections/S5.mp4

N=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames,width,height,r_frame_rate -of csv=p=0 sections/S5.mp4)
echo "S5 $N"
sel=""; for i in $(seq 0 15); do sel+="+eq(n\,$(( (i*304+7)/15 )))"; done
ffmpeg -v error -y -i sections/S5.mp4 -vf "select=${sel#+},scale=216:384,tile=8x2:padding=4:color=red" -frames:v 1 -q:v 3 qa/S5.jpg
