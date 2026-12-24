# 整塔生成：参照应县木塔的层数、柱网与总高（67.31 米），细部按《营造法式》推定，属艺术复原而非测绘
import numpy as np, struct, json, sys
import kit
from kit import FEN as F, T8, extrude, lathe, cbox, Soup
rng=np.random.default_rng(1056)
C225=np.cos(np.pi/8)
CATS='台基 柱础 立柱 阑额 栌斗 华栱 横栱 小斗 下昂 耍头 枋 梁 楼板 檐椽 飞椽 望板 角梁 板瓦 筒瓦 屋脊 勾栏 门窗 墙 塔刹 风铃 铁链 斜撑 槫'.split()
CI={n:i for i,n in enumerate(CATS)}
# 材质号（着色器里同号）
STONE,WOOD,ELM,COLW,TILE,IRON,PLASTER,PAPER,LACQ,BRONZE,PLANK,BRICK,GOLD=1,2,3,4,5,6,7,8,9,10,11,12,13

class Scene:
    def __init__(s): s.mesh=[]; s.mname={}; s.names=[]; s.M=[]; s.meta=[]; s.cur=8; s.jc=0; s.grp=0; s.ng=0
    def set(s): s.ng+=1; s.grp=s.ng
    def jit(s,a=4e-4): s.jc+=1; return a*np.sin(s.jc*12.9898+.7)
    def m(s,name,fn):
        if name not in s.mname:
            r=fn(); r=r.mesh() if isinstance(r,Soup) else r; s.mname[name]=len(s.mesh); s.mesh.append(r); s.names.append(name)
        return s.mname[name]
    def put(s,mesh,T,X,Z,mat,cat,lvl,seq=0.0,sc=None,kind=0):
        """批量放置：T 位置，X 局部 x 轴方向，Z 大致朝上方向，sc 三轴缩放"""
        T=np.atleast_2d(np.asarray(T,float)); n=len(T); X=np.broadcast_to(np.asarray(X,float),(n,3)); Z=np.broadcast_to(np.asarray(Z,float),(n,3))
        X=X/np.linalg.norm(X,axis=1,keepdims=True); Y=np.cross(Z,X); Y/=np.linalg.norm(Y,axis=1,keepdims=True); Z=np.cross(X,Y)
        sc=np.ones((n,3)) if sc is None else np.broadcast_to(np.asarray(sc,float),(n,3))
        M=np.stack([X*sc[:,:1],Y*sc[:,1:2],Z*sc[:,2:3],T],2)
        q=np.zeros((n,8)); q[:,6]=s.cur; q[:,7]=s.grp; q[:,0]=mesh; q[:,1]=mat; q[:,2]=CI[cat]; q[:,3]=lvl; q[:,4]=seq; q[:,5]=kind
        s.M.append(M); s.meta.append(q)
S=Scene()
UP=np.array([0,0,1.])
def side(k):
    S.cur=int(k)%8; S.jc=0; return side_(k)
def cor(k):
    S.cur=int(k)%8; S.jc=0; return cor_(k)
def side_(k): a=-np.pi/2+k*np.pi/4; return np.array([np.cos(a),np.sin(a),0]),np.array([-np.sin(a),np.cos(a),0])
def cor_(k): a=-np.pi/2+k*np.pi/4+np.pi/8; return np.array([np.cos(a),np.sin(a),0]),np.array([-np.sin(a),np.cos(a),0])
def beam(L,w,h,b=0.006): L=round(L,2); return S.m(f'beam{L:.2f}x{w:.3f}x{h:.3f}',lambda:cbox(L,w,h,b))

