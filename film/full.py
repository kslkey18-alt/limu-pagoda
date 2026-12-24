# 正式分辨率抽帧：full.py spp sub dn ind 时刻...
from shots import *
spp,sub,dn,ind=map(int,sys.argv[1:5]); ts=[float(x) for x in sys.argv[5:]]; J=Job(1920,1080,bounces=4)
for t in ts: pack(t,t+float(os.environ.get("SHUT",".36"))/24,J,spp,sub,dn,ind)
run(ROOT+'film/inst.bin',J,ROOT+'test/f_%02d.png',env={'LIMU_TIME':'1'})
for i,t in enumerate(ts): os.replace(ROOT+'test/f_%02d.png'%(i+1),ROOT+'test/f_%.2f.png'%t)
