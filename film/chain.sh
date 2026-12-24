#!/bin/bash
# 等 78–104 秒正常渲完，再换上低噪点的雾，重渲 64–78 秒。前一批被停掉就不接着跑
cd /data/user/0/cc.codroid/files/home/workspace/limu/film
while ps -eo args | grep -q "[f]inal.sh $(printf '%s ' 1872 1920)"; do sleep 5; done
[ -s ../out/seg/s2448.mp4 ] || { echo "前一批没有渲完，不接着跑"; exit 3; }
cp ../rt3/wf.glsl ../rt3/k_prim.spv ../rt/ && echo "$(date +%T) 换上低噪点的雾，重渲 64-78 秒" >> ../out/final.log
MINB=22 ./final.sh 1536 1584 1632 1680 1728 1776 1824
