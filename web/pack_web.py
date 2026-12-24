# 打包：10 万个零件的位置姿态按八面对称存成“局部坐标”，三级网格量化，整体 deflate
from names import *
import zlib
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
N=len(M); A_=M[:,:,:3].astype(float); sc=np.linalg.norm(A_,axis=1); Rm=A_/sc[:,None,:]; cur=Q[:,6].astype(int)%8; b=open('bake.out','rb').read(); AO=np.frombuffer(b,np.uint8,N*6).reshape(N,6).astype(float); VIS=np.frombuffer(b,np.uint32,N,N*6); GAO=np.frombuffer(b,np.uint8,160*160,N*10).reshape(160,160)
# ---- 搭建次序：沿用影片的时间表；主角斗栱与开场就在的件改随同类；台基补一段砌筑 ----
land=np.load('../film/events.npz')['land'].copy(); phi=np.arctan2(P[:,1],P[:,0]); base=cat==C['台基']; early=(land<25.05)&~base; seq=Q[:,4]
key=np.stack([lvl*100,cat,np.round(seq,2),Q[:,5],mid],1); ok=~early&~base
for i in np.flatnonzero(early):
    w=np.flatnonzero(ok&(np.abs(key-key[i]).max(1)<1e-6)); 
    if len(w)==0: w=np.flatnonzero(ok&(cat==cat[i])&(np.abs(lvl-lvl[i])<.01)&(np.abs(seq-seq[i])<1.01))
    d=np.abs((phi[w]-phi[i]+np.pi)%(2*np.pi)-np.pi); land[i]=np.median(land[w[np.argsort(d)[:3]]])
print('改随同类的件',early.sum(),' 时间范围',land[~base].min(),land[~base].max()); t0,t1=24.4,70.4; tau=np.clip(.085+.915*(land-t0)/(t1-t0),0,1); rs=np.random.default_rng(5)
zb=P[:,2]; sw=((phi+np.pi/2)/(2*np.pi))%1; up=np.hypot(P[:,0],P[:,1])<17.9; tau[base]=(.004+.070*np.clip(.62*zb/4+.30*sw+.08*rs.random(N),0,1))[base]
# ---- 方位可见标记：只从正南一侧拍，八面的对应件拼成一圈 ----
MV=np.fromfile('mask.out',np.uint32).reshape(N,5)>1
# ---- 八面对称：每个零件转回第 0 面，找到对应件，共用同一组数 ----
co,si=np.cos(-cur*np.pi/4),np.sin(-cur*np.pi/4); Z=np.zeros(N); O=np.ones(N); Rz=np.stack([co,-si,Z,si,co,Z,Z,Z,O],1).reshape(N,3,3); Pl=np.einsum('nij,nj->ni',Rz,P); Rl=np.einsum('nij,njk->nik',Rz,Rm); lvs=np.unique(lvl); li=np.searchsorted(lvs,lvl)
order=[]; canon=np.arange(N); 
for m in range(K):
    ids=np.flatnonzero(mid==m); s0=ids[cur[ids]==0]; s0=s0[np.lexsort((np.round(Pl[s0,0],2),np.round(Pl[s0,1],2),np.round(Pl[s0,2],1),sid[s0],li[s0]))]; order.append(s0); T=cKDTree(Pl[s0]) if len(s0) else None; pos={}
    for k in range(1,8):
        q=ids[cur[ids]==k]
        if len(q)==0: continue
        rest=np.ones(len(q),bool); rk=np.full(len(q),10**9)
        if T is not None:
            d,j=T.query(Pl[q]); g=(d<2.5e-3)&(np.abs(Rl[q]-Rl[s0[j]]).max((1,2))<4e-3)&(np.abs(sc[q]-sc[s0[j]]).max(1)<2e-3)&(sid[q]==sid[s0[j]])&(li[q]==li[s0[j]]); u,first=np.unique(np.where(g,j,-1-np.arange(len(q))),return_index=True); gg=np.zeros(len(q),bool); gg[first]=True; g&=gg; canon[q[g]]=s0[j[g]]; rk[g]=j[g]
        order.append(q[np.lexsort((np.round(Pl[q,1],2),np.round(Pl[q,2],1),sid[q],li[q],rk))])
order=np.concatenate(order); print('对称共用的件 %.1f%%'%(100*(canon!=np.arange(N)).mean()+100*np.isin(np.arange(N),canon[canon!=np.arange(N)]).mean()))
cntc=np.bincount(canon,minlength=N); ao=np.stack([np.bincount(canon,weights=AO[:,j],minlength=N) for j in range(6)],1)/np.maximum(cntc,1)[:,None]
# 朝向轴也要跟着转：局部六轴的见光 = 世界六轴按方向插值；对称平均后仍以第 0 面为准
ms_=np.zeros((N,5),int); hasc=cntc[canon]==8
for k in range(8):
    w=cur==k; b_=(-k)%8
    for j in range(5): np.bitwise_or.at(ms_[:,j],canon[w],MV[w,j].astype(int)<<b_)
