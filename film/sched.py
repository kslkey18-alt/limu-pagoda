# 时间表：全片唯一的一次“建造”。96 拍/分，一拍 0.625 秒，一小节 2.5 秒；落位时刻同时交给音频
from lib import *
BEAT=.625; BAR=2.5
rng=np.random.default_rng(2026)
P=M[:,:,3].astype(float); phi=np.arctan2(P[:,1],P[:,0]); rad=np.hypot(P[:,0],P[:,1]); grp=Q[:,7].astype(int); mat=Q[:,1].astype(int)
c_=lambda *n: np.isin(cat,[CI[x] for x in n]); L_=lambda v: np.abs(lvl-v)<.01
HP=np.array([-11.85*T8/3,-11.85,Z1:=13.42])            # 主角斗栱的位置：一层外檐南面
land=np.full(N,1e9); dep=np.full(N,1e9); mode=np.zeros(N); app=np.zeros((N,3)); hop=np.zeros(N); fly=rng.uniform(2.1,3.0,N)
def sweep(w,ph0,dirn=1): return ((dirn*(phi[w]-ph0))/(2*np.pi))%1.0      # 绕塔一圈 0..1
def both(w,ph0): return np.abs((phi[w]-ph0+np.pi)%(2*np.pi)-np.pi)/np.pi   # 从某面向两侧展开 0..1
S0=-np.pi/2
# ---- 开场就在的：台基、南面柱与阑额 ----
land[c_('台基')]=-1e9
hs=(np.abs(P[:,1]+11.85)<.35)&(np.abs(P[:,0])<5.3)
stage=hs&L_(1)&(c_('立柱','柱础')|(c_('阑额')))&(P[:,2]<13.42); land[stage]=-1e9
hero=(grp>0)&(grp==grp[np.flatnonzero(c_('栌斗')&(np.linalg.norm(P-HP,axis=1)<.02))[0]])
# ---- 特写：主角斗栱逐件落位 ----
hi=np.flatnonzero(hero); off=P[hi]-HP; f=off/.017; ev_label=[]
def pick(name,x=None,y=None,z=None):
    m=np.array([CATS[cat[i]]==name for i in hi])
    for v,a in((x,-f[:,1]),(y,f[:,0]),(z,f[:,2])):
        if v is not None: m&=np.abs(a-v)<4.5
    return hi[m]
used=set()
def at(t,ids,up=(0,0,1.),d=2.0,dur=.95,spin=0.0,lab=None):
    for i in np.atleast_1d(ids):
        assert i not in used,(t,i); used.add(i); land[i]=t; dep[i]=t-dur; mode[i]=5; app[i]=np.asarray(up)*d; hop[i]=spin
    if lab: ev_label.append((t,lab,np.mean(P[np.atleast_1d(ids)],0)))
at(2.5,pick('栌斗'),d=2.6,dur=.62,lab='栌斗'); mode[pick('栌斗')]=6
b=lambda bar,beat: bar*BAR+(beat-1)*BEAT         # 第 bar 小节（从 0 数）第 beat 拍
at(b(3,1),pick('横栱',0,0,12),lab='泥道栱'); at(b(3,3),pick('华栱',0,0,12),lab='华栱')
for k,(x,y,z) in enumerate(((30,0,27),(-30,0,27),(0,-25,27),(0,25,27))): at(b(4,1)+k*BEAT/2,pick('小斗',x,y,z),dur=.7,spin=.5,lab='交互斗' if k==0 else ('散斗' if k==2 else None))
at(b(4,3)+BEAT,pick('横栱',0,0,33),lab='慢栱'); at(b(5,1),pick('华栱',0,0,33))
for k,(x,y,z) in enumerate(((60,0,48),(0,-40,48),(0,40,48),(-60,0,48))): at(b(5,2)+k*BEAT/4,pick('小斗',x,y,z),dur=.6,spin=.5)
at(b(5,4),pick('横栱',60,0,54),lab='瓜子栱')
e1=np.array([0,-np.cos(np.arctan(.4)),-np.sin(np.arctan(.4))])
at(b(6,1),pick('下昂')[np.argsort(P[pick('下昂')][:,2])[0]],up=-e1,d=2.6,dur=1.15,lab='下昂')
at(b(6,2),pick('小斗',60,-25,69),dur=.6,spin=.5); at(b(6,2)+BEAT/2,pick('小斗',60,25,69),dur=.6,spin=.5); at(b(6,3),pick('小斗',86,0,None),dur=.6,spin=.5)
at(b(7,1),pick('横栱',60,0,75)); at(b(7,2),pick('小斗',60,-40,90),dur=.6,spin=.5); at(b(7,2)+BEAT/2,pick('小斗',60,40,90),dur=.6,spin=.5)
at(b(7,3),pick('下昂')[np.argsort(P[pick('下昂')][:,2])[1]],up=-e1,d=2.6,dur=1.15); at(b(7,4),pick('小斗',112,0,71.5),dur=.6,spin=.5)
at(b(8,1),pick('横栱',112,0,77.5),lab='令栱'); at(b(8,2),pick('耍头'),up=(0,-1.,0),d=1.4,lab='耍头')
at(b(8,3),pick('小斗',112,-30,92.5),dur=.6,spin=.5); at(b(8,3)+BEAT/2,pick('小斗',112,30,92.5),dur=.6,spin=.5); at(b(8,4),pick('枋',112,0,98.5),lab='替木')
rest=np.array([i for i in hi if i not in used]); HERO_N=len(used)
# ---- 立柱（第 10 小节起，25.0 秒）----
T0=10*BAR
def put(w,t,D=None,hopv=None,ap=(0,0,3.0)):
    w=np.flatnonzero(w&(land>9e8)) if w.dtype==bool else w
    if len(w)==0: return
    t=np.broadcast_to(np.asarray(t(w) if callable(t) else t,float),(len(w),)).copy(); land[w]=t; dep[w]=t-(fly[w] if D is None else D); app[w]=np.asarray(ap); hop[w]=rng.uniform(2,9,len(w)) if hopv is None else hopv