# ---------- 铺作 ----------
AL=np.arctan(0.4); CA,SA=np.cos(AL),np.sin(AL)
def g(L,**k): return S.m('gong%g%s'%(L,''.join(f'{a}{b}' for a,b in sorted(k.items()))),lambda:kit.gong(L,**k))
LUDOU=lambda:S.m('栌斗',lambda:kit.dou(32,32,24,24,20,8,4)); LUJ=lambda:S.m('角栌斗',lambda:kit.dou(36,36,28,28,20,8,4))
JH=lambda:S.m('交互斗',lambda:kit.dou(18,16,14,12)); SD=lambda:S.m('散斗',lambda:kit.dou(16,14,12,10,ears=2))
def arms(P,n,t,lvl,kind,sq,k=1.0,lat=True,tail=True,nidao=True,xie=False,inner=True,lat0=True,kd=0):
    """一缝出跳：P 栌斗底心，n 出跳方向，t 横向；k 斜缝放大系数。返回（撩檐跳距, 榑心高）分°"""
    at=lambda x,y,z:P+n*(x*k*F)+t*(y*F)+UP*(z*F+S.jit())
    H=lambda L,x,z,s:S.put(g(L,full=True,notch='bot'),at(x,0,z),n,UP,WOOD,'华栱',lvl,sq+s,kind=kd)
    def Y(L,x,z,s,seg=4):
        if not lat: return
        S.put(g(L,seg=seg),at(x,0,z),t,UP,WOOD,'横栱',lvl,sq+s,kind=kd); e=L/2-6
        for sy in(-1,1): S.put(SD(),at(x,sy*e,z+15),t,UP,ELM,'小斗',lvl,sq+s+.4+.1*sy,kind=kd)
    J=lambda x,z,s:S.put(JH(),at(x,0,z),t,UP,ELM,'小斗',lvl,sq+s+.5,kind=kd)
    if nidao: Y(62,0,12,1); Y(92,0,33,3)
    def up3(z0s):      # 柱头缝上层枋间小斗
        if nidao and lat:
            for i,z in enumerate(z0s):
                for sy in(-25,25): S.put(SD(),at(0,sy,z+15),t,UP,ELM,'小斗',lvl,sq+5+2*i+.4,kind=kd)
    if xie:            # 斜华栱：45°两向
        for sg in(-1,1):
            d=(n+sg*t)/np.sqrt(2)
            for L,z,s in((72*1.35,12,1.6),(132*1.25,33,3.6)):
                S.put(g(L,full=True,notch='bot'),P+UP*(z*F+5e-4*sg),d,UP,WOOD,'华栱',lvl,sq+s,kind=kd)
                for q in((-1,1) if inner else (1,)): S.put(JH(),P+d*(q*(L/2-6)*F)+UP*((z+15)*F),np.array([-d[1],d[0],0]),UP,ELM,'小斗',lvl,sq+s+.5,kind=kd)
    H(round(72*k),0,12,2); J(30,27,2)
    if inner: J(-30,27,2)
    if kind=='A':
        H(round(132*k),0,33,4); J(60,48,4); 
        if inner: J(-60,48,4)
        if lat0: Y(62,60,54,5)
        al=np.arctan(.4/k); CA,SA=np.cos(al),np.sin(al)
        def A(x0,z0,Lin,s):
            e=n*CA-UP*SA; u=n*SA+UP*CA; o=P+n*(x0*k*F)+UP*(z0*F); a=26*k/CA
            S.put(S.m(f'昂{Lin:.0f}k{k:.2f}',lambda:kit.ang(Lin,a+34,a+11)),o,e,u,WOOD,'下昂',lvl,sq+s,kind=kd)
            z=z0-.4*26+15/CA; J(x0+26,z,s); return z+6
        z=A(60,54,(122*k)/CA if tail else 70,6); 
        if lat0: Y(92,60,75,7)
        z=A(86,z,(148*k)/CA if tail else 90,8); x=112
    elif kind=='B':
        H(round(128*k),0,33,4); J(58,48,4); H(round(180*k),0,54,6); J(84,69,6)
        if inner: J(-58,48,4); J(-84,69,6)
        if lat0: Y(62,58,54,5); Y(92,58,75,7)
        x,z=84,75
    else:
        H(round(128*k),0,33,4); J(58,48,4)
        if inner: J(-58,48,4)
        x,z=58,54
    Y(72,x,z,9,5); S.put(S.m(f'耍头{x}k{k:.2f}',lambda:kit.shuatou(x*k+18,x*0+27)),at(x,0,z),n,UP,WOOD,'耍头',lvl,sq+10,kind=kd)
    if lat: S.put(S.m('替木',lambda:kit.timu(126)),at(x,0,z+21),t,UP,WOOD,'枋',lvl,sq+11,kind=kd)
    up3([54,75] if kind!='C' else [54])
    return x,z+21+12+11
JUMP=dict(A=(112,None),B=(84,119),C=(58,98)); 
def zlin(kind):
    if kind=='A':
        z=54.; 
        for _ in range(2): z=z-.4*26+15/CA+6
        return z+44
    return JUMP[kind][1]
def ring_beam(a,z,w,h,lvl,cat,seq,ext=.0,mat=WOOD,n=1,phase=0):
    L=2*a*T8+ext*2; l=L/n; m=beam(l-.004,w,h)
    for k in range(8):
        nn,tt=side(k)
        for i in range(n): S.put(m,nn*a+tt*(-L/2+l*(i+.5))+UP*z,tt,UP,mat,cat,lvl,seq+.1*i)
def purlin(a,z,r,lvl,seq,ext=.12):
    L=2*a*T8+2*ext; m=S.m('圆木16',lambda:kit.rod(16))
    for k in range(8): nn,tt=side(k); S.put(m,nn*a-tt*L/2+UP*z,tt,UP,WOOD,'槫',lvl,seq,sc=(L,r,r))
