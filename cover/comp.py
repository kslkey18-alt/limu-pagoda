from stage import *
AZ=-100; er,ec,ez=AX(AZ); L=lambda x: np.abs(lvl-x)<.01; DIAG=np.linalg.norm(BB[:,1]-BB[:,0],axis=1)[Q[:,0].astype(int)]
def basis(pos,tgt): F=unit(np.asarray(tgt,float)-np.asarray(pos,float)); R=unit(np.cross(F,[0,0,1.])); return np.stack([R,np.cross(R,F),F],1)
S3=shot3=SC and state(24.6)[1]                          # 片中第三个斗栱特写的机位
def asfilm(v,roll=0,yaw=0,pitch=0):
    a=np.radians(roll); Z=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); y=np.radians(yaw); Y=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]); x=np.radians(pitch); X=np.array([[1,0,0],[0,np.cos(x),-np.sin(x)],[0,np.sin(x),np.cos(x)]]); return basis(v['pos'],v['tgt'])@Z@X@Y@basis(S3['pos'],S3['tgt']).T
def make(name,vx,v,seed=3,spire=9.0,hero=(-1.24,-.68,8.6,13,0,0),hs=1.,npick=1000,ntile=9000,small=(('筒瓦',-.52,-.70,4.6,((1,-.5,.5),(0,1,.3))),('小斗',-.16,-.88,5.4,((1,.5,.3),(-.3,1,-.5))),('栌斗',-.70,-.50,9.5,((1,.35,.4),(-.3,1,-.5))),('华栱',1.52,.72,9.5,((1,.45,.35),(-.4,1,-.35))),('横栱',1.60,-.40,9,((1,-.35,.5),(.3,1,-.4))),('下昂',1.02,.93,13,((1,.30,.6),(-.3,1,-.3))))):
    g=np.random.default_rng(seed); land=lvl<5.1
    fr=np.flatnonzero(L(5.2)&c_('梁','槫','立柱','角梁')); rf=np.flatnonzero(L(5.2)&c_('檐椽')); tl=np.flatnonzero(L(5.2)&c_('板瓦','筒瓦','屋脊','望板','飞椽'))
    tl=g.choice(tl,ntile,replace=False); F=[lift(fr,3.4,.0,g,0,0),lift(rf,3.4,.10,g,.5,.02)]
    big=np.flatnonzero((lvl>=2.4)&(lvl<5.1)&c_('栌斗','华栱','横栱','下昂','耍头','梁','枋','立柱','阑额','小斗','勾栏')&(DIAG<6)); pick=g.choice(big,npick); S=np.where(np.isin(cat[pick],[CI['小斗'],CI['栌斗']]),1.7,1.)*np.exp(g.normal(.45,.32,npick))
    F+=[vortex(tl,AZ,g,**vx),vortex(pick,AZ,g,**{**vx,'sig':(vx['sig'][0]*1.2,vx['sig'][1]*1.25)},scale=S,dev=.35)]
    if hero: F.append(near(HERO,v,hero[0],hero[1],hero[2],asfilm(v,*hero[3:]),g,hs,pivot=HP+np.array([0,-.35,1.0])))
    for n,x,y,d,rt in small: F.append(near1(n,v,x,y,d,rt[0],g,rt[1],rt[2] if len(rt)>2 else 1.))
    return build(land,F,C+name,spire=spire,slab=lambda lv,k: lv<5.1,cam=v['pos'])
def near1(n,v,x,y,d,ax,g,up=(0,1,.2),scale=1.):
    c,R,U,F=camframe(v); i=one(n,L(1)|L(2)); h=np.tan(np.radians(v['fov'])/2)*d; W3=np.stack([R,U,F],1); t_=unit(W3@np.asarray(ax,float)); u=W3@np.asarray(up,float); u=unit(u-t_*(u@t_)); la=LONG[Q[i[0],0].astype(int)]; A=np.zeros((1,3,3)); A[0,:,la]=t_; b=(la+1)%3; e_=(la+2)%3
    if e_==2: A[0,:,2]=u; A[0,:,b]=np.cross(u,t_)
    else: A[0,:,b]=u; A[0,:,e_]=np.cross(t_,u)
    sc=np.linalg.norm(M[i][:,:,:3],axis=1)*scale; return fly(i,(c+F*d+R*x*h+U*y*h)[None],A*sc[:,None,:],sc,g)
vx=dict(C=(0,0,43),beta=17,tau=50,r0=12,r1=47,turns=1.45,arms=1,psi=-1.35,sig=(.5,2.3),pw=1.)
key=lambda I,c=(1.,.68,.38),a=-150,r=160,z=58,R=14.: [lamp(cyl(a,r,z),R,tuple(np.array(c)*I))]
def vw(e,po,lamps=None,**k): return view(50,AZ,k.get('r',82),6,k.get('tz',34.5),k.get('fov',49),k.get('off',21),e,{**dict(contrast=1.28,sat=1.25),**po},ap=.022,focus=80,lamps=lamps)
K=dict(cloud=.22,**MIST); LIT=lambda p,l:dict(lit=8.,paper=p,lamp=l)
