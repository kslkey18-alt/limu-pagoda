import sys, time, numpy as np, struct, json
from tower import *
import kit
t0=time.time(); Z0=4.0; AI=5.1
# ---------- 台基 ----------
def octin(x,y,a): r=np.stack([np.abs(np.cos(i*np.pi/4)*x+np.sin(i*np.pi/4)*y) for i in range(4)]).max(0); return r<a
def stones():
    S.cur=8; lv=0; B=lambda L,h,d:S.m(f'石{L:.2f}x{h:.2f}x{d:.2f}',lambda:cbox(L,d,h,.012))
    def wall(p,q,z0,z1,out,rows,cap=True,capw=.75):
        p,q=np.array([*p,0.]),np.array([*q,0.]); L=np.linalg.norm(q-p); t=(q-p)/L; n=np.array([*out,0.]); h=(z1-z0-(.17 if cap else 0))/rows
        for r in range(rows):
            m=max(1,int(round(L/1.15))); e=np.linspace(0,L,m+1); 
            if r%2 and m>1: e=np.concatenate([[0],(e[:-1]+e[1:])/2,[L]])
            for a,b in zip(e[:-1],e[1:]): S.put(B(round(b-a-.012,2),round(h-.01,3),.55),p+t*(a+b)/2-n*(.275+rng.uniform(0,.012))+UP*(z0+h*(r+.5)),t,UP,STONE,'台基',lv,r*.3)
        if cap:
            m=max(1,int(round(L/1.7))); l=L/m; S.put(B(round(l-.01,2),.17,capw),p+t*((np.arange(m)+.5)*l)[:,None]-n*(capw/2-.06)+UP*(z1-.085),t,UP,STONE,'台基',lv,rows*.3)
    h=20.; w=7.; d=25.
    for k in range(4):
        c,s_=np.cos(k*np.pi/2-np.pi/2),np.sin(k*np.pi/2-np.pi/2); n=(c,s_); R=lambda x,a:(c*a-s_*x,s_*a+c*x); t=(-s_,c)
        wall(R(-h,h),R(-w,h),0,2.,n,4); wall(R(w,h),R(h,h),0,2.,n,4); wall(R(-w,h),R(-w,d),0,2.,(-t[0],-t[1]),4); wall(R(w,d),R(w,h),0,2.,t,4)
        wall(R(-w,d),R(-2.2,d),0,2.,n,4); wall(R(2.2,d),R(w,d),0,2.,n,4)
        for (a0,zz,N) in((d,0.,12),(17.75,2.,12)):       # 踏道 + 垂带
            rise=2./N; run=.30
            for i in range(N): S.put(B(4.2,round(rise-.004,3),run+.12),np.array([*R(0,a0+run*(N-i)-run/2-.06),zz+rise*(i+.5)]),np.array([*t,0]),UP,STONE,'台基',lv,1+i*.05)
            for sx in(-1,1):
                p=np.array([*R(sx*2.32,a0+run*N+.1),zz+.08]); q=np.array([*R(sx*2.32,a0-.05),zz+2.02]); D=q-p; L=np.linalg.norm(D); S.put(B(round(L,2),.18,.36),(p+q)/2,D,UP,STONE,'台基',lv,1.7)
                S.put(S.m('象眼',lambda:extrude([(0,0),(3.6,0),(0,2.)],.30,.0)),np.array([*R(sx*2.32,a0),zz]),np.array([*n,0]),UP,STONE,'台基',lv,.9)
    A=17.73
    for k in range(8): d_,_=cor(k-1); e_,_=cor(k); n_,t_=side(k); r=A/C225; wall(d_[:2]*r,e_[:2]*r,2.,4.,n_[:2],4)
    S.cur=8; g=.86; u=(np.arange(-24,24)+.5)*g; X,Y=np.meshgrid(u,u); X,Y=X.ravel(),Y.ravel(); P=S.m('石板',lambda:cbox(g-.008,g-.008,.14,.006))
    up=octin(X,Y,A-.55); S.put(P,np.stack([X[up],Y[up],np.full(up.sum(),4-.07)+rng.uniform(-.004,.002,up.sum())],1),np.array([1,0,0.]),UP,STONE,'台基',lv,2)
    lo=(np.maximum(abs(X),abs(Y))<h-.55)&~octin(X,Y,A-.2); S.put(P,np.stack([X[lo],Y[lo],np.full(lo.sum(),2-.07)+rng.uniform(-.004,.002,lo.sum())],1),np.array([1,0,0.]),UP,STONE,'台基',lv,1.5)
    x=(np.arange(16)-7.5)*g; y=(np.arange(6)+.5)*g+h-.6; X,Y=np.meshgrid(x,y); X,Y=X.ravel(),Y.ravel()
    for k in range(4): c,s_=np.cos(k*np.pi/2-np.pi/2),np.sin(k*np.pi/2-np.pi/2); S.put(P,np.stack([c*Y-s_*X,s_*Y+c*X,np.full(len(X),2-.07)],1),np.array([c,s_,0.]),UP,STONE,'台基',lv,1.5)