q8=lambda x:np.round(x/(BEAT/2))*(BEAT/2); q16=lambda x:np.round(x/(BEAT/4))*(BEAT/4)
C=c_('立柱','柱础')
def cols(level,rmin,rmax,t0,t1,q=q8,ph=S0,D=2.6):
    w=C&L_(level)&(rad>rmin)&(rad<rmax)&(land>9e8); put(w,lambda w:t0+q((t1-t0)*both(w,ph))-np.where(c_('柱础')[w],.16,0),D=D,ap=(0,0,9.0),hopv=6)
cols(1,11,13.2,T0,T0+2.8); cols(1,14.5,17,T0+1.25,T0+4.2,q16); cols(1,0,6,T0+3.75,T0+5.0)
def layer(level,t0,t1,cats,s0,s1,sw=.35,ph=S0,dirn=1,jit=.05,q=None,extra=None):
    """某层某类零件：按 seq 自下而上，同时绕塔推进"""
    w=c_(*cats)&L_(level)&(land>9e8)
    if extra is not None: w&=extra
    def t(w): s=np.clip((seq[w]-s0)/(s1-s0),0,1); x=t0+(t1-t0)*((1-sw)*s+sw*sweep(w,ph,dirn))+rng.normal(0,jit,len(w)); return x if q is None else q(x)
    put(w,t)
BR=('栌斗','华栱','横栱','小斗','下昂','耍头'); 
layer(1,T0+3.4,T0+6.0,('阑额',),1.5,3.2,sw=.7)
# 一层与副阶铺作：波前绕塔一圈，镜头跟着它走（第 12~16 小节）
def wave(w,t0,T,rise=1.5,s0=4,s1=16): return t0+T*sweep(w,S0-.12)+rise*np.clip((seq[w]-s0)/(s1-s0),0,1)+rng.normal(0,.03,len(w))
main1=(np.abs(rad-13)<3.6)&(P[:,2]>13.2); W0=T0+4.6; WT=8.2
w=c_(*BR,'枋','槫')&L_(1)&main1&(land>9e8)&(Q[:,5]!=2); put(w,lambda w:wave(w,W0,WT,1.5,6,18))
w=c_(*BR,'枋','槫')&L_(1)&(rad>12.5)&(P[:,2]<13.2)&(land>9e8); put(w,lambda w:wave(w,W0+.9,WT,1.3,4,15))
w=c_(*BR,'枋','梁')&L_(1)&(land>9e8); put(w,lambda w:T0+8.5+3.5*np.clip(seq[w]/10,0,1)+1.5*sweep(w,S0))
land[rest]=T0+7.5+np.arange(len(rest))*.05; dep[rest]=land[rest]-1.6; app[rest]=[0,0,1.5]; hop[rest]=3
# 椽、望板、瓦：每层一次“开扇”
def eaves_(L,t0,t1,ph=S0,dirn=1,sw=.42,s0=None):
    w0=L_(L)&c_('檐椽','飞椽','望板','角梁','板瓦','筒瓦','屋脊','梁','槫','立柱','风铃'); lo,hi_=seq[w0&c_('檐椽')].min(),seq[w0&c_('筒瓦')].max(); s0=lo-3 if s0 is None else s0
    layer(L,t0,t1,('梁','槫','立柱'),s0-1,hi_,sw=.12,ph=ph,dirn=dirn); layer(L,t0,t1,('檐椽','飞椽','望板','角梁','板瓦','筒瓦','屋脊','风铃'),s0+1.5,hi_+.5,sw=sw,ph=ph,dirn=dirn,jit=.04)
