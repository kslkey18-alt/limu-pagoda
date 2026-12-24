# 预览：抽帧拼图。用法 sheet.py 起 止 步长 [宽] [spp]
from shots import *
import subprocess
a,b,s=map(float,sys.argv[1:4]); W=int(sys.argv[4]) if len(sys.argv)>4 else 480; spp=int(sys.argv[5]) if len(sys.argv)>5 else 12; col=int(sys.argv[6]) if len(sys.argv)>6 else 4; H=W*9//16; H-=H%2; ts=np.arange(a,b-1e-6,s); J=Job(W,H,bounces=3)
for t in ts: pack(t,t+.5/24,J,spp,1,3,1)
out=ROOT+'test/sheet.png'; J.write(TMP+'/js.bin'); rows=-(-len(ts)//col); dr=','.join(f"drawtext=fontfile=/system/fonts/Roboto-Regular.ttf:text='{t:.2f}':x=6:y=5:fontsize={max(12,W//26)}:fontcolor=white:borderw=1:enable='eq(n,{i})'" for i,t in enumerate(ts))
r=subprocess.run(['bash','-c',f"set -o pipefail; gpu-run {ROOT}rt/limu {ROOT}model/mesh.bin {ROOT}film/inst.bin {TMP}/js.bin - {ROOT}model/groups.bin | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -i - -vf \"{dr},tile={col}x{rows}\" -frames:v 1 {out}"],capture_output=True,text=True); print(r.stderr[-900:])
