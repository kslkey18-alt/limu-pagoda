# 量颗粒：旧（已渲好的分段）对新（fogtest 的两帧）。噪声 = 相邻两帧差里的高频部分 / √2
import numpy as np, subprocess, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as g
R='/data/user/0/cc.codroid/files/home/workspace/limu/'; tag=sys.argv[1]
B={71.79:{'左侧薄雾':(0,860,500,950),'右侧薄雾':(1350,960,1900,1070),'中远处林间':(0,760,700,850),'石台':(720,970,870,1010),'天空':(100,100,500,300)},69.70:{'云海左':(50,450,600,1000),'云海右':(1250,450,1850,780),'右下树周围':(1200,800,1500,980),'左下树周围':(460,930,560,1060),'天空':(100,100,700,250)}}
def old(f,n=2):
    s=f//48*48; d=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',R+'out/seg/s%04d.mp4'%s,'-vf',f"select='between(n,{f-s},{f-s+n-1})'",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; return np.frombuffer(d,np.uint8).reshape(-1,1080,1920,3)
Y=lambda x:(x.astype(np.float32)@np.array([.299,.587,.114],np.float32))
for t,bx in B.items():
    if len(sys.argv)>2 and '%.2f'%t not in sys.argv[2:]: continue
    f=int(round(t*24)); o=old(f); n=[np.asarray(Image.open(R+'test/ft_%s_%.2f_%d.png'%(tag,t,e)).convert('RGB')) for e in(0,1)]
    r=[]
    for a in(o,n): d=Y(a[1])-Y(a[0]); r.append(d-g(d,3))
    print(f'{t:.2f} 秒：','；'.join(f'{k} {r[0][y0:y1,x0:x1].std()/1.414:.2f}→{r[1][y0:y1,x0:x1].std()/1.414:.2f}' for k,(x0,y0,x1,y1) in bx.items()), '| 平均亮度差 %.2f'%(Y(n[0]).mean()-Y(o[0]).mean()))
    c=(0,840,640,1020) if t>71 else (1150,760,1550,985); w=c[2]-c[0]; h=c[3]-c[1]; k=2 if t>71 else 3; im=Image.new('RGB',(w*k,h*k*2+6))
    for i,a in enumerate((o[0],n[0])): im.paste(Image.fromarray(a).crop(c).resize((w*k,h*k),Image.LANCZOS),(0,i*(h*k+6)))
    im.save(R+'test/fc_%s_%.0f.png'%(tag,t))
