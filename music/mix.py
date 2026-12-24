# 混音与母带：每轨按“有声段的短时响度”定电平，两条混响，最后压到 -14 LUFS

from dsp import *
import subprocess,sys
D='/data/user/0/cc.codroid/files/home/workspace/limu/out/aud/'
def ld(n): x=np.load(D+n+'.npy'); y=np.zeros((2,N),np.float32); k=min(N,x.shape[1]); y[:,:k]=x[:,:k]; return y
def st95(x): h=int(.4*SR); m=x.astype(np.float32).mean(0) if x.ndim>1 else x; k=len(m)//h; e=np.sqrt((x[:,:k*h].reshape(2,k,h)**2).mean((0,2))+1e-12); e=e[e>e.max()*10**(-45/20)]; return 20*np.log10(np.percentile(e,95)+1e-12)
#        目标 dB   声像   大厅  小室  低切  高切
T=dict(
 hero   =(-17.5,  0,   .20, .42, 45, None), knock  =(-22.5, 0, .22, .10, 60, None), tile=(-31, 0, .22, .1, 500, 13000), spire=(-19.5, 0, .50, 0, 45, 15000), drum=(-16.5, 0, .20, .10, 26, 12000), amb=(-31,0,.10,0,20,None),
 violins=(-20.0,-.30,  .42, 0, 180, None), violins2=(-22.5,.22, .46,0,140,None), lowstr=(-21.5,.12,.34,0,45,9000), bass=(-21.5,.10,.16,0,32,3500), cello=(-23.5,.28,.38,0,60,9000), trem=(-26,.0,.40,0,200,None), horn=(-22.0,-.18,.55,0,70,7000), brass=(-26,.26,.45,0,70,8000), choir=(-25.5,0,.60,0,170,10000),
 xiao=(-21.0,.05,.62,.1,220,None), erhu=(-25.0,-.10,.45,.05,200,7500), koto=(-24.0,.24,.42,.1,70,None), harp=(-26.5,-.36,.50,0,90,None), celesta=(-31,.36,.60,0,400,None), pad=(-29.5,0,.42,0,110,8000), timp=(-24,.12,.40,0,38,6000), spicc=(-23.5,.05,.26,0,45,8000))
def cymbals():
    b=Bus(); r=np.random.default_rng(44)
    def crash(dec,lo=1800,seed=0):
        n=int(dec*3*SR); t=np.arange(n)/SR; o=[]
        for c in range(2):
            q=np.random.default_rng(seed*7+c); y=np.zeros(n)
            for a,z,k in((lo,3600,.9),(3600,7000,.62),(7000,13500,.36)): y+=filt(q.standard_normal(n),a,z)*np.exp(-t/(dec*k))
            for f in q.uniform(1500,9500,46): y+=.10*np.sin(2*PI*f*t+q.random()*6.28)*np.exp(-t/(dec*q.uniform(.3,.9)))
            y[:int(.004*SR)]*=np.linspace(0,1,int(.004*SR)); o.append(y)
        o=np.array(o); return o/np.abs(o).max()
    def swell(t1,L,g):
        c=crash(L*.55,seed=int(t1*3)); n=int(L*SR); w=c[:,:n][:,::-1].copy(); t=np.arange(w.shape[1])/SR; w*=(t/L)**1.6; b.add(t1-w.shape[1]/SR,w,g)
    for t,g,d in((25.0,.30,1.5),(33.75,.20,1.1),(52.5,.36,1.7),(57.5,.18,1.0),(70.0,.46,2.3)): b.add(t,crash(d,seed=int(t)),g)
    for t,L,g in((25.0,2.6,.34),(33.75,1.2,.20),(52.5,2.2,.42),(65.0,1.0,.12),(70.0,2.4,.40),(76.25,1.0,.10)): swell(t,L,g)
    for t,g in((25.0,.8),(52.5,.8),(70.0,1.0)):          # 低频下坠
        n=int(1.8*SR); x=np.arange(n)/SR; b.add(t,np.sin(2*PI*np.cumsum(31+22*np.exp(-x/.16))/SR)*np.exp(-x/.62),.50*g)
    return b.x
SEC=[0,7.5,25,33.75,47.5,52.5,65,70,76.25,88.75,98,104]
# 每段的推子（dB）：段的起点依次是 0 7.5 25 33.75 47.5 52.5 65 70 76.25 88.75 98
RIDE=dict(xiao=[-4,-4.5,0,0,-5,0,0,0,0,-7.5,-8.5],lowstr=[0,2,0,4,3,0,4,0,2,11,11],bass=[0,1,0,0,0,0,0,0,1,7,7],pad=[2,3,0,0,1,0,2,0,2,3,4],violins2=[0,0,0,4,4,1,5,0,4,11,11],choir=[0,0,3,0,0,1,4,0,2,10,10],erhu=[0,0,0,-2,0,-1,0,-1,0,1,1],koto=[0,1,0,0,0,0,0,0,1,0,0],
 knock=[0,0,1,2,3,3.5,0,0,0,0,0],tile=[0,0,0,3,5,4,0,0,0,0,0],hero=[0,0,0,0,0,0,0,0,0,0,0],amb=[0,0,0,-2,3,-2,3,0,3,4,6],harp=[0,0,0,0,1,0,0,0,1,3,2],celesta=[0,0,0,0,2,0,0,0,0,5,3],cello=[0,0,1,0,0,0,0,0,4,0,0],spire=[0]*11)
