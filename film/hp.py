import sys,numpy as np,subprocess
from PIL import Image
from scipy.ndimage import gaussian_filter as g
from unstripe import fix
R='/data/user/0/cc.codroid/files/home/workspace/limu/'; t=float(sys.argv[1]); f=int(t*24); s=f//48*48; n=4
d=subprocess.run(['ffmpeg','-v','error','-i',R+'out/seg/s%04d.mp4'%s,'-vf',f"select='between(n,{f-s},{f-s+n-1})'",'-fps_mode','passthrough','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
v=np.frombuffer(d,np.uint8).reshape(-1,1080,1920,3).astype(np.float32); w=np.stack([fix(x,(f+i)/24) for i,x in enumerate(v)]); a,b=v.mean(0),w.mean(0); print(t,'改动最大 %.2f 级，平均 %.4f 级'%(np.abs(b-a).max(),np.abs(b-a).mean()))
W=np.array([.299,.587,.114],np.float32); z=lambda x:Image.fromarray(np.clip(128+12*(g(x@W,1.2)-g(x@W,14)),0,255).astype(np.uint8)).crop((300,560,1500,1080)); o=Image.new('L',(1200,1166)); o.paste(z(a),(0,0)); o.paste(z(b),(0,526)); 
dd=np.clip(128+60*((b-a)@W),0,255).astype(np.uint8); o=o.crop((0,0,1200,1046)); o.save(R+'test/hp_%s.png'%sys.argv[1]); Image.fromarray(dd).resize((960,540)).save(R+'test/hpd_%s.png'%sys.argv[1])