stones()
# ---------- 五层六檐 ----------
info={}
# 副阶
columns(15.1,Z0,4.25,.27,1,0,base=True); ties(15.1,Z0,4.25,.27,1,2)
ap,zp=puzuo_ring(15.1,Z0+4.42,'C',1,4,center_xie=False); E0=Eave(ap,zp,18.35,12.35,.47,.012,.55,.42,1); eave(E0,17); EAVES=[(E0,1),(Ea,1.2)] if 0 else [(E0,1)]
for k in range(8):
    n,t=side(k); d,_=cor(k)
    for y in(-1/3,1/3): S.put(beam(3.0,.24,.36,.01),n*13.5+t*(y*15.1*T8)+UP*(Z0+4.42+66*F),n,UP,WOOD,'梁',1,10)
    S.put(beam(3.3,.26,.38,.01),d*(13.5/C225)+UP*(Z0+4.42+66*F),d,UP,WOOD,'梁',1,10)
# 一层身
H1=9.25; a1=11.85; columns(a1,Z0,H1,.33,1,.5,base=True); ties(a1,Z0,H1,.33,1,2.5)
b1=Z0+H1+.17; ap,zp=puzuo_ring(a1,b1,'A',1,6); Ea=Eave(ap,zp,16.05,11.7,.47,.02,.55,.42,1.2); eave(Ea,18); EAVES.append((Ea,1.2))
interior(AI,a1,Z0,H1,1,.8,b1)
L=2*a1*T8; l=L/3
for k in range(8):
    n,t=side(k)
    for i in range(3):
        c=n*a1+t*(-L/2+l*(i+.5))
        if i==1 and k%4==0:
            S.put(S.m('大门',lambda:(lambda s:[s.add(leaf(1.18,4.2),t=(x,0,0)) for x in(-.6,.6)] and s)(Soup())),c+UP*(Z0+.2),t,UP,LACQ,'门窗',1,14); S.put(S.m('纸',lambda:cbox(1,1,1,0)),c+UP*(Z0+3.1)-n*.04,t,UP,PAPER,'门窗',1,14.2,sc=(2.3,.004,2.5))
            for sx in(-1,1): S.put(S.m('墙块',lambda:cbox(1,1,1,.0)),c+t*(sx*(1.2+(l/2-1.2)/2))+UP*(Z0+2.3),t,UP,PLASTER,'墙',1,13,sc=(l/2-1.2,.5,4.6))
            S.put(S.m('墙块',lambda:cbox(1,1,1,.0)),c+UP*(Z0+4.5+2.2),t,UP,PLASTER,'墙',1,13.5,sc=(l,.5,4.3))
        else: S.put(S.m('墙块',lambda:cbox(1,1,1,.0)),c+UP*(Z0+.2+4.4),t,UP,PLASTER,'墙',1,13,sc=(l,.5,8.6))
