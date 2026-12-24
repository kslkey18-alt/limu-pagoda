import sys,json,numpy as np
D=np.load(sys.argv[2] if len(sys.argv)>2 else '/data/user/0/cc.codroid/files/home/workspace/limu/model/tower.npz'); Q=D['Q']; cats=json.load(open('/data/user/0/cc.codroid/files/home/workspace/limu/model/meta.json'))['cats']; c=Q[:,2].astype(int); C={k:i for i,k in enumerate(cats)}; lv=np.round(Q[:,3],1); U=np.fromfile(sys.argv[1],np.uint32).reshape(-1,2)
print('朝天的面露出来的像素（每像素约 2 厘米，20 个方向合计）'); tot=0
for k in ('望板','檐椽','飞椽','角梁','槫','梁','枋'):
    o={}
    for L in np.unique(lv[c==C[k]]): w=(c==C[k])&(lv==L); n=int(U[w,0].sum()); m=int((U[w,0]>3).sum()); 
    for L in np.unique(lv[c==C[k]]):
        w=(c==C[k])&(lv==L); n=int(U[w,0].sum()); o[float(L)]=(n,int((U[w,0]>3).sum())); tot+=n if k in('望板','檐椽','飞椽') else 0
    print(' ',k,'{层:(像素,件数)}',o)
print('望板+椽子合计',tot,' 瓦面总像素',int(U[np.isin(c,[C['板瓦'],C['筒瓦']]),0].sum()))
