#!/bin/bash
# all 240 finished frames (4 workers), then the MP4:  ./finish.sh [frames_dir]
d=${1:-frames}; mkdir -p $d; for k in 0 1 2 3; do python3 edit.py $d $(seq -s, $k 4 239) skip > fr_$k.log 2>&1 & done; wait
n=$(ls $d/*.png | wc -l); echo "frames $n"; grep -lE "Traceback|Error" fr_?.log; [ $n -eq 240 ] && ./mux.sh $d demo.mp4 && echo FINISHED