ms_=ms_[canon]; ms_[~hasc]=255; print('成套八面的件 %.1f%%；五档仰角下看得到的比例'%(100*hasc.mean()),[round(float(np.mean([(ms_[:,j]>>i&1).mean() for i in range(8)])),2) for j in range(5)])
AX=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float)
def rotcube(c,ang):      # 把世界轴上的值换到转过 ang 的局部轴上
    out=c.copy(); ca,sa=np.cos(ang),np.sin(ang)
    for j,(x,y) in enumerate(((1,0),(-1,0),(0,1),(0,-1))):
        wx=ca*x-sa*y; wy=sa*x+ca*y; out[:,j]=wx*wx*np.where(wx>0,c[:,0],c[:,1])+wy*wy*np.where(wy>0,c[:,2],c[:,3])
    return out
AL=rotcube(AO,cur*np.pi/4); ao=np.stack([np.bincount(canon,weights=AL[:,j],minlength=N) for j in range(6)],1)/np.maximum(cntc,1)[:,None]; ao=ao[canon]
Pq=np.round((Pl[canon]+[30,30,0])/[60,60,70]*65535).astype(int); assert Pq.min()>=0 and Pq.max()<=65535
q4=Ro.from_matrix(Rl[canon]).as_quat(); im=np.abs(q4).argmax(1); q4*=np.sign(q4[np.arange(N),im])[:,None]; oth=np.array([[1,2,3],[0,2,3],[0,1,3],[0,1,2]])[im]; q3=np.round(np.take_along_axis(q4,oth,1)*np.sqrt(2)*32767).astype(int)
su,sx=np.unique(np.round(sc[canon],4),axis=0,return_inverse=True); sx=sx.reshape(-1); print('缩放表',len(su))
out=[]; 
def pl(a,w=2):           # 拆成高低字节两层
    a=np.asarray(a).astype(np.int64)&0xffff; out.append((a>>8).astype(np.uint8).tobytes()); out.append((a&255).astype(np.uint8).tobytes())
by=lambda a:out.append(np.asarray(a).astype(np.uint8).tobytes()); o=order
for j in range(3): pl(Pq[o,j])
by(im[o]); 
for j in range(3): pl(q3[o,j])
pl(sx[o]); by(sid[o]); by(mat[o]); by(li[o]); pl(grp[o]); by(kind[o]|((VIS[o]>0).astype(int)<<2)|0); by(cur[o]); pl(np.round(tau[o]*65535))
for j in range(6): by(np.round(ao[o,j]/255*63))
[by(ms_[o,j]) for j in range(5)]; by(GAO); inst=b''.join(out); out=[]
info=[]
for l in L:
    for V,Nn,T,_ in l:
        lo,hi=V.min(0).astype(float),V.max(0).astype(float); c,h=(lo+hi)/2,np.maximum((hi-lo)/2,1e-5); 
        # 顶点按首次使用的次序重排，索引差分更小
        u,f=np.unique(T.reshape(-1),return_index=True); r=u[np.argsort(f)]; inv=np.zeros(len(V),int); inv[r]=np.arange(len(r)); T2=inv[T.astype(int)]; V2=V[r]; N2=Nn[r].astype(float); N2/=np.linalg.norm(N2,axis=1,keepdims=True)+1e-12; vq=np.round((V2-c)/h*32767).astype(int); nx=np.abs(N2).sum(1,keepdims=True); oc=N2[:,:2]/nx; ng=N2[:,2]<0; oc[ng]=(1-np.abs(oc[ng][:,::-1]))*np.where(oc[ng]>=0,1,-1); oq=np.round(oc*127).astype(int)&255
        info.append([len(r),len(T2)]+[round(float(x),5) for x in (*c,*h)]); d=np.diff(np.concatenate([[0],T2.reshape(-1)]))
        for j in range(3): pl(np.diff(np.concatenate([[0],vq[:,j]])))
        by(oq[:,0]); by(oq[:,1]); pl(d)
geo=b''.join(out); 
co_=lambda x:zlib.compress(x,9)[2:-4]
hd=dict(n=N,k=K,cnt=np.bincount(mid,minlength=K).tolist(),mesh=[x for i in info for x in i],scale=np.round(su,4).reshape(-1).tolist(),sub=SUB,subcat=[int(cat[sid==i][0]) for i in range(len(SUB))],cats=cats,lv=lvs.tolist(),names=names)
hj=json.dumps(hd,ensure_ascii=False,separators=(',',':')).encode(); hj+=b' '*((-len(hj))%4)
raw=np.array([len(hj),len(inst),len(geo)],np.uint32).tobytes()+hj+inst+geo; z=co_(raw); open('data.z','wb').write(z); print('原始 %.2f MB → 压缩 %.2f MB（零件 %.2f，网格 %.2f）'%(len(raw)/1e6,len(z)/1e6,len(co_(inst))/1e6,len(co_(geo))/1e6))
# 留一份解码对照，给网页那头核对
np.savez('check.npz',pos=P[order],rot=Rm[order],sc=sc[order],tau=tau[order],sid=sid[order])