def puzuo_ring(a,z,kind,lvl,seq,center_xie=True,inner=True,kd=0):
    """外檐一圈：8 转角 + 16 柱头 + 24 补间"""
    hs=a*T8
    for k in range(8):
        n,t=side(k)
        for i,y in enumerate((-1/3,1/3)):
            P=n*a+t*(y*hs)+UP*z; S.set(); S.put(LUDOU(),P,t,UP,ELM,'栌斗',lvl,seq,kind=kd); arms(P,n,t,lvl,kind,seq,inner=inner,kd=kd); S.grp=0
        for i,y in enumerate((-2/3,0,2/3)):          # 补间
            P=n*a+t*(y*hs)+UP*z; S.set(); S.put(LUDOU(),P,t,UP,ELM,'栌斗',lvl,seq+.3,kind=kd); arms(P,n,t,lvl,kind,seq+.3,xie=(i==1 and center_xie),nidao=(i==1),lat0=(i==1),inner=inner,kd=kd); S.grp=0
        d,e=cor(k); n2,t2=side_((k+1)%8); P=d*(a/C225)+UP*z
        S.set(); S.put(LUJ(),P,e,UP,ELM,'栌斗',lvl,seq,kind=kd)
        arms(P,d,e,lvl,kind,seq+.15,k=1/C225,lat=False,nidao=False,inner=inner,kd=kd); arms(P,n,t,lvl,kind,seq,inner=inner,tail=False,kd=kd); arms(P,n2,t2,lvl,kind,seq+.05,inner=inner,tail=False,kd=kd); S.grp=0
    x,_=JUMP[kind]; zz=54
    lim=zlin(kind)+12+.47*x-14; i=0
    while zz+15<lim:
        ring_beam(a,z+(zz+7.5)*F,10*F,15*F,lvl,'枋',seq+5+i*1.3,ext=.18)
        if zz+36<lim and i>=1:
            for k in range(8):
                n,t=side(k); ys=np.linspace(-.9,.9,9)*hs; S.put(SD(),n*a+t*ys[:,None]+UP*(z+(zz+15)*F),t,UP,ELM,'小斗',lvl,seq+5.6+i*1.3,kind=kd)
        zz+=21; i+=1
    if kind in'AB': ring_beam(a+(60 if kind=='A' else 58)*F,z+(96+7.5)*F,9.4*F,15*F,lvl,'枋',seq+9.5,ext=.1)
    ap=a+x*F; zc=z+zlin(kind)*F; purlin(ap,zc,12*F,lvl,seq+12); return ap,zc+12*F

def columns(a,z,H,r,lvl,seq,nb=3,mat=COLW,base=False):
    m=S.m(f'柱{r:.2f}x{H:.2f}',lambda:kit.column(r,H)); hs=a*T8
    def one(P,s):
        S.put(m,P,side_(S.cur)[0],UP,mat,'立柱',lvl,s)
        if base: S.put(S.m(f'柱础{r:.2f}',lambda:lathe([(r*1.75,0),(r*1.75,.05),(r*1.62,.12),(r*1.3,.17),(r*1.16,.185)],32,25)),P,side_(S.cur)[0],UP,STONE,'柱础',lvl,s-1)
    for k in range(8):
        n,t=side(k); d,_=cor(k); one(d*(a/C225)+UP*z,seq)
        if nb==3:
            for y in(-1/3,1/3): one(n*a+t*(y*hs)+UP*z,seq+.2)
def ties(a,z,H,r,lvl,seq,nb=3,sill=True):
    """阑额（两柱之间）、普拍枋、地栿"""
    L=2*a*T8; l=L/nb; ln=l-2*r*.86; mE=beam(ln,.17,.36); mD=beam(l-2*r,.2,.2)
    for k in range(8):
        n,t=side(k)
        for i in range(nb):
            c=n*a+t*(-L/2+l*(i+.5)); S.put(mE,c+UP*(z+H-.19),t,UP,WOOD,'阑额',lvl,seq+.05*i)
            if sill: S.put(mD,c+UP*(z+.1),t,UP,WOOD,'阑额',lvl,seq-.5)
    ring_beam(a,z+H+.085,.42,.17,lvl,'阑额',seq+.6,ext=.24)

# ---------- 屋檐 ----------
class Eave:
    def __init__(s,ap,zp,ae,at,k1,k2,L0,E0,lvl): s.__dict__.update(locals()); s.a0=ap-.25; s.sh=.86*k1; s.back=.62
    def f(s,u): return np.clip((np.abs(u)-.38)/.62,0,1)**2.3
    def edge(s,u): return s.ae+s.E0*s.f(u)
    def low(s,a): d=s.ap-a; return s.zp+np.where(d>0,s.k1*d+s.k2*d*d,s.k1*.97*d)
    def lift(s,x,a): u=np.abs(x)/(a*T8); w=np.clip((a-(s.ap-2.4))/(s.ae-(s.ap-2.4)),0,1); return s.L0*s.f(np.clip(u,0,1))*w
    def hi(s,a): return s.low(s.a0)+.035-s.sh*(a-s.a0)
    def zl(s,x,a): return s.low(a)+s.lift(x,a)
    def zh(s,x,a): return s.hi(a)+s.lift(x,a)
    def zr(s,x,a): return np.maximum(s.low(a)+.06,s.hi(a)+.165)+s.lift(x,a)+.055*s.f(np.clip(np.abs(x)/(a*T8),0,1))
    def xin(s,x,ae,ai):   # 翼角布椽：靠角部分内端向角聚拢
        xc=.60*ai*T8; m=ae*T8; ax=np.abs(x); return np.sign(x)*np.where(ax<xc,ax,xc+(ax-xc)*(ai*T8*.965-xc)/np.maximum(m-xc,1e-6))
