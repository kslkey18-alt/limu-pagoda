# 逐段质检：scan.py 起帧 止帧 [拼图输出]。查帧数、亮度、单帧跳变、孤立亮点；不用显卡
import numpy as np, subprocess, sys, os
ROOT='/data/user/0/cc.codroid/files/home/workspace/limu/'; SEG=ROOT+'out/seg/s%04d.mp4'; STEP=48; FPS=24; CUTS=[7.5,12.5,17.5,25,25.45,33.75,40,47.5,52.5,57.5,65,71.25,76.25,88.75]
def dec(p,w,h,pix,extra=''):
    c=['ffmpeg','-v','error','-threads','2','-i',p,'-vf',f'{extra}scale={w}:{h}:flags=area','-fps_mode','passthrough','-f','rawvideo','-pix_fmt',pix,'-']; d=subprocess.run(c,capture_output=True).stdout; n={'gray':1,'rgb24':3}[pix]; return np.frombuffer(d,np.uint8).reshape(-1,h,w,n)
def flies(p,fr):
    """孤立亮点：比周围 8 个像素都亮 70 级以上"""
    d=dec(p,1920,1080,'gray',f"select='not(mod(n\\,{fr}))',")[...,0].astype(np.int16); o=[]
    for x in d:
        m=np.zeros_like(x)-1
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                if dx or dy: m=np.maximum(m,np.roll(x,(dy,dx),(0,1)))
        o.append(int(((x-m)[2:-2,2:-2]>70).sum()))
    return o
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); L=[]; tiles=[]; bad=[]
    for s in range(a//STEP*STEP,b,STEP):
        p=SEG%s; e=min(s+STEP,2496); g=dec(p,480,270,'rgb24')
        if len(g)!=e-s: bad.append(f'段 {s}：帧数 {len(g)}，应为 {e-s}')
        L.append(g); q=flies(p,12); print(f'段 {s:4d} {s/FPS:6.2f}–{e/FPS:6.2f}s 帧 {len(g)} 亮度 {g.mean():5.1f}（{g.mean((1,2,3)).min():.1f}–{g.mean((1,2,3)).max():.1f}） 亮点 {q}',flush=True)
        tiles+=[g[i] for i in(0,16,32)]
    v=np.concatenate(L).astype(np.float32); f0=a//STEP*STEP; d=np.abs(v[1:]-v[:-1]).mean((1,2,3)); j=np.abs(v[1:-1]-(v[:-2]+v[2:])/2).mean((1,2,3))   # j：这一帧跟前后两帧的平均差多少
    k=11; med=np.array([np.median(j[max(0,i-k):i+k+1]) for i in range(len(j))])
    for i in np.where((j>med*2.2+.6))[0]:
        t=(f0+1+i)/FPS; c=min(abs(t-x) for x in CUTS); print(f'  跳变 {t:7.3f}s 帧 {f0+1+i} 差 {j[i]:.2f}（邻近中位 {med[i]:.2f}）{"← 镜头切换" if c<.06 else ""}')
    sm=[j[i] for i in range(len(j)) if (f0+1+i)%STEP in(0,STEP-1)]; print('段接缝处的单帧差',np.round(sm,2),'全体中位',round(float(np.median(j)),2)); print('问题：',bad or '无')
    if len(sys.argv)>3:
        from PIL import Image; c=6; r=-(-len(tiles)//c); im=np.zeros((r*270,c*480,3),np.uint8)
        for i,t in enumerate(tiles): im[i//c*270:i//c*270+270,i%c*480:i%c*480+480]=t
        Image.fromarray(im).save(sys.argv[3],quality=90)
