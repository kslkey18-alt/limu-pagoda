# 去掉大光晕的栅格：渲染器的第三档光晕每 16 像素取一次样，小而亮的提灯会印出条纹。
# 从成片反推线性亮度 → 重算"稀疏 − 密集"的差 → 换算回显示值减掉。只用于 88.75 秒之后的夜景
import numpy as np
from scipy.ndimage import convolve1d
from shots import state, ENV, POST
A=np.array([0.842479062253094,0.0423282422610123,0.0423756549057051,0.0784335999999992,0.878468636469772,0.0784336,0.0792237451477643,0.0791661274605434,0.879142973793104]).reshape(3,3).T
B=np.array([1.19687900512017,-0.0528968517574562,-0.0529716355144438,-0.0980208811401368,1.15190312990417,-0.0980434501171241,-0.0990297440797205,-0.0989611768448433,1.15107367264116]).reshape(3,3).T
Ai,Bi=np.linalg.inv(A).astype(np.float32),np.linalg.inv(B).astype(np.float32); A,B=A.astype(np.float32),B.astype(np.float32); LO,HI=-12.47393,4.026069; LW=np.array([.2126,.7152,.0722],np.float32)
def poly(v): x2=v*v; x4=x2*x2; return 15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+0.4298*x2+0.1191*v-0.00232
_v=np.linspace(0,1,8193); _y=np.maximum.accumulate(poly(_v))
def fwd(c,P):   # 线性（已乘暗角）→ 显示 0..1
    v=(np.clip(np.log2(np.maximum(c@A.T,1e-7)),LO,HI)-LO)/(HI-LO); v=np.maximum(poly(v),0)**P['contrast']; l=(v@LW)[...,None]; v=l+(v-l)*P['sat']; return np.clip(v@B.T,0,1)*P['fade']
def inv(x,P):
    v=np.clip(x/max(P['fade'],1e-3),0,1)@Bi.T; l=(v@LW)[...,None]; v=np.maximum(l+(v-l)/P['sat'],0)**(1/P['contrast']); v=np.interp(v,_y,_v).astype(np.float32); return np.maximum(np.exp2(v*(HI-LO)+LO)@Ai.T,0)
_r=26.; _i=np.arange(-68,69); _g=np.exp(-_i**2/(2*_r*_r)).astype(np.float32); KD=_g/_g.sum(); KS=np.where(_i%4==0,_g,0); KS=(KS/KS.sum()).astype(np.float32)
def blur(s,k): return convolve1d(convolve1d(s,k,axis=1,mode='nearest'),k,axis=0,mode='nearest')
def vign(H,W,vg):
    y,x=np.mgrid[0:H,0:W].astype(np.float32); e=np.hypot(((x+.5)/W-.5)*W/H,(y+.5)/H-.5); q=np.clip((e-.25)/.8,0,1); return (1-vg*q*q*(3-2*q))[...,None]
def up4(s,H,W):   # 与着色器相同的双线性放大
    y=(np.arange(H)+.5)/4-.5; x=(np.arange(W)+.5)/4-.5; h,w=s.shape[:2]; y0=np.floor(y).astype(int); x0=np.floor(x).astype(int); fy=(y-y0)[:,None,None].astype(np.float32); fx=(x-x0)[None,:,None].astype(np.float32); c=lambda a,n:np.clip(a,0,n-1); r=s[c(y0,h)]*(1-fy)+s[c(y0+1,h)]*fy; return r[:,c(x0,w)]*(1-fx)+r[:,c(x0+1,w)]*fx
