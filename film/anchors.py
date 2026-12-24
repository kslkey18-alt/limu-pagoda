# 引线锚点：在零件自己的表面上取点，逐时刻做遮挡检测，只留全程看得见的，再挑离文字最近的
from shots import *
import struct
mb=open(ROOT+'model/mesh.bin','rb').read(); nm=struct.unpack_from('<I',mb,0)[0]; mi=np.frombuffer(mb,np.uint32,nm*4,4).reshape(nm,4); nV,nT=struct.unpack_from('<II',mb,4+nm*16); o=4+nm*16+8; V=np.frombuffer(mb,np.float32,nV*4,o).reshape(nV,4)[:,:3]; TR=np.frombuffer(mb,np.uint32,nT*3,o+nV*16).reshape(nT,3)
def tris(i): a,b,c,d=mi[int(Q[i,0])]; return V[a+TR[c:c+d]]@M[i][:,:3].T.astype(np.float32)+M[i][:,3]
sm=lambda x:(lambda x:x**3*(x*(x*6-15)+10))(min(1,max(0,x)))
hi=list(SC.hi)+[int(i) for i in np.flatnonzero(SC.stage)]
def scene(t):
    o=[]; w=[]
    for i in hi:
        L,D=SC.land[i],SC.dep[i]
        if t<D and L>0: continue
        T=tris(i)
        if t<L: s=(t-D)/(L-D); e=s*s if SC.mode[i]==6 else (.945*sm(s/.74) if s<.74 else .945+.055*((s-.74)/.26)**2); T=T+SC.app[i]*(1-e)
        o.append(T); w+=[i]*len(T)
    return np.concatenate(o),np.array(w)
def vis(c,pts,T):
    a,e1,e2=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0]; ok=np.ones(len(pts),bool)
    for k,p in enumerate(pts):
        d=p-c; h=np.cross(d,e2); det=(e1*h).sum(1); det=np.where(np.abs(det)<1e-12,1e-12,det); s=c-a; u=(s*h).sum(1)/det; q=np.cross(s,e1); v=(q@d)/det; tt=(e2*q).sum(1)/det; ok[k]=not np.any((u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(tt>1e-3)&(tt<.9985))
    return ok
def pj(p,t):
    S=state(t)[1]; c=np.asarray(S['pos'],float); F=unit(np.asarray(S['tgt'],float)-c); R=unit(np.cross(F,[0,0,1.])); U=np.cross(R,F); d=p-c; z=d@F; f=540/np.tan(np.radians(S['fov'])/2); return np.stack([960+d@R/z*f,540-d@U/z*f],1),c
LAB=[('栌斗',2.5,4.5,7.0,(1500,270),'l'),('泥道栱',7.5,7.56,9.7,(400,170),'r'),('华栱',8.75,8.85,10.75,(1430,170),'l'),('散斗',10.9375,11.0,12.44,(1450,170),'l'),('慢栱',11.875,12.75,14.7,(1560,560),'l'),('下昂',15.0,15.05,17.42,(120,190),'l'),('令栱',20.0,20.06,21.8,(1010,120),'r'),('替木',21.875,21.95,24.7,(1660,420),'l')]
if __name__=='__main__':
    out=[]
    for name,ld,a,b,lab,ax in LAB:
        i=[i for i in SC.hi if abs(SC.land[i]-ld)<1e-6][0]; T=tris(i); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(n,axis=1); r=np.random.default_rng(3); k=r.choice(len(T),260,p=ar/ar.sum()); u=r.random((260,2)); f=u.sum(1)>1; u[f]=1-u[f]; P_=T[k,0]+(T[k,1]-T[k,0])*u[:,:1]+(T[k,2]-T[k,0])*u[:,1:]; nn=n[k]/ar[k,None]; good=np.ones(260,bool); D=np.zeros(260); face=np.full(260,9.)
        for t in np.linspace(a+.15,b-.2,5):
            q,c=pj(P_,t); fc=np.abs(((c-P_)*nn).sum(1))/np.linalg.norm(c-P_,axis=1); face=np.minimum(face,fc); inn=(q[:,0]>30)&(q[:,0]<1890)&(q[:,1]>30)&(q[:,1]<1050); g=good&(fc>.12)&inn; s,_=scene(t); good=g.copy(); j=np.flatnonzero(g); good[j]=vis(c,P_[j],s); D+=np.hypot(*(q-np.array(lab)).T)/5
        j=np.flatnonzero(good); print(name,'可见候选',len(j)); d=D[j]; near=j[d<=np.percentile(d,22)]; best=near[np.argmax(face[near])]; q,_=pj(P_[best:best+1],(a+b)/2); print('   锚点屏幕',q.round()[0],'相对原点',(P_[best]-M[i][:,3]).round(3)); out.append(P_[best])
    np.save(ROOT+'film/anchors.npy',np.array(out))