def W(k,x,a,z): n,t=side(k); x,a,z=np.broadcast_arrays(*[np.asarray(q,float) for q in(x,a,z)]); return n*a[...,None]+t*x[...,None]+UP*z[...,None]
def eave(E,seq,tiers=1,purl=True):
    lvl=E.lvl; R10=S.m('圆木10',lambda:kit.rod(10)); r=.058; sp=.235
    n=int(E.edge(1)*T8*.985/sp); xe=np.arange(-n,n+1)*sp; ue=xe/(E.edge(1)*T8); ar=E.edge(ue)-E.back
    xr=xe*ar/(E.edge(ue)); FX=S.m('飞椽',lambda:extrude([(0,-.5),(1,-.36),(1,.5),(0,.5)],1,0))
    if tiers==1: segs=[(np.maximum(E.ap-1.75,E.at+.02),None)]
    else:
        br=np.linspace(E.ap,E.at+.25,tiers+1); segs=[(br[1],None)]+[(br[i+1],br[i]) for i in range(1,tiers)]
    for si,(ai,ao) in enumerate(segs):
        if ao is None: xo,aoo=xr,ar
        else: xo=E.xin(np.arange(-n,n+1)*sp,E.edge(1),ao); xo=xe*(ao*T8*.97)/(E.edge(1)*T8); keep=np.arange(len(xo))%(1 if ao*T8>3.2 else 2)==0; xo=xo[keep]; aoo=np.full(len(xo),ao)
        xi=E.xin(xo,E.edge(1)-E.back,ai) if ao is None else xo*ai/ao
        for k in range(8):
            p0=W(k,xi,ai,E.zl(xi,np.full(len(xi),float(ai)))-r*1.04+(.05 if si else 0)); p1=W(k,xo,aoo,E.zl(xo,aoo)-r*1.04+(.05 if si else 0)); d=p1-p0; L=np.linalg.norm(d,axis=1)
            S.put(R10,p0,d,UP,WOOD,'檐椽',lvl,seq+si*1.6,sc=np.stack([L,np.full(len(L),r),np.full(len(L),r)],1))
    ae=E.edge(ue); xi=E.xin(xe,E.edge(1),E.a0)
    for k in range(8):
        p0=W(k,xi,E.a0,E.zh(xi,np.full(len(xi),E.a0))+.055); p1=W(k,xe,ae,E.zh(xe,ae)+.055); d=p1-p0; L=np.linalg.norm(d,axis=1)
        S.put(FX,p0,d,UP,WOOD,'飞椽',lvl,seq+2,sc=np.stack([L,np.full(len(L),.092),np.full(len(L),.108)],1))
    # 望板：横铺
    bw=.24
    def boards(alo,ahi,zf,s0,dz):
        m=max(1,int(round((ahi-alo)/bw))); 
        for j in range(m):
            a=alo+(ahi-alo)*(j+.5)/m; hw=a*T8; q=max(2,int(hw*2/1.7)); q+=q%2; e=np.linspace(-hw,hw,q+1)
            for k in range(8):
                xa,xb=e[:-1]+.002,e[1:]-.002; xa[0]-=.05; xb[-1]+=.05; aa=np.full(q,a); 
                ea=np.where(np.abs(xa)/hw>.4,E.edge(xa/hw)-E.ae,0)*(a-alo)/(ahi-alo+1e-6); eb=np.where(np.abs(xb)/hw>.4,E.edge(xb/hw)-E.ae,0)*(a-alo)/(ahi-alo+1e-6)
                p0=W(k,xa,aa+ea,zf(xa,aa+ea)+dz); p1=W(k,xb,aa+eb,zf(xb,aa+eb)+dz); d=p1-p0; L=np.linalg.norm(d,axis=1)
                n_,t_=side(k); sl=(zf(np.zeros(1),np.array([a+.1]))-zf(np.zeros(1),np.array([a-.1])))[0]/.2; nz=UP-n_*sl
                S.put(S.m('板',lambda:cbox(1,1,1,0)),(p0+p1)/2,d,nz,PLANK,'望板',lvl,seq+1+s0+.6*(j/m),sc=np.stack([L,np.full(q,bw*1.04*np.hypot(1,sl)),np.full(q,.028)],1))
    boards(E.at,E.ae-E.back+.05,E.zl,0,.014 if tiers==1 else .03); boards(E.ap+.55,E.ae-.03,E.zh,1.6,.124)
    # 角梁
    for k in range(8):
        d,e=cor(k); P=lambda a,z:d*(a/C225)+UP*z
        A1=E.edge(1)-.5; z1=float(E.zl(A1*T8,A1)); ai=max(E.ap-2.0,E.at); zi=float(E.zl(ai*T8,ai)); p0,p1=P(ai,zi-.2),P(A1,z1-.2)
        L=np.linalg.norm(p1-p0); S.put(S.m(f'大角梁{L:.2f}',lambda:extrude([(0,-.16),(L-.3,-.16),(L-.12,-.06),(L,.02),(L,.16),(0,.16)],.24,.008)),p0,p1-p0,UP,WOOD,'角梁',lvl,seq-.6)
        A2=E.edge(1)+.10; z2=float(E.zh(A2*T8,A2))+.02; p0,p1=P(E.a0-.6,float(E.zl((E.a0-.6)*T8,E.a0-.6))+.10),P(A2,z2+.05); L=np.linalg.norm(p1-p0)
        S.put(S.m(f'子角梁{L:.2f}',lambda:extrude([(0,-.09),(L-.1,-.10),(L,-.02),(L,.11),(0,.11)],.19,.006)),p0,p1-p0,UP,WOOD,'角梁',lvl,seq+2.2)
        # 套兽 + 风铃
        S.put(S.m('套兽',lambda:lathe([(0.0001,-.02),(.10,0),(.125,.06),(.12,.16),(.09,.22),(.05,.27),(0.0001,.29)],14,50,axis='x')),p1-(p1-p0)/L*.04,p1-p0,UP,TILE,'屋脊',lvl,seq+5.4)
        q=p1-(p1-p0)/L*.26-UP*.16
        S.put(S.m('铃',bell),q,e,UP,BRONZE,'风铃',lvl,seq+8); S.put(S.m('铃舌',clapper),q,e,UP,IRON,'风铃',lvl,seq+8.1)
    tiles(E,seq+3)
