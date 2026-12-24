# 整理三级网格（统一三角形朝向、检查封闭性），并给烘焙程序准备输入
import sys,pickle,numpy as np,json; sys.path.insert(0,'../model')
R='../model/'; D=np.load(R+'tower.npz'); M=D['M'].astype(np.float32); Q=D['Q']; mid=Q[:,0].astype(int); meta=json.load(open(R+'meta.json')); names=meta['names']; K=len(names)
def load(p):
    d=pickle.load(open(p,'rb')); assert d['names'][:K]==names; o=[]
    for V,N,T in d['mesh'][:K]:
        T=np.asarray(T).astype(np.int64).copy(); g=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); a=np.linalg.norm(g,axis=1); k=a>1e-12; T=T[k]; g=g[k]; s=(g*(N[T].sum(1))).sum(1)<0; T[s]=T[s][:,::-1]; o.append((V.astype(np.float32),N.astype(np.float32),T.astype(np.uint32),int(s.sum())))
    return o
L=[load(R+'mesh.pkl'),load('l1/mesh.pkl'),load('l2/mesh.pkl')]
cnt=np.bincount(mid,minlength=K)
if __name__=='__main__':
    for i,l in enumerate(L): print('级',i,'唯一三角',sum(len(m[2]) for m in l),'顶点',sum(len(m[0]) for m in l),'展开 %.2f M'%(sum(len(m[2])*c for m,c in zip(l,cnt))/1e6),'翻正',sum(m[3] for m in l))
    def vol(m): V,N,T,_=m; V=V.astype(float); return (V[T[:,0]]*np.cross(V[T[:,1]],V[T[:,2]])).sum()/6
    def closed(m):
        V,N,T,_=m; k=np.round(V*1e4).astype(np.int64); _,q=np.unique(k,axis=0,return_inverse=True); q=q.reshape(-1); t=q[T.astype(int)]; e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); e=e[e[:,0]!=e[:,1]]; h=e[:,0]*1000003+e[:,1]; r=e[:,1]*1000003+e[:,0]; u,c=np.unique(h,return_counts=True); v,d=np.unique(r,return_counts=True); return abs(len(u)-len(np.intersect1d(u,v)))
    for i,l in enumerate(L): print('级',i,'不封闭:',[(names[j],closed(m)) for j,m in enumerate(l) if closed(m)>0][:26]); print('   体积为负:',[names[j] for j,m in enumerate(l) if vol(m)<-1e-9][:20])
    c=Q[:,2].astype(int); t2=np.array([len(m[2]) for m in L[2]]); t1=np.array([len(m[2]) for m in L[1]]); print({k:(int(t1[mid[c==i]].sum()),int(t2[mid[c==i]].sum())) for i,k in enumerate(meta['cats'])})
    m=L[1]; vo=np.cumsum([0]+[len(x[0]) for x in m]); to=np.cumsum([0]+[len(x[2]) for x in m])
    with open('bake.in','wb') as f:
        np.array([len(M),K,vo[-1],to[-1]],np.uint32).tofile(f); M.tofile(f); mid.astype(np.uint32).tofile(f); vo.astype(np.uint32).tofile(f); to.astype(np.uint32).tofile(f); np.concatenate([x[0] for x in m]).astype(np.float32).tofile(f); np.concatenate([x[1] for x in m]).astype(np.float32).tofile(f); np.concatenate([x[2] for x in m]).astype(np.uint32).tofile(f)
