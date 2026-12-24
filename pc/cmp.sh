#!/bin/bash
# cmp.sh 前缀 输出 每行几对 时刻...   上原片下 Blender
cd /data/user/0/cc.codroid/files/home/workspace/limu/pc; P=$1; O=$2; C=$3; shift 3; L=(); for t in "$@"; do [ -s ref/r_$t.jpg ] || ffmpeg -v error -y -ss $t -i /storage/emulated/0/cccodroid/立木/立木_成片.mp4 -frames:v 1 -vf scale=960:-1 ref/r_$t.jpg; montage ref/r_$t.jpg ${P}_$t.png -tile 1x2 -resize 480x270 -geometry 480x270+1+1 -background black test/_p_$t.png; L+=(-label "$t" test/_p_$t.png); done; montage "${L[@]}" -tile ${C}x -geometry +3+2 -background '#333' -fill white $O; rm -f test/_p_*.png; identify $O
