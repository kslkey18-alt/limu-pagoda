# 分镜：每个镜头给出任意时刻的机位、镜头、光线、天气
from lib import *
import sched as SC
HP=SC.HP; FPS=24
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def ease5(x): x=np.clip(x,0,1); return x**3*(x*(6*x-15)+10)
def path(keys,t):
    """关键帧 (t, 向量...)：Catmull-Rom，端点速度为零"""
    T=np.array([k[0] for k in keys],float); V=np.array([np.ravel(k[1]) for k in keys],float); t=np.clip(t,T[0],T[-1]); i=min(int(np.searchsorted(T,t,'right'))-1,len(T)-2); h=T[i+1]-T[i]; s=(t-T[i])/h
    m=lambda j: np.zeros(V.shape[1]) if j in(0,len(T)-1) else (V[j+1]-V[j-1])/(T[j+1]-T[j-1])
    a,b=V[i],V[i+1]; ma,mb=m(i)*h,m(i+1)*h; return (2*s**3-3*s*s+1)*a+(s**3-2*s*s+s)*ma+(-2*s**3+3*s*s)*b+(s**3-s*s)*mb
def lin(keys,t): return np.array([np.interp(t,[k[0] for k in keys],c) for c in np.array([np.ravel(k[1]) for k in keys],float).T])
def mixenv(A,B,k):
    A={**ENV,**A}; B={**ENV,**B}; o={}
    for q in A:
        a,b=A[q],B[q]; o[q]=tuple(np.asarray(a,float)*(1-k)+np.asarray(b,float)*k) if isinstance(a,(tuple,list,np.ndarray)) else a*(1-k)+b*k
    return o
def envkeys(keys,t):
    T=[k[0] for k in keys]
    if t<=T[0]: return {**ENV,**keys[0][1]}
    for (a,A),(b,B) in zip(keys[:-1],keys[1:]):
        if t<=b: return mixenv(A,B,ease((t-a)/(b-a)))
    return {**ENV,**keys[-1][1]}
def cyl(a,r,z): q=np.radians(a); return np.array([r*np.cos(q),r*np.sin(q),z])
# ---------- 光线 ----------
SPOT=(*(HP+np.array([0,-.45,.75])),3.4)
studio=dict(sun=(-166,33),sunr=6.0,sunc=(11.5,8.9,6.0),disc=0,zen=(.0035,.0042,.0055),hor=(.0022,.0025,.003),cloud=0,gnd=(.0015,.0015,.0015),fog=(0,0,0),fogs=0,mount=0,spot=SPOT)
# 户外的天光全部由大气散射算出：只给太阳位置、浑浊度、云量；雾色也跟着天光走
S16=(16.,16.,16.)
AIR=dict(atm=1.,sunc=S16,sunr=.55,disc=1,haze=1.5,adapt=.55,cloud=.5,fog=(1,1,1),fogg=.62,fogn=.55,mount=1,gnd=(0,0,0))
dawn={**AIR,'sun':(58,6.0),'cloud':.55,'fogs':.0020,'fogh':22,'haze':1.4}
morn={**AIR,'sun':(5,24),'cloud':.48,'fogs':.0014,'fogh':26}
noon={**AIR,'sun':(-62,46),'cloud':.46,'fogs':.0009,'fogh':30,'haze':1.2}
gold={**AIR,'sun':(-158,11),'cloud':.50,'fogs':.0014,'fogh':24,'haze':1.6}
dusk={**AIR,'adapt':0.,'sun':(-172,-1.0),'cloud':.52,'fogs':.0022,'fogh':20,'stars':.0}
night={**AIR,'adapt':0.,'sun':(-176,-14),'moon':(-60,34),'moonI':.50,'moonb':.5,'cloud':.36,'fogs':.0022,'fogh':20,'stars':.05}
STLAMP=[lamp(HP+np.array([3.4,2.2,2.3]),.6,(34,40,52)),lamp(HP+np.array([-.6,-4.6,-.4]),1.0,(4.2,2.9,1.8))]    # 冷色轮廓光、暖色补光
# ---------- 镜头 ----------
SH=[]
def shot(a,b,name): 
    def d(f): SH.append((a,b,name,f)); return f
    return d
def stl(k): return [[*l[:4],*(np.array(l[4:7])*k),0] for l in STLAMP]
@shot(0,7.5,'一块木头')
def s0(t):
    u=t/7.5; an=np.radians(-122+20*ease(u)); pos=HP+np.array([np.cos(an)*2.25,np.sin(an)*2.25,.66-.14*u]); tg=HP+np.array([0,0,.17]); k=ease((t-.5)/2.4); e={**studio,'sunc':tuple(np.array(studio['sunc'])*k)}
    return dict(pos=pos,tgt=tg,fov=25-1.5*u,env=e,focus=np.linalg.norm(pos-tg)-.20,ap=.017,lamps=stl(k),post=dict(exposure=.92,vig=.55,bloom=.25))
