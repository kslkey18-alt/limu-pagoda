# 合成：正式画面 + 字幕层 → 成片画面。compose.py 起秒 止秒 输出；或 compose.py still 时刻...
from titles import *
from unstripe import fix
clean=lambda im,t: fix(im,t) if 88.75<=t<104 else im     # 夜景去掉光晕栅格
SEG=ROOT+'out/seg/s%04d.mp4'; STEP=48
def frames(a,b):
    """按帧号读正式画面；超过 104 秒的是黑场"""
    f=a
    while f<b:
        if f>=2496: yield f,np.zeros((H,W,3),np.uint8); f+=1; continue
        s=f//STEP*STEP; e=min(b,s+STEP,2496); p=subprocess.Popen(['ffmpeg','-v','error','-i',SEG%s,'-vf',f'select=gte(n\\,{f-s})','-fps_mode','passthrough','-frames:v',str(e-f),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        for g in range(f,e):
            d=p.stdout.read(W*H*3)
            if len(d)<W*H*3: raise SystemExit(f'第 {g} 帧读不到')
            yield g,np.frombuffer(d,np.uint8).reshape(H,W,3)
        p.stdout.close(); p.wait(); f=e
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t in map(float,sys.argv[2:]):
            for f,x in frames(int(round(t*FPS)),int(round(t*FPS))+1): im=clean(x.astype(np.float32),f/FPS); overlay(im,f/FPS); Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save(ROOT+'test/ov_%.2f.png'%t)
    else:
        a,b=[int(round(float(x)*FPS)) for x in sys.argv[1:3]]; e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15.5','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',sys.argv[3]],stdin=subprocess.PIPE)
        for f,x in frames(a,b): im=clean(x.astype(np.float32),f/FPS); overlay(im,f/FPS); e.stdin.write(np.clip(im+.5,0,255).astype(np.uint8).tobytes())
        e.stdin.close(); sys.exit(e.wait())
