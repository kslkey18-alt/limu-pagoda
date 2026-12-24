#!/bin/bash
cd /data/user/0/cc.codroid/files/home/workspace/limu/pc; f=$1; shift; blender -b $f --python-exit-code 1 -P crop.py -- "$@" 2>&1 | grep -E "渲染|Error|error" | tail -8
