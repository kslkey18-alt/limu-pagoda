# 把就位后的零件按 层×部位×面 分组；八面几何全等的共用一份网格
import numpy as np, json, struct
D=np.load('tower.npz'); M=D['M'].astype(float); Q=D['Q']; meta=json.load(open('meta.json')); C=meta['cats']; cat=Q[:,2].astype(int); side=Q[:,6].astype(int)
G={}; 
for i,s in enumerate(['立柱 柱础 阑额 梁 斜撑 门窗 墙 楼板 勾栏','栌斗 华栱 横栱 小斗 下昂 耍头 枋 槫','檐椽 飞椽 望板 角梁','板瓦 筒瓦 屋脊','塔刹 铁链','台基']):
    for n in s.split(): G[C.index(n)]=i
g=np.array([G.get(c,-1) for c in cat]); key=np.round(Q[:,3]*10).astype(int)*10+g; ids=[]; uniq=[]; gi=[]; ug=[]
for k in np.unique(key[g>=0]):
    base=[]
    for s in range(9):
        w=np.flatnonzero((key==k)&(g>=0)&(side==s))
        if not len(w): continue
        a=-(s%8)*np.pi/4; R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]]); L=np.einsum('ij,njk->nik',R,M[w]); u=-1
        for (uu,wb,Lb) in base:
            if len(wb)==len(w) and (Q[wb,0]==Q[w,0]).all() and np.abs(L-Lb).max()<2e-4: u=uu; break
        if u<0: u=len(uniq); uniq.append((s%8,w)); ug.append(k%10); base.append((u,w,L))
        gi.append((u,s%8,w))
seed=np.random.default_rng(7).integers(1,1<<20,len(M)); tri=np.array(meta['tri'])
for u,s,w in gi: b=uniq[u][1]; seed[w]=(seed[b]+7919*s) if s!=uniq[u][0] else seed[w]
# 基准面自身也要带上它的面号，保证合并前后种子一致
sb=seed.copy()
for ui,(s,w) in enumerate(uniq): sb[w]=np.random.default_rng(ui+99).integers(1,1<<20,len(w))
for u,s,w in gi: seed[w]=sb[uniq[u][1]]+7919*s
off=0; H=[]; mem=[]
for (s,w),gg in zip(uniq,ug): H.append((off,len(w),s,gg)); mem.append(w); off+=len(w)
for u,s,w in gi: H.append((u,s,off,len(w))); mem.append(w); off+=len(w)
with open('groups.bin','wb') as f: f.write(struct.pack('<4I',len(uniq),len(gi),off,0)); f.write(np.array(H,np.uint32).tobytes()); f.write(np.concatenate(mem).astype(np.uint32).tobytes())
sp=np.zeros(len(M),np.uint32)
for ui,(s,w) in enumerate(uniq): sp[w]=sb[w]
np.savez('seeds.npz',seed=seed,base=sp); n=sum(tri[Q[w,0].astype(int)].sum() for s,w in uniq); print('独立组 %d，组实例 %d，合并后三角形 %.2f M（展开 %.2f M）'%(len(uniq),len(gi),n/1e6,tri[Q[:,0].astype(int)].sum()/1e6))