eaves_(1,T0+11.6,T0+16.6,sw=.45); eaves_(1.2,T0+13.0,T0+18.6,dirn=-1,sw=.45)
layer(1,T0+11,T0+14,('门窗','墙'),12.5,14.5,sw=.5)
def storey(L,t0,t1,ph,dirn):
    """平座 + 一层：时间按工序比例切分"""
    d=t1-t0; p=L-.5
    layer(p,t0,t0+d*.16,('立柱','斜撑','阑额'),0,1.6,sw=.45,ph=ph,dirn=dirn); layer(p,t0+d*.08,t0+d*.27,BR+('枋','梁'),2,7.2,sw=.4,ph=ph,dirn=dirn); layer(p,t0+d*.2,t0+d*.36,('楼板','勾栏'),7.5,9.6,sw=.4,ph=ph,dirn=dirn)
    layer(L,t0+d*.27,t0+d*.38,('立柱','阑额'),0,2.8,sw=.5,ph=ph,dirn=dirn); layer(L,t0+d*.36,t0+d*.62,BR+('枋','梁','槫'),3.4,17,sw=.38,ph=ph,dirn=dirn); layer(L,t0+d*.46,t0+d*.6,('门窗','墙'),12,12.4,sw=.6,ph=ph,dirn=dirn)
    eaves_(L+.2,t0+d*.55,t1,ph=ph,dirn=dirn)
storey(2,T0+15.0,T0+22.4,S0,1); storey(3,T0+20.4,T0+27.4,S0+2.0,-1); storey(4,T0+25.6,T0+32.4,S0+.6,1); storey(5,T0+30.6,T0+39.6,S0+.2,-1)
# 塔刹：一件一声
K=T0+40.0; w=np.flatnonzero(c_('塔刹')); s=seq[w]
tm=np.interp(s,[0,.5,1,2.4,2.8,3.2,3.7,4.2,4.7,5.2,6,7,7.6,8.4],[K-.6,K,K+.31,K+1.25,K+1.56,K+1.875,K+2.1875,K+2.5,K+2.8125,K+3.125,K+3.4375,K+3.75,K+4.0625,K+5.0]); put(w,tm,D=1.7,ap=(0,0,5.5),hopv=2)
w=np.flatnonzero(c_('铁链')); put(w,K+3.4+1.35*(seq[w]-9)+rng.normal(0,.02,len(w)),D=1.1,ap=(0,0,.4),hopv=1)
PEARL=K+5.0      # 宝珠落位：70.0 秒
left=np.flatnonzero(land>9e8); print('还没排到的零件',len(left),{(CATS[cat[i]],round(float(lvl[i]),1)) for i in left[:3000]})
assert len(left)==0
# ---- 散开的塔：每个零件悬在自己最终高度的外圈，姿态不变，整体缓缓绕行 ----
tile=c_('板瓦','筒瓦','屋脊','风铃'); sp=c_('塔刹'); ch=c_('铁链'); w5=lvl>4.6
R=rad*3.1+44+rng.normal(0,.5,N); R[c_('立柱','柱础','阑额','门窗','墙','斜撑')]+=-6; R[tile]+=8; R[w5]+=34
z=P[:,2]*1.02+1.2+rng.normal(0,.22,N); z[lvl<1.3]+=2.2; z[tile]+=1.0
om=np.full(N,.021); 
R[sp]=rad[sp]; z[sp]=P[sp,2]+5.0+3.1*np.clip(seq[sp],0,9); R[ch]=rad[ch]*1.0+3.2; z[ch]=P[ch,2]+2.6
dw=(lvl<1.3)&c_('门窗','墙'); R[dw]=rad[dw]; z[dw]=P[dw,2]-9.6; dl=np.radians(rng.normal(46,5,N)); dl[dw]=0; om[dw]=0; dl[sp]=0; om[sp]=0; ph=phi+dl-om*dep; ph[land<0]=0
w=~(mode>0); app[w,2]=np.where(np.isin(cat[w],[CI['立柱'],CI['柱础']]),9.0,2.6); hop[w]=rng.uniform(.5,3.0,w.sum()); hop[sp]=0; app[w,0]=rng.normal(0,.35,w.sum()); app[sp,0]=0; app[w,1]=0; app[sp,2]=0; app[dw]=0; hop[dw]=0
def forest():
    """松林：避开镜头和塔之间；九百七十年里一代代长、一代代没"""
    g=np.random.default_rng(77); o=[]; CV=[(104,-96),(112,-101),(76,-97),(97,-94),(118,-91),(112,-99)]; cv=[np.array([a*np.cos(np.radians(b)),a*np.sin(np.radians(b))]) for a,b in CV]
    cl=[(np.array([r*np.cos(a),r*np.sin(a)]),g.uniform(9,30)) for r,a in zip(np.sqrt(g.uniform(66**2,430**2,150)),g.uniform(0,6.283,150))]
    n=0
    while n<1500:
        c,w=cl[g.integers(len(cl))]; q=c+g.normal(0,w,2); d=np.hypot(*q)
        if d<64 or d>470: continue
        bad=False
        for C in cv:
            v=q-C; L=np.hypot(*v); u=-C/np.hypot(*C); ang=np.degrees(np.arccos(np.clip(v@u/L,-1,1)))
            if L<58 or (ang<19 and L<np.hypot(*C)+40): bad=True; break
        if bad: continue
        h=g.uniform(6.5,13.5)*(1.15 if g.random()<.2 else 1); m='松%d'%g.integers(3); a=g.uniform(0,6.283); X=(np.cos(a),np.sin(a),0); sd=int(g.integers(1,1<<18)); w_=h*g.uniform(.95,1.35)
        def add(t0,t1,gr): r=extra(m,(*q,-.1),X,mat=19,sc=(w_,w_,h),seed=sd,tShow=t0,tHide=t1); r[:,38]=gr; o.append(r)
        if g.random()<.35: add(24.9,1e9,0)
        else:
            t=76.25+g.uniform(0,9); add(24.9,t,0); 
            while t<88.75:
                t+=g.uniform(.1,1.6); e=t+g.uniform(2.2,6.5); add(t,e if e<88.7 else 1e9,1.3); t=e
        n+=1
    return np.concatenate(o)
