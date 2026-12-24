# 单帧样张：stills.py 宽 spp dn 时刻... -> test/st_<时刻>.jpg
from shots import *
W=int(sys.argv[1]); spp=int(sys.argv[2]); dn=int(sys.argv[3]); ts=[float(x) for x in sys.argv[4:]]; H=W*9//16; H-=H%2; J=Job(W,H,bounces=4)
for t in ts: pack(t,t+.5/24,J,spp,1,dn,1)
run(ROOT+'film/inst.bin',J,ROOT+'test/st_%02d.png',verbose=True)
for i,t in enumerate(ts): os.replace(ROOT+'test/st_%02d.png'%(i+1),ROOT+'test/st_%.2f.png'%t)
