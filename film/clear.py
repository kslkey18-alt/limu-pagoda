# 净空检查：逐帧算每个零件离镜头的远近，会糊住镜头的就换一条飞行路线（只改待命位置和弧线，不改落位时刻）
from shots import *
import struct
R_=SC.records(); n=N; r=R_[:n]
mb=open(ROOT+'model/mesh.bin','rb').read(); nm=struct.unpack_from('<I',mb,0)[0]; mi=np.frombuffer(mb,np.uint32,nm*4,4).reshape(nm,4); nV,nT=struct.unpack_from('<II',mb,4+nm*16); V=np.frombuffer(mb,np.float32,nV*4,4+nm*16+8).reshape(nV,4)[:,:3]
hb=np.array([ (np.linalg.norm(np.ptp(V[a:a+b],0)*0+np.abs(V[a:a+b]).max(0)) if b else 0) for a,b,_,_ in mi]); mc=np.array([(V[a:a+b].max(0)+V[a:a+b].min(0))/2 if b else np.zeros(3) for a,b,_,_ in mi]); hx=np.array([np.ptp(V[a:a+b],0)/2 if b else np.zeros(3) for a,b,_,_ in mi])
mid=Q[:,0].astype(int); sc=r[:,16:19]; size=np.linalg.norm(hx[mid]*sc,axis=1); cen=np.einsum('nij,nj->ni',M[:,:,:3],mc[mid])   # 半径、中心相对原点的偏移
sm=lambda x:(lambda x:x**3*(x*(x*6-15)+10))(np.clip(x,0,1))
def landE(s): s=np.clip(s,0,1); a=1-(1-s)**1.9; b=s*s*(3-2*s); return b+(a-b)*sm(s)
T=M[:,:,3].astype(float); pT=np.arctan2(T[:,1],T[:,0]); rT=np.hypot(T[:,0],T[:,1])
def pos(i,t,q):
    """i 个零件在各自时刻 t 的中心；q = 飞行参数字典（与 i 同长）"""
    s=(t-q['dep'])/np.maximum(q['land']-q['dep'],1e-6); e=landE(s); d=q['ph']+q['om']*t-pT[i]; d-=2*np.pi*np.floor((d+np.pi)/(2*np.pi)); ez=np.where(s<=0,0,sm(np.minimum(1,s*1.15))); R=q['R']+(rT[i]-q['R'])*e; a=pT[i]+d*(1-e); k=1-e; z=q['z']+(T[i,2]-q['z'])*ez+q['bA']*np.sin(q['bP']+t*.8)*k+q['hop']*4*e*k*(1-.5*e)+q['ap']*4*e*k*k
    da=a-pT[i]; c,s_=np.cos(da),np.sin(da); o=cen[i]; return np.stack([R*np.cos(a)+c*o[:,0]-s_*o[:,1],R*np.sin(a)+s_*o[:,0]+c*o[:,1],z+o[:,2]],1)
def getq(i): x=r[i].astype(float); return dict(dep=x[:,20],land=x[:,21],R=x[:,22],ph=x[:,23],z=x[:,24],om=x[:,25],bA=x[:,26],bP=x[:,27],hop=x[:,36],ap=x[:,35])
FT=np.arange(25.5,72.5,1/10.); CAM=[]; LIM={'破晓':.10,'绕行':.17,'层层':.10,'井道':.30,'铺瓦':.17,'封顶':.075,'塔刹':.12,'落成':.05}
for t in FT: nme,S=state(t); p=np.asarray(S['pos'],float); F=unit(np.asarray(S['tgt'],float)-p); CAM.append((*p,*F,np.tan(np.radians(S['fov'])/2)*2.05,LIM[nme]))
CAM=np.array(CAM)
def worst(i,q,step=1):
    """每个零件全程对镜头的最大遮挡（角半径 / 该镜头允许值）；只算出现以后、落位之前"""
    w=np.zeros(len(i)); 
    for k in range(0,len(FT),step):
        t=FT[k]; a=(t<q['land']+.02)&(t>=r[i,19]); j=np.flatnonzero(a)
        if len(j)==0: continue
        C=CAM[k]; d=pos(i[j],t,{x:y[j] for x,y in q.items()})-C[:3]; L=np.linalg.norm(d,axis=1); ang=size[i[j]]/np.maximum(L,.05); f=d@C[3:6]; off=np.sqrt(np.maximum(L*L-f*f,0)); vis=(f>-size[i[j]])&(off-size[i[j]]*1.2<np.maximum(f,0)*C[6]); dst=np.linalg.norm(T[i[j]]+cen[i[j]]-C[:3],axis=1); w[j]=np.maximum(w[j],np.where(vis,ang/np.maximum(C[7],1.12*size[i[j]]/np.maximum(dst,.05)),0))
    return w
mv=np.flatnonzero((r[:,15]!=5)&(r[:,15]!=6)&(r[:,21]>0)&(r[:,21]<1e8)&~np.isin(cat,[CI['塔刹'],CI['铁链']]))
q0=getq(mv); w=worst(mv,q0); bad=np.flatnonzero(w>1); print('会挡镜头的零件',len(bad),'最严重 %.1f 倍'%w.max())
rng=np.random.default_rng(9); q={k:v.copy() for k,v in q0.items()}; best=w.copy()
for it in range(30):
    b=np.flatnonzero(best>1)
    if len(b)==0: break
    c={k:v[b].copy() for k,v in q0.items()}; m=len(b); s=rng.choice([-1,1],m); g=.35+it*.05; c['ph']=c['ph']+s*rng.uniform(.1,1.3,m)*min(g,1.6); c['R']=c['R']+rng.uniform(-6,26,m)*min(g,1.); c['z']=np.maximum(2.5,c['z']+rng.normal(0,5,m)*g); c['hop']=np.maximum(-8,c['hop']+rng.normal(1.5,7,m)*g); c['dep']=c['dep']-rng.uniform(0,.9,m)*g
    ww=worst(mv[b],c); ok=ww<best[b]; j=b[ok]
    for k in q: q[k][j]=c[k][ok]
    best[j]=ww[ok]
print('改线后仍超限',int((best>1).sum()),'最严重 %.2f 倍'%best.max(),{CATS[int(c)]:int(k) for c,k in zip(*np.unique(cat[mv[best>1]],return_counts=True))})
r[mv,20]=q['dep']; r[mv,22]=q['R']; r[mv,23]=q['ph']; r[mv,24]=q['z']; r[mv,36]=q['hop']; dd=(r[:,19]>1e3*0-1e8)&(r[:,19]>25); 
R_[:n]=r; R_.tofile(ROOT+'film/inst.bin')
