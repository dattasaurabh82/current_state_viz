# Makes sections/S6.mp4 ("the year as one picture"): 331 silent frames, 1080x1920, 30 fps.
# Viz push, mood list card, tension grid, hope grid, close view of the tie. Also writes qa/S6.jpg.
set -euo pipefail
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FF="ffmpeg -hide_banner -loglevel error -y"
ENC="-an -r 30 -c:v libx264 -crf 16 -pix_fmt yuv420p"

still() { # input, filter, frames, output
  $FF -loop 1 -framerate 30 -i "$1" -vf "$2,setsar=1" -frames:v "$3" $ENC "$4"
}

$FF -i assets/screens/viz_all_m.png -vf "scale=2160:3840:flags=lanczos,zoompan=z='1+0.06*on/113':x='0.5*(iw-iw/zoom)':y='0.3*(ih-ih/zoom)':d=114:s=1080x1920:fps=30,setsar=1" -frames:v 114 $ENC "$T/a.mp4"
# the whole mood list: six rows, gentle tension to no data, with their numbers
$FF -i assets/screens/desk4_all.png -vf "crop=944:512:168:1180,scale=1000:-2:flags=lanczos,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:white" -frames:v 1 "$T/list.png"
still "$T/list.png" "null" 44 "$T/b.mp4"
still assets/derived/grid_tension.png "null" 44 "$T/c.mp4"
still assets/derived/grid_hope.png "null" 66 "$T/d.mp4"

# the first two rows of the mood list: gentle tension 132, cautious hope 131
$FF -i assets/screens/desk4_all.png -vf "crop=944:176:168:1180,scale=1000:-2:flags=lanczos,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:white" -frames:v 1 "$T/tie.png"
$FF -i "$T/tie.png" -vf "scale=2160:3840:flags=lanczos,zoompan=z='1+0.05*on/62':x='0.5*(iw-iw/zoom)':y='0.5*(ih-ih/zoom)':d=63:s=1080x1920:fps=30,setsar=1" -frames:v 63 $ENC "$T/e.mp4"

$FF -i "$T/a.mp4" -i "$T/b.mp4" -i "$T/c.mp4" -i "$T/d.mp4" -i "$T/e.mp4" -filter_complex "[0][1][2][3][4]concat=n=5:v=1:a=0[v]" -map "[v]" -frames:v 331 $ENC sections/S6.mp4

SEL=$(python3 -c "print('+'.join('eq(n\\,%d)'%round(i*330/15) for i in range(16)))")
$FF -i sections/S6.mp4 -vf "select='$SEL',scale=216:384,tile=8x2:padding=4:color=red" -frames:v 1 -q:v 2 qa/S6.jpg
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_read_frames,pix_fmt,codec_name -of csv=p=0 sections/S6.mp4
