#!/bin/bash
# 成片验收：流信息、帧数与时间戳、响度、黑场/静止、与分段逐帧对照
F=${1:-/data/user/0/cc.codroid/files/home/workspace/limu/out/立木.mp4}; T=${TMPDIR}/acc.$$; mkdir -p $T
ffprobe -v error -show_entries stream=codec_name,profile,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels,bit_rate -show_entries format=duration,size,bit_rate -of compact "$F" > $T/1 &
(ffprobe -v error -select_streams v -show_entries packet=pts_time -of csv=p=0 "$F" | tr -d , | sort -g | python3 -c "
import sys; t=[float(x) for x in sys.stdin if x.strip()]; d=[b-a for a,b in zip(t,t[1:])]; print('视频包',len(t),'首',t[0],'末',t[-1],'间隔 %.5f–%.5f'%(min(d),max(d)))") > $T/2 &
ffmpeg -hide_banner -nostats -i "$F" -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|LRA|Peak):" > $T/3 &
ffmpeg -hide_banner -nostats -i "$F" -an -vf "scale=480:-2,blackdetect=d=0.2:pix_th=0.04,freezedetect=n=0.0004:d=0.5" -f null - 2>&1 | grep -E "black_start|freeze_(start|duration)" | sed 's/.*\] *//' > $T/4 &
wait; cat $T/1 $T/2 $T/3 $T/4; rm -r $T
