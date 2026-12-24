# 音效：全部来自片子的时间表。每个零件落位 = 一声；音色看材质，音高看长短，远近左右看镜头
import sys; sys.path.insert(0,'/data/user/0/cc.codroid/files/home/workspace/limu/film'); sys.path.insert(0,'/data/user/0/cc.codroid/files/home/workspace/limu/music')
from dsp import *
import shots as SH
from shots import state,CATS,CI,HP
OUT='/data/user/0/cc.codroid/files/home/workspace/limu/out/aud/'; os.makedirs(OUT,exist_ok=True)
E=np.load('/data/user/0/cc.codroid/files/home/workspace/limu/film/events.npz'); land,cat,P,size=E['land'],E['cat'].astype(int),E['P'],E['size']; L=size.max(1); V=size.prod(1)
# ---------- 音色 ----------
BAR=np.array([1,2.756,5.404,8.933,13.34,18.64])
def wood(f0,hard=.5,body=.5,seed=0,dur=None):
    r=np.random.default_rng(seed); d=.030+9.5/f0**.93*(1.1); dur=dur or min(1.2,d*7+.08); n=int(dur*SR); t=np.arange(n)/SR; f=f0*BAR*(1+r.normal(0,.012,6)); dec=d/(1+np.arange(6)*(.75-.15*hard))**1.05; amp=np.array([1,.52,.30,.17,.09,.05])*np.array([1,.6+.8*hard,.45+1.1*hard,.3+1.3*hard,hard*1.2,hard])*r.uniform(.75,1.25,6)
    y=np.zeros(n)
    for a,b,c in zip(f,dec,amp):
        if a<19000: y+=c*np.exp(-t/b)*np.sin(2*PI*a*t*(1+.004*np.exp(-t/.01))+r.random()*.6)
    c=filt(r.standard_normal(n),900+2200*hard,min(18000,5200+7000*hard))*np.exp(-t/(.0016+.0022*(1-hard))); k=filt(r.standard_normal(n),90,520)*np.exp(-t/.022)*body; y+=.55*(.4+hard)*c+.9*k; a=int(.0006*SR); y[:a]*=np.linspace(0,1,a); return y/np.abs(y).max()
def clay(f0,seed=0):
    r=np.random.default_rng(seed); f=f0*np.array([1,1.47,2.09,2.56,3.42,4.3])*(1+r.normal(0,.02,6)); y=modal(f,np.array([.045,.035,.028,.020,.014,.010])*r.uniform(.7,1.4),[1,.7,.65,.4,.3,.22],.30,True,r); n=len(y); y+=.5*filt(r.standard_normal(n),3500,12000)*np.exp(-np.arange(n)/SR/.0022); return y/np.abs(y).max()
def metal(f0,dec=2.4,seed=0,bright=1.0):
    r=np.random.default_rng(seed); q=np.array([.5,1,1.183,1.506,2.0,2.514,2.662,3.011,4.166,5.433,6.796,8.215]); a=np.array([.34,.85,.52,.40,1.0,.30,.36,.45,.42,.30,.20,.12])*np.array([1]*5+[bright]*7); d=dec*np.array([1.7,1.0,.72,.55,.50,.33,.30,.27,.19,.13,.10,.07]); t=np.arange(int(min(9,dec*3.6)*SR))/SR; y=np.zeros_like(t)
    for f,b,c in zip(f0*q,d,a):
        if f<20000: y+=c*np.exp(-t/b)*(np.sin(2*PI*f*t+r.random()*6.28)+.6*np.sin(2*PI*f*(1+.0011*r.random())*t+r.random()*6.28))
    s=filt(r.standard_normal(len(t)),2500,9000)*np.exp(-t/.004)*.5*bright; y+=s; y[:int(.0015*SR)]*=np.linspace(0,1,int(.0015*SR)); return y/np.abs(y).max()
def tink(f0,seed=0): r=np.random.default_rng(seed); return modal(f0*np.array([1,2.32,4.25,6.63])*(1+r.normal(0,.01,4)),[.22,.12,.06,.03],[1,.6,.4,.25],.8,True,r)*.5
def drum(f0=52,dec=.85,slap=.35,seed=0,tone=1.0):
    r=np.random.default_rng(seed); n=int((dec*4.5+.2)*SR); t=np.arange(n)/SR; ph=2*PI*np.cumsum(f0*(1+.55*np.exp(-t/.018)+.10*np.exp(-t/.09)))/SR; y=np.sin(ph)*np.exp(-t/dec)
    for q,a,d in((1.593,.42,.42),(2.135,.30,.30),(2.295,.22,.24),(2.653,.20,.20),(2.917,.14,.16),(3.60,.10,.10)): y+=tone*a*np.sin(ph*q+r.random()*6)*np.exp(-t/(dec*d))
    y+=slap*filt(r.standard_normal(n),220,2600)*np.exp(-t/.018)+slap*.5*filt(r.standard_normal(n),1800,7000)*np.exp(-t/.006); y[:40]*=np.linspace(0,1,40); return np.tanh(1.5*y/np.abs(y).max())/np.tanh(1.5)