def bell():
    s=Soup(); s.add(lathe([(.012,-.05),(.012,0)],8)); s.add(lathe([(.0001,-.05),(.05,-.055),(.078,-.085),(.085,-.14),(.088,-.21),(.098,-.27),(.112,-.31),(.105,-.312),(.09,-.27),(.079,-.21),(.075,-.14),(.06,-.09),(.0001,-.075)],24,40,caps=False)); return s
def clapper():
    s=Soup(); s.add(lathe([(.006,-.08),(.006,-.36)],6)); s.add(lathe([(.0001,-.29),(.028,-.27),(.028,-.25),(.0001,-.23)],10,60,caps=False)); s.add(cbox(.12,.006,.13,.001),t=(0,0,-.42)); return s
def tiles(E,seq):
    lvl=E.lvl; pw=.31; TL=.40; tp=.33
    BT=S.m('筒瓦',lambda:kit.barrel(.088,TL)); BD=S.m('瓦当',lambda:kit.barrel(.092,TL,cap=True,seg=10)); PT=S.m('板瓦',lambda:kit.pan(.27,TL,sag=.05)); PL=S.m('重唇板瓦',lambda:kit.pan(.27,TL,sag=.05,lip=True))
    n=int(E.edge(1)*T8/pw)
    for kind in(0,1):
        X=[];Tt=[];Zz=[];first=[];sq=[]
        for j in range(-n-1,n+2):
            x=(j+(.5 if kind else 0))*pw; u=abs(x)/(E.edge(1)*T8)
            if u>.992: continue
            ae=float(E.edge(u))+.07; ai=max(E.at,abs(x)/T8+.10)
            if ae-ai<.15: continue
            a=np.linspace(ae,ai,160); z=E.zr(np.full(160,x),a); s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(a),np.diff(z)))]); m=max(1,int(np.ceil((s[-1]-.06)/tp)))
            q=np.arange(m)*tp; a0=np.interp(q,s,a); z0=np.interp(q,s,z); a1=np.interp(q+TL*.8,s,a); z1=np.interp(q+TL*.8,s,z); bad=(q+TL*.8>s[-1]); a1=np.where(bad,a0-.8*TL*.85,a1); z1=np.where(bad,z0+.8*TL*.5,z1)
            X.append(np.stack([np.full(m,x),a0,z0,a1,z1],1)); first.append(np.arange(m)==0); sq.append(q/9.)
        X=np.concatenate(X); first=np.concatenate(first); sq=np.concatenate(sq)
        for k in range(8):
            p0=W(k,X[:,0],X[:,1],X[:,2]); p1=W(k,X[:,0],X[:,3],X[:,4]); d=p1-p0; d/=np.linalg.norm(d,axis=1,keepdims=True); nz=UP-d*d[:,2:3]; nz/=np.linalg.norm(nz,axis=1,keepdims=True)
            d2=d-nz*.045; off=(.050 if kind else .060); T=p0+nz*off
            j=np.random.default_rng(int(kind+lvl*310)); n_,t_=side_(k); J=np.stack([n_,t_,UP]); T=T+j.normal(0,.0025,T.shape)@J; d2=d2+j.normal(0,.006,d2.shape)@J
            for f,me in((True,BD if kind else PL),(False,BT if kind else PT)):
                w=first==f; S.put(me,T[w],d2[w],nz[w],TILE,'筒瓦' if kind else '板瓦',lvl,seq+(.35 if kind else 0)+sq[w])
    # 戗脊（沿角线）与围脊
    Rg=S.m('脊段',lambda:ridge(.40,.24,.27)); 
    for k in range(8):
        d,e=cor(k); a=np.linspace(E.edge(1)-.12,E.at,300); z=E.zr(a*T8,a); r=a/C225; s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(r),np.diff(z)))]); m=int(s[-1]/.385); q=(np.arange(m)+.5)*s[-1]/m
        rr=np.interp(q,s,r); zz=np.interp(q,s,z); r2=np.interp(q+.1,s,r); z2=np.interp(q+.1,s,z); r1=np.interp(q-.1,s,r); z1=np.interp(q-.1,s,z)
        P=d*rr[:,None]+UP*(zz[:,None]+.05); D=d*(r2-r1)[:,None]+UP*(z2-z1)[:,None]; S.put(Rg,P,D,UP,TILE,'屋脊',lvl,seq+2.2+q/12.,sc=(s[-1]/m/.40*1.02,1,1))
        S.put(S.m('蹲兽',beast),P[0]+UP*.24+(P[0]-P[1])*.35,-D[0]*[1,1,.3],UP,TILE,'屋脊',lvl,seq+4.5); S.put(S.m('蹲兽',beast),P[min(4,m-1)]+UP*.24,-D[min(4,m-1)]*[1,1,.3],UP,TILE,'屋脊',lvl,seq+4.6,sc=(1.25,1.25,1.35))
    if E.at>3:
        zz=float(E.zr(0.,np.float64(E.at)))
        for k in range(8):
            n_,t_=side(k); L=2*E.at*T8; m=int(L/.4); S.put(Rg,n_*(E.at+.05)+t_*((np.arange(m)+.5)*L/m-L/2)[:,None]+UP*(zz+.02),t_,UP,TILE,'屋脊',lvl,seq+2.6+.1*np.arange(m)/m,sc=(L/m/.40*1.01,1,1))
