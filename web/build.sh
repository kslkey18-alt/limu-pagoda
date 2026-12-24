#!/bin/bash
# 把数据、着色器、界面合成一个网页文件
cd "$(dirname "$0")" && python3 - <<'P'
import base64,zlib,re
z=open('data.z','rb').read(); raw=len(zlib.decompress(z,-15)); js='\n'.join(open('src/'+f).read() for f in('gl.js','data.js','words.js','main.js','ui.js')); assert '</script' not in js
h=open('src/page.html').read().replace('@@RAW@@',str(raw)).replace('@@DATA@@',base64.b64encode(z).decode()).replace('@@JS@@',js); open('index.html','w').write(h); print('index.html %.0f KB'%(len(h.encode())/1024))
P