def hero_cam(t,a0,a1,r0,r1,z0,z1,tz0,tz1,f0,f1,T0,T1,ap=.016,env=studio):
    u=ease((t-T0)/(T1-T0))*.4+.6*(t-T0)/(T1-T0); an=np.radians(a0+(a1-a0)*u); r=r0+(r1-r0)*u; pos=HP+np.array([np.cos(an)*r,np.sin(an)*r,z0+(z1-z0)*u]); tg=HP+np.array([0,-.35,tz0+(tz1-tz0)*u]); return dict(pos=pos,tgt=tg,fov=f0+(f1-f0)*u,env=env,focus=np.linalg.norm(pos-tg)-.25,ap=ap,lamps=STLAMP,post=dict(exposure=.92,vig=.5,bloom=.25))
@shot(7.5,12.5,'斗栱一')
def s1(t): return hero_cam(t,-134,-114,3.0,3.1,1.02,.80,.34,.42,26,26,7.5,12.5)
@shot(12.5,17.5,'斗栱二')
def s2(t): return hero_cam(t,-44,-64,4.0,3.9,.95,.60,.66,.80,28,28,12.5,17.5,env={**studio,'sun':(-20,36)})
@shot(17.5,25,'斗栱三')
def s3(t): return hero_cam(t,-142,-112,5.0,6.3,.20,.0,1.02,1.18,31,31,17.5,25,.014)
@shot(25,33.75,'破晓')
def s4(t):
    k=ease5(min(1,(t-25)/6.2)); a=path([(25,-112),(29,-104),(33.75,-80)],t)[0]; r=np.exp(path([(25,np.log(6.3)),(26.6,np.log(9.5)),(28.8,np.log(25)),(31.3,np.log(43)),(33.75,np.log(49))],t)[0]); z=path([(25,0.0),(28,1.5),(31,7.5),(33.75,11)],t)[0]
    c=HP*(1-k); pos=np.array([c[0]+np.cos(np.radians(a))*r,c[1]+np.sin(np.radians(a))*r,HP[2]+z]); tg=(HP+np.array([0,-.35,1.18]))*(1-k)+np.array([0,0,23.])*k
    if t<25.45: e={**studio,'sunc':tuple(np.array(studio['sunc'])*(1-ease((t-25)/.45)))}
    else: e={**dawn,'sun':(58+2*(t-30),-4.6+11.6*ease5((t-25.45)/5.4)**.8+.35*max(0,t-30.8)),'stars':.03*(1-ease((t-26)/1.5))}
    return dict(pos=pos,tgt=tg,fov=31+23*k,env=e,ap=.014*(1-k),focus=np.linalg.norm(pos-tg)-.2,lamps=stl(1-ease((t-25)/1.3)) if t<26.4 else None,post=dict(exposure=.92 if t<25.45 else (.45-.08*np.exp(-((t-28)/1.1)**2))*(.02+.98*ease((t-25.45)/1.5)),vig=.42,bloom=.5))
@shot(33.75,40,'绕行')
def s5(t):
    v=(t-33.75)/6.25; ph=np.degrees(SC.S0-.12)+360*(t-SC.W0)/SC.WT; a=ph-32-10*v; pos=cyl(a,25+2.5*v,9.6+3.4*v); tg=cyl(ph+8,12.0,12.6)
    return dict(pos=pos,tgt=tg,fov=48,env=envkeys([(33.75,{**dawn,'sun':(40,11)}),(40,{**morn,'sun':(16,19)})],t),ap=.02,focus=np.linalg.norm(pos-tg)-3,post=dict(exposure=.47,bloom=.45))
@shot(40,47.5,'层层')
def s6(t):
    u=(t-40)/7.5; pos=cyl(-152+62*(.35*u+.65*ease(u)),50-4*u,11+19*u); return dict(pos=pos,tgt=np.array([0,0,16.5+8.5*u]),fov=46,env=envkeys([(40,{**morn,'sun':(12,22)}),(47.5,{**morn,'sun':(-24,40)})],t),ap=.0,post=dict(exposure=.45,bloom=.4))
