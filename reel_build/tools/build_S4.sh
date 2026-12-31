#!/bin/bash
# Makes sections/S4.mp4 (the player, 276 frames, 1080x1920, 30 fps, no sound)
# and the contact sheet qa/S4.jpg from assets/screens/player_<day>_m.png.
set -e
cd "$(dirname "$0")/.."
S=assets/screens
T=$(mktemp -d)
ENC="-an -c:v libx264 -crf 16 -pix_fmt yuv420p -r 30"

# push <png> <frames> <end zoom> <fixed x share> <fixed y share> <out>
push() {
  ffmpeg -v error -y -i "$1" -vf "scale=2160:3840,zoompan=z='1+($3-1)*on/($2-1)':x='$4*(iw-iw/zoom)':y='$5*(ih-ih/zoom)':d=$2:s=1080x1920:fps=30,setsar=1" -frames:v "$2" $ENC "$6"
}

push $S/player_2026-02-08_m.png 73 1.05 0.5 0.5 "$T/a.mp4"

i=0
for d in 03-02 04-03 06-16 08-26 10-17 11-05 12-24 03-02; do
  i=$((i+1)); n=10; [ $i -eq 8 ] && n=12
  ffmpeg -v error -y -loop 1 -framerate 30 -i $S/player_2026-${d}_m.png -vf "scale=1080:1920,setsar=1" -frames:v $n $ENC "$T/b$i.mp4"
done

# fixed points sit left of the targets so the date text and play button stay in frame
push $S/player_2026-06-16_m.png 38 1.8 0.08 0.23 "$T/c.mp4"
push $S/player_2026-06-16_m.png 83 1.5 0.12 0.85 "$T/d.mp4"

IN=""; F=""; k=0
for f in a b1 b2 b3 b4 b5 b6 b7 b8 c d; do
  IN="$IN -i $T/$f.mp4"; F="$F[$k:v]"; k=$((k+1))
done
ffmpeg -v error -y $IN -filter_complex "${F}concat=n=$k:v=1:a=0[v]" -map "[v]" -frames:v 276 $ENC sections/S4.mp4

# 16 frames spread evenly, first and last included
SEL=""
for j in $(seq 0 15); do SEL="$SEL+eq(n\,$(( (j*275+7)/15 )))"; done
ffmpeg -v error -y -i sections/S4.mp4 -vf "select='${SEL#+}',scale=216:384,tile=8x2" -frames:v 1 -q:v 2 qa/S4.jpg
rm -f "$T"/*.mp4; rmdir "$T"
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,nb_read_frames -of compact sections/S4.mp4
ffprobe -v error -show_entries stream=codec_type -of csv=p=0 sections/S4.mp4
