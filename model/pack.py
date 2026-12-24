# 打包网格；同时给反弹光线准备简化替身：替身都缩在真零件里面，屋面用整片薄壳代替几万片瓦
import pickle, struct, numpy as np, json, extras, tower
from kit import Soup, cbox, lathe
from tower import side_, UP, T8, TILE, PLANK, CI
d=pickle.load(open('mesh.pkl','rb')); mesh=list(d['mesh']); names=list(d['names']); eaves=d['eaves']
for n,f in extras.ALL: r=f(); mesh.append(r.mesh() if isinstance(r,Soup) else r); names.append(n)
n0=len(mesh); proxy=[-1]*n0; new=[]
def addm(m,nm): mesh.append(m.mesh() if isinstance(m,Soup) else m); names.append(nm); return len(mesh)-1
def box(lo,hi):
    s=Soup(); s.add(cbox(*(hi-lo),0),t=(lo+hi)/2); return s
SKIP='格子门 直棂窗 大门 筒瓦 瓦当 板瓦 重唇板瓦 板 链环 勾片 瘿项 铃 铃舌 套兽 蹲兽 莲瓣 燕身 燕翼 松 雪片 灯笼盖'.split(); SAME='地面 纸 人 头 斗笠 灯笼 相轮 圆光 仰月 宝盖 宝珠 刹杆 覆钵 砖座 象眼 墙块'.split()
for i in range(n0):
    nm=names[i]; V=mesh[i][0]; lo,hi=V.min(0).astype(float),V.max(0).astype(float); c,h=(lo+hi)/2,(hi-lo)/2
    if any(nm.startswith(s) for s in SKIP) and nm not in('板',): continue
    if any(nm.startswith(s) for s in SAME): proxy[i]=i; continue
    if nm=='板': continue
    if nm.startswith('柱') or nm=='雷公柱': r=h[0]*.9; proxy[i]=addm(lathe([(r,lo[2]),(r,hi[2])],8),nm+'替'); continue
    if nm.startswith('圆木'): proxy[i]=addm(lathe([(.93,0),(.93,1)],6,axis='x'),nm+'替'); continue
    k=np.array([.97,.97,.97])
    if '斗' in nm: k=np.array([.84,.84,.96])
    elif nm.startswith('gong'): k=np.array([.93,.97,.93])
    elif nm.startswith('昂'): k=np.array([.90,.97,.9])
    proxy[i]=addm(box(c-h*k,c+h*k),nm+'替')
# 屋面薄壳：下皮木、上皮瓦
slabs=[]
for j,(E,lv) in enumerate(eaves):
    for up in(0,1):
        s=Soup(); nu,nv=14,8 if lv<5 else 16; A=np.linspace(0,1,nv+1); U=np.linspace(-1,1,nu+1)
        def P(u,q):
            a=E.at+(float(E.edge(u))-E.at-.03)*q; x=u*a*T8*.985; ar=float(E.edge(u))-E.back
            z=float(E.zr(np.float64(x),np.float64(a)))+.03 if up else (float(E.zl(np.float64(x),np.float64(a)))+.012 if a<=ar else float(E.zh(np.float64(x),np.float64(a)))+.122)
            return side_(0)[0]*a+side_(0)[1]*x+UP*z
        G=[[P(u,q) for q in A] for u in U]
        for a in range(nu):
            for b in range(nv): s.quad(G[a][b],G[a+1][b],G[a+1][b+1],G[a][b+1])
        slabs.append((addm(s,f'薄壳{j}{up}'),TILE if up else PLANK,lv,up))
with open('mesh.bin','wb') as f:
    f.write(struct.pack('<I',len(mesh))); vo=to=0
    for V,N,T in mesh: f.write(struct.pack('<4I',vo,len(V),to,len(T))); vo+=len(V); to+=len(T)
    f.write(struct.pack('<2I',vo,to))
    for V,N,T in mesh:
        bad=~np.isfinite(N).all(1)|(np.linalg.norm(np.nan_to_num(N),axis=1)<1e-6); N=np.where(bad[:,None],np.array([0,0,1.]),N); nx=np.abs(N).sum(1,keepdims=True); o=N[:,:2]/nx; neg=N[:,2]<0; o2=o.copy(); o2[neg]=(1-np.abs(o[neg][:,::-1]))*np.where(o[neg]>=0,1,-1); e=np.clip(np.round(o2*32767),-32767,32767).astype(np.int16)
        a=np.zeros(len(V),dtype=[('p','<f4',3),('n','<i2',2)]); a['p']=V; a['n']=e; f.write(a.tobytes())
    for V,N,T in mesh: f.write(T.astype('<u4').tobytes())
open('groups.bin','wb').write(struct.pack('<4I',0,0,0,0))
json.dump(dict(names=names,proxy=proxy+[-1]*(len(mesh)-n0),slabs=slabs),open('names.json','w'),ensure_ascii=False)
D=np.load('tower.npz'); q=D['Q'][:,0].astype(int); print('%d 种网格（含替身）；反弹光线只看 %d 个替身，而不是 %d 个零件'%(len(mesh),(np.array(proxy)[q]>=0).sum()+len(slabs)*8,len(q)))
