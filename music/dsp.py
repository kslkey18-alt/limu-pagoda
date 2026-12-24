# 声音的底层：合成、混响、摆位
import numpy as np, os
from scipy.signal import fftconvolve, butter, sosfilt, sosfiltfilt, resample_poly
SR=48000; END=108.0; N=int(SR*(END+2.5)); PI=np.pi
rng=np.random.default_rng(1056)
mtof=lambda m:440*2**((np.asarray(m,float)-69)/12)
PENT=np.array([0,3,5,7,10])     # 羽调五声（以 D 为主音）
def quant(f,root=62,scale=PENT):
    m=69+12*np.log2(np.maximum(f,20)/440); d=(m-root)%12; o=np.floor((m-root)/12); s=np.append(scale,12); k=np.abs(d[...,None]-s).argmin(-1); return mtof(root+12*o+s[k])
def noise(n,r=rng): return r.standard_normal(n)
def filt(x,lo=None,hi=None,o=2,zero=False):
    f=sosfiltfilt if zero else sosfilt
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return f(s,x,axis=-1)
def adsr(n,a,r,p=1.0): e=np.ones(n); na=min(n,int(a*SR)); nr=min(n,int(r*SR)); e[:na]=np.sin(np.linspace(0,PI/2,na))**2 if na else 1; e[n-nr:]*=np.cos(np.linspace(0,PI/2,nr))**2 if nr else 1; return e**p
class Bus:
    def __init__(s): s.x=np.zeros((2,N),np.float32)
    def add(s,t,y,g=1.0,pan=0.0):
        i=int(round(t*SR)); 
        if i>=N or i<-len(y[-1] if y.ndim>1 else y): return
        if y.ndim==1: a=(pan+1)*PI/4; y=np.stack([y*np.cos(a),y*np.sin(a)])*1.2
        j=max(0,-i); i=max(i,0); m=min(y.shape[1]-j,N-i); s.x[:,i:i+m]+=(g*y[:,j:j+m]).astype(np.float32)
def modal(f,dec,amp,dur,phase=True,r=rng):
    t=np.arange(int(dur*SR))/SR; y=np.zeros_like(t)
    for a,b,c in zip(f,dec,amp):
        if a<SR*.46: y+=c*np.exp(-t/b)*np.sin(2*PI*a*t+(r.random()*2*PI if phase else 0))
    return y
def ir(rt,pre=.02,bright=5200,dark=1.0,seed=1,early=True,width=1.0,lowcut=120):
    """合成厅堂：分频段指数衰减噪声 + 早期反射"""
    r=np.random.default_rng(seed); n=int((rt*1.25+pre)*SR); t=np.arange(n)/SR; o=np.zeros((2,n))
    for c in range(2):
        for lo,hi,k in((60,250,1.12),(250,900,1.0),(900,2800,.80),(2800,7000,.52),(7000,14000,.30)):
            b=filt(r.standard_normal(n),lo,hi,2); g=min(1.0,(bright/((lo*hi)**.5))**.9) if (lo*hi)**.5>bright else 1; o[c]+=b*np.exp(-6.9*t/(rt*k*dark))*g/np.sqrt((hi-lo)/2000+.15)
    o*=1-np.exp(-t/.012); 
    if width<1: m=o.mean(0); o=m+(o-m)*width
    p=int(pre*SR); o=np.concatenate([np.zeros((2,p)),o],1)[:,:n]
    if early:
        for i in range(14): d=int((.006+.055*r.random()**1.3)*SR); o[i%2,d]+=.9*(-1)**i*np.exp(-d/SR*22)*o.std()*14*r.uniform(.5,1)
    o=filt(o,lowcut); return (o/np.sqrt((o**2).sum(1,keepdims=True))).astype(np.float32)
def conv(x,h): return np.stack([fftconvolve(x[c],h[c])[:x.shape[1]] for c in(0,1)]).astype(np.float32)
def env(keys,n=N): t=np.arange(n)/SR; k=np.array(keys,float); return np.interp(t,k[:,0],k[:,1]).astype(np.float32)
def wsave(p,x,peak=None):
    from scipy.io import wavfile
    if peak: x=x/np.abs(x).max()*peak
    wavfile.write(p,SR,(np.clip(x,-1,1).T*32767).astype(np.int16))
def db(x): return 20*np.log10(np.sqrt((x.astype(np.float64)**2).mean())+1e-12)