def records():
    r=base_rec(); w=land>-1e8; r[w,21]=land[w]; r[w,20]=dep[w]; r[w,19]=24.6; r[hi,19]=np.where(np.isin(mode[hi],(5,6)),dep[hi],24.6); r[dw,19]=dep[dw]; q=sp&w; r[q,19]=np.maximum(63.4,dep[q]-1.6); r[q,38]=1.1; q=ch&w; r[q,19]=dep[q]-1.0; r[q,38]=.8; r[w&(mode>0),15]=mode[w&(mode>0)]
    r[:,22]=R; r[:,23]=ph; r[:,24]=z; r[:,25]=om; r[:,26]=rng.uniform(.1,.5,N); r[:,27]=rng.uniform(0,6.28,N)
    ax=unit(rng.normal(0,1,(N,3))); b=c_('风铃'); ax[b]=M[b][:,:,0]; ax[mode>=5]=[0,0,1]; r[:,28:31]=ax; r[:,31]=rng.uniform(.02,.10,N); r[:,32]=rng.uniform(.5,1.1,N); r[sp,31]=0; h5=mode>=5; r[h5,31]=hop[h5]; r[h5,32]=0
    r[:,33:36]=app; r[:,36]=np.where(h5,0,hop); bell=c_('风铃'); r[bell,15]=1; r[bell,39]=np.random.default_rng(4).random(bell.sum())
    sl=slab_recs(); k=0
    for m_,mt,lv_,up in SLABS:   # 屋面薄壳：等该面多数零件到位才出现
        for s_ in range(8): q=L_(lv_)&(c_('板瓦') if up else c_('望板'))&(Q[:,6]==s_); sl[k,19]=np.percentile(land[q],60); k+=1
    r[c_('台基'),19]=24.9; gd=ground(); gd[:,19]=24.9; sl[:,19]=np.maximum(sl[:,19],24.9)
    return np.concatenate([r,sl,gd,forest()])
if __name__=='__main__':
    print('特写零件',HERO_N,'剩余小斗',len(rest)); h=np.histogram(land[land>0],np.arange(0,76,2.5))[0]; print(dict(zip(np.arange(0,75,2.5),h)))
    for t,l,p in ev_label: print('%.3f %s'%(t,l),p.round(2))
    np.savez(ROOT+'film/events.npz',land=land,cat=cat,P=P,size=np.linalg.norm(M[:,:,:3],axis=1)); records().tofile(ROOT+'film/inst.bin')