def ride(k):
    r=RIDE.get(k); 
    if r is None: return 1.0
    p=[(0,r[0])]
    for i in range(1,11): p+=[(SEC[i]-.12,r[i-1]),(SEC[i]+.12,r[i])]
    return 10**(env(p+[(104.5,r[-1])])/20)
def shelf(x,f,g): return x+(10**(g/20)-1)*filt(x,f,None,1)
AIR=dict(hero=4.5,knock=5,tile=2,violins=3,violins2=3,harp=3,koto=3,choir=2,xiao=-1.5,cello=2,drum=3)
mix=np.zeros((2,N),np.float32); hall=np.zeros((2,N),np.float32); room=np.zeros((2,N),np.float32); G={}; TB={}
for k,(tg,pan,h,s,lo,hi) in T.items():
    x=ld(k); g=10**((tg-st95(x))/20); G[k]=20*np.log10(g); x=filt(x*g,lo if lo else None,hi) if hi else filt(x*g,lo)
    if k in AIR: x=shelf(x,3200,AIR[k])
    if pan: x=x*np.array([[min(1,1-pan)],[min(1,1+pan)]])
    x=x*ride(k); TB[k]=[db(x[:,int(a*SR):int(b*SR)]) for a,b in zip(SEC[:-1],SEC[1:])]
    mix+=x.astype(np.float32); hall+=(h*x).astype(np.float32); room+=(s*x).astype(np.float32)
c=cymbals(); mix+=c*.55; hall+=c*.16
fo=env([(0,1),(101.8,1),(103.75,0),(110,0)]); mix*=fo; hall*=fo; room*=fo
# 黑场里最后一声：和开头落下的那块木头是同一声
q=ld('hero')[:,int(2.48*SR):int(3.9*SR)]*10**(G['hero']/20)*.92; q=q*np.linspace(1,0,q.shape[1])**.5; i0=int(104.08*SR); mix[:,i0:i0+q.shape[1]]+=q; hall[:,i0:i0+q.shape[1]]+=q*.34; room[:,i0:i0+q.shape[1]]+=q*.45
H=conv(hall,ir(3.1,.030,4600,seed=3)); R=conv(room,ir(1.15,.008,7000,seed=9,width=.8,lowcut=160)); 
wet=env([(0,1),(47.3,1),(47.6,1.7),(52.3,1.6),(52.7,1),(64.8,1),(65.2,1.35),(104,1.25)])
m=mix+H*1.35*wet+R*1.0
# 总线：轻压缩 + 前瞻限幅
def comp(x,th=-18,ratio=2.0,at=.018,re=.24):
    p=np.sqrt(np.maximum(filt((x**2).mean(0),None,12),1e-12)); d=20*np.log10(p+1e-9); over=np.maximum(0,d-th); gr=-over*(1-1/ratio); return x*10**(gr/20)
m=m*10**(env([(0,-1.5),(7.4,-1.5),(7.6,0),(25,0),(47.4,0),(47.7,-1.5),(52.3,-.5),(52.6,.6),(64.8,.6),(65.2,-.5),(69.9,-.5),(70.05,.4),(76.2,.2),(76.6,0),(88.6,0),(89,-2.2),(98,-3),(103.8,-3),(104,-1.6),(110,-1.6)])/20); m=comp(m); m=shelf(filt(m,24),7000,2.0)
def limit(x,ceil):
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    pk=np.abs(x).max(0); w=int(.004*SR)*2+1; e=maximum_filter1d(pk,w); g=np.minimum(1,ceil/np.maximum(e,1e-9)); g=np.minimum(uniform_filter1d(g,w),g if False else uniform_filter1d(g,w)); return x*g
def lufs(p): r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; import re; s=r[r.rindex('Summary'):]; return [float(re.search(k+r':\s+(-?[\d.]+)',s).group(1)) for k in('I','LRA','Peak')]
n=int(END*SR); m=m[:,:n]; m*=env([(0,0),(.05,1),(106.6,1),(107.95,0)],n)
g=10**(-1/20)/np.abs(m).max(); wsave(D+'t.wav',m*g); I,_,_=lufs(D+'t.wav'); g*=10**((-14.2-I)/20)
for _ in range(3): y=limit(m*g,10**(-1.6/20)); wsave(D+'mix.wav',y); I,L,P=lufs(D+'mix.wav'); g*=10**((-14.0-I)/20)
print('          '+' '.join('%5.0f'%x for x in SEC[:-1]))
for k,v in TB.items(): print('%-9s'%k,' '.join('%5.0f'%x if x>-70 else '    .' for x in v))
print('响度 %.1f LUFS  动态 %.1f LU  真峰值 %.1f dB'%(I,L,P)); print(' '.join('%s%+.0f'%(k,v) for k,v in G.items()))
sec=[(0,7.5),(7.5,25),(25,33.75),(33.75,40),(40,47.5),(47.5,52.5),(52.5,65),(65,70),(70,76.25),(76.25,88.75),(88.75,98),(98,104),(104,108)]
for a,b in sec: q=y[:,int(a*SR):int(b*SR)]; f=np.abs(np.fft.rfft(q.mean(0)))**2; fr=np.fft.rfftfreq(q.shape[1],1/SR); bd=[f[(fr>=u)&(fr<v)].sum() for u,v in((20,120),(120,500),(500,2000),(2000,6000),(6000,16000))]; s=sum(bd); print('%5.1f-%5.1f  %.1f dB  频段 %s'%(a,b,db(q),' '.join('%4.1f'%(10*np.log10(x/s+1e-9)) for x in bd)))
