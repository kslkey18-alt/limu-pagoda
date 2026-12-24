# 原渲染器的胶片曲线 vs Blender 的 AgX 各种 look：用真实画面里的颜色分布比较
import bpy,numpy as np,itertools,os
rng=np.random.default_rng(2); n=128*128
base=np.array([(.6,.38,.2),(.13,.14,.15),(.3,.09,.05),(.33,.31,.28),(.06,.08,.03),(.5,.5,.5),(.2,.3,.6),(.7,.5,.4)]); c=base[rng.integers(0,8,n)]*rng.uniform(.7,1.3,(n,3)); lt=np.array([(1.,.75,.5),(.6,.8,1.2),(1,1,1),(1.,.6,.35)])[rng.integers(0,4,n)]; L=c*lt*2.**rng.uniform(-5,2.6,(n,1)); L=L.astype(np.float32)
A=np.array([[0.842479062253094,0.0423282422610123,0.0423756549057051],[0.0784335999999992,0.878468636469772,0.0784336],[0.0792237451477643,0.0791661274605434,0.879142973793104]]); Bm=np.array([[1.19687900512017,-0.0528968517574562,-0.0529716355144438],[-0.0980208811401368,1.15190312990417,-0.0980434501171241],[-0.0990297440797205,-0.0989611768448433,1.15107367264116]])
def film(L,con,sat):
    v=np.maximum(L,1e-7)@A; v=np.clip(np.log2(v),-12.47393,4.026069); v=(v+12.47393)/(4.026069+12.47393); x2=v*v; x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232; v=np.maximum(v,0)**con; l=v@[.2126,.7152,.0722]; v=l[:,None]+(v-l[:,None])*sat; return np.clip(v@Bm,0,1)
im=bpy.data.images.new('x',128,128,float_buffer=True,is_data=False); im.colorspace_settings.name='Linear Rec.709'; s=bpy.context.scene; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='16'; s.render.image_settings.color_mode='RGB'
def bl(X,look,exp=0.,gam=1.):
    px=np.ones((n,4),np.float32); px[:,:3]=X; im.pixels.foreach_set(px.ravel()); im.update(); s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exp; s.view_settings.gamma=gam; p='test/_look.png'; im.save_render(p,scene=s); j=bpy.data.images.load(p); j.colorspace_settings.name='Non-Color'; o=np.empty(n*4,np.float32); j.pixels.foreach_get(o); bpy.data.images.remove(j); return o.reshape(n,4)[:,:3]
def presat(X,k): l=X@[.2126,.7152,.0722]; return np.maximum(l[:,None]+(X-l[:,None])*k,0).astype(np.float32)
for con,sat in((1.18,1.18),(1.26,1.24)):
    T=film(L,con,sat); print('== 原片 对比%.2f 饱和%.2f 平均'%(con,sat),T.mean(0).round(3)); R=[]
    for look in('AgX - Base Contrast','AgX - Medium High Contrast','AgX - High Contrast','AgX - Very High Contrast','AgX - Punchy'):
        for ex in(-.3,-.15,0.,.15,.3,.45):
            o=bl(L,look,ex); R.append((np.sqrt(((o-T)**2).mean()),look,ex,1.,o))
    R.sort(key=lambda r:r[0]); [print('  %.4f %s 曝光%+.2f 平均'%(r[0],r[1],r[2]),r[4].mean(0).round(3)) for r in R[:3]]
    b=R[0]; 
    for look,ex in((R[0][1],R[0][2]),(R[1][1],R[1][2]),(R[2][1],R[2][2])):
        for k in(1.1,1.2,1.3): o=bl(presat(L,k),look,ex); print('     预饱和%.1f %s %+.2f → %.4f'%(k,look,ex,np.sqrt(((o-T)**2).mean())))