# ---------- 每个零件 ----------
hero=np.zeros(len(land),bool); hv={}      # 特写：按节拍给定的音
HM={2.5:50,7.5:57,8.75:60,10.0:62,10.3125:65,10.625:67,10.9375:69,11.875:57,12.5:62,13.125:69,13.28125:72,13.4375:74,13.59375:77,14.375:65,15.0:50,15.625:72,15.9375:74,16.25:77,17.5:55,18.125:74,18.4375:77,18.75:53,19.375:79,20.0:57,20.625:62,21.25:77,21.5625:81,21.875:50}
def build():
    kn=Bus(); far=Bus(); ti=Bus(); hr=Bus(); ord_=np.argsort(land); g_=[]
    mc={'瓦':[CI[x] for x in('板瓦','筒瓦','屋脊')],'墙':[CI['墙']],'铁':[CI['塔刹'],CI['铁链']]}
    for t,m in HM.items():
        big=m<=57; y=wood(float(mtof(m))*(1 if m>52 else 1),.42 if big else .62,.95 if big else .4,seed=int(t*100),dur=1.1 if big else .7); f=float(mtof(m)); n=len(y); tt=np.arange(n)/SR; y=y+.55*np.sin(2*PI*f*tt)*np.exp(-tt/(.26 if big else .15)); 
        if m==50: y[:]+= .9*drum(68,.22,.1,int(t*7))[:n] if len(drum(68,.22,.1,1))>=n else 0
        hr.add(t,y/np.abs(y).max(),{50:1.0,53:.95,55:.9,57:.85}.get(m,.62)*(1.12 if t==2.5 else 1),pan=np.clip((m-66)/40,-.35,.35)); 
    bank={}
    def get(kind,k,v):
        key=(kind,k,v)
        if key not in bank:
            f=float(mtof(k)); s=hash((kind,k,v))%99991; bank[key]=(wood(f,.45 if kind=='w' else .7,.5 if kind=='w' else .15,s) if kind in'wr' else clay(f,s) if kind=='c' else None).astype(np.float32)
        return bank[key]
    idx=[i for i in ord_ if 24.9<land[i]<72 and cat[i] not in mc['铁']]; tt=land[idx]; dens=np.histogram(tt,np.arange(24,73,.05))[0]; dens=np.convolve(dens,np.ones(5)/5,'same')/.05     # 每秒多少件
    cam={}
    for i in idx:
        t=land[i]; q=round(t*4)/4
        if q not in cam: S=state(min(q,103.9))[1]; p=np.asarray(S['pos'],float); F=np.asarray(S['tgt'],float)-p; F/=np.linalg.norm(F); R=np.cross(F,np.asarray(S.get('up',(0,0,1)),float)); cam[q]=(p,F,R/np.linalg.norm(R))
        p,F,R=cam[q]; d=P[i]-p; D=np.linalg.norm(d); pan=float(np.clip(d@R/max(D,1)*1.25,-.9,.9)); g=1/(1+(D/16)**1.15); de=dens[min(len(dens)-1,int((t-24)/.05))]; g*=min(1,(26/max(de,1))**.62)
        c=cat[i]; r=np.random.default_rng(int(i)); v=int(i)%3
        if c in mc['瓦']: f=1500*(.36/max(L[i],.12))**.7*r.uniform(.9,1.2); k=int(round(69+12*np.log2(f/440))); kn_=ti; y=get('c',k,v); g*=.42
        elif c in mc['墙']: y=drum(70,.16,.2,int(i)%5,.4).astype(np.float32); g*=.8; kn_=kn
        else:
            f=float(quant(np.array(205*(3.0/max(L[i],.15))**.72*(1.0 if V[i]>.02 else 1.12)))); k=int(round(69+12*np.log2(f/440))); small=V[i]<.012; y=get('r' if small else 'w',k,v); g*=(.55+.45*min(1.6,(V[i]/.12)**.33)); kn_=kn
        kn_.add(t,y,g*r.uniform(.65,1.15),pan)
    print('零件声',len(idx),'音色',len(bank)); return hr,kn,ti
