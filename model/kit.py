# 零件库：按《营造法式》材分（1 分°= 1.7 厘米，材 15×10 分°，栔 6 分°）生成斗、栱、昂、椽、瓦等网格
import numpy as np
FEN = 0.017
T8 = np.tan(np.pi/8)

class Soup:
    """三角形汤：每个角自带法线，最后去重成索引网格"""
    def __init__(s): s.P=[]; s.N=[]
    def tri(s,a,b,c,n=None,ns=None):
        a,b,c=map(lambda q:np.asarray(q,float),(a,b,c))
        if ns is None:
            if n is None:
                n=np.cross(b-a,c-a); l=np.linalg.norm(n)
                if l<1e-14: return
                n=n/l
            ns=(n,n,n)
        s.P.append((a,b,c)); s.N.append(ns)
    def quad(s,a,b,c,d,n=None,ns=None):
        if ns is None: s.tri(a,b,c,n); s.tri(a,c,d,n)
        else: s.tri(a,b,c,ns=(ns[0],ns[1],ns[2])); s.tri(a,c,d,ns=(ns[0],ns[2],ns[3]))
    def add(s,o,M=None,t=(0,0,0)):
        P,N=(o.P,o.N) if isinstance(o,Soup) else (o[0][o[2]],o[1][o[2]])
        M=np.eye(3) if M is None else np.asarray(M,float)
        IT=np.linalg.inv(M).T
        for p,n in zip(P,N):
            p=np.asarray(p)@M.T+np.asarray(t); n=np.asarray(n)@IT.T; n=n/np.linalg.norm(n,axis=1,keepdims=True)
            s.P.append(tuple(p)); s.N.append(tuple(n))
        return s
    def mesh(s):
        P=np.asarray(s.P,float).reshape(-1,3); N=np.asarray(s.N,float).reshape(-1,3)
        K=np.round(np.hstack([P*1e5,N*1e3])).astype(np.int64)
        _,i,inv=np.unique(K,axis=0,return_index=True,return_inverse=True)
        return P[i].astype(np.float32),N[i].astype(np.float32),inv.reshape(-1,3).astype(np.uint32)

def area2(p): x,y=p[:,0],p[:,1]; return np.dot(x,np.roll(y,-1))-np.dot(y,np.roll(x,-1))
def ccw(p): p=np.asarray(p,float); return p if area2(p)>0 else p[::-1]
def chamfer2d(p,c):
    """凸角切小斜边"""
    if c<=0: return p
    out=[]; n=len(p)
    for i in range(n):
        a,b,d=p[i-1],p[i],p[(i+1)%n]; u=a-b; v=d-b; lu,lv=np.hypot(*u),np.hypot(*v)
        cr=(b-a)[0]*(d-b)[1]-(b-a)[1]*(d-b)[0]
        if cr>1e-12 and cr/(lu*lv)>0.35 and min(lu,lv)>2.5*c: out+= [b+u/lu*c, b+v/lv*c]
        else: out.append(b)
    return np.array(out)
def inset(p,b):
    n=len(p); out=[]
    for i in range(n):
        e0=p[i]-p[i-1]; e1=p[(i+1)%n]-p[i]; e0=e0/np.hypot(*e0); e1=e1/np.hypot(*e1)
        n0=np.array([-e0[1],e0[0]]); n1=np.array([-e1[1],e1[0]]); m=n0+n1; k=max(0.3,1+n0@n1)
        out.append(p[i]+m*(b/k))
    return np.array(out)
def earclip(p):
    n=len(p); idx=list(range(n)); T=[]; guard=0
    cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(idx)>3 and guard<4000:
        guard+=1; best=None
        for k in range(len(idx)):
            i,j,l=idx[k-1],idx[k],idx[(k+1)%len(idx)]; a,b,c=p[i],p[j],p[l]
            if cr(a,b,c)<=1e-14: continue
            if any(q not in (i,j,l) and cr(a,b,p[q])>=-1e-13 and cr(b,c,p[q])>=-1e-13 and cr(c,a,p[q])>=-1e-13 for q in idx): continue
            best=k; break
        if best is None:   # 退化角：直接丢
            best=min(range(len(idx)),key=lambda k:abs(cr(p[idx[k-1]],p[idx[k]],p[idx[(k+1)%len(idx)]])))
        T.append((idx[best-1],idx[best],idx[(best+1)%len(idx)])); idx.pop(best)
    T.append(tuple(idx)); return T

