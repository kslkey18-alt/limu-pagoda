from lib import *
import re,io,contextlib
R=np.concatenate([base_rec(),ground(),slab_recs()]); R.tofile(TMP+'/p.bin')
day=dict(sun=(-128,32),sunr=.55,sunc=(11,9.6,7.8),zen=(.22,.42,.85),hor=(.72,.82,.95),cloud=.45,fog=(.62,.72,.84),fogs=.0016)
def go(tag,b,**k):
    J=Job(1280,720,bounces=b); 
    for pos,tgt,fov in(((-62,-104,16),(0,0,33),40),((-20,-34,24.5),(-4,-8,22),38)): p=params(pos,tgt,fov,{**day,**k}); J.frame(p,p,100,100,spp=16)
    J.write(TMP+'/pj.bin'); r=subprocess.run(['bash','-c',f"gpu-run {ROOT}rt/limu {ROOT}model/mesh.bin {TMP}/p.bin {TMP}/pj.bin /dev/null {ROOT}model/groups.bin"],capture_output=True,text=True,env={**os.environ,'LIMU_TIME':'1'}); print(tag,re.findall(r'显卡 (\d+)',r.stderr),flush=True)
for b in(0,1,2,4): go('流水线 弹%d 有雾'%b,b)