VG={}
def grid(im,t):
    """返回要减掉的线性光差 D（未乘暗角）和参数。只有亮处才可能是光晕的源，其余不必反算"""
    P={**POST,**state(t)[1].get('post',{})}; H,W=im.shape[:2]; V=VG.setdefault((H,W,P['vig']),vign(H,W,P['vig'])); s=np.zeros((H,W,3),np.float32); b=im.max(-1)>110*max(P['fade'],.02); s[b]=inv(im[b][None]/255.,P)[0]/V[b]
    hot=im.min(-1)>246*P['fade']; s[hot]=np.maximum(s[hot],np.array([20.8,10.4,3.5],np.float32)*P['exposure']/1.3)   # 提灯芯子在画面里已经爆白，用已知的灯火亮度
    s=np.minimum(s,24.); h,w=H//4,W//4; q=s[:h*4,:w*4].reshape(h,4,w,4,3).mean((1,3)); l=q.max(-1,keepdims=True); k=np.clip((l-.7)/1.7,0,1); q=q*(k*k*(3-2*k)); return P['bloom']*.22*(blur(q,KS)-blur(q,KD)),V,P
def fix(im,t):
    D,V,P=grid(im,t); H,W=im.shape[:2]; r=np.abs(D).max(-1)>6e-5
    if not r.any() or P['fade']<.02: return im
    y,x=np.where(r); y0,y1,x0,x1=max(0,y.min()*4-8),min(H,y.max()*4+12),max(0,x.min()*4-8),min(W,x.max()*4+12); U=up4(D,H,W)[y0:y1,x0:x1]; m=np.abs(U).max(-1)>5e-5; o=im.copy(); c=inv(im[y0:y1,x0:x1][m][None]/255.,P)[0]; o[y0:y1,x0:x1][m]+=(fwd(np.maximum(c-U[m]*V[y0:y1,x0:x1][m],0)[None],P)[0]-fwd(c[None],P)[0])*255.; return o
if __name__=='__main__':
    import subprocess,sys,time
    from PIL import Image
    R='/data/user/0/cc.codroid/files/home/workspace/limu/'; W3=np.array([.299,.587,.114],np.float32)
    def fr(f,n):
        s=f//48*48; d=subprocess.run(['ffmpeg','-v','error','-i',R+'out/seg/s%04d.mp4'%s,'-vf',f"select='between(n,{f-s},{f-s+n-1})'",'-fps_mode','passthrough','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; return np.frombuffer(d,np.uint8).reshape(-1,1080,1920,3).astype(np.float32)
    f=int(float(sys.argv[1])*24); v=fr(f,6); t0=time.time(); w=np.stack([fix(x,(f+i)/24) for i,x in enumerate(v)]); print('每帧 %.2f 秒'%((time.time()-t0)/6))
    x=inv(v[0]/255.,{**POST,**state(f/24)[1]['post']}); print('正反算误差（级）%.3f'%np.abs(fwd(x,{**POST,**state(f/24)[1]['post']})*255-v[0])[200:900].mean())
    def comb(img,box,ax=0):
        x0,y0,x1,y1=box; p=(img@W3)[y0:y1,x0:x1].mean(ax); n=len(p)//16*16; k=np.arange(n); q=p[:n]-np.polyval(np.polyfit(k,p[:n],4),k); return 2*2*abs((q*np.exp(-2j*np.pi*k/16)).mean())
    a,b=v.mean(0),w.mean(0)
    for n,bx in {'提灯左侧水面':(560,900,720,1000),'塔影暗处':(850,1000,1010,1070),'石台水影':(860,840,1020,870),'水面右下':(1000,1010,1160,1075),'远处水面':(1400,900,1560,1000)}.items(): print(n,'竖条 %.2f→%.2f 级；横条 %.2f→%.2f 级'%(comb(a,bx),comb(b,bx),comb(a,bx,1),comb(b,bx,1)))
    z=lambda x:Image.fromarray(np.clip((x-4)*3.2,0,255).astype(np.uint8)).crop((420,800,1420,1080)); o=Image.new('RGB',(1000,566)); o.paste(z(a),(0,0)); o.paste(z(b),(0,286)); o.resize((2000,1132),Image.LANCZOS).save(R+'test/unstripe_%s.jpg'%sys.argv[1],quality=90)