# 二至五层
T=[(2,'A',11.35,11.3,2.95,11.10,.46,.022),(3,'B',10.85,10.8,2.88,10.60,.47,.02),(4,'C',10.35,10.3,2.80,10.10,.48,.02),(5,'C',9.85,9.8,2.75,1.0,.50,.027)]
E=Ea; zpb=b1
for lv,kd,apz,ac,Hc,at,k1,k2 in T:
    base=float(E.zr(0.,np.float64(E.at)))+.42; zf=pingzuo(apz,base,zpb+70*F,lv-.5,0,AI)
    columns(ac,zf,Hc,.26,lv,0); ties(ac,zf,Hc,.26,lv,2); facade(ac,zf,Hc,.26,lv,12); b=zf+Hc+.17
    ap,zp=puzuo_ring(ac,b,kd,lv,4); interior(AI,ac,zf,Hc,lv,.5,b)
    E=Eave(ap,zp,ap+1.42+.70+.12*(5-lv),at,k1,k2,.55 if lv<5 else .62,.42,lv+.2); 
    EAVES.append((E,lv+.2))
    if lv<5: eave(E,17)
    else:
        for i,a in enumerate(np.linspace(E.ap,E.at+.25,6)[1:-1]):
            z=float(E.low(np.float64(a)))-.13-.02; purlin(a,z-.12,.17,5.2,15+i*.5,ext=.1); m=int(2*a*T8/2.6)+1
            for k in range(8):
                n,t=side(k); d,_=cor(k); h=z-.3-(b+1.3); S.put(beam(h,.26,.26,.01),d*(a/C225)+UP*(b+1.3+h/2),UP,d,WOOD,'梁',5.2,14+i*.5)
            ring_beam(a,b+1.3,.28,.4,5.2,'梁',13.5+i*.5,ext=.1)
        for k in range(8):   # 由戗：沿角线一直到顶
            d,_=cor(k); q=np.linspace(E.ap-.2,E.at+.1,6)
            for i,(u,v) in enumerate(zip(q[:-1],q[1:])): p0=d*(u/C225)+UP*(float(E.low(np.float64(u)))-.17); p1=d*(v/C225)+UP*(float(E.low(np.float64(v)))-.17); S.put(beam(np.linalg.norm(p1-p0)+.05,.22,.28),(p0+p1)/2,p1-p0,UP,WOOD,'角梁',5.2,16+i*.3)
        for k in range(4): d,_=cor(k); S.cur=8; S.put(beam(2*ac/C225,.3,.42,.012),UP*(b+1.0+k*.02),d,UP,WOOD,'梁',5.2,12.5)
        S.cur=8; S.put(S.m('雷公柱',lambda:lathe([(.32,0),(.32,7.0)],20)),UP*(b+1.4),np.array([1,0,0.]),UP,COLW,'立柱',5.2,13)
        eave(E,17,tiers=5)
    zpb=b; info[lv]=dict(floor=zf,ac=ac,eave_a=E.ae,eave_z=float(E.zr(0.,np.float64(E.ae))),b=b)
