#!/bin/bash
# Makes sections/S3A.mp4 and sections/S3B.mp4 (334 frames each, 1080x1920, 30 fps, silent),
# "what it does at night", with contact sheets qa/S3A.jpg and qa/S3B.jpg. S3A and S3B differ in shot 2.
set -euo pipefail
cd "$(dirname "$0")/.."
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
FF="ffmpeg -hide_banner -loglevel error -y"
ENC="-an -c:v libx264 -crf 16 -pix_fmt yuv420p -r 30"
MID="-an -c:v libx264 -crf 10 -pix_fmt yuv420p -r 30"

# pan: image, scaled height, frames, output. Left edge to right edge at constant speed.
# A picture narrower than 1080 is centred and stays still.
pan() {
  $FF -i "$1" -vf "scale=-2:$2:flags=lanczos,format=rgba" -frames:v 1 "$T/pan.png"
  $FF -f lavfi -i "color=white:s=1080x1920:r=30,format=rgb24" -loop 1 -framerate 30 -i "$T/pan.png" -filter_complex "[0:v][1:v]overlay=x='if(gt(w,W),-(w-W)*t/($3/30),(W-w)/2)':y=(H-h)/2:eval=frame:format=rgb,format=yuv420p,setsar=1" -frames:v "$3" $MID "$4"
}

R=assets/repo
pan $R/web-monitor-preview-1.png 1500 64 "$T/s1a.mp4"
pan $R/web-monitor-preview-3.png 1500 64 "$T/s1b.mp4"

# shot 2, A: five news flashes, 14 frames each
i=1
for n in n01 n02 n03 n04 n05; do
  $FF -i news/${n}_flash.mp4 -filter_complex "[0:v]scale=1080:608:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt601,setsar=1,setparams=colorspace=unknown:color_primaries=unknown:color_trc=unknown[c];color=white:s=1080x1920:r=30,format=rgb24,format=yuv420p[b];[b][c]overlay=0:656:shortest=1,format=yuv420p" -frames:v 14 $MID "$T/a$i.mp4"
  i=$((i+1))
done

# shot 2, B: code screenshot
pan assets/site_photos/code_scrnshot_1856.png 1300 70 "$T/b.mp4"

pan $R/PipelineOverview.png 1400 69 "$T/s3.mp4"

# shot 4
pan $R/PromptArchitecture.png 800 33 "$T/s4a.mp4"
pan $R/web-monitor-preview-2.png 1500 34 "$T/s4b.mp4"

join() { # output, parts...
  local out=$1; shift
  local in=() lab="" k=0
  for p in "$@"; do in+=(-i "$p"); lab+="[$k:v]setsar=1[v$k];"; k=$((k+1)); done
  local c=""
  for ((j=0;j<k;j++)); do c+="[v$j]"; done
  $FF "${in[@]}" -filter_complex "${lab}${c}concat=n=$k:v=1:a=0[o]" -map "[o]" $ENC "$out"
}

join sections/S3A.mp4 "$T"/s1a.mp4 "$T"/s1b.mp4 "$T"/a{1,2,3,4,5}.mp4 "$T"/s3.mp4 "$T"/s4a.mp4 "$T"/s4b.mp4
join sections/S3B.mp4 "$T"/s1a.mp4 "$T"/s1b.mp4 "$T"/b.mp4 "$T"/s3.mp4 "$T"/s4a.mp4 "$T"/s4b.mp4

# contact sheets: 16 frames spread evenly
sel=$(for i in $(seq 0 15); do printf 'eq(n\,%d)+' $(( (i*333+7)/15 )); done)
sel=${sel%+}
for s in S3A S3B; do
  $FF -i sections/$s.mp4 -vf "select='$sel',scale=216:384,drawbox=c=0x888888:t=1,tile=8x2" -frames:v 1 -update 1 -q:v 3 qa/$s.jpg
  echo "$s $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames,width,height,r_frame_rate,pix_fmt,codec_name -of csv=p=0 sections/$s.mp4) audio=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 sections/$s.mp4 | wc -l | tr -d ' ')"
done
