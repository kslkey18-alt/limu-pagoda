#!/bin/bash
# 跟在渲染后面走：after.sh 起秒 止秒 编号。画面齐了就质检 + 合字幕；渲染进程没了就报告退出
cd /data/user/0/cc.codroid/files/home/workspace/limu/film; a=$1; b=$2; n=$3; S=../out/seg; idle=0
fa=$((a*24)); fb=$((b*24)); [ $fb -gt 2496 ] && fb=2496
miss(){ m=0; for f in $(seq $((fa/48*48)) 48 $((fb-1))); do [ -s "$(printf "$S/s%04d.mp4" $f)" ] || m=$((m+1)); done; echo $m; }
while [ "$(miss)" -gt 0 ]; do
  if ps -ef | grep -q "[f]inal.sh"; then idle=0; else idle=$((idle+1)); fi
  [ $idle -ge 4 ] && { echo "渲染进程不在了，$a–$b 秒还差 $(miss) 段"; exit 3; }
  sleep 15
done
nice -n 8 python3 compose.py $a $b ../out/part/$n.tmp.mp4 > ../out/part/$n.log 2>&1 & c=$!
nice -n 8 python3 scan.py $fa $fb ../test/sc_$n.jpg; s=$?
wait $c && mv ../out/part/$n.tmp.mp4 ../out/part/$n.mp4 && echo "$(date +%T) $a–$b 秒 合成完成 $(stat -c %s ../out/part/$n.mp4) 字节，质检退出码 $s" || { echo "合成失败"; tail -5 ../out/part/$n.log; exit 4; }