def extrude(outline,w,b=0.004,c=None):
    """(x,z) 平面的轮廓沿 y 拉出厚 w，棱边都倒角"""
    c=b if c is None else c
    p=chamfer2d(ccw(outline),c); q=inset(p,b) if b>0 else p; s=Soup(); n=len(p); h=w/2
    P=lambda a,y:(a[0],y,a[1])
    for i in range(n):
        a,d=p[i],p[(i+1)%n]; e=d-a; e=e/np.hypot(*e); nn=np.array([e[1],0,-e[0]])
        s.quad(P(a,-h+b),P(d,-h+b),P(d,h-b),P(a,h-b),nn)
        if b>0:
            a2,d2=q[i],q[(i+1)%n]
            for y,sg in((h,1),(-h,-1)):
                m=nn+np.array([0,sg,0]); m/=np.linalg.norm(m); s.quad(P(a,y-sg*b),P(d,y-sg*b),P(d2,y),P(a2,y),m)
    for t in earclip(q):
        for y,sg in((h,1),(-h,-1)): s.tri(P(q[t[0]],y),P(q[t[1]],y),P(q[t[2]],y),np.array([0,sg,0.]))
    return s
def cbox(lx,ly,lz,b=0.004,center=True):
    o=extrude([(-lx/2,-lz/2),(lx/2,-lz/2),(lx/2,lz/2),(-lx/2,lz/2)],ly,b)
    if not center: r=Soup(); r.add(o,t=(0,0,lz/2)); return r
    return o
def ringloft(rings,cap0=True,cap1=True):
    """rings: [(k,3)] 等点数环，逐层连接，平直着色"""
    s=Soup(); n=len(rings[0])
    for A,B in zip(rings[:-1],rings[1:]):
        for i in range(n):
            j=(i+1)%n; s.quad(A[i],A[j],B[j],B[i])
    for R,do,sg in((rings[0],cap0,-1),(rings[-1],cap1,1)):
        if do:
            c=np.mean(R,0)
            for i in range(n): s.tri(c,R[i],R[(i+1)%n],np.array([0,0,float(sg)]))
    # 统一朝外
    C=np.mean([np.mean(r,0) for r in rings],0)
    return s
def rectring(hx,hy,z,c):
    c=min(c,hx*.4,hy*.4)
    return np.array([(hx-c,-hy,z),(hx,-hy+c,z),(hx,hy-c,z),(hx-c,hy,z),(-hx+c,hy,z),(-hx,hy-c,z),(-hx,-hy+c,z),(-hx+c,-hy,z)],float)
def dou(tw,td,bw,bd,H=10,ear=4,flat=2,slot=10,ears=4,c=0.6):
    """斗：欹（带䫜）+ 平 + 耳；ears=4 十字开口，2 顺身开口（槽沿 x）。单位分°，原点在底面中心"""
    f=FEN; qi=H-ear-flat; R=[]
    for k in range(9):
        t=k/8; hol=np.sin(np.pi*t)*0.9*(qi/8)      # 䫜：向内微凹
        R.append(rectring((bw+(tw-bw)*t)/2-hol,(bd+(td-bd)*t)/2-hol,qi*t,c))
    R.append(rectring(tw/2,td/2,qi+flat,c)); s=ringloft([r*f for r in R])
    ex=(tw-slot)/2; ey=(td-slot)/2
    if ears==4:
        for sx in(-1,1):
            for sy in(-1,1):
                e=extrude(np.array([(-ex/2,-.5),(ex/2,-.5),(ex/2,ear),(-ex/2,ear)])*f,ey*f,0.35*f)
                s.add(e,t=(sx*(slot/2+ex/2)*f,sy*(slot/2+ey/2)*f,(qi+flat)*f))
    else:
        for sy in(-1,1):
            e=extrude(np.array([(-tw/2,-.5),(tw/2,-.5),(tw/2,ear),(-tw/2,ear)])*f,ey*f,0.35*f)
            s.add(e,t=(0,sy*(slot/2+ey/2)*f,(qi+flat)*f))
    return s.mesh()
def juansha(tip,n,run,drop):
    """栱头卷杀：从栱尖 (tip,drop) 到底 (tip-run,0) 的 n 瓣折线"""
    a=np.linspace(0,np.pi/2,n+1); return [(tip-run*(1-np.cos(t)),drop*(1-np.sin(t))) for t in a]