def ridge(L,w,h):
    s=Soup(); 
    for i in range(4): s.add(cbox(L-.006,w-.02*(i%2)-.02*i,h*.18,.004),t=(0,0,h*(.09+.18*i)))
    b=lathe([(.075,0),(.075,L-.004)],14,axis='x',caps=True); s.add(b,t=(-(L-.004)/2,0,h*.78)); return s
def beast():
    s=Soup(); s.add(lathe([(.0001,0),(.085,.0),(.09,.05),(.07,.12),(.055,.17),(.06,.20),(.062,.24),(.045,.28),(.0001,.295)],12,60,caps=False)); s.add(lathe([(.0001,-.02),(.04,0),(.038,.05),(.0001,.09)],10,60,axis='x',caps=False),t=(.03,0,.22))
    for y in(-.03,.03): s.add(lathe([(.016,.0),(.0001,.07)],6),t=(-.01,y,.265))
    s.add(lathe([(.05,0),(.03,.08),(.0001,.13)],8,60,caps=False),np.array([[1,0,-.5],[0,1,0],[0,0,1.]]),t=(-.06,0,.03)); return s

# ---------- 平座、勾栏、门窗、楼板 ----------
def floor(ai,ao,z,lvl,seq):
    bw=.30; m=int((ao-ai)/bw)
    for j in range(m):
        a=ai+(ao-ai)*(j+.5)/m; hw=a*T8; q=max(2,int(hw*2/2.3)); e=np.linspace(-hw,hw,q+1)+np.concatenate([[0],np.random.default_rng(j*13+int(lvl*10)).uniform(-.25,.25,q-1),[0]])
        for k in range(8):
            n,t=side(k); e[0]-=.07; e[-1]+=.07; c=(e[1:]+e[:-1])/2; L=np.diff(e)-.006; S.put(S.m('板',lambda:cbox(1,1,1,0)),n*a+t*c[:,None]+UP*z,t,UP,PLANK,'楼板',lvl,seq+.9*j/m,sc=np.stack([L,np.full(q,(ao-ai)/m-.004),np.full(q,.07)],1))
def balustrade(a,z,lvl,seq):
    L=2*a*T8; nb=6; l=L/nb; h=1.02; post=S.m('望柱',lambda:post_()); cp=S.m('角望柱',lambda:post_(.17,1.32))
    for k in range(8):
        n,t=side(k); d,e=cor(k); S.put(cp,d*(a/C225)+UP*z,e,UP,LACQ,'勾栏',lvl,seq)
        for i in range(1,nb): S.put(post,n*a+t*(-L/2+l*i)+UP*z,t,UP,LACQ,'勾栏',lvl,seq+.1)
        for zz,hh,ww in((.07,.13,.13),(.60,.07,.12),(h-.05,.085,.10)):
            S.put(beam(L-.1,ww,hh,.012 if zz>.9 else .005),n*a+UP*(z+zz),t,UP,LACQ,'勾栏',lvl,seq+.3)
        for i in range(nb):       # 勾片华板
            c=n*a+t*(-L/2+l*(i+.5))+UP*(z+.35); S.put(S.m(f'勾片{l:.2f}',lambda:goupian(l-.13,.43)),c,t,UP,LACQ,'勾栏',lvl,seq+.5)
            S.put(S.m('瘿项',lambda:lathe([(.03,0),(.045,.06),(.028,.13),(.05,.24),(.05,.29)],10,50)),n*a+t*(-L/2+l*(i+.5))+UP*(z+.63),t,UP,LACQ,'勾栏',lvl,seq+.55)
def post_(w=.13,h=1.2):
    s=Soup(); s.add(cbox(w,w,h,.008),t=(0,0,h/2)); s.add(lathe([(.03,0),(.035,.03),(w*.52,.06),(w*.55,.10),(w*.4,.15),(.0001,.2)],12,50,caps=False),t=(0,0,h)); return s
def goupian(L,H):
    s=Soup(); w=.028; bar=lambda x0,x1,z0,z1:s.add(cbox(x1-x0,w,z1-z0,.003),t=((x0+x1)/2,0,(z0+z1)/2)); n=max(2,int(round(L/.42))); p=L/n; b=.034
    for i in range(n):
        x=-L/2+p*i; sg=1 if i%2 else -1
        bar(x,x+p*.72,sg*H*.18-b/2,sg*H*.18+b/2); bar(x+p*.70,x+p*.70+b,-H/2 if sg>0 else -H*.18-b/2,H*.18+b/2 if sg>0 else H/2); bar(x+p*.30,x+p*.30+b,sg*H*.18 if sg>0 else -H/2,H/2 if sg>0 else sg*H*.18)
    bar(-L/2,-L/2+b,-H/2,H/2); bar(L/2-b,L/2,-H/2,H/2); return s
