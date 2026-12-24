# 逐帧数据 → anim.npz：环境量（已乘曝光）、机位、灯
import sys,numpy as np; sys.path.insert(0,'/data/user/0/cc.codroid/files/home/workspace/limu/film'); sys.path.insert(0,'.')
import shots as SHT, types
bpy=types.ModuleType('bpy'); bpy.types=types.SimpleNamespace(NodeSocket=object); sys.modules['bpy']=bpy
from sky import kidx
S=np.load('shots.npz'); O=np.fromfile('env_o.bin',np.float32).reshape(-1,32).astype(float); P=S['P'].astype(float); X=S['X'].astype(float); PO=S['post'].astype(float); MI=S['misc'].astype(float); N=len(P); t=np.arange(N)/24.; out_=O[:,0]>.5
E=O[:,26]*PO[:,0]*np.maximum(PO[:,5],0)**2.2*2.**np.interp(PO[:,1],[1.18,1.26],[-.15,-.30]); e=lambda a:a*E[:,None]; A={}
az,el=np.radians(MI[:,1]),MI[:,2]; maz,mel=np.radians(MI[:,3]),MI[:,4]
A['sky_sun']=np.stack([np.cos(az),np.sin(az),[kidx(v) for v in el]],1); A['sky_sunc']=np.where(out_[:,None],e(P[:,20:23]),0); A['sky_moon']=np.stack([np.cos(maz),np.sin(maz),[kidx(v) for v in mel]],1); A['sky_moonc']=e(X[:,2:3]*[.70,.84,1.10])*out_[:,None]
A['sky_base']=np.where(out_[:,None],0,e((P[:,24:27]+P[:,28:31])/2)); A['ldir']=O[:,1:4]; A['lcol']=np.where(out_[:,None],e(O[:,4:7]),0); A['cloudc']=e(O[:,7:10]); A['amb']=np.where(out_[:,None],e(O[:,10:13]),0); A['gndc']=np.where(out_[:,None],e(O[:,13:16]),e(P[:,32:35]))
A['cover']=P[:,27]; A['wind']=P[:,60]; A['disc']=np.where(out_&(O[:,25]>.5),P[:,23],0); A['discc']=np.cos(np.radians(MI[:,0])); A['stars']=P[:,35]*E; mv=np.stack([np.cos(np.radians(mel))*np.cos(maz),np.cos(np.radians(mel))*np.sin(maz),np.sin(np.radians(mel))],1); A['moond']=mv; A['moonb']=P[:,55]*E; A['mount']=P[:,43]
A['fogs']=np.maximum(P[:,39],1e-7); A['fogh']=P[:,40]; A['fogg']=P[:,41]; A['fogv']=np.full(N,.8); A['fogv'][1140:1260]=.12; A['age']=P[:,44]; A['snow']=P[:,45]; A['wet']=P[:,46]; A['lit']=P[:,48]; A['paper']=P[:,49]*E; A['lamp']=P[:,50]*E; A['px']=2*P[:,3]/1080.; A['time']=t; A['camz']=P[:,2]
# 主光
H=A['fogh']; att=np.exp(-A['fogs']*H*np.exp(-20/H)/np.maximum(O[:,3],.10)); D=e(O[:,4:7])*np.where(out_,att,1)[:,None]
# 灯：影棚两盏、檐灯五层、手提灯、炮火五处
L=S['lamps'].astype(float); st=np.zeros((N,2,3)); w=t<26.5; st[w]=np.stack([e(L[:,0,4:7]),e(L[:,1,4:7])],1)[w]
ev=np.zeros((N,5,3)); w=t>=88.75; 
for i in range(5): ev[w,i]=e(L[:,8*i,4:7])[w]
hl=np.zeros((N,3)); hl[w]=e(L[:,40,4:7])[w]
sh=np.zeros((N,5,3)); ss=np.zeros((N,5))
for i,(d,z,a) in enumerate(SHT.SHELL):
    x=t-SHT.WAR-d; k=(x>=0)&(x<.55); sh[k,i]=np.array([15000,6200,1900.])*np.exp(-x[k]*10)[:,None]; k=(x>=0)&(x<.17); ss[k,i]=3+30*x[k]
sh*=E[:,None,None]
np.savez('anim.npz',**{'E_'+k:np.asarray(v) for k,v in A.items()},pos=P[:,0:3],R=P[:,4:7],U=P[:,8:11],F=P[:,12:15],tanf=P[:,3],ap=P[:,7],fd=P[:,11],D=D,out=out_,sunr=MI[:,0],st=st,ev=ev,hl=hl,sh=sh,ss=ss,shp=[SHT.cyl(a,13.5 if z<30 else 11.2,z) for d,z,a in SHT.SHELL],stp=[L[0,0,:4],L[0,1,:4]],evp=np.array([L[2400,i,:3] for i in range(40)]),hlp=L[2400,40,:4],sway=S['sway'],bell=S['bell'],names=S['names'],start=S['start'],end=S['end'],HP=SHT.HP,WALK=SHT.WALK,E=E,post=PO,
 b_g=SHT.BG,b_o=SHT.BO,b_p=SHT.BP,b_s=SHT.BS,m_p=SHT.HP+SHT.MT,m_v=SHT.MV,m_s=SHT.MS,m_f=SHT.MF)
print('曝光乘积',{str(n):[round(float(E[a]),2),round(float(E[(a+b)//2]),2)] for n,a,b in zip(S['names'],S['start'],S['end'])}); print('主光',{str(n):D[(a+b)//2].round(2).tolist() for n,a,b in zip(S['names'],S['start'],S['end'])})
