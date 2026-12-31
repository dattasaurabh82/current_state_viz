#!/bin/bash
# Makes reel_build/sections/S8.mp4: poster card push in, tote clip card at 1.5x, tote still card push in.
# 355 frames, 1080x1920, 30 fps, silent. Also writes the contact sheet reel_build/qa/S8.jpg.
set -euo pipefail
cd "$(dirname "$0")/../.."
SRC=current_state_tote_instagram
QA=reel_build/qa
TMP=$QA/S8_tmp
mkdir -p "$TMP"

ENC=(-c:v libx264 -crf 10 -pix_fmt yuv420p -r 30 -an -colorspace bt709 -color_primaries bt709 -color_trc bt709)
YUV="scale=out_color_matrix=bt709:out_range=tv"

# push <frames> <end zoom>: centred slow zoom on a 2160x3840 still
push() {
  echo "$YUV,format=yuv444p,zoompan=z='1+($2-1)*on/($1-1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=$1:s=1080x1920:fps=30,format=yuv420p,setsar=1"
}

# shot 1: poster, centre 1900x1425, card (1000 px wide, here at 2x)
ffmpeg -v error -y -i "$SRC/poster.jpeg" -vf "format=rgb24,crop=1900:1425,scale=2000:1500:flags=lanczos,pad=2160:3840:(ow-iw)/2:(oh-ih)/2:white,$(push 105 1.06)" -frames:v 105 "${ENC[@]}" "$TMP/1.mp4"

# shot 2: first 7.0 s of the tote clip at 1.5x, card 1000x1250, never cropped
ffmpeg -v error -y -t 7.0 -i "$SRC/mp4/tote_punch_long_4x5.mp4" -vf "setpts=PTS/1.5,fps=30,scale=1000:1250:flags=lanczos,format=rgb24,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:white,tpad=stop_mode=clone:stop_duration=1,$YUV,format=yuv420p,setsar=1" -frames:v 140 "${ENC[@]}" "$TMP/2.mp4"

# shot 3: tote still, card
ffmpeg -v error -y -i "$SRC/stills/tote_still_4_4x5.jpg" -vf "format=rgb24,scale=2000:2500:flags=lanczos,pad=2160:3840:(ow-iw)/2:(oh-ih)/2:white,$(push 110 1.05)" -frames:v 110 "${ENC[@]}" "$TMP/3.mp4"

ffmpeg -v error -y -i "$TMP/1.mp4" -i "$TMP/2.mp4" -i "$TMP/3.mp4" -filter_complex "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]" \
  -map "[v]" -frames:v 355 -c:v libx264 -crf 16 -pix_fmt yuv420p -r 30 -an \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart reel_build/sections/S8.mp4
rm -f "$TMP/1.mp4" "$TMP/2.mp4" "$TMP/3.mp4"
rmdir "$TMP"

# 16 frames evenly spread from frame 0 to frame 354
SEL=$(python3 -c "print('+'.join(r'eq(n\,%d)'%round(i*354/15) for i in range(16)))")
ffmpeg -v error -y -i reel_build/sections/S8.mp4 -vf "select='$SEL',scale=216:384,tile=8x2" -frames:v 1 -q:v 2 "$QA/S8.jpg"

ffprobe -v error -count_frames -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,pix_fmt -of compact reel_build/sections/S8.mp4
