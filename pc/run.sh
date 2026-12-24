#!/bin/bash
# run.sh 工程 引擎 时刻 宽 采样 前缀 [M]
cd /data/user/0/cc.codroid/files/home/workspace/limu/pc; f=$1; shift; blender -b $f --python-exit-code 1 -P shot.py -- "$@" 2>&1 | grep -vE "mounted|^Fra:|Saved:|^ Time|^$|quit" | tail -${TAILN:-25}
