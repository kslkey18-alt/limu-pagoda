// 封面排版：沿用《一沙一世界》那套版式。用法 node gen.mjs 16x9|4x3 底图.png 输出.png
import fs from 'node:fs'; import {launch} from '../../grain/test/cdp.mjs';
const V={'16x9':{W:1920,H:1080,L:70,T:44,c:74,f1:164,f2:212,k:61,m:28,g:'58% 64% at 8% 26%'},'4x3':{W:1600,H:1200,L:56,T:48,c:70,f1:146,f2:192,k:54,m:28,g:'66% 56% at 8% 24%'}};
const [n,bg,out]=process.argv.slice(2),v=V[n];
const html=`<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><style>*{margin:0}body{background:#04121d;width:${v.W}px;height:${v.H}px;overflow:hidden;position:relative}
img{position:absolute;left:0;top:0;width:${v.W}px;height:${v.H}px}
.v{position:absolute;inset:0;background:radial-gradient(${v.g},#04091ac8 0,#04091a96 45%,#04091a3c 76%,transparent 100%)}
.t{position:absolute;left:${v.L}px;top:${v.T}px;font-family:"Noto Serif CJK SC",serif;font-weight:900;color:#fff1d0;white-space:nowrap}
s{display:inline-block;text-decoration:none;background:linear-gradient(90deg,#ffd257,#ff9d2e);color:#1a0c06;font-size:${v.c}px;line-height:1.3;padding:6px 26px 12px;border-radius:12px;-webkit-text-stroke:1.5px #1a0c06;box-shadow:0 8px 30px #0009}
h1{font-size:${v.f1}px;line-height:1.14;font-weight:900;margin-top:16px;-webkit-text-stroke:3.5px #fff1d0;text-shadow:0 0 16px #050a1cf0,0 0 34px #050a1cc0,0 5px 12px #000a}h1 b{color:#ffbe45;-webkit-text-stroke:3.5px #ffbe45}h1 b.g{display:block;font-size:${v.f2}px;line-height:1.12;-webkit-text-stroke:5px #ffbe45;letter-spacing:.01em}
em{display:inline-block;font-style:normal;margin-top:${v.m}px;background:#d8341a;color:#fff;font-size:${v.k}px;line-height:1.3;padding:2px 30px 12px;transform:rotate(-2deg);transform-origin:0 50%;-webkit-text-stroke:1.1px #fff;box-shadow:0 10px 30px #000a}em i{font-style:normal;font-size:1.32em;line-height:1;color:#ffe169;-webkit-text-stroke:3px #ffe169;margin-right:.06em}</style>
<img src="${bg}"><div class=v></div><div class=t><s>最新模型 Claude Opus 5.6</s><h1><b>AI</b>用手机造出<b class=g>千年木塔</b></h1><em><i>99974</i>个零件 一块块搭起来！</em></div>`;
fs.writeFileSync(n+'.html',html); const b=await launch({w:v.W,h:v.H,dpr:1,url:'file://'+process.cwd()+'/'+n+'.html'}); await b.sleep(900); await b.shot(out); await b.close(); fs.unlinkSync(n+'.html'); process.exit(0);
