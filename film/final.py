# 正式渲染一段：final.py 起帧 止帧 输出。每个镜头按难度给采样数
from shots import *
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
Q_={'一块木头':(48,8,2,1),'斗栱一':(48,8,2,1),'斗栱二':(48,8,2,1),'斗栱三':(48,8,2,1),'破晓':(32,8,3,2),'绕行':(32,8,4,2),'层层':(32,8,3,2),'井道':(32,8,4,2),'铺瓦':(32,8,4,2),'封顶':(32,8,3,2),'塔刹':(36,4,3,2),'落成':(36,2,3,2),'九百七十年':(32,2,3,2),'它还站着':(40,2,3,2)}
J=Job(1920,1080,bounces=4)
for f in range(a,b):
    t=f/FPS; spp,sub,dn,ind=Q_[state(t)[0]]; pack(t,t+.36/FPS,J,spp,sub,dn,ind)
for i,F in enumerate(J.F): F[133]=a+i     # 噪声种子跟帧号走，分段渲染也连续
run(ROOT+'film/inst.bin',J,f'-c:v libx264 -preset faster -crf 9 -pix_fmt yuv420p -g 24 {out}',verbose=False)
