from lib import *
import sys
R=np.concatenate([base_rec(),ground(),slab_recs()]); J=Job(1280,720)
day=dict(sun=(-128,32),sunr=.55,sunc=(11,9.6,7.8),zen=(.22,.42,.85),hor=(.72,.82,.95),cloud=.45,fog=(.62,.72,.84),fogs=.0016,fogh=30,fogn=.5,gnd=(.2,.19,.16))
for pos,tgt,fov in(((-62,-104,16),(0,0,33),40),((-20,-34,24.5),(-4,-8,22),38)): p=params(pos,tgt,fov,day); J.frame(p,p,100,100,spp=64,dn=4,post=dict(exposure=.42))
run(R,J,ROOT+'test/s%d.png',env={'LIMU_TIME':'1'})
