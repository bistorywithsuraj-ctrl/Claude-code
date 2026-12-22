#!/bin/bash
# full final render, two shots at a time (resumable)
run() { r=1280,720,8; case $1 in p*) r=960,540,8;; esac; RES=$r ${BLENDER_PY:-python3} render_shot.py $1 2>&1 | grep -E "^$1 [0-9]|Error|error" | grep -v CUEW >> final.log; }
export -f run
printf '%s\n' s4b s6 s3a s4a s1 s2 s3b s3c p3 p1 p2 p4 | xargs -P 2 -I{} bash -c 'run {}'
[ -f out/p3e/0168.json ] || RES=960,540,8 ${BLENDER_PY:-python3} stage.py 2>&1 | grep -E "^p3e [0-9]|Error" | grep -v CUEW >> final.log   # empty stage for the line-art page
echo ALLDONE >> final.log
