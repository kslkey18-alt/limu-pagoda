# 薄雾对比：fogtest.py 渲染器目录 时刻...；每个时刻渲连续两帧，正式采样数，存 test/ft_<目录>_<时刻>_<0|1>.png
import os,sys; os.environ['LIMU_RT']=sys.argv[1]
from shots import *
exec(open('final.py').read().split('J=Job')[0].split('from shots import *')[1].split('\n',2)[2]) if False else None
Q_={'封顶':(32,8,3,2),'塔刹':(36,4,3,2),'落成':(36,2,3,2)}
J=Job(1920,1080,bounces=4); T=[]
for t0 in map(float,sys.argv[2:]):
    for e in(0,1): f=int(round(t0*FPS))+e; t=f/FPS; spp,sub,dn,ind=Q_[state(t)[0]]; pack(t,t+.36/FPS,J,spp,sub,dn,ind); J.F[-1][133]=f; T.append((t0,e))
run(ROOT+'film/inst.bin',J,ROOT+'test/ftmp_'+sys.argv[1]+'_%02d.png',env={'LIMU_TIME':'1'})
for i,(t,e) in enumerate(T): os.replace(ROOT+'test/ftmp_%s_%02d.png'%(sys.argv[1],i+1),ROOT+'test/ft_%s_%.2f_%d.png'%(sys.argv[1],t,e))
