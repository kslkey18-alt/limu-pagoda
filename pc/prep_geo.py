# 模型 → geo.npz：网格（焊接顶点 + 自定义法线）、零件表、松树、见天程度、远山轮廓、字幕锚点
import sys,time,json,re,numpy as np; R='/data/user/0/cc.codroid/files/home/workspace/limu/'; sys.path[:0]=[R+'model',R+'film']
import pickle,extras
from kit import Soup
t0=time.time(); d=pickle.load(open(R+'model/mesh.pkl','rb')); mesh=[(a[0],a[1],a[2]) for a in d['mesh']]; names=list(d['names'])
for n,f in extras.ALL: r=f(); r=r.mesh() if isinstance(r,Soup) else r; mesh.append(r); names.append(n)
MI={n:i for i,n in enumerate(names)}; D=np.load(R+'model/tower.npz'); M=D['M'].astype(float); Q=D['Q']; cats=json.load(open(R+'model/meta.json'))['cats']; N=len(M); I=np.fromfile(R+'film/inst.bin',np.float32).reshape(-1,40).astype(float)
assert np.allclose(I[:N,:12].reshape(-1,3,4),M,atol=1e-6)
# ---- 每种（网格, 材质）一个原型 ----
mi=Q[:,0].astype(int); mt=Q[:,1].astype(int); cat=Q[:,2].astype(int); key=mi*100+mt; uk,inv=np.unique(key,return_inverse=True); MATN={0:'地面',1:'石',2:'梁枋木',3:'斗木',4:'柱木',5:'灰瓦',6:'铁',7:'红墙',8:'窗纸',9:'朱漆',10:'铜',11:'板木',12:'砖',13:'鎏金',14:'雨燕',15:'浮尘',16:'衣',17:'肤',18:'灯笼',19:'松',20:'竹笠'}
order=np.lexsort((uk,np.array([np.bincount(cat[inv==i]).argmax() for i in range(len(uk))]))); rank=np.empty(len(uk),int); rank[order]=np.arange(len(uk)); proto=rank[inv]; pk=uk[order]
def nice(i,c):
    n=names[i]
    if n.startswith('beam'): return cats[c]+' '+n[4:].replace('x','×')
    if n.startswith('gong'): return cats[c]+' '+re.match(r'gong([\d.]+)',n)[1]+'分'
    return n.replace('x','×')
pn=[f'{j:03d} {nice(k//100,np.bincount(cat[proto==j]).argmax())}·{MATN[k%100]}' for j,k in enumerate(pk)]
# ---- 网格：按位置焊接，保留每个角的法线 ----
FL=[0,0]
def weld(m):
    V,Nn,T=m; K=np.round(V.astype(float)*2e5).astype(np.int64); _,f,iv=np.unique(K,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); T2=iv[T]; ok=(T2[:,0]!=T2[:,1])&(T2[:,1]!=T2[:,2])&(T2[:,0]!=T2[:,2]); s=np.sort(T2,1); _,u=np.unique(s,axis=0,return_index=True); q=np.zeros(len(T2),bool); q[u]=1; dup=(ok&~q).sum(); T2,nn=T2[ok],np.nan_to_num(Nn[T[ok]]).astype(float); W=V[f].astype(float); g=np.cross(W[T2[:,1]]-W[T2[:,0]],W[T2[:,2]]-W[T2[:,0]]); flip=(g*nn.sum(1)).sum(1)<0; T2[flip]=T2[flip][:,[0,2,1]]; nn[flip]=nn[flip][:,[0,2,1]]; FL[0]+=int(flip.sum()); FL[1]+=len(flip)      # 绕向统一朝外
    return V[f],T2,nn.reshape(-1,3),dup
out={}; ndup=0; used=sorted(set(k//100 for k in pk))+[MI[n] for n,_ in extras.ALL if n!='地面']; VV=[];TT=[];NN=[];off=[]; vo=to=0; mid={}
for i in used: v,t,n,dd=weld(mesh[i]); ndup+=dd; mid[i]=len(off); off.append((vo,len(v),to,len(t))); VV.append(v); TT.append(t); NN.append(n); vo+=len(v); to+=len(t)
print('翻正三角形',FL); print('网格',len(used),'焊接后顶点',vo,'三角形',to,'重复面',ndup,'原型',len(pk))
# ---- 姿态：缩放 + 四元数 ----
A=M[:,:,:3]; sc=np.linalg.norm(A,axis=1); Rm=A/sc[:,None,:]
def quat(R):
    m=R; t=np.trace(m,axis1=1,axis2=2); q=np.zeros((len(m),4)); K=np.stack([t,m[:,0,0],m[:,1,1],m[:,2,2]],1).argmax(1)
    for c in range(4):
        w=K==c; m_=m[w]
        if not w.any(): continue
        if c==0: s=np.sqrt(1+t[w])*2; q[w]=np.stack([s/4,(m_[:,2,1]-m_[:,1,2])/s,(m_[:,0,2]-m_[:,2,0])/s,(m_[:,1,0]-m_[:,0,1])/s],1)
        else:
            i=c-1; j=(i+1)%3; k=(i+2)%3; s=np.sqrt(1+m_[:,i,i]-m_[:,j,j]-m_[:,k,k])*2; o=np.zeros((w.sum(),4)); o[:,0]=(m_[:,k,j]-m_[:,j,k])/s; o[:,1+i]=s/4; o[:,1+j]=(m_[:,j,i]+m_[:,i,j])/s; o[:,1+k]=(m_[:,k,i]+m_[:,i,k])/s; q[w]=o
    return q/np.linalg.norm(q,axis=1,keepdims=True)
q=quat(Rm); w,x,y,z=q.T; R2=np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],1).reshape(-1,3,3); print('四元数还原误差 %.1e'%np.abs(R2-Rm).max())
# ---- 与原着色器同一套随机数 ----
def hu(a,b,c):
    a,b,c=[np.asarray(v,np.int64)&0xFFFFFFFF for v in(a,b,c)]; h=((a*0x8da6b343)^(b*0xd8163841)^(c*0xcb1ab31f))&0xFFFFFFFF; h^=h>>13; h=h*0x9E3779B1&0xFFFFFFFF; h^=h>>15; h=h*0x85ebca6b&0xFFFFFFFF; return ((h^(h>>16))>>8)/16777216.
