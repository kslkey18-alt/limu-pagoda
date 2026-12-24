# 封面正片：python3 final.py 16x9|4x3 [每像素光线数]
from comp import *
n=sys.argv[1]; spp=int(sys.argv[2]) if len(sys.argv)>2 else 256
e={**G(37,3.2,haze=.8,**K),'fogs':.00012,'adapt':.3,**LIT(6.5,30)}; po=dict(exposure=.47,sat=1.30,contrast=1.34,bloom=.34,grain=.006)
SM=(('栌斗',-.70,-.50,9.5,((1,.35,.4),(-.3,1,-.5))),('小斗',-.16,-.86,5.4,((1,.5,.3),(-.3,1,-.5))),('华栱',1.52,.72,9.5,((1,.45,.35),(-.4,1,-.35))),('横栱',1.60,-.42,9,((1,-.35,.5),(.3,1,-.4))))
if n=='16x9': v=vw(e,po,key(1.9e5,(1.,.65,.35),a=-160),off=25,tz=34.5); make('w.bin',{**vx,'C':tuple(np.array([0,0,43])+er*3.4),'r1':45},v,small=SM,hero=(-1.24,-.71,8.6,13,0,0)); shoot([v],'F16x9',W=1920,H=1080,spp=spp,dn=2,inst=C+'w.bin')
else:
    v=vw(e,po,key(1.9e5,(1.,.65,.35),a=-160),off=24.5,tz=35.5,fov=53); SM=tuple((a,x*.70 if x>1 else x*.62,y,d,r) for a,x,y,d,r in SM); make('q.bin',{**vx,'C':tuple(np.array([0,0,43])+er*3.4),'r1':44},v,hero=(-.84,-.68,8.4,13,0,0),small=SM); shoot([v],'F4x3',W=1600,H=1200,spp=spp,dn=2,inst=C+'q.bin')