# ---------- 塔刹 ----------
def spire():
    b=Bus(); K=65.0; T=[K-.6,K,K+.3125,K+1.25,K+1.5625,K+1.875,K+2.1875,K+2.5,K+2.8125,K+3.125,K+3.4375,K+3.75,K+4.0625]; m=[50,57,62,66,69,71,74,76,78,81,83,86,90]
    for i,(t,n) in enumerate(zip(T,m)): b.add(t,metal(float(mtof(n)),2.6-.10*i,seed=n,bright=.55+.03*i),.40-.010*i,pan=.32*np.sin(i*1.9))
    for n,g,d in((38,1.0,6.5),(50,.62,5.5),(57,.30,4.5),(62,.34,4.2),(74,.20,3.2),(86,.13,2.6)): b.add(70.0,metal(float(mtof(n)),d,seed=200+n,bright=.7),g)
    r=np.random.default_rng(5); ch=np.flatnonzero(cat==CI['铁链']); 
    for i in ch: b.add(land[i],tink(float(mtof(r.choice([86,88,90,93,95,98,102])))*r.uniform(.995,1.005),int(i)%40),.030*r.uniform(.4,1.2),pan=r.uniform(-.8,.8))
    return b
# ---------- 鼓 ----------
def drums():
    d=Bus(); D={k:[drum(f,dc,sl,s,tn) for s in range(4)] for k,(f,dc,sl,tn) in dict(o=(49,.95,.32,1.0),m=(74,.50,.45,1.0),s=(118,.26,.55,.9),r=(190,.12,.75,.7)).items()}; r=np.random.default_rng(3); b=lambda bar,beat: bar*2.5+(beat-1)*.625
    def h(k,t,g,p=0): d.add(t+r.normal(0,.0035),D[k][r.integers(4)],g*r.uniform(.9,1.08),p)
    # 25 秒：立柱
    for bar,beat,g in((10,1,1.0),(10,3,.7),(11,1,.9),(11,2.5,.55),(11,3,.7),(12,1,.95),(12,2,.55),(12,3,.8),(12,4,.6),(13,1,1.0),(13,1.5,.5),(13,2,.75),(13,2.5,.6)): h('o',b(bar,beat),g)
    for k in range(16): h('m',b(13,1)+k*.625/4*1.0*(20/16)*0+k*.078125,.16+.030*k,.25*(-1)**k) if k<16 else 0
    pat=[('o',1,1.0,0),('m',1.5,.36,-.3),('s',1.75,.24,.35),('m',2,.42,.3),('s',2.5,.40,-.35),('o',2.5,.55,0),('m',3,.40,.25),('s',3.25,.22,-.4),('m',3.5,.45,-.25),('o',4,.72,0),('s',4.5,.42,.35),('s',4.75,.30,-.3)]
    def groove(a,c,g,fill=()):
        for bar in np.arange(a,c):
            for k,bt,v,p in pat:
                t=b(bar,bt)
                if t<c*2.5-.01: h(k,t,v*g,p)
            if int(bar) in fill:
                for q in range(8): h('s' if q%2 else 'm',b(bar,3)+q*.15625,g*(.30+.055*q),.4*np.sin(q))
    groove(13.5,19,.80,(15,18)); 
    for bar in(19,20): h('o',b(bar,1),.34); h('o',b(bar,3),.24)
    for q in range(20): h('m',b(20,1.0)+1.25+q*.0625,.05+.026*q,.3*(-1)**q)
    groove(21,26,1.0,(22,24)); 
    for q in range(16): h('s' if q%2 else 'm',b(25,1)+1.25+q*.078125,.25+.045*q,.4*(-1)**q)
    h('o',65.0,.62); h('o',70.0,1.15); h('o',70.02,.8); h('o',b(29,1),.6); h('o',b(29,3),.42); h('o',b(30,1),.55)
    # 炮声、地震
    for q,a in((0,1.0),(.13,.7),(.31,.9),(.52,.65),(.74,.8)): y=drum(38,.75,.5,int(q*100),.6); n=len(y); y=y+.9*filt(np.random.default_rng(int(q*9)).standard_normal(n),60,900)*np.exp(-np.arange(n)/SR/.22); d.add(86.02+q,y/np.abs(y).max(),.60*a,.5*np.sin(q*17))
    return d
