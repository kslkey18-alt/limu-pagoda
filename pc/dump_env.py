# 逐帧导出：机位、太阳、天光、雾、曝光、灯 → env_in.bin（给 envbake 算大气）与 shots.npz
import sys,os; sys.path.insert(0,'/data/user/0/cc.codroid/files/home/workspace/limu/film')
from shots import *
N_=2496; P_=np.zeros((N_,64),np.float32); X_=np.zeros((N_,32),np.float32); K=['exposure','contrast','sat','vig','bloom','fade']; PO=np.zeros((N_,len(K)),np.float32); SW=np.zeros((N_,2),np.float32); BL=np.zeros(N_,np.float32); SHI=np.zeros(N_,int); MISC=np.zeros((N_,8),np.float32); LA=[]
names=[s[2] for s in SH]; spots=np.zeros((N_,4),np.float32)
for f in range(N_):
    t=f/24.; n,S=state(t); SHI[f]=names.index(n); e={**ENV,**S['env']}
    P_[f]=params(S['pos'],S['tgt'],S['fov'],{**S['env'],'wind':S['env'].get('wind',0) or t},focus=S.get('focus'),ap=S.get('ap',0),t=t,roll=S.get('roll',0),up=S.get('up',(0,0,1))); X_[f]=globals()['extras'](S['env']) if 'extras' in globals() else 0
    q={**POST,**S.get('post',{})}; PO[f]=[q[k] for k in K]; SW[f]=S.get('sway',(0,0)); BL[f]=S.get('bell',.35); LA.append(S.get('lamps') or [])
    MISC[f]=[e['sunr'],e['sun'][0],e['sun'][1],e['moon'][0],e['moon'][1],e.get('snow',0),e.get('age',0),e.get('flash',0)]
ml=max(len(l) for l in LA); L_=np.zeros((N_,ml,8),np.float32)
for f,l in enumerate(LA):
    for i,x in enumerate(l): L_[f,i]=x
P_.tofile('env_p.bin'); X_.tofile('env_x.bin')
np.savez('shots.npz',P=P_,X=X_,post=PO,postk=K,sway=SW,bell=BL,shot=SHI,names=names,start=[int(round(s[0]*24)) for s in SH],end=[int(round(s[1]*24)) for s in SH],misc=MISC,lamps=L_)
print(names,[int(round(s[0]*24)) for s in SH]); print('灯最多',ml,'各镜头灯数',{names[i]:int((np.abs(L_[SHI==i]).sum((2))>0).sum(1).max()) for i in range(len(names))})
