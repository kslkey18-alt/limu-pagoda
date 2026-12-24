# 屋面修正（只挪高度，不增减零件、不改顺序）：第五层内架椽子落到槫上；望板按弦高让到瓦底以下
# 原始数据留在 tower0.npz / film/inst0.bin，重复运行结果不变
import os,sys,json,pickle,shutil,numpy as np
R='/data/user/0/cc.codroid/files/home/workspace/limu/'; sys.path.insert(0,R+'model'); import tower
from tower import *
for a,b in(('model/tower.npz','model/tower0.npz'),('film/inst.bin','film/inst0.bin')):
    if not os.path.exists(R+b): shutil.copy(R+a,R+b)
D=np.load(R+'model/tower0.npz'); M=D['M'].copy(); M0=D['M']; Q=D['Q']; cats=json.load(open(R+'model/meta.json'))['cats']; c=Q[:,2].astype(int); C={k:i for i,k in enumerate(cats)}; lv=np.round(Q[:,3],1); side=Q[:,6].astype(int); eaves=pickle.load(open(R+'model/mesh.pkl','rb'))['eaves']
NS=[side_(k) for k in range(8)]; n=np.array([NS[k%8][0] for k in side]); t=np.array([NS[k%8][1] for k in side])
for E,L in eaves:
    if E.at<3:      # 攒尖顶：分架的椽子
        w=np.flatnonzero((c==C['檐椽'])&(abs(lv-L)<.01)); m=M[w].astype(float); ao=((m[:,:,3]+m[:,:,0])*n[w]).sum(1); j=w[ao<E.ap-.1]; M[j,2,3]-=.045; print('层',L,'降低椽子',len(j),'根，4.5 厘米')
    w=np.flatnonzero((c==C['望板'])&(abs(lv-L)<.01)); m=M[w].astype(float); ex=np.full(len(w),-9.)
    for u in np.linspace(-.5,.5,17):
        for v in(-.5,-.25,0,.25,.5):
            p=m[:,:,3]+m[:,:,0]*u+m[:,:,1]*v+m[:,:,2]*.5; a=(p*n[w]).sum(1); x=(p*t[w]).sum(1); zz=np.minimum.reduce([E.zr(x+h,a) for h in(-.10,-.05,0,.05,.10)]); ex=np.maximum(ex,p[:,2]-(zz-.005-.010))      # 瓦谷最低处上表面再往下 1 厘米；瓦横向是平的，翼角处取左右 10 厘米内最低的那处
    d=np.maximum(0,ex); M[w,2,3]-=d.astype(np.float32); print('层',L,'望板让低',int((d>0).sum()),'/',len(w),'块，最多 %.1f 厘米'%(d.max()*100))
# 每垄最上一片板瓦：离戗脊还差一截的，加长伸到脊下（工匠裁瓦补缝）
for E,L in eaves:
    w=np.flatnonzero((c==C['板瓦'])&(abs(lv-L)<.01)); m=M[w].astype(float); nn,tt=n[w],t[w]; x=(m[:,:,3]*tt).sum(1); a0=(m[:,:,3]*nn).sum(1); end=m[:,:,3]+m[:,:,0]*.40; a1=(end*nn).sum(1); row=np.round(x/.31).astype(int); key=side[w]*1000+row; o=np.lexsort((a1,key)); f=np.r_[True,np.diff(key[o])!=0]; top=o[f]
    need=(np.abs(row[top]*.31)-.135)/T8+.27; gap=a1[top]-need; j=(gap>.01)&(need>E.at-.1); k=top[j]; ext=np.minimum(gap[j]/np.maximum(a0[k]-a1[k],.05),1.1); M[w[k],:,0]*=(1+ext)[:,None].astype(np.float32); print('层',L,'垄',len(top),'加长',len(k),'片，最多 %.0f 厘米'%(ext.max()*40 if len(ext) else 0))
# 脊座往下加厚，封住脊底和瓦垄之间的空当（真做法用“当沟”瓦）；脊顶高度不变
nm=json.load(open(R+'model/meta.json'))['names']; w=np.flatnonzero(Q[:,0].astype(int)==nm.index('脊段')); m=M[w].astype(float); hip=np.abs(m[:,2,0])>.02*np.linalg.norm(m[:,:,0],axis=1); H=.24; g=np.where(hip,.085,.06); z=m[:,:,2]; l=np.linalg.norm(z,axis=1); M[w,:,3]-=(z/l[:,None]*g[:,None]).astype(np.float32); M[w,:,2]*=(1+g/(l*H*1.13))[:,None].astype(np.float32); print('脊座加厚：戗脊',int(hip.sum()),'段，围脊',int((~hip).sum()),'段')
np.savez(R+'model/tower.npz',**{k:(M if k=='M' else D[k]) for k in D.files}); ch=np.flatnonzero((M!=M0).any((1,2))); print('改动零件',len(ch))
I0=np.fromfile(R+'film/inst0.bin',np.float32); I=np.fromfile(R+'film/inst.bin',np.float32); REC=40; I0=I0.reshape(-1,REC); I=I.reshape(-1,REC); assert I0.shape==I.shape and np.array_equal(I0[:len(M),:12].reshape(-1,3,4),M0); J=I0.copy(); J[:len(M),:12]=M.reshape(-1,12); q=(M!=M0).any((1,2)); J[:len(M)][q,16:19]=np.linalg.norm(M[q][:,:,:3],axis=1); J.tofile(R+'film/inst.bin'); print('影片数据只改了第',sorted(set(np.flatnonzero((J!=I0).any(0)).tolist())),'列')