def gong(L,seg=4,run=None,full=False,notch='top',eye=3,seat=12,nw=10,b=0.005,center=True):
    """栱：长 L（全长，分°）。full=足材(21)两端降到 15 承交互斗；notch='top' 余栱上开口深十分，'bot' 华栱底开口深五分"""
    h=L/2; run=run or seg*4; r=juansha(h,seg,run,9); lo=[(-x,z) for x,z in r][::-1]  # 左下 -> ...
    bot=[(-x,z) for x,z in juansha(h,seg,run,9)]          # 左端从尖到底
    pts=[(-h,15)]+bot
    if notch=='bot': pts+=[(-nw,0),(-nw,5),(nw,5),(nw,0)]
    pts+=r[::-1]+[(h,15)]
    if full: top=[(h-seat,15),(h-seat-1.5,21),(-h+seat+1.5,21),(-h+seat,15)]
    else:
        c0=9 if center else 6; e=[]
        if h-seat-c0>8:
            m=[(h-seat,15),(h-seat-2,15-eye),(c0+2,15-eye),(c0,15)]; e=m
        nt=[(nw/2,15),(nw/2,5),(-nw/2,5),(-nw/2,15)] if notch=='top' else []
        top=e+nt+[(-x,z) for x,z in e[::-1]]
    return extrude(np.array(pts+top,float)*FEN,10*FEN,b).mesh()
def halfgong(L0,L1,seg=4,full=True,b=0.005,seat=12,tail=False):
    """单侧出跳的华栱：从 x=-L0（平头）到 x=L1（卷杀栱头）"""
    r=juansha(L1,seg,seg*4,9); top=[(L1-seat,15),(L1-seat-1.5,21),(-L0,21)] if full else [(-L0,15)]
    return extrude(np.array([(-L0,0)]+r[::-1]+[(L1,15)]+top,float)*FEN,10*FEN,b).mesh()
def ang(Lin,Lout,cut,b=0.005):
    """批竹昂：沿自身斜轴，x 向外；昂尖自斗外斜杀，尖厚二分"""
    return extrude(np.array([(-Lin,0),(Lout,0),(Lout,2.2),(cut,15),(-Lin,15)],float)*FEN,10*FEN,b).mesh()
def shuatou(Lin,Lout,b=0.005):
    """耍头（蚂蚱头）"""
    o=[(-Lin,0),(Lout-3,0),(Lout,4.5),(Lout-4,8),(Lout,10.5),(Lout-7,15),(-Lin,15)]
    return extrude(np.array(o,float)*FEN,10*FEN,b).mesh()
def timu(L,b=0.004):
    h=L/2; o=[(-h,12),(-h,7),(-h+4,3),(-h+10,0),(h-10,0),(h-4,3),(h,7),(h,12)]
    return extrude(np.array(o,float)*FEN,10*FEN,b).mesh()