@shot(47.5,52.5,'井道')
def s7(t):
    u=(t-47.5)/5; q=np.radians(40+50*u); return dict(pos=np.array([1.2*np.cos(q),1.2*np.sin(q),12.5+14.5*(.5*u+.5*ease(u))]),tgt=np.array([-.6*np.cos(q),-.6*np.sin(q),60.]),fov=84-6*u,env={**noon,'sun':(-52,60),'fogs':.0045,'fogh':80,'fogg':.65,'cloud':.55},roll=28*u,ap=.0,post=dict(exposure=.72,bloom=.5,vig=.35),up=(0,1,0))
@shot(52.5,57.5,'铺瓦')
def s8(t):
    u=(t-52.5)/5; pos=cyl(-132+34*u,23.5-2.0*u,46.2-1.8*u); tg=cyl(-104+32*u,10.2,38.4+1.2*u); return dict(pos=pos,tgt=tg,fov=46,env=envkeys([(52.5,{**noon,'sun':(-40,44)}),(57.5,{**noon,'sun':(-72,42)})],t),ap=.02,focus=np.linalg.norm(pos-tg)-2,post=dict(exposure=.46,bloom=.35))
@shot(57.5,65,'封顶')
def s9(t):
    u=(t-57.5)/7.5; pos=cyl(-58-50*(.4*u+.6*ease(u)),92-6*u,30+27*ease(u)); return dict(pos=pos,tgt=np.array([0,0,32+4*u]),fov=45,env=envkeys([(57.5,{**noon,'sun':(-120,36)}),(65,{**gold,'sun':(-172,14)})],t),ap=.0,post=dict(exposure=.48+.06*u,bloom=.45))
SEA=dict(sea=(8.,37.,.16,.021),seaw=(0,0,.62,0))
@shot(65,71.25,'塔刹')
def s10(t):
    u=(t-65)/6.25; pos=cyl(-68-26*u,16.5-1.5*u,59.0+6.5*ease(u)); return dict(pos=pos,tgt=np.array([0,0,58.6+4.8*ease(u)]),fov=47-3*u,env={**gold,**SEA,'seaw':(t*1.6,t*.5,.62,0),'sun':(-192,7.2),'fogs':.0010,'fogh':40},ap=.012,post=dict(exposure=.40,bloom=.55,sat=1.30))
WPOS=cyl(-101,112,11.5); WTGT=np.array([0,0,33.2]); WF=43
@shot(71.25,76.25,'落成')
def s11(t):
    u=(t-71.25)/5; pos=cyl(-96-5*ease(u),104+8*ease(u),18-6.5*ease(u)); return dict(pos=pos,tgt=WTGT,fov=WF,env={**gold,'sun':(-158-11*(1-u),2.66+6.4*(1-u)),'fogs':.0018,'fogh':14,'sea':(-1.5,6.5,.030,.034),'seaw':(t*1.2,t*.4,.7,0)},ap=.0,post=dict(exposure=.52,contrast=1.26,sat=1.24,bloom=.55),bell=1.8*np.exp(-u*1.2)+.3)
@shot(76.25,88.75,'九百七十年')
def s12(t): return dict(pos=WPOS,tgt=WTGT,fov=WF,env=years(t),ap=0,post=dict(exposure=.46,bloom=.5),sway=quake(t),bell=.6,lamps=shells(t))
WALK=np.array([-9.5,-52.0,0.])
@shot(88.75,104,'它还站着')
def s13(t):
    u=(t-88.75)/15.25; k=ease(u); l=8*ease((t-91.2)/7.0); pos=cyl(-97+6*k,76+42*k,2.3+1.5*k); el=.7-5.4*ease((t-89.2)/7.8)-3.5*ease((t-96)/6); K=16*(1+7.5*ease((t-90.2)/4.5)); w=mixenv({**dusk,'sun':(-172,el),'sunc':(K,K,K*1.05)},{**night,'sun':(-172,el),'sunc':(K,K,K*1.05)},ease((t-91)/6.5))
    return dict(pos=pos,tgt=np.array([0,0,31-4*k]),fov=56-6*k,env={**w,'age':1.0,'wet':1.6,'lit':l,'paper':3.4,'lamp':16},ap=0,lamps=eave_lamps(l)+[lamp(WALK+np.array([.42,.36,.95]),.10,(9,4.6,1.6))],post=dict(exposure=2.3-1.0*ease((t-90)/6),sat=1.10,bloom=.9,fade=1-ease((t-101.6)/2.0)),bell=.5)
def eave_lamps(l):
    o=[]
    for i,(z,a) in enumerate(((8.6,13.4),(20.4,9.0),(29.1,8.6),(37.5,8.2),(45.2,7.8))):
        k=float(np.clip((l-i)/.7,0,1)); 
        for s in range(8): p=cyl(-90+45*s,a,z); o.append(lamp(p,.12,tuple(np.array([30,14.5,4.6])*k*(1.5 if i==0 else 1))))
    return o
