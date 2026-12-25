#!/bin/bash
# after every part is exported: ./finish.sh [song.wav]   -> film, phone-friendly copy, page copies and page pictures (log: out/finish.log)
set -e; cd "$(dirname "$0")"; S=$(cd .. && pwd); say() { echo "$(date -u +%T) $*" | tee -a out/finish.log; }
python3 exp.py join out/film.mp4 $1 2>&1 | grep -v -i fontconfig | tee -a out/finish.log
n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 out/film.mp4); say "film pictures: $n of 5252"; [ "$n" = 5252 ]
C="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -pix_fmt yuv420p -movflags +faststart"
X="-r 24 -fps_mode cfr -pix_fmt yuv420p -c:v libx264 -preset slow -profile:v high -level 4.0 -g 48 -keyint_min 24 -aq-mode 3"
ffmpeg -v error -y -i out/film.mp4 $X -b:v 4300k -maxrate 10M -bufsize 14M -pass 1 -passlogfile out/p1080 -an -f mp4 /dev/null
ffmpeg -v error -y -i out/film.mp4 $X -b:v 4300k -maxrate 10M -bufsize 14M -pass 2 -passlogfile out/p1080 -c:a aac -b:a 192k $C "$S/golden_hour_full_video.t.mp4" && mv "$S/golden_hour_full_video.t.mp4" "$S/golden_hour_full_video.mp4"; say "1080p copy $(stat -c %s "$S/golden_hour_full_video.mp4")"
mkdir -p "$S/page2/site"; W="$S/page2/site"; V="scale=1280:720:flags=lanczos"
ffmpeg -v error -y -i out/film.mp4 -vf $V $X -b:v 1050k -maxrate 3500k -bufsize 6M -pass 1 -passlogfile out/p720 -an -f mp4 /dev/null
ffmpeg -v error -y -i out/film.mp4 -vf $V $X -b:v 1050k -maxrate 3500k -bufsize 6M -pass 2 -passlogfile out/p720 -c:a aac -b:a 112k $C "$W/golden-hour.mp4"; say "page mp4 $(stat -c %s "$W/golden-hour.mp4")"
i=0; for t in 2 21.5 30.1 40.4 57.5 79.8 88.6 112.2 120.4 136.1 168.7 188.2; do i=$((i+1)); ffmpeg -v error -y -ss $(python3 -c "print($t+${OFFS:-0.75})") -i out/film.mp4 -frames:v 1 -vf "crop=1430:804:245:138,scale=640:360:flags=area" -q:v 4 "$W/s$i.jpg"; done
say "page pictures done"
P="-r 24 -fps_mode cfr -c:v libvpx-vp9 -b:v 980k -maxrate 3000k -g 96 -row-mt 1 -tile-columns 2 -threads 4 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709"
ffmpeg -v error -y -i out/film.mp4 -vf $V $P -cpu-used 4 -pass 1 -passlogfile out/pvp9 -an -f webm /dev/null
ffmpeg -v error -y -i out/film.mp4 -vf $V $P -cpu-used 2 -pass 2 -passlogfile out/pvp9 -c:a libopus -b:a 96k "$W/golden-hour.webm"; say "page webm $(stat -c %s "$W/golden-hour.webm")"; say "FINISHED"
for f in "$S/golden_hour_full_video.mp4" "$W/golden-hour.mp4"; do say "$(basename "$f") pictures $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$f"), sound $(ffprobe -v error -select_streams a -show_entries stream=duration -of csv=p=0 "$f") s"; done
say "ALL COPIES READY"