sd=I[:,14].astype(np.int64); h=hu(sd,11,12); rnd=np.stack([hu(sd,1,2),hu(sd,3,4),hu(sd,5,6)],1); lvl=np.floor(I[:,13]/256)
# ---- 见天程度：把所有零件的朝上表面拍成高度图 ----
rg=np.random.default_rng(5); cell=.05; W=1100; H=np.full((W,W),-9.,np.float32); S=[]; ns=48
for i in range(len(mesh)):
    V,Nn,T=mesh[i]; a=V[T[:,0]].astype(float); e1=V[T[:,1]]-a; e2=V[T[:,2]]-a; ar=np.linalg.norm(np.cross(e1,e2),axis=1); k=rg.choice(len(T),ns,p=ar/ar.sum()); u=rg.random((ns,2)); f=u.sum(1)>1; u[f]=1-u[f]; nn=np.nan_to_num(Nn[T[k]].astype(float)).mean(1); S.append((a[k]+e1[k]*u[:,:1]+e2[k]*u[:,1:],nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)))
P=np.empty((N,ns,3),np.float32); U=np.empty((N,ns),bool)
for i in set(mi.tolist()): w=mi==i; P[w]=np.einsum('nij,kj->nki',A[w],S[i][0])+M[w][:,None,:,3]; U[w]=np.einsum('nj,kj->nk',(Rm[w]/sc[w][:,None,:])[:,2],S[i][1])>.2
gx=np.clip(((P[...,0]/cell)+W/2).astype(int),0,W-1); gy=np.clip(((P[...,1]/cell)+W/2).astype(int),0,W-1); np.maximum.at(H,(gx.ravel(),gy.ravel()),P[...,2].ravel())
from scipy.ndimage import maximum_filter
Hm=maximum_filter(H,3); see=(P[...,2]>Hm[gx,gy]-.22)&U; op=see.sum(1)/np.maximum(U.sum(1),1); op=np.where(U.sum(1)==0,0,op); print('见天零件 >0.5 的比例',{cats[c]:round(float((op[cat==c]>.5).mean()),2) for c in range(len(cats))})
# ---- 松树 ----
tr=np.flatnonzero((I[:,13].astype(int)&255)==19); T=I[tr]; tm=np.array([[MI['松0'],MI['松1'],MI['松2']].index(int(v)&4095) for v in T[:,12]]); X=T[:,[0,4,8]]; tz=np.arctan2(X[:,1],X[:,0])
np.savez('geo.npz',V=np.concatenate(VV),T=np.concatenate(TT),NN=np.concatenate(NN).astype(np.float32),off=np.array(off),mesh_names=[names[i] for i in used],proto_mesh=[mid[k//100] for k in pk],proto_mat=[k%100 for k in pk],proto_name=pn,ex=[mid[MI[n]] for n in('燕身','燕翼','人','头','斗笠','灯笼','灯笼盖','松0','松1','松2','雪片')],
 pos=M[:,:,3],quat=q,scl=sc,proto=proto,rnd=rnd[:N],h=h[:N],lvl=lvl[:N],open=op,cat=cat,cats=cats,tShow=I[:N,19],tDep=I[:N,20],tLand=I[:N,21],cyl=I[:N,22:26],bob=I[:N,26:28],ax=I[:N,28:31],ang=I[:N,31:33],app=I[:N,33:36],hop=I[:N,36],mode=I[:N,15],ex0=I[:N,38],ex1=I[:N,39],
 tree_pos=T[:,[3,7,11]],tree_rot=tz,tree_scl=T[:,16:19],tree_id=tm,tree_h=h[tr],tree_show=T[:,19],tree_hide=T[:,37],tree_grow=T[:,38])
# ---- 远山：四层山脊高度，1 圈 16384 点 ----
def vn(x):
    i=np.floor(x); f=x-i; f=f*f*(3-2*f); r=0; i=i.astype(np.int64)
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+hu(i[...,0]+a,i[...,1]+b,i[...,2]+c)*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return r
W=16384; az=(np.arange(W)+.5)/W*2*np.pi-np.pi; HH=[]
for l in range(4):
    f=2.2+1.3*l; a=az+l*1.7; p=np.stack([np.cos(a)*f,np.sin(a)*f,np.full(W,l*9.1+2.)],1); s=0; am=.5
    for _ in range(6): n=1-np.abs(vn(p)*2-1); s=s+am*n*n; p=p*2.1+[3.1,7.7,1.3]; am*=.48
    hh=(.092-.020*l)*s*1.5-.002; hh*=.65+.55*vn(np.stack([np.cos(az)*1.7,np.sin(az)*1.7,np.full(W,l*3.)],1)); HH.append(hh)
np.save('ridge.npy',np.stack(HH,1).astype(np.float32)); print('远山高',np.stack(HH).max(1).round(3),'%.1fs'%(time.time()-t0))