YR=lambda t: 1056+970*ease((t-76.25)/12.0)
SHELL=((0,31,-118),(.13,47,-84),(.31,22,-62),(.52,39,-108),(.74,27,-92))
def shells(t):
    """1926：几声炮，几下火光"""
    o=[]
    for d,z,a in SHELL:
        x=t-WAR-d
        if 0<=x<.55: o.append(lamp(cyl(a,13.5 if z<30 else 11.2,z),.8,tuple(np.array([15000,6200,1900.])*np.exp(-x*10))))
    return o or None
def bursts(t):
    o=[]
    for i,(d,z,a) in enumerate(SHELL):
        x=t-WAR-d
        if 0<=x<.17:
            s=3.0+30*x; A=frm(np.array([1.,.2*i,0]),np.array([0,0,1.]),cyl(a,13.5 if z<30 else 11.2,z),[s*1.15,s,s*.95]); o.append(rec('灯笼',18,900+i,1,A,A,[s]*3))
    return o or None
QK=(80.32,83.15); WAR=86.02          # 对应 1305、1626 两次大地震与 1926 年炮火
def quake(t):
    a=0.
    for q,A in((QK[0],.55),(QK[1],.62),(WAR,.22)): d=t-q; a+=A*np.exp(-d*1.8)*np.sin(d*15) if 0<d<3 else 0
    return (a,a*.55)
from scipy.interpolate import PchipInterpolator
_f=[0,.035,.08,.14,.21,.30,.38,.45,.51,.555,.60,.64,.68,.725,.80,.875,.92,.96,1.0]; _e=[-1.0,.5,2.6,8,24,46,24,8,2.6,.5,-1.0,-2.3,-3.8,-6.5,-16,-6.5,-3.8,-2.3,-1.0]
ELP=PchipInterpolator(np.concatenate([np.array(_f[-4:-1])-1,_f,np.array(_f[1:4])+1]),np.concatenate([_e[-4:-1],_e,_e[1:4]]))
def years(t):
    """970 年压进 12.5 秒：日月轮转、四季、风化。太阳连续地升落，天色由大气散射给出"""
    u=(t-76.25)/12.5; x=.505+u*5.0; f=x%1.0; age=ease(u*1.03)**1.15
    # 太阳在地平线附近走得慢：晨昏各占约 0.45 秒，不闪
    el=float(ELP(f)); az=-180*f/.58 if f<.58 else -180-180*(f-.58)/.42; sun=(az,el); v=np.clip((f-.60)/.40,0,1); k=np.sin(np.pi*v); mo=(-25-140*v,8+34*k) if f>.6 else (-20,-20); mi=.15*ease((-el-2.6)/6.5)
    e={**AIR,'sun':sun,'moon':mo,'moonI':mi,'moonb':mi*5.5,'stars':.10*mi/.15,'cloud':.46,'fogs':.0016,'fogh':18,'adapt':.66}
    sn=0.
    for c in(1.95,4.05): sn=max(sn,float(np.clip(1-abs(x-c)/.50,0,1))**.55)
    d=t-WAR; e['flash']=float(np.exp(-d*7)*(.5+.5*np.sin(d*60))) if 0<d<.9 else 0.
    e['lamp']=170.*max([0]+[np.exp(-(t-WAR-q[0])*14) for q in SHELL if 0<=t-WAR-q[0]<.17]); e['snow']=sn; e['age']=float(age); e['wind']=t*14; return e
# ---------- 会动的小东西 ----------
def rec(mesh,mt,seed,mask,A,B,sc): return np.concatenate([[MI[mesh],mt,seed,mask],np.ravel(A),np.ravel(B),sc,[0]])
def frm(X,Z,T,sc):
    X=unit(X); Y=unit(np.cross(Z,X)); Z=np.cross(X,Y); return np.stack([X*sc[0],Y*sc[1],Z*sc[2],T],1)
_r=np.random.default_rng(11); BN=150; BG=_r.integers(0,4,BN); BO=_r.normal(0,1,(BN,3))*[3.6,3.6,2.6]; BP=_r.random(BN)*6.28; BS=_r.uniform(.9,1.12,BN)
def bird_pos(i,t):
    g=BG[i]; th=(.62+.06*g)*t*BS[i]*.98+g*1.7+BP[i]*.12; r=21+5*np.sin(.23*t+g*2)+3*g*.6; z=47+7*np.sin(.31*t+g*1.9)+3*g*.7; q=t*.55+BP[i]; o=BO[i]; return np.array([(r+o[0]+1.5*np.sin(q))*np.cos(th),(r+o[0]+1.5*np.sin(q))*np.sin(th),z+o[2]+1.3*np.sin(q*1.7+1)])
