# Makes sections/S1.mp4 ("the year in dots"): 179 silent frames, 1080x1920, 30 fps.
# Tote dots card, then grid_all.png wiped in from the top, then a push on it. Also writes qa/S1.jpg.
set -euo pipefail
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FF="ffmpeg -hide_banner -loglevel error -y"
ENC="-an -r 30 -c:v libx264 -crf 16 -pix_fmt yuv420p"
G=assets/derived/grid_all.png

$FF -i ../current_state_tote_instagram/mp4/tote_dots_4x5.mp4 -vf "scale=1000:-2:flags=lanczos,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:white,format=rgb24,format=yuv420p,setparams=range=tv:color_primaries=unknown:color_trc=unknown:colorspace=unknown,setsar=1" -frames:v 53 $ENC "$T/a.mp4"

$FF -f lavfi -i "color=white:s=1080x1920:r=30:d=3" -loop 1 -framerate 30 -t 3 -i "$G" -filter_complex \
 "[0]format=yuv420p,setsar=1,settb=AVTB[w];[1]format=yuv420p,setsar=1,fps=30,settb=AVTB[g];[w][g]xfade=transition=wipedown:duration=2:offset=0[v]" \
 -map "[v]" -frames:v 83 $ENC "$T/b.mp4"

$FF -i "$G" -vf "scale=2160:3840:flags=lanczos,zoompan=z='1+0.25*on/42':x='0.45*(iw-iw/zoom)':y='0.40*(ih-ih/zoom)':d=43:s=1080x1920:fps=30,setsar=1" -frames:v 43 $ENC "$T/c.mp4"

$FF -i "$T/a.mp4" -i "$T/b.mp4" -i "$T/c.mp4" -filter_complex "[0][1][2]concat=n=3:v=1:a=0[v]" -map "[v]" -frames:v 179 $ENC sections/S1.mp4

SEL=$(python3 -c "print('+'.join('eq(n\\,%d)'%round(i*178/15) for i in range(16)))")
$FF -i sections/S1.mp4 -vf "select='$SEL',scale=216:384,tile=8x2:padding=4:color=red" -frames:v 1 -q:v 2 qa/S1.jpg
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_read_frames,pix_fmt,codec_name -of csv=p=0 sections/S1.mp4
