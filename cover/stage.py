# 封面专用的摆法：下面几层完整，顶上还在搭，零件绕塔盘旋。只写新的实例文件，不动影片用的那份
from cov import *
import struct
RAW=np.fromfile(ROOT+'film/inst.bin',np.float32).reshape(-1,40)
_b=open(ROOT+'model/mesh.bin','rb').read(); _n=struct.unpack_from('<I',_b)[0]; _t=np.frombuffer(_b,np.uint32,_n*4+2,4); _V=np.frombuffer(_b,np.uint8,int(_t[_n*4])*16,4+(_n*4+2)*4).reshape(-1,16)[:,:12].copy().view(np.float32).reshape(-1,3)
BB=np.array([[ _V[a:a+n].min(0),_V[a:a+n].max(0)] if n else np.zeros((2,3)) for a,n in _t[:_n*4].reshape(-1,4)[:,:2]]); LONG=(BB[:,1]-BB[:,0]).argmax(1)
AX=lambda az: (np.array([-np.sin(np.radians(az)),np.cos(np.radians(az)),0]),np.array([np.cos(np.radians(az)),np.sin(np.radians(az)),0]),np.array([0,0,1.]))   # 画面右、朝镜头、上
def orient(i,T,g,dev=.45,scale=1.):
    """把第 i 批零件的长轴顺着 T，再随机歪一点、随机滚一圈；返回 3x3 列向量×缩放"""
    n=len(i); m=Q[i,0].astype(int); la=LONG[m]; t=unit(T+g.normal(0,dev,(n,3))); h=unit(np.cross(t,g.normal(0,1,(n,3)))); k=np.cross(t,h); sc=np.linalg.norm(M[i][:,:,:3],axis=1)*np.asarray(scale).reshape(-1,1); A=np.zeros((n,3,3)); idx=np.arange(n); A[idx,:,la]=t; A[idx,:,(la+1)%3]=h; A[idx,:,(la+2)%3]=k; return A*sc[:,None,:],sc
def fly(i,pos,A,sc,g,seed0=1):
    r=RAW[i].copy(); r[:,:12]=np.concatenate([A,pos[:,:,None]],2).reshape(-1,12); r[:,15]=9; r[:,16:19]=sc; r[:,19:22]=-1e9; r[:,37]=1e9; r[:,38]=0; r[:,14]=g.integers(1,1<<20,len(i)); return r
def build(land,flying,out,spire=5.0,slab=lambda lv,k:lv<4.5,cam=None,clear=60):
    """land：已落位；flying：另外摆放的记录；其余藏起来"""
    r=RAW.copy(); n=N; r[:n,19:22]=np.where(land,-1e9,1e9)[:,None]; r[:n,37]=np.where(land,1e9,-1e9); r[:n,38]=0; b=r[:n,15]>=5; r[:n,15][b]=0; r[:n,20:22]=-1e9
    k=n
    for m_,mt,lv,up in SLABS:
        for s in range(8): r[k,19]=-1e9 if slab(lv,s) else 1e9; k+=1
    if cam is not None:                                  # 镜头跟前的松树不要
        q=r[k:]; near_=np.hypot(q[:,3]-cam[0],q[:,7]-cam[1])<clear; near_[0]=False; q[near_,37]=-1e9; print('去掉近处的树',int(near_.sum()))
    sp=np.flatnonzero((lvl>5.9)&(cat==CI['塔刹'])); q=RAW[sp].copy(); q[:,11]+=spire; q[:,15]=9; q[:,19:22]=-1e9; q[:,37]=1e9; q[:,38]=0
    np.concatenate([r]+[f for f in flying]+([q] if spire is not None else [])).astype(np.float32).tofile(out); return out
