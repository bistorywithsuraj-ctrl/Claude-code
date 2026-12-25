#!/bin/bash
# after every part is exported: ./finish.sh [song.wav]   -> film, phone-friendly copy, page copies and page pictures (log: out/finish.log)
# only some steps:  STEPS="1080 720" ./finish.sh        steps: join 1080 720 tiles webm
set -e; cd "$(dirname "$0")"; S=$(cd .. && pwd); W="$S/page2/site"; mkdir -p "$W"; STEPS=" ${STEPS:-join 1080 720 tiles webm} "; say() { echo "$(date -u +%T) $*" | tee -a out/finish.log; }; has() { [[ "$STEPS" == *" $1 "* ]]; }
has join && python3 exp.py join out/film.mp4 $1 2>&1 | grep -v -i fontconfig | tee -a out/finish.log
n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 out/film.mp4); say "film pictures: $n of 5252"; [ "$n" = 5252 ]
# A compressed film renews its whole picture now and then. In the middle of a calm shot the eye can catch that as a small tick, so the renewals sit on the cuts of the film (keys.py).
K=$(python3 keys.py out/film.mp4 2> out/keys.log | tail -1); say "$(grep renewals out/keys.log | cut -c1-400)"; [ -n "$K" ]
C="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -pix_fmt yuv420p -movflags +faststart"
X="-r 24 -fps_mode cfr -pix_fmt yuv420p -c:v libx264 -preset slow -profile:v high -level 4.0 -g 600 -keyint_min 1 -sc_threshold 0 -force_key_frames $K -aq-mode 3"; V="scale=1280:720:flags=lanczos"
two() { # two rounds:  two <log name> <out file> <sound rate> <options...>
  local l=$1 o=$2 a=$3; shift 3; ffmpeg -v error -y -i out/film.mp4 "$@" $X -pass 1 -passlogfile out/$l -an -f mp4 /dev/null; ffmpeg -v error -y -i out/film.mp4 "$@" $X -pass 2 -passlogfile out/$l -c:a aac -b:a $a $C "$o.t.mp4" && mv "$o.t.mp4" "$o"; say "$(basename "$o") $(stat -c %s "$o")"; }
has 1080 && two p1080 "$S/golden_hour_full_video.mp4" 192k -b:v 4300k -maxrate 10M -bufsize 14M
has 720 && two p720 "$W/golden-hour.mp4" 112k -vf $V -b:v 1050k -maxrate 3500k -bufsize 6M
has tiles && ./tiles12.sh && say "page pictures done"
P="-r 24 -fps_mode cfr -c:v libvpx-vp9 -b:v 980k -maxrate 3000k -g 96 -row-mt 1 -tile-columns 2 -threads 4 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709"
if has webm; then
  ffmpeg -v error -y -i out/film.mp4 -vf $V $P -cpu-used 4 -pass 1 -passlogfile out/pvp9 -an -f webm /dev/null
  ffmpeg -v error -y -i out/film.mp4 -vf $V $P -cpu-used 2 -pass 2 -passlogfile out/pvp9 -c:a libopus -b:a 96k "$W/golden-hour.webm"; say "page webm $(stat -c %s "$W/golden-hour.webm")"
fi
for f in "$S/golden_hour_full_video.mp4" "$W/golden-hour.mp4"; do say "$(basename "$f") pictures $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$f"), sound $(ffprobe -v error -select_streams a -show_entries stream=duration -of csv=p=0 "$f") s"; done
say "ALL COPIES READY"
