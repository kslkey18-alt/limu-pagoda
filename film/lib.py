# 片子的公共部分：读塔、写实例、写任务、预览
import numpy as np, json, subprocess, os, sys, struct
ROOT='/data/user/0/cc.codroid/files/home/workspace/limu/'; TMP=os.environ.get('TMPDIR',ROOT+'test')
D=np.load(ROOT+'model/tower.npz'); M=D['M']; Q=D['Q']; meta=json.load(open(ROOT+'model/meta.json')); _nm=json.load(open(ROOT+'model/names.json')); NAMES=_nm['names']; PROXY=np.array(_nm['proxy']); SLABS=_nm['slabs']; code=lambda m:np.asarray(m)+4096*(PROXY[np.asarray(m)]+1); CATS=meta['cats']; CI={n:i for i,n in enumerate(CATS)}; MI={n:i for i,n in enumerate(NAMES)}
N=len(M); cat=Q[:,2].astype(int); lvl=Q[:,3]; seq=Q[:,4]; T8=np.tan(np.pi/8)
REC=40
CATS=CATS
def unit(v): v=np.asarray(v,float); return v/np.linalg.norm(v,axis=-1,keepdims=True)
def base_rec():
    r=np.zeros((N,REC),np.float32); r[:,:12]=M.reshape(N,12); r[:,12]=code(Q[:,0].astype(int))
    lit=np.clip(np.floor(lvl),0,250); r[:,13]=Q[:,1]+256*lit; r[:,14]=np.random.default_rng(7).integers(1,1<<20,N); r[:,16:19]=np.linalg.norm(M[:,:,:3],axis=1)
    r[:,19]=-1e9; r[:,20]=-1e9; r[:,21]=-1e9; r[:,28]=1; r[:,37]=1e9
    b=cat==CI['风铃']; r[b,15]=1; X=M[b][:,:,0]; r[b,28:31]=X; r[b,29:30]=X[:,1:2]; r[b,26]=0; r[b,27]=np.random.default_rng(3).random(b.sum())*6.28; r[b,39]=np.random.default_rng(4).random(b.sum()); return r
def extra(mesh,T,X=(1,0,0),Z=(0,0,1),mat=0,sc=(1,1,1),lv=0,seed=5,mode=9,tShow=-1e9,tHide=1e9):
    """一次加一批固定物件"""
    T=np.atleast_2d(np.asarray(T,float)); n=len(T); X=unit(np.broadcast_to(np.asarray(X,float),(n,3))); Z=np.broadcast_to(np.asarray(Z,float),(n,3)); Y=unit(np.cross(Z,X)); Z=np.cross(X,Y); sc=np.broadcast_to(np.asarray(sc,float),(n,3))
    r=np.zeros((n,REC),np.float32); m=np.stack([X*sc[:,:1],Y*sc[:,1:2],Z*sc[:,2:3],T],2); r[:,:12]=m.reshape(n,12); r[:,12]=code(MI[mesh]); r[:,13]=mat+256*lv; r[:,14]=seed+np.arange(n)*17; r[:,15]=mode; r[:,16:19]=sc; r[:,19:22]=-1e9; r[:,19]=tShow; r[:,28]=1; r[:,37]=tHide; return r
def slab_recs():
    """屋面替身薄壳：每层八面"""
    o=[]
    for m,mat,lv,up in SLABS:
        for k in range(8):
            a=k*np.pi/4; r=np.zeros(REC,np.float32); r[:12]=[np.cos(a),-np.sin(a),0,0,np.sin(a),np.cos(a),0,0,0,0,1,0]; r[12]=4095+4096*(m+1); r[13]=mat; r[14]=k+1; r[15]=9; r[16:19]=1; r[19:22]=-1e9; r[28]=1; r[37]=1e9; o.append(r)
    return np.array(o)