c_=lambda *n: np.isin(cat,[CI[x] for x in n]); P=M[:,:,3].astype(float); PH=np.arctan2(P[:,1],P[:,0]); RD=np.hypot(P[:,0],P[:,1])
def vortex(i,az,g,C=(0,0,49),beta=14,tau=40,r0=10,r1=46,turns=1.25,arms=3,psi=0.,u=None,sig=(.8,3.2),dev=.45,scale=1.,pw=.85):
    """倾斜的旋臂：a 往右上，b 往远处上方；近处的一侧压低，从塔前掠过"""
    er,ec,ez=AX(az); a=unit(er*np.cos(np.radians(beta))+ez*np.sin(np.radians(beta))); b=unit(-ec*np.cos(np.radians(tau))+ez*np.sin(np.radians(tau))); b=unit(b-a*(a@b)); nn=np.cross(a,b); n=len(i); u=g.random(n) if u is None else u
    k=g.integers(0,arms,n); s=(sig[0]+(sig[1]-sig[0])*u)[:,None]; ps=psi+2*np.pi*(k/arms+turns*u); rr=r0+(r1-r0)*u**pw; e=g.normal(0,1,(n,3))*s*[1.25,1,.55]
    rh=np.cos(ps)[:,None]*a+np.sin(ps)[:,None]*b; th=-np.sin(ps)[:,None]*a+np.cos(ps)[:,None]*b; p=np.asarray(C)+rh*(rr[:,None]+e[:,:1])+th*e[:,1:2]+nn*e[:,2:3]; dr=(r1-r0)*pw*np.maximum(u,.02)**(pw-1); T=unit(rh*dr[:,None]+th*(rr*2*np.pi*turns)[:,None]); A,sc=orient(i,T,g,dev,scale); return fly(i,p,A,sc,g)
def small_rot(n,g,deg):
    k=unit(g.normal(0,1,(n,3))); a=np.radians(g.normal(0,deg,n)); K=np.zeros((n,3,3)); K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-k[:,2],k[:,1],k[:,2],-k[:,0],-k[:,1],k[:,0]; I3=np.eye(3)[None]; s,c=np.sin(a)[:,None,None],np.cos(a)[:,None,None]; return I3+s*K+(1-c)*(K@K)
def lift(i,dz,spread,g,deg=3.,jit=.12):
    """拆开：原姿态往上抬 dz、往外散 spread 倍，微微歪一点"""
    n=len(i); p=P[i].copy(); p[:,:2]*=np.asarray(1+spread).reshape(-1,1); p[:,2]+=dz; p+=g.normal(0,jit,(n,3)); R=small_rot(n,g,deg); A=R@M[i][:,:,:3]; return fly(i,p,A,np.linalg.norm(M[i][:,:,:3],axis=1),g)
def camframe(v):
    F=unit(np.asarray(v['tgt'],float)-v['pos']); R=unit(np.cross(F,[0,0,1.])); return np.asarray(v['pos'],float),R,np.cross(R,F),F
def euler(rx,ry,rz):
    x,y,z=np.radians([rx,ry,rz]); X=np.array([[1,0,0],[0,np.cos(x),-np.sin(x)],[0,np.sin(x),np.cos(x)]]); Y=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]); Z=np.array([[np.cos(z),-np.sin(z),0],[np.sin(z),np.cos(z),0],[0,0,1]]); return Z@Y@X
def near(ids,v,x,y,d,rot,g,scale=1.,pivot=None,spread=0.):
    """把一组零件当整体摆到镜头前：x、y 是画面坐标（-1..1，按画幅高），d 是离镜头多远"""
    c,R,U,F=camframe(v); h=np.tan(np.radians(v['fov'])/2)*d; o=c+F*d+R*x*h+U*y*h; pv=P[ids].mean(0) if pivot is None else np.asarray(pivot); q=(P[ids]-pv)*(1+spread)*scale@rot.T+o; A=np.einsum('ij,njk->nik',rot,M[ids][:,:,:3])*scale; return fly(ids,q,A,np.linalg.norm(M[ids][:,:,:3],axis=1)*scale,g)
HERO=np.flatnonzero(SC.hero); one=lambda n,w: np.flatnonzero(c_(n)&w)[:1]
MIST=dict(sea=(-1.5,6.5,.026,.034),seaw=(60,20,.7,0))