def lathe(prof,seg=24,hard=35,caps=True,axis='z',phase=0.0):
    """回转体 prof=[(r,z)...]；相邻段夹角大于 hard 度则硬边"""
    pr=np.asarray(prof,float); d=np.diff(pr,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-12
    fn=np.stack([d[:,1],-d[:,0]],1); s=Soup(); A=phase+np.arange(seg+1)*2*np.pi/seg; m=len(d)
    def vn(i,k):   # 第 i 段在点 k 处的法线
        o=i-1 if k==i else i+1
        if 0<=o<m and fn[i]@fn[o]>np.cos(np.radians(hard)): v=fn[i]+fn[o]; return v/np.linalg.norm(v)
        return fn[i]
    X=lambda r,a,z:np.array([r*np.cos(a),r*np.sin(a),z])
    for i in range(m):
        n0,n1=vn(i,i),vn(i,i+1); (r0,z0),(r1,z1)=pr[i],pr[i+1]
        for k in range(seg):
            a,b=A[k],A[k+1]; N=lambda n,q:np.array([n[0]*np.cos(q),n[0]*np.sin(q),n[1]])
            if r0>1e-6 and r1>1e-6: s.quad(X(r0,a,z0),X(r0,b,z0),X(r1,b,z1),X(r1,a,z1),ns=(N(n0,a),N(n0,b),N(n1,b),N(n1,a)))
            elif r1>1e-6: s.tri(X(0,a,z0),X(r1,b,z1),X(r1,a,z1),ns=(N(n0,(a+b)/2),N(n1,b),N(n1,a)))
            elif r0>1e-6: s.tri(X(r0,a,z0),X(r0,b,z0),X(0,a,z1),ns=(N(n0,a),N(n0,b),N(n1,(a+b)/2)))
    if caps:
        for (r,z),sg in((pr[0],-1.),(pr[-1],1.)):
            if r>1e-6:
                for k in range(seg): s.tri((0,0,z),X(r,A[k],z),X(r,A[k+1],z),np.array([0,0,sg]))
    if axis=='x':
        o=Soup(); o.add(s,np.array([[0,0,1],[0,1,0],[-1,0,0]],float)); return o
    return s
def column(r,H,seg=28):
    """柱：上端三分之一卷杀，柱头覆盆状"""
    rt=r*0.86; p=[(r*1.0,0),(r*1.0,H*0.62)]
    for t in np.linspace(0.62,0.985,7)[1:]: u=(t-0.62)/0.365; p.append((r-(r-rt)*u**1.7,H*t))
    p+=[(rt*0.985,H*0.993),(rt*0.93,H)]
    return lathe(p,seg,30).mesh()
def rod(seg=10,r=1.0,ch=0.0):
    """单位长圆木（沿 x，0..1），半径 r；用时缩放"""
    return lathe([(r,0),(r,1)],seg,axis='x').mesh()
def barrel(R,L,seg=8,th=0.014,cap=False):
    """筒瓦：半圆筒，沿 x 从 0（檐口侧）到 L；cap=带瓦当"""
    s=Soup(); A=np.linspace(0,np.pi,seg+1); Y=lambda r,a:(r*np.cos(a),r*np.sin(a))
    for k in range(seg):
        a,b=A[k],A[k+1]; pa,pb=Y(R,a),Y(R,b); na=np.array([0,np.cos(a),np.sin(a)]); nb=np.array([0,np.cos(b),np.sin(b)])
        s.quad((0,*pa),(0,*pb),(L,*[q*.97 for q in pb]),(L,*[q*.97 for q in pa]),ns=(na,nb,nb,na))
        if not cap:
            ia,ib=Y(R-th,a),Y(R-th,b); s.quad((0,*pa),(0,*pb),(0,*ib),(0,*ia),np.array([-1.,0,0]))
            s.quad((0,*ia),(0,*ib),(L,*ib),(L,*ia),ns=(-na,-nb,-nb,-na))
    if cap:   # 瓦当：圆面、宽边、莲瓣
        n=24; prof=[(R*1.02,0.004),(R*1.02,-0.020),(R*0.94,-0.027),(R*0.80,-0.027),(R*0.76,-0.016),(R*0.34,-0.016),(R*0.28,-0.030),(0.0,-0.034)]
        d=lathe([(r,-z) for r,z in prof],n,30,caps=False); m=Soup(); m.add(d,np.array([[0,0,-1],[0,1,0],[1,0,0]],float)); s.add(m,t=(0,0,0))
        for k in range(8):
            a=k*np.pi/4+np.pi/8; pet=lathe([(0.0001,-0.024),(R*0.10,-0.021),(R*0.13,-0.016)],8,60,caps=False); q=Soup(); q.add(pet,np.array([[0,0,1],[0,1,0],[1,0,0]],float)); s.add(q,np.diag([1,1.0,1.0]),t=(0,R*0.55*np.cos(a),R*0.55*np.sin(a)))
    return s.mesh()
def pan(W,L,sag=0.045,seg=6,th=0.016,lip=False):
    """板瓦：凹面朝上，沿 x"""
    s=Soup(); u=np.linspace(-1,1,seg+1); Z=lambda t:sag*(t*t-1)
    for k in range(seg):
        y0,y1=u[k]*W/2,u[k+1]*W/2; z0,z1=Z(u[k]),Z(u[k+1]); g0,g1=4*sag*u[k]/W,4*sag*u[k+1]/W
        n0=np.array([0,-g0,1])/np.hypot(1,g0); n1=np.array([0,-g1,1])/np.hypot(1,g1)
        s.quad((0,y0,z0),(0,y1,z1),(L,y1,z1),(L,y0,z0),ns=(n0,n1,n1,n0)); s.quad((0,y0,z0-th),(0,y1,z1-th),(L,y1,z1-th),(L,y0,z0-th),ns=(-n0,-n1,-n1,-n0))
        dz=th if not lip else th+0.055; s.quad((0,y0,z0),(0,y1,z1),(0,y1,z1-dz),(0,y0,z0-dz),np.array([-1.,0,0]))
    return s.mesh()
def torus(R,r,seg=48,ts=12,flat=1.0):
    s=Soup()
    f=lambda a,b:(np.array([(R+r*np.cos(b))*np.cos(a),(R+r*np.cos(b))*np.sin(a),r*flat*np.sin(b)]),np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)/flat]))
    for i in range(seg):
        for j in range(ts):
            q=[f(a*2*np.pi/seg,b*2*np.pi/ts) for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            s.quad(*[x[0] for x in q],ns=tuple(x[1]/np.linalg.norm(x[1]) for x in q))
    return s
def surface(fn,nu,nv,double=0.0):
    """参数曲面（光滑法线）；double>0 时背面偏移成薄壳"""
    U=np.linspace(0,1,nu+1); V=np.linspace(0,1,nv+1); P=np.array([[fn(u,v) for v in V] for u in U],float)
    du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12; s=Soup()
    for sg in ((1,) if double<=0 else (1,-1)):
        Q=P if sg>0 else P-N*double
        for i in range(nu):
            for j in range(nv):
                k=((i,j),(i+1,j),(i+1,j+1),(i,j+1)); s.quad(*[Q[a] for a in k],ns=tuple(N[a]*sg for a in k))
    return s
