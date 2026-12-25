#!/bin/bash
# ./stills.sh module out.jpg columns f,f,f,f,... : finished frames through 2 processes -> one sheet
export ALT=${ALT-pvp}; m=$1; o=$2; n=$3; IFS=, read -ra F <<< "$4"; a=(); b=(); for i in "${!F[@]}"; do if (( i % 2 )); then b+=(${F[$i]}); else a+=(${F[$i]}); fi; done
j() { local IFS=,; echo "$*"; }
(nice -n 2 python3 cut.py $m still $(j "${a[@]}") 2>&1 | grep -v ontconfig) & [ ${#b[@]} -gt 0 ] && (nice -n 2 python3 cut.py $m still $(j "${b[@]}") 2>&1 | grep -v ontconfig) & wait
python3 - "$m" "$o" "$n" "$4" <<'PY'
import sys, cv2, numpy as np
m,o,n,F=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4].split(','); W=1920//n; H=W*9//16; I=[]
for f in F:
    q=cv2.imread(f'out/{m}_{int(f):05d}.png'); q=np.zeros((1080,1920,3),'u1') if q is None else q; q=cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA); cv2.putText(q,f,(8,20),0,.6,(255,255,255),1,cv2.LINE_AA); I.append(q)
while len(I)%n: I.append(np.zeros((H,W,3),'u1'))
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,88])
PY
