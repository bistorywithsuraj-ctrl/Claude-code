#!/bin/bash
# frames + song -> demo (picture 24 fps, audio starts exactly on the first kick)
# plays on phones: High profile, level 4.0, few reference frames. Upload master: CRF=15 RATE=50M LEVEL=4.2 ./mux.sh frames master.mp4
ffmpeg -y -v error -framerate 24 -i ${1:-frames}/%04d.png -ss ${4:-8.08414} -t 10 -i ${3:-song.wav} -af "afade=t=in:d=0.005,afade=t=out:st=9.55:d=0.45" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -profile:v high -level:v ${LEVEL:-4.0} -refs 3 -bf 2 -g 24 -crf ${CRF:-22} -maxrate ${RATE:-9M} -bufsize ${RATE:-9M} -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ac 2 -ar 48000 -movflags +faststart -t 10 ${2:-demo.mp4}
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,bit_rate -of csv ${2:-demo.mp4}
