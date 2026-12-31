#!/bin/bash
# Makes sections/S2.mp4 ("the device", 320 frames, 1080x1920, 30 fps, silent)
# and qa/S2.jpg (contact sheet of 16 frames).
set -e
cd "$(dirname "$0")/.."
T=$(mktemp -d)
trap 'rm -r "$T"' EXIT
P=assets/site_photos
ENC="-c:v libx264 -crf 16 -pix_fmt yuv420p -r 30 -an"
n=0
LIST=()

# cover still: file, horizontal centre of the subject (share of width)
cover() { ffmpeg -v error -y -i "$1" -vf "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:'max(0,min(iw-1080,iw*$2-540))':'(ih-1920)/2',setsar=1,format=rgb24" -frames:v 1 "$T/still.png"; }
# card still: 1000 px wide on white
card() { ffmpeg -v error -y -i "$1" -filter_complex "color=white:s=1080x1920,format=rgb24[bg];[0:v]scale=1000:-2:flags=lanczos,format=rgba[c];[bg][c]overlay=(W-w)/2:(H-h)/2:format=rgb,setsar=1,format=rgb24" -frames:v 1 "$T/still.png"; }
next() { n=$((n+1)); OUT="$T/s$(printf %02d $n).mp4"; LIST+=("$OUT"); }
hold() { next; ffmpeg -v error -y -loop 1 -framerate 30 -i "$T/still.png" -frames:v $1 $ENC "$OUT"; }
# push: frames, end zoom, towards the centre
push() { next; ffmpeg -v error -y -i "$T/still.png" -vf "scale=2160:3840:flags=lanczos,zoompan=z='1+($2-1)*on/($1-1)':x='(iw-iw/zoom)*0.5':y='(ih-ih/zoom)*0.5':d=$1:s=1080x1920:fps=30" -frames:v $1 $ENC "$OUT"; }

# 1: frames 0-58
cover "$P/PXL_20260123_175041974.LONG_EXPOSURE-01.COVER_3859.jpg" 0.33; push 59 1.08
# 2: frames 59-121
cover "$P/IMG_20251121_123250_354_1440.jpg" 0.5;                        hold 16
cover "$P/PXL_20260123_174418292.LONG_EXPOSURE-01.COVER_4080.jpg" 0.37; hold 16
cover "$P/PXL_20260123_174300178.LONG_EXPOSURE-01.COVER_4080.jpg" 0.68; hold 16
cover "$P/PXL_20260123_173634383.LONG_EXPOSURE-01.COVER_4080.jpg" 0.45; hold 15
# 3: frames 122-178
cover "$P/PXL_20260123_174801362.LONG_EXPOSURE-01.COVER_4013.jpg" 0.46; push 57 1.05
# 4: frames 179-288, faster and faster
card  "$P/Current-State-Enclosure-Drawing_1024.jpg";                    hold 16
cover "$P/IMG_20251121_123250_330_1440.jpg" 0.5;                        hold 14
card  "$P/enclosure_2025-Nov-22_12-15-31PM-000_CustomizedView11598953559_1280.png"; hold 13
cover "$P/PXL_20260106_204631747.PORTRAIT_3072.jpg" 0.5;                hold 12
card  "$P/Current-State-Assembly-View_1024.jpg";                        hold 11
cover "$P/PXL_20260106_205241507_3039.jpg" 0.6;                         hold 10
card  "assets/repo/PCB_render.png";                                     hold 9
cover "$P/PXL_20260123_174018729.PORTRAIT_3341.jpg" 0.22;               hold 9
card  "$P/Assembly_2025-Nov-19_10-55-03PM-000_CustomizedView41381359193_1024.png"; hold 8
cover "$P/PXL_20260106_205146289_3072.jpg" 0.5;                         hold 8
# 5: frames 289-319
cover "$P/PXL_20251211_183429741_2288.jpg" 0.5;                         hold 31

IN=(); F=""
for i in "${!LIST[@]}"; do IN+=(-i "${LIST[$i]}"); F+="[$i:v]"; done
mkdir -p sections qa
ffmpeg -v error -y "${IN[@]}" -filter_complex "${F}concat=n=${#LIST[@]}:v=1:a=0[v]" -map "[v]" $ENC sections/S2.mp4

N=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames,width,height,r_frame_rate -of csv=p=0 sections/S2.mp4)
echo "S2 $N"
sel=""; for i in $(seq 0 15); do sel+="+eq(n\,$(( (i*319+7)/15 )))"; done
ffmpeg -v error -y -i sections/S2.mp4 -vf "select=${sel#+},scale=216:384,tile=8x2:padding=4:color=red" -frames:v 1 -q:v 3 qa/S2.jpg
