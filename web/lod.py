# 用同一套零件代码生成“远看用”的简化网格：lod.py 级别(1|2) 输出目录。零件名与次序和正式模型完全一致
import sys,os,numpy as np
LV=int(sys.argv[1]); out=os.path.abspath(sys.argv[2]); MODEL=os.path.abspath(os.path.join(os.path.dirname(__file__),'../model')); sys.path.insert(0,MODEL); os.chdir(out)
import kit
from kit import Soup,FEN
_ex,_la,_to,_su,_ju=kit.extrude,kit.lathe,kit.torus,kit.surface,kit.juansha
def extrude(o,w,b=0,c=None): return _ex(o,w,0,0)
def dp(p,e):
    p=np.asarray(p,float)
    if len(p)<3: return p
    a,b=p[0],p[-1]; d=b-a; l=np.hypot(*d); q=np.abs((p[:,0]-a[0])*d[1]-(p[:,1]-a[1])*d[0])/l if l>1e-9 else np.hypot(*(p-a).T); i=int(q.argmax())
    return p[[0,-1]] if q[i]<e else np.vstack([dp(p[:i+1],e)[:-1],dp(p[i:],e)])
def lathe(prof,seg=24,hard=35,caps=True,axis='z',phase=0.):
    p=np.asarray(prof,float); ext=max(np.ptp(p[:,0]),p[:,0].max()*.5); q=dp(p*np.array([1,min(1,ext*4/max(np.ptp(p[:,1]),1e-6))]),ext*(.06 if LV==1 else .16)); q=np.array([p[np.abs(p*np.array([1,min(1,ext*4/max(np.ptp(p[:,1]),1e-6))])-r).sum(1).argmin()] for r in q])
    s=(14 if seg>=36 else 12 if seg>=24 else 8 if seg>=12 else 6) if LV==1 else (8 if seg>=36 else 6 if seg>=12 else 5)
    return _la(q,min(seg,s),hard+15,caps,axis,phase)
