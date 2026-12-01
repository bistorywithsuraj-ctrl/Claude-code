#!/bin/bash
# Assemble PENNY: frames + soundtrack -> penny.mp4
#   ./make.sh FRAMES_DIR [fps_of_frames=24]   (use 12 if only odd frames are rendered)
set -e
cd "$(dirname "$0")"
FR=${1:-frames}; IN_FPS=${2:-24}
python3 sound.py /tmp/penny.wav
ffmpeg -y -loglevel error -framerate "$IN_FPS" -pattern_type glob -i "$FR/f*.png" -i /tmp/penny.wav \
  -filter_complex "[0:v]scale=1080:1350:flags=lanczos,format=gbrp,split[a][b];[b]gblur=sigma=22,eq=brightness=-0.08[g];\
[a][g]blend=all_mode=screen:all_opacity=0.22,vignette=PI/5,noise=alls=5:allf=t,fps=24,\
fade=t=in:st=0:d=0.6,fade=t=out:st=19.3:d=0.7,format=yuv420p[v]" \
  -map "[v]" -map 1:a -c:v libx264 -crf 17 -preset slow -c:a aac -b:a 192k -t 20 -movflags +faststart penny.mp4
