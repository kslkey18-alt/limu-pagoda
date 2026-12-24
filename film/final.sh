#!/bin/bash
# 分段渲染，可随时中断续跑；电量低于 22% 且没充电就等。读不到电量（应用在后台时可能被拒）不算没电，照常渲
cd /data/user/0/cc.codroid/files/home/workspace/limu/film; S=../out/seg; N=2496; STEP=48; LOG=../out/final.log
bat(){ timeout 20 priv 'dumpsys battery' 2>/dev/null </dev/null | awk '/^ *level:/{l=$2;g=1} /AC powered: true|USB powered: true|Wireless powered: true/{c=1} END{if(g) print l+0, c+0; else print -1, 0}'; }
order="$*"; [ -z "$order" ] && order=$(seq 0 $STEP $((N-1)))
for a in $order; do b=$((a+STEP)); [ $b -gt $N ] && b=$N; o=$(printf "$S/s%04d.mp4" $a); [ -s "$o" ] && continue
  while :; do set -- $(bat); L=${1:--1}; C=${2:-0}; if [ "$C" = 1 ] || [ "$L" -lt 0 ] || [ "$L" -ge ${MINB:-22} ]; then break; fi; echo "$(date +%T) 电量 $L% 未充电，等待" >> $LOG; sleep 180; done
  t0=$(date +%s); if python3 final.py $a $b "$o.tmp.mp4" >> $LOG 2>&1 </dev/null; then mv "$o.tmp.mp4" "$o"; echo "$(date +%T) 段 $a-$b 完成 $(( $(date +%s)-t0 )) 秒 电量 $L% 充电 $C" >> $LOG; else echo "$(date +%T) 段 $a 失败" >> $LOG; sleep 5; fi
done; echo "$(date +%T) 全部完成" >> $LOG