def juansha(tip,n,run,drop): return _ju(tip,2 if LV==1 else 1,run,drop)
def torus(R,r,seg=48,ts=12,flat=1.): return _to(R,r,max(7 if LV==1 else 5,seg//(3 if LV==1 else 5)),4 if LV==1 else 3,flat)
def surface(fn,nu,nv,double=0.): return _su(fn,max(2,nu//(2 if LV==1 else 4)),max(2,nv//(2 if LV==1 else 4)),double)
def ringsq(hx,hy,z): return np.array([(hx,-hy,z),(hx,hy,z),(-hx,hy,z),(-hx,-hy,z)],float)
def nobottom(o,zlo):          # 去掉埋在斗身里的底面
    s=Soup()
    for p,n in zip(o.P,o.N):
        if not all(abs(a[2]-zlo)<1e-6 for a in p): s.P.append(p); s.N.append(n)
    return s
def dou(tw,td,bw,bd,H=10,ear=4,flat=2,slot=10,ears=4,c=.6):
    f=FEN; qi=H-ear-flat; T=(0,.45,1) if LV==1 else (0,1); R=[ringsq((bw+(tw-bw)*t)/2-np.sin(np.pi*t)*.11*qi,(bd+(td-bd)*t)/2-np.sin(np.pi*t)*.11*qi,qi*t) for t in T]; R.append(ringsq(tw/2,td/2,(qi+flat) if LV==1 else H)); s=kit.ringloft([r*f for r in R])
    if LV==1:
        ex=(tw-slot)/2; ey=(td-slot)/2; z0=(qi+flat)*f
        for sy in(-1,1):
            for sx in((-1,1) if ears==4 else (0,)):
                w=ex if ears==4 else tw; e=_ex(np.array([(-w/2,0),(w/2,0),(w/2,ear),(-w/2,ear)])*f,ey*f,0,0); s.add(nobottom(e,0.),t=(sx*(slot/2+ex/2)*f,sy*(slot/2+ey/2)*f,z0))
    return s.mesh()
def gong(L,seg=4,run=None,full=False,notch='top',eye=3,seat=12,nw=10,b=0,center=True):
    h=L/2; run=run or seg*4; r=juansha(h,seg,run,9); bot=[(-x,z) for x,z in r]; pts=[(-h,15)]+bot
    if LV==1 and notch=='bot': pts+=[(-nw,0),(-nw,5),(nw,5),(nw,0)]
    pts+=r[::-1]+[(h,15)]; top=[(h-seat,15),(h-seat-1.5,21),(-h+seat+1.5,21),(-h+seat,15)] if full else ([(nw/2,15),(nw/2,5),(-nw/2,5),(-nw/2,15)] if LV==1 and notch=='top' else [])
    return _ex(np.array(pts+top,float)*FEN,10*FEN,0,0).mesh()
def column(r,H,seg=28): rt=r*.86; return _la([(r,0),(r,H*.62),(r*.95,H*.84),(rt,H*.985),(rt*.93,H)] if LV==1 else [(r,0),(r,H*.62),(rt,H)],12 if LV==1 else 7,40).mesh()
def rod(seg=10,r=1.,ch=0.): return _la([(r,0),(r,1)],8 if LV==1 else 5,60,axis='x').mesh()
def barrel(R,L,seg=8,th=.014,cap=False):
    s=Soup(); n=5 if LV==1 else 3; A=np.linspace(0,np.pi,n+1); k=1.03 if LV==1 else 1.08; Y=lambda a,q=1.:(R*k*q*np.cos(a),R*k*q*np.sin(a))
    for a,b in zip(A[:-1],A[1:]): na,nb=np.array([0,np.cos(a),np.sin(a)]),np.array([0,np.cos(b),np.sin(b)]); s.quad((0,*Y(a)),(0,*Y(b)),(L,*Y(b,.97)),(L,*Y(a,.97)),ns=(na,nb,nb,na))
    if cap:
        m=12 if LV==1 else 6; B=np.arange(m+1)*2*np.pi/m; X=np.array([-1.,0,0])
        for a,b in zip(B[:-1],B[1:]):
            s.tri((-.028,0,0),(-.028,*Y(b)),(-.028,*Y(a)),X)
            if LV==1: s.quad((-.028,*Y(a)),(-.028,*Y(b)),(.004,*Y(b)),(.004,*Y(a)),ns=tuple(np.array([0,np.cos(q),np.sin(q)]) for q in(a,b,b,a)))
    return s.mesh()
def pan(W,L,sag=.045,seg=6,th=.016,lip=False):
    s=Soup(); u=np.linspace(-1,1,(3 if LV==1 else 2)+1); Z=lambda t:sag*(t*t-1)
    for a,b in zip(u[:-1],u[1:]):
        ga,gb=4*sag*a/W,4*sag*b/W; n0=np.array([0,-ga,1])/np.hypot(1,ga); n1=np.array([0,-gb,1])/np.hypot(1,gb); s.quad((0,a*W/2,Z(a)),(0,b*W/2,Z(b)),(L,b*W/2,Z(b)),(L,a*W/2,Z(a)),ns=(n0,n1,n1,n0)); dz=th if not lip else th+.055
        if LV==1 or lip: s.quad((0,a*W/2,Z(a)),(0,b*W/2,Z(b)),(0,b*W/2,Z(b)-dz),(0,a*W/2,Z(a)-dz),np.array([-1.,0,0]))
    return s.mesh()
for n in 'extrude lathe juansha torus surface dou gong column rod barrel pan'.split(): setattr(kit,n,globals()[n])
import tower
def ridge(L,w,h):
    s=Soup(); s.add(_ex(np.array([(-L/2,0),(L/2,0),(L/2,h*.70),(-L/2,h*.70)]),w-.04,0,0)); n=5 if LV==1 else 3; A=np.linspace(0,np.pi,n+1); R=.078; z=h*.74; Y=lambda a:(R*np.cos(a),z+R*np.sin(a))
    for a,b in zip(A[:-1],A[1:]): na,nb=np.array([0,np.cos(a),np.sin(a)]),np.array([0,np.cos(b),np.sin(b)]); s.quad((-L/2,*Y(a)),(-L/2,*Y(b)),(L/2,*Y(b)),(L/2,*Y(a)),ns=(na,nb,nb,na))
    return s
tower.ridge=ridge
if LV==2:                      # 远处的格眼：保留边框，棂条减到三分之一
    src=open(MODEL+'/tower.py').read(); a=src.index('def leaf(w,h):'); b=src.index('def facade('); code=src[a:b].replace('/.085)','/.26)').replace(',.013,z1-z0',',.036,z1-z0').replace(',x1-x0,.013,',',x1-x0,.036,').replace('/.105)','/.32)').replace('cbox(.045,.045','cbox(.12,.045'); exec(compile(code,'leaf2','exec'),tower.__dict__)
exec(compile(open(MODEL+'/build.py').read(),'build','exec'),{'__name__':'build'})