# ---------- 塔刹 ----------
def spire():
    S.cur=8; z=float(E.zr(0.,np.float64(1.0)))-.35; lv=6; X=np.array([1,0,0.]); top0=z
    def octl(ps): return kit.ringloft([np.array([(a/C225*np.cos(q),a/C225*np.sin(q),h) for q in np.pi/8+np.arange(8)*np.pi/4]) for a,h in ps])
    br=[(1.45,0),(1.45,.35),(1.30,.35),(1.30,.55),(1.12,.60),(1.12,1.25),(1.28,1.32),(1.28,1.45),(1.42,1.52),(1.42,1.72),(1.2,1.78)]
    for i,(p,q) in enumerate(zip(br[:-1:2],br[1::2])): S.put(S.m(f'砖座{i}',lambda:octl([p,q])),UP*z,X,UP,BRICK,'塔刹',lv,i*.1)
    z+=1.78
    def petal(u,v): # 仰莲瓣
        w=.42*np.sin(np.pi*(.12+.80*u**.8))**.7*(1 if u<.97 else .6); y=(v-.5)*2*w; return (.55+.62*u**.75-.10*u**6*0+.16*u**3-(y/w)**2*.10*np.sin(np.pi*u*.9)*1.0 if w>0 else .55,y,1.05*u**1.25)
    pm=S.m('莲瓣',lambda:kit.surface(petal,14,10,.035))
    for r in range(3):
        for k in range(12): a=(k+.5*(r%2))*np.pi/6; S.put(pm,UP*(z+.02+.16*r),np.array([np.cos(a),np.sin(a),0]),UP,IRON,'塔刹',lv,1+r*.4+k*.02,sc=(1.0-.14*r,1.0-.12*r,1.0-.05*r))
    S.put(S.m('覆钵',lambda:lathe([(.62,0),(.62,.12),(.86,.2),(.93,.42),(.9,.68),(.76,.95),(.52,1.15),(.40,1.22),(.40,1.32),(.5,1.36),(.5,1.44),(.12,1.5)],40,28)),UP*(z+.55),X,UP,IRON,'塔刹',lv,2.4)
    S.put(S.m('刹杆',lambda:lathe([(.10,0),(.085,5),(.05,9.4)],14)),UP*(z+1.6),X,UP,IRON,'塔刹',lv,2.8); zr=z+2.55
    def wheel(R):
        s=Soup(); s.add(lathe([(R*.93,-.15),(R,-.13),(R*1.03,0),(R,.13),(R*.93,.15),(R*.90,.0),(R*.93,-.15)],48,30,caps=False)); s.add(lathe([(.13,-.2),(.19,-.12),(.21,0),(.19,.12),(.13,.2)],20,40))
        for k in range(8): c,q=np.cos(k*np.pi/4),np.sin(k*np.pi/4); s.add(cbox(R*.9-.17,.05,.07,.006),np.array([[c,-q,0],[q,c,0],[0,0,1.]]),t=(c*(R*.9+.17)/2,q*(R*.9+.17)/2,0))
        for k in range(16): a=k*np.pi/8; s.add(lathe([(.0001,-.1),(.035,-.08),(.045,-.02),(.02,.02),(.0001,.03)],8,60,caps=False),t=(R*np.cos(a),R*np.sin(a),-.2))
        return s
    for i,R in enumerate((.92,.86,.79,.71,.62)): S.put(S.m(f'相轮{i}',lambda:wheel(R)),UP*(zr+i*.66),X,UP,IRON,'塔刹',lv,3.2+i*.5)
    zg=zr+4.35
    def halo():   # 圆光：竖立镂空火焰轮
        s=Soup(); R=np.array([[1,0,0],[0,0,-1],[0,1,0.]]); s.add(kit.torus(.62,.045,48,10),R); s.add(kit.torus(.30,.035,32,8),R)
        for k in range(12): a=k*np.pi/6; c,q=np.cos(a),np.sin(a); M=np.array([[c,0,-q],[0,1,0],[q,0,c]]); s.add(cbox(.30,.04,.04,.004),M,t=(c*.46,0,q*.46)); fl=extrude([(0,-.12),(.10,-.13),(.20,-.05),(.36,.03),(.18,.06),(.08,.12),(0,.12)],.045,.006); s.add(fl,M,t=(c*.63,0,q*.63))
        return s
    for a in(0,np.pi/2): S.put(S.m('圆光',halo),UP*zg,np.array([np.cos(a+np.pi/8),np.sin(a+np.pi/8),0]),UP,IRON,'塔刹',lv,6)
    def moon():
        o=[(.62*np.cos(a),.62*np.sin(a)) for a in np.linspace(np.pi*1.02,np.pi*1.98,26)]+[(.50*np.cos(a),.11+.50*np.sin(a)) for a in np.linspace(np.pi*1.93,np.pi*1.07,24)]; return extrude(np.array(o),.07,.012,0)
    zm=zg+1.95; S.put(S.m('仰月',moon),UP*zm,np.array([np.cos(np.pi/8),np.sin(np.pi/8),0]),UP,GOLD,'塔刹',lv,7)
    zb=zm-.45; S.put(S.m('宝盖',lambda:lathe([(.05,0),(.34,.04),(.36,.10),(.30,.16),(.12,.24),(.07,.36),(.07,.5)],28,35)),UP*zb,X,UP,IRON,'塔刹',lv,7.6)
    TOP=67.31; h=TOP-(zb+.5); S.put(S.m('宝珠',lambda:lathe([(.06,0),(.20,.04),(.22,.10),(.10,.17),(.16,.24),(.25,.38),(.235,.52),(.14,.64),(.07,.72),(.10,.78),(.155,.88),(.145,.98),(.075,1.08),(.02,h-.02),(.0001,h)],28,32)),UP*(zb+.5),X,UP,GOLD,'塔刹',lv,8.4)
    # 八条铁链
    def link(): 
        s=kit.torus(.036,.0095,14,6); o=Soup(); o.add(s,np.diag([1.9,1,1.])); return o
    lk=S.m('链环',link); zt=zm-.62
    for k in range(8):
        d,e=cor(k); a_=float(E.edge(1))*.80; p1=np.array([a_/C225,float(E.zr(a_*T8,np.float64(a_)))+.42]); p0=np.array([.10,zt]); u=np.linspace(0,1,400); c=p0+(p1-p0)*u[:,None]; c[:,1]-=1.7*4*u*(1-u)*.55
        s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(c,axis=0).T))]); m=int(s[-1]/.112); q=(np.arange(m)+.5)*s[-1]/m; r=np.interp(q,s,c[:,0]); z_=np.interp(q,s,c[:,1]); r2=np.interp(q+.03,s,c[:,0]); z2=np.interp(q+.03,s,c[:,1])
        D=d*(r2-r)[:,None]+UP*(z2-z_)[:,None]; D/=np.linalg.norm(D,axis=1,keepdims=True); nr=np.cross(np.broadcast_to(e,D.shape),D); alt=(np.arange(m)%2)[:,None]; S.put(lk,d*r[:,None]+UP*z_[:,None],D,np.where(alt,nr,e+0*nr),IRON,'铁链',lv,9+q/s[-1])
    return top0