def leaf(w,h):
    """格子门扇：边桯、腰华板、障水板、方格眼"""
    s=Soup(); f=.055; th=.05; P=lambda x,z,lx,lz,t=th,y=0:s.add(cbox(lx,t,lz,.004),t=(x,y,z))
    P(-w/2+f/2,h/2,f,h); P(w/2-f/2,h/2,f,h); zs=(f/2,h*.30,h*.38,h-f/2)
    for z in zs: P(0,z,w-2*f,f)
    P(0,h*.165,w-2*f,h*.27-f,.018); P(0,h*.34,w-2*f,h*.08-f,.018); x0,x1,z0,z1=-w/2+f,w/2-f,h*.38+f/2,h-f
    nx=max(3,int((x1-x0)/.085)); nz=int((z1-z0)/.085)
    for i in range(1,nx): P(x0+(x1-x0)*i/nx,(z0+z1)/2,.013,z1-z0,.022,.004)
    for i in range(1,nz): P(0,z0+(z1-z0)*i/nz,x1-x0,.013,.022,-.004)
    return s
def lattice_window(w,h,sill):
    s=Soup(); P=lambda x,z,lx,lz,t=.06:s.add(cbox(lx,t,lz,.005),t=(x,0,z)); P(0,sill+.04,w,.09,.1); P(0,h-.045,w,.09,.1); P(-w/2+.045,(sill+h)/2,.09,h-sill,.1); P(w/2-.045,(sill+h)/2,.09,h-sill,.1); n=int((w-.2)/.105)
    sq=np.array([[np.cos(np.pi/4),-np.sin(np.pi/4),0],[np.sin(np.pi/4),np.cos(np.pi/4),0],[0,0,1]])
    for i in range(n): s.add(cbox(.045,.045,h-sill-.17,0),sq,t=(-w/2+.1+(w-.2)*(i+.5)/n,0,(sill+h)/2))
    return s
def facade(a,z,H,r,lvl,seq):
    L=2*a*T8; l=L/3; w=l-2*r+.02; h=H-.37-.2
    for k in range(8):
        n,t=side(k); main=k%2==0
        for i in range(3):
            c=n*a+t*(-L/2+l*(i+.5))+UP*(z+.2); door=(i==1)
            if door:
                q=4 if main else 2; ww=w/q if main else (w-.5)/2
                xs=[(-w/2+ww*(j+.5)) for j in range(4)] if main else [-.25-ww/2,.25+ww/2]
                for x in xs: S.put(S.m(f'格子门{ww:.2f}x{h:.2f}',lambda:leaf(ww-.012,h)),c+t*x,t,UP,LACQ,'门窗',lvl,seq+.2)
                if not main: S.put(beam(h,.2,.2),c+UP*h/2,UP,n,WOOD,'门窗',lvl,seq)
                S.put(S.m('纸',lambda:cbox(1,1,1,0)),c+UP*(h*.69)-n*.035,t,UP,PAPER,'门窗',lvl,seq+.3,sc=(w-.05,.004,h*.6))
            else:
                S.put(S.m(f'直棂窗{w:.2f}x{h:.2f}',lambda:lattice_window(w,h,.75)),c,t,UP,LACQ,'门窗',lvl,seq+.1); S.put(S.m('墙块',lambda:cbox(1,1,1,.0)),c+UP*.375,t,UP,PLASTER,'墙',lvl,seq,sc=(w,.14,.75))
                S.put(S.m('纸',lambda:cbox(1,1,1,0)),c+UP*(.75+(h-.75)/2)-n*.06,t,UP,PAPER,'门窗',lvl,seq+.3,sc=(w-.1,.004,h-.95))
def interior(ai,ao,z,H,lvl,seq,dz):
    """内槽：8 柱、阑额普拍枋、里外出跳铺作、乳栿；dz 铺作底高"""
    columns(ai,z,H,.30,lvl,seq,nb=1,base=(lvl==1)); ties(ai,z,H,.30,lvl,seq+2,nb=1,sill=False); hs=ai*T8
    for k in range(8):
        n,t=side(k); d,e=cor(k)
        for y in(-.42,.42): P=n*ai+t*(y*hs)+UP*dz; S.set(); S.put(LUDOU(),P,t,UP,ELM,'栌斗',lvl,seq+3,kind=2); arms(P,-n,t,lvl,'C',seq+3,kd=2,nidao=True); S.grp=0
        P=d*(ai/C225)+UP*dz; S.set(); S.put(LUJ(),P,e,UP,ELM,'栌斗',lvl,seq+3,kind=2); arms(P,-d,e,lvl,'C',seq+3.1,kd=2,nidao=False,lat=False); S.grp=0
        L=(ao-ai)/C225; S.put(beam(L,.26,.40,.012),d*((ao+ai)/2/C225)+UP*(dz+(54+12)*F),d,UP,WOOD,'梁',lvl,seq+7)
        for y in(-1/3,1/3): S.put(beam(ao-ai,.24,.38,.012),n*((ao+ai)/2)+t*(y*ao*T8)+UP*(dz+(54+12)*F),n,UP,WOOD,'梁',lvl,seq+7.2)
    for zz,q in((54,6),(75,7)): ring_beam(ai,dz+(zz+7.5)*F,10*F,15*F,lvl,'枋',seq+q,ext=.15)
    ring_beam(ai-58*F,dz+(75+7.5)*F,9*F,15*F,lvl,'枋',seq+8,ext=.05)