def ambience():
    a=Bus(); r=np.random.default_rng(8); t=np.arange(N)/SR
    def slow(f,s): x=filt(np.random.default_rng(s).standard_normal(N//480+10),None,f/50,o=2) if False else np.interp(np.arange(N)/SR,np.arange(int((END+4)*f))/f,np.random.default_rng(s).random(int((END+4)*f))); return x
    for c in(0,1):
        w=filt(r.standard_normal(N),160,900); w2=filt(r.standard_normal(N),900,3800); g=slow(.5,30+c)**1.6; a.x[c]+=(w*.55*g+w2*.10*g**2)*env([(0,0),(25,0),(28,.35),(33,.22),(47.4,.14),(48.5,.34),(52.5,.20),(57.5,.26),(64.5,.30),(65.5,.75),(71,.7),(72,.34),(76.2,.36),(88.7,.55),(89,.25),(96,.20),(101,.16),(104,0)])
        k=np.zeros(N)                                   # 昼夜一轮，一次呼吸
        for i in range(5): k+=np.exp(-((t-(77.4+2.5*i))/.42)**2)
        a.x[c]+=filt(r.standard_normal(N),300,2600)*k*.20
        for q,A,ln in((80.32,1.0,2.4),(83.15,1.15,2.6)): e=np.where(t>q-.05,np.minimum(1,(t-q+.05)/.12)*np.exp(-np.maximum(0,t-q)/ln*2.2),0); a.x[c]+=filt(r.standard_normal(N),22,95,3)*e*2.6*A+filt(r.standard_normal(N),95,420)*e*.30*A*(.5+.5*np.sin(2*PI*7.3*t+c))
        lap=filt(r.standard_normal(N),250,1500)*(.35+.65*slow(.8,60+c)**2); a.x[c]+=lap*env([(0,0),(88.6,0),(90,.10),(101,.10),(104,0)])
    # 木架在地震里吱呀：粘滑摩擦
    for q in(80.45,80.9,81.5,83.3,83.7,84.2,84.9):
        n=int(.5*SR); tt=np.arange(n)/SR; f=r.uniform(260,520)*(1+.35*np.sin(2*PI*r.uniform(1.5,3)*tt)); ph=np.cumsum(f)/SR; y=(ph%1-.5); y=filt(y,500,3200)*np.clip(np.sin(PI*tt/.5),0,1)**1.5*(.5+.5*np.sign(np.sin(2*PI*31*tt)+.3)); a.add(q,y,.16,r.uniform(-.6,.6))
    # 檐角风铃
    def bell(t0,g,p): a.add(t0,tink(float(mtof(r.choice([93,95,98,100,102,105]))),int(t0*50)%60),g,p)
    for x in np.concatenate([r.uniform(65.5,76,16),r.uniform(76.3,88.6,22),r.uniform(89,103,26),80.35+r.exponential(.5,14),83.2+r.exponential(.6,18)]): bell(float(x),.05*r.uniform(.5,1.2),r.uniform(-.8,.8))
    # 雨燕：暮色里的尖叫，天黑就停
    for i in range(46):
        x=88.9+9.0*r.beta(1.1,2.2); n=int(r.uniform(.10,.32)*SR); tt=np.arange(n)/SR; f=r.uniform(5200,7200)*(1-.22*tt/tt[-1]); y=np.sin(2*PI*np.cumsum(f)/SR)*(.55+.45*np.sin(2*PI*r.uniform(55,85)*tt))*np.clip(np.sin(PI*tt/tt[-1]),0,1)**.7; a.add(x,y,.020*r.uniform(.3,1),r.uniform(-.9,.9))
    # 夜虫
    for f,p,s in((4350,-.6,0),(4720,.55,.37),(3980,.1,.7)):
        e=env([(0,0),(94,0),(98,1),(101.5,1),(103.8,0)]); y=np.sin(2*PI*f*t)*np.clip(np.sin(2*PI*27*t),0,1)*(np.sin(2*PI*1.55*(t+s))>.15)*e; i0=int(93.9*SR); a.add(93.9,y[i0:],.0075,p)
    return a
if __name__=='__main__':
    w=sys.argv[1:] or ['part','spire','drum','amb']; o={}
    if 'part' in w: o['hero'],o['knock'],o['tile']=build()
    if 'spire' in w: o['spire']=spire()
    if 'drum' in w: o['drum']=drums()
    if 'amb' in w: o['amb']=ambience()
    for n,b in o.items(): np.save(OUT+n+'.npy',b.x); print(n,'峰值 %.2f 均方根 %.1f dB'%(np.abs(b.x).max(),db(b.x)))