sp0=spire()
# ---------- 汇总、导出 ----------
M=np.concatenate(S.M); Q=np.concatenate(S.meta); n=len(M)
tri=np.array([len(m[2]) for m in S.mesh]); cnt=np.bincount(Q[:,2].astype(int),minlength=len(CATS))
print('构件 %d，网格 %d 种，三角形（展开）%.2f M，唯一 %d'%(n,len(S.mesh),tri[Q[:,0].astype(int)].sum()/1e6,tri.sum()))
print(' '.join(f'{c}{k}' for c,k in zip(CATS,cnt)))
print('楼面/檐口',{k:{a:round(b,2) for a,b in v.items()} for k,v in info.items()},'刹座底 %.2f'%sp0)
assert np.isfinite(M).all()
nl=int(((Q[:,2]==CI['栌斗'])).sum()); print('斗栱朵数（含平座与内槽）',nl)
np.savez('tower.npz',M=M.astype(np.float32),Q=Q)
import pickle; pickle.dump(dict(mesh=S.mesh,names=S.names,eaves=EAVES),open('mesh.pkl','wb'))
json.dump(dict(cats=CATS,names=S.names,info=info,tri=tri.tolist(),spire0=sp0,vert=[len(m[0]) for m in S.mesh]),open('meta.json','w'),ensure_ascii=False)
print('%.1fs'%(time.time()-t0))
