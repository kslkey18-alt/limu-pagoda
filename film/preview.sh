#!/bin/bash
# 低清全片：preview.sh 宽 spp 起 止 输出
cd /data/user/0/cc.codroid/files/home/workspace/limu/film
python3 - "$@" <<'P'
import sys; sys.argv=['x']+sys.argv[1:]
from shots import *
W,spp,a,b,out=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]; H=W*9//16; H-=H%2; J=Job(W,H,bounces=3)
for i in range(int(round(a*24)),int(round(b*24))): pack(i/24,i/24+.5/24,J,spp,1,3,2)
run(ROOT+'film/inst.bin',J,'-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p '+out)
P