def ground(): return extra('地面',(0,0,0),mat=0)
# ---- 环境与镜头 ----
ENV=dict(sun=(45,30),sunr=0.6,sunc=(1,1,1),disc=1.0,zen=(.2,.35,.7),cloud=.3,hor=(.6,.7,.8),cb=1.0,gnd=(.15,.14,.12),stars=0.0,fog=(.5,.55,.6),fogs=0.0,fogh=25.,fogg=.6,fogn=.5,mount=1.0,age=0.,snow=0.,wet=0.,dust=0.,lit=0.,paper=0.,lamp=0.,moon=(0,-30),moonb=0.,wind=0.,clamp=30.,spot=(0,0,0,0),atm=0.,haze=1.5,moonI=0.,adapt=0.,sea=(0,1,0,.02),seaw=(0,0,.6,0))
POST=dict(exposure=1.0,contrast=1.18,sat=1.18,vig=.25,lift=(0,0,0),gain=(1,1,1),bloom=.35,grain=.018,fade=1.0,radius=1.0)
def dirv(az,el): a,e=np.radians(az),np.radians(el); return np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])
def params(pos,tgt,fov,env,focus=None,ap=0.0,t=0.0,roll=0.0,up=(0,0,1)):
    e={**ENV,**env}; pos=np.asarray(pos,float); tgt=np.asarray(tgt,float); F=unit(tgt-pos); R=unit(np.cross(F,np.asarray(up,float))); U=np.cross(R,F)
    if roll: c,s=np.cos(np.radians(roll)),np.sin(np.radians(roll)); R,U=R*c+U*s,U*c-R*s
    fd=focus if focus else np.linalg.norm(tgt-pos); p=np.zeros((16,4),np.float32)
    p[0]=[*pos,np.tan(np.radians(fov)/2)]; p[1]=[*R,ap]; p[2]=[*U,fd]; p[3]=[*F,t]; p[4]=[*dirv(*e['sun']),np.cos(np.radians(e['sunr']))]; p[5]=[*e['sunc'],e['disc']]; p[6]=[*e['zen'],e['cloud']]; p[7]=[*e['hor'],e['cb']]; p[8]=[*e['gnd'],e['stars']]; p[9]=[*e['fog'],e['fogs']]
    p[10]=[e['fogh'],e['fogg'],e['fogn'],e['mount']]; p[11]=[e['age'],e['snow'],e['wet'],e['dust']]; p[12]=[e['lit'],e['paper'],e['lamp'],0]; p[13]=[*dirv(*e['moon']),e['moonb']]; p[14]=e['spot']; p[15]=[e['wind'],e['clamp'],0,0]; return p.ravel()
def extras(env):
    e={**ENV,**env}; x=np.zeros(32,np.float32); x[:4]=[e['atm'],e['haze'],e['moonI'],e['adapt']]; x[4:8]=e['sea']; x[8:12]=e['seaw']; return x
class Job:
    def __init__(s,W=1920,H=1080,bounces=4): s.W,s.H,s.b=W,H,bounces; s.F=[]; s.L=[]; s.dyn=[]; s.nd=0
    def frame(s,A,B,tA,tB,spp=64,sub=1,lamps=None,dyn=None,sway=(0,0),bell=0.0,dn=0,post={},seed=None,ind=1,ex=None):
        q={**POST,**post}; f=np.zeros(192,np.float32); f[:64]=A; f[64:128]=B; f[128:140]=[tA,tB,spp,sub,0 if lamps is None else len(lamps),len(s.F) if seed is None else seed,s.nd,0 if dyn is None else len(dyn),*sway,bell,dn]
        f[140:144]=[q['exposure'],q['contrast'],q['sat'],q['vig']]; f[144:148]=[*q['lift'],0]; f[148:152]=[*q['gain'],0]; f[152:156]=[q['bloom'],q['grain'],q['fade'],q['radius']]; f[156]=ind; f[160:192]=0 if ex is None else ex; s.F.append(f); s.L.append(lamps); 
        if dyn is not None and len(dyn): s.dyn.append(np.asarray(dyn,np.float32)); s.nd+=len(dyn)
    def write(s,path):
        nl=max([0]+[len(l) for l in s.L if l is not None]); md=max([0]+[int(f[135]) for f in s.F]); h=np.zeros(16,np.uint32); h[:6]=[s.W,s.H,len(s.F),md,nl,s.b]
        with open(path,'wb') as f:
            f.write(h.tobytes()); f.write(np.stack(s.F).tobytes())
            for l in s.L: a=np.zeros((nl,8),np.float32); 
            if nl: 
                A=np.zeros((len(s.F),nl,8),np.float32)
                for i,l in enumerate(s.L):
                    if l is not None: A[i,:len(l)]=l
                f.write(A.tobytes())
            for d in s.dyn: f.write(d.tobytes())
def lamp(pos,r,col): return [*pos,r,*col,0]
def run(inst,job,out,verbose=True,env={}):
    """渲染成 PNG（多帧时按编号）或直接喂给 ffmpeg"""
    ip=inst if isinstance(inst,str) else TMP+'/inst_%d.bin'%os.getpid(); jp=TMP+'/job_%d.bin'%os.getpid()
    if not isinstance(inst,str): np.asarray(inst,np.float32).tofile(ip)
    job.write(jp); cmd=f"gpu-run {ROOT}{os.environ.get('LIMU_RT','rt')}/limu {ROOT}model/mesh.bin {ip} {jp} - {ROOT}model/groups.bin | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {job.W}x{job.H} -r 24 -i - {out}"
    r=subprocess.run(['bash','-c','set -o pipefail; '+cmd],capture_output=True,text=True,env={**os.environ,**env}); os.path.exists(jp) and os.remove(jp)
    if not isinstance(inst,str): os.remove(ip)
    if verbose or r.returncode: print(r.stderr.strip()[-1500:])
    if r.returncode: sys.exit(r.returncode)
