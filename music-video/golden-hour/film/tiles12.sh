#!/bin/bash
# the twelve scene pictures of the web page (JPEG wants the bt601 colour matrix, the film uses bt709): film second (+ .06) and what to show: a = whole picture with the black bars, z = closer
cd "$(dirname "$0")"; W=$(cd .. && pwd)/page2/site; i=0
for q in 3.0:a 22.25:z 31.1:a 41.75:a 58.25:z 83.4:a 89.6:z 114.5:z 121.95:a 138.8:z 169.45:z 189.1:z; do i=$((i+1)); [ "${q#*:}" = a ] && C="" || C="crop=1430:804:245:138,"
  ffmpeg -v error -y -ss $(python3 -c "print(${q%:*}+.06)") -i out/film.mp4 -frames:v 1 -vf "${C}scale=640:360:flags=area:in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc,format=yuvj420p" -q:v 4 "$W/s$i.jpg"; done