def pingzuo(a,z,zb,lvl,seq,ai):
    """平座层：叉柱、斜撑、平座铺作、楼板、勾栏。返回楼面高"""
    h=z-.17-zb; columns(a,zb,h,.24,lvl,seq,3); columns(ai,zb,h,.24,lvl,seq,1); L=2*a*T8; l=L/3
    for k in range(8):
        n,t=side(k)
        for i in range(3):
            for sg in(-1,1):
                p=n*a+t*(-L/2+l*(i+.5)-sg*(l/2-.25))+UP*(zb+.1); q=n*a+t*(-L/2+l*(i+.5)+sg*(l/2-.25))+UP*(zb+h-.2); D=q-p; m=np.linalg.norm(D); S.put(beam(m,.14,.18),(p+q)/2+n*(.08*sg),D,UP,WOOD,'斜撑',lvl,seq+1)
    ring_beam(a,z-.085,.38,.17,lvl,'阑额',seq+1.5,ext=.2); ring_beam(ai,z-.085,.38,.17,lvl,'阑额',seq+1.5,ext=.2)
    hs=a*T8
    for k in range(8):
        n,t=side(k)
        for y in(-1/3,1/3,-2/3,0,2/3): P=n*a+t*(y*hs)+UP*z; S.set(); S.put(LUDOU(),P,t,UP,ELM,'栌斗',lvl,seq+2,kind=1); pz(P,n,t,lvl,seq+2,full=abs(y)<.5); S.grp=0
        d,e=cor(k); n2,t2=side_((k+1)%8); P=d*(a/C225)+UP*z; S.set(); S.put(LUJ(),P,e,UP,ELM,'栌斗',lvl,seq+2,kind=1); pz(P,d,e,lvl,seq+2.1,k=1/C225,lat=False); pz(P,n,t,lvl,seq+2); pz(P,n2,t2,lvl,seq+2.05); S.grp=0
    for zz in(54,): ring_beam(a,z+(zz+7.5)*F,10*F,15*F,lvl,'枋',seq+5,ext=.15)
    top=z+90*F; ring_beam(a+58*F,top-7.5*F,10*F,15*F,lvl,'枋',seq+6,ext=.1); ring_beam(a,top-7.5*F,10*F,15*F,lvl,'枋',seq+6,ext=.1); ring_beam(ai,top-7.5*F,10*F,15*F,lvl,'枋',seq+6,ext=.1)
    ae=a+58*F+.42
    for k in range(8):        # 楞木
        n,t=side(k); d,_=cor(k)
        for y in np.linspace(-.92,.92,9): 
            i0=max(ai,abs(y)*a); S.put(beam(ae-i0-.05,.15,.2),n*((ae+i0)/2)+t*(y*a*T8)+UP*(top+.1),n,UP,WOOD,'梁',lvl,seq+6.5)
        L=(ae-ai)/C225; S.put(beam(L,.2,.2),d*((ae+ai)/2/C225)+UP*(top+.1),d,UP,WOOD,'梁',lvl,seq+6.4)
    ring_beam(ae+.0,top+.06,.05,.34,lvl,'枋',seq+7,ext=.03,mat=LACQ)     # 雁翅板
    zf=top+.2; floor(ai+.05,ae+.02,zf+.035,lvl,seq+7.5); balustrade(ae-.12,zf+.07,lvl,seq+9); return zf+.07
def pz(P,n,t,lvl,sq,k=1.0,lat=True,full=True):
    at=lambda x,y,z:P+n*(x*k*F)+t*(y*F)+UP*(z*F+S.jit())
    for L,z,s in((72,12,1),(128,33,2)):
        S.put(g(round(L*k),full=True,notch='bot'),at(0,0,z),n,UP,WOOD,'华栱',lvl,sq+s,kind=1)
        for sg in(1,-1): S.put(JH(),at(sg*(L/2-6),0,z+15),t,UP,ELM,'小斗',lvl,sq+s+.4,kind=1)
    if lat:
        for L,x,z,s,seg in(((62,0,12,.8,4),(92,0,33,1.8,4)) if full else ())+((72,58,54,2.8,5),):
            S.put(g(L,seg=seg),at(x,0,z),t,UP,WOOD,'横栱',lvl,sq+s,kind=1)
            for sy in(-1,1): S.put(SD(),at(x,sy*(L/2-6),z+15),t,UP,ELM,'小斗',lvl,sq+s+.4,kind=1)
    S.put(S.m(f'耍头平{k:.2f}',lambda:kit.shuatou(58*k+18,24)),at(58,0,54),n,UP,WOOD,'耍头',lvl,sq+3,kind=1)