def birds(t0,t1):
    o=[]
    for i in range(BN):
        fr=[]
        for t in(t0,t1):
            p=bird_pos(i,t); v=bird_pos(i,t+.03)-p; ac=bird_pos(i,t+.15)-2*p+bird_pos(i,t-.15); up=np.array([0,0,1.])+ac*.9; fl=np.clip(np.sin(t*1.3+BP[i]*3)*1.6+.4,0,1); a=.10+.75*fl*np.sin(t*2*np.pi*7.2+BP[i]*5); X=unit(v); Y=unit(np.cross(up,X)); Z=np.cross(X,Y); s=2.6
            L=Y*np.cos(a)+Z*np.sin(a); R=-Y*np.cos(a)+Z*np.sin(a); fr.append((np.stack([X*s,Y*s,Z*s,p],1),np.stack([X*s,L*s,np.cross(X,L)*s,p],1),np.stack([X*s,R*s,np.cross(R,X)*s,p],1)))
        for m,k in(('燕身',0),('燕翼',1),('燕翼',2)): o.append(rec(m,14,i,1,fr[0][k],fr[1][k],(2.6,2.6,2.6)))
    return o
_m=np.random.default_rng(5); MT=_m.uniform(-1,1,(320,3))*[2.6,2.6,1.7]+[0,-.6,.9]; MV=_m.normal(0,1,(320,3))*.022; MS=_m.uniform(.0007,.0017,320); MF=_m.random(320)*6.28
def motes(t0,t1):
    o=[]; S=state(t0)[1]; cp=np.asarray(S['pos'],float); fd=S['focus']
    for i in range(320):
        d=np.linalg.norm(HP+MT[i]+MV[i]*t0-cp); coc=2*S['ap']*abs(1/max(d,.05)-1/fd)*1080/(2*np.tan(np.radians(S['fov'])/2))
        if d<.9 or coc>11: continue      # 太近、虚得太开的不要：只会变成噪点
        A=[frm(np.array([1,.3,.2]),np.array([0,0,1.]),HP+MT[i]+MV[i]*t+.03*np.sin(np.array([.5,.4,.3])*t+MF[i]),[MS[i]]*3) for t in(t0,t1)]; o.append(rec('雪片',15,i,1,A[0],A[1],[MS[i]]*3))
    return o
def walker(t):
    p=WALK; X=unit(np.array([.18,1.,0])); Z=np.array([0,0,1.]); o=[]; Y=np.cross(Z,X); br=.004*np.sin(t*1.6)
    for m,mt,T,s in(('人',16,p,1.),('头',17,p+Z*(1.60+br),1.),('斗笠',20,p+Z*(1.655+br),1.),('灯笼',18,p+X*.42+Y*-.30+Z*.95,.9),('灯笼盖',20,p+X*.42+Y*-.30+Z*.95,.9)): A=frm(X,Z,T,[s]*3); o.append(rec(m,mt,3,3,A,A,[s]*3))
    return o
def dyn(t0,t1):
    if t0<25.4: return motes(t0,t1)
    if 85.9<t0<87.1: return bursts(t0)
    if t0>=88.75: return walker(t0)+(birds(t0,t1) if t0<100 else [])
    return None
def state(t):
    for a,b,n,f in SH:
        if a<=t<b: return n,f(t)
    return SH[-1][2],SH[-1][3](min(t,SH[-1][1]-1e-3))
def pack(t0,t1,job,spp,sub,dn,ind,W=None):
    """一帧：快门开合各取一次机位"""
    n,A=state(t0); a,b=[(x[0],x[1]) for x in SH if x[2]==n][0]; B=[f for x,y,m,f in SH if m==n][0](min(max(t1,a),b-1e-4)); g=lambda S,t: params(S['pos'],S['tgt'],S['fov'],{**S['env'],'wind':S['env'].get('wind',0) or t},focus=S.get('focus'),ap=S.get('ap',0),t=t,roll=S.get('roll',0),up=S.get('up',(0,0,1)))
    job.frame(g(A,t0),g(B,t1),t0,t1,spp=spp,sub=sub,lamps=A.get('lamps'),dyn=dyn(t0,t1),sway=A.get('sway',(0,0)),bell=A.get('bell',.35),dn=dn,post=A.get('post',{}),ind=ind,ex=extras(A['env'])); return n
END=104.0
