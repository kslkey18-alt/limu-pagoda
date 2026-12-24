#!/bin/bash
# 出成片：finish.sh 分段号... → out/立木.mp4（画面重编码一次 + 配乐），然后并行验收
cd /data/user/0/cc.codroid/files/home/workspace/limu/out/part; O=../立木.mp4; : > l.txt; n=0
for p in "$@"; do [ -s $p.mp4 ] || { echo "缺 $p"; exit 1; }; echo "file '$p.mp4'" >> l.txt; k=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $p.mp4); n=$((n+k)); done
echo "分段合计 $n 帧（应为 2592）"; [ $n = 2592 ] || exit 2
ffmpeg -v error -y -f concat -safe 0 -i l.txt -i ../aud/mix.wav -map 0:v -map 1:a -t 108 -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -profile:v high -g 72 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O.tmp.mp4 && mv $O.tmp.mp4 $O || exit 3
ls -la $O
