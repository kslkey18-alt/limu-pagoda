# 天空：大气图集 + 云 + 远山 + 星月；雾；全部环境量放在“场景自定义属性”里，材质和天空都从那里读
import bpy,numpy as np,nk
from nk import B,F,V
PI=np.pi
# 名称: (初值, 说明)。颜色都已乘好曝光
ENV={'sky_sun':((1.,0.,30.),'太阳方位 cos、sin，和仰角在图集里的档位'),'sky_sunc':((4.,4.,4.),'大气散射用的日照强度'),'sky_moon':((1.,0.,0.),'月亮方位与档位'),'sky_moonc':((0.,0.,0.),'月光散射强度'),
 'sky_base':((0.,0.,0.),'影棚里的底光'),'ldir':((0.,0.,1.),'主光方向'),'lcol':((1.,1.,1.),'主光颜色（给雾和日轮用）'),'cloudc':((1.,1.,1.),'云的受光色'),'amb':((.3,.3,.3),'平均天光'),'gndc':((.1,.1,.1),'地平线以下的颜色'),
 'cover':(.5,'云量 0~1'),'wind':(0.,'云飘移的时间'),'disc':(1.,'日轮亮度'),'discc':(.99995,'日轮大小（余弦）'),'stars':(0.,'星空亮度'),'moond':((0.,0.,-1.),'月亮方向'),'moonb':(0.,'月轮亮度'),'mount':(1.,'远山 0/1'),
 'fogs':(.0014,'雾的浓度'),'fogh':(24.,'雾的高度（米）'),'fogg':(.62,'雾的前向散射'),'fogv':(.8,'雾里日光的可见比例'),'age':(0.,'风化 0~1：0 新木，1 九百多年后'),'snow':(0.,'积雪 0~1'),'wet':(0.,'地面积水 0~1.6'),'lit':(0.,'窗里点灯点到第几层（0~8）'),'paper':(0.,'窗纸亮度'),'lamp':(0.,'灯笼亮度'),'px':(.0008,'一个像素的张角，远处细纹理据此淡出'),'time':(0.,'影片秒数')}
def env(b,name):
    k=('env',name)
    if k not in b.c: q=b.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name=name); q.label=name; vec=isinstance(ENV[name][0],tuple); b.c[k]=V(b,q.outputs['Vector']) if vec else F(b,q.outputs['Fac'])
    return b.c[k]
EL0,EL1,PW0,PW1=19.,62.,1.5,1.9
def kidx(el,K=48): u=-((-el/EL0)**(1/PW0)) if el<0 else (el/EL1)**(1/PW1); return float(np.clip((u+1)/2*(K-1),0,K-1.001))
def load_images():
    b=open('atlas.bin','rb').read(); K,EH,AW,_=np.frombuffer(b,np.int32,4); A=np.frombuffer(b,np.float32,K*EH*AW*3,16+K*4).reshape(K*EH,AW,3); im=bpy.data.images.new('天空图集',AW,K*EH,alpha=False,float_buffer=True,is_data=True); px=np.ones((K*EH,AW,4),np.float32); px[...,:3]=A; im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); im.use_fake_user=True
    R=np.load('ridge.npy'); W=len(R); r=bpy.data.images.new('远山轮廓',W,4,alpha=True,float_buffer=True,is_data=True); r.alpha_mode='CHANNEL_PACKED'; r.pixels.foreach_set(np.tile(R,(4,1,1)).astype(np.float32).ravel()); r.update(); r.pack(); r.use_fake_user=True; return im,r
def hg(b,c,g): return (1-g*g)/(4*PI)/b.pow(1+g*g-c*(2*g),1.5)
def teximg(b,im,uv,ext='EXTEND'):
    q=b.n('ShaderNodeTexImage',image=im,interpolation='Linear',extension=ext); b.put(q.inputs[0],uv); return q
def atm(b,d,sun,col,im,K=48,EH=64,AW=64):
    """查大气图集：视线 d，太阳（方位 cos/sin、档位）"""
    z=b.clamp(d.z,0.,1.); h=b.len(b.vec(d.x,d.y,0.)); c=b.clamp((d.x*sun.x+d.y*sun.y)/b.max(h,1e-5),-1.,1.); az=b.m('ARCCOSINE',c)/PI; u=(b.sqrt(az)*(AW-1)+.5)/AW; v=b.sqrt(b.m('ARCSINE',z)*(2/PI))*(EH-1); k=sun.z; k0=b.floor(k); f=k-k0
    a=V(b,teximg(b,im,b.vec(u,(k0*EH+v+.5)/(K*EH),0.)).outputs[0]); c2=V(b,teximg(b,im,b.vec(u,((k0+1.)*EH+v+.5)/(K*EH),0.)).outputs[0]); return b.mix(a,c2,f)*col
def smooth_hg(b,c,g):
    """g 是节点时的 HG 相函数"""
    return (1.-g*g)/(4*PI)/b.pow(1.+g*g-c*g*2.,1.5)
def fog_group():
    """大气透视：给定起点高度、视线、距离 → 透过率与雾色"""
    t=bpy.data.node_groups.new('立木·雾','ShaderNodeTree'); I=t.interface
    for n,ty in(('相机高','NodeSocketFloat'),('视线','NodeSocketVector'),('距离','NodeSocketFloat')): I.new_socket(n,in_out='INPUT',socket_type=ty)
    I.new_socket('雾量',in_out='OUTPUT',socket_type='NodeSocketFloat'); I.new_socket('雾色',in_out='OUTPUT',socket_type='NodeSocketColor'); b=B(t); gi=b.n('NodeGroupInput'); go=b.n('NodeGroupOutput'); z0=F(b,gi.outputs[0]); d=V(b,gi.outputs[1]); L=F(b,gi.outputs[2])
    s=env(b,'fogs'); H=env(b,'fogh'); dz=d.z; dz=b.mix(dz,1e-4,b.lt(b.abs(dz),1e-4)); tau=s*H/dz*b.exp(b.max(z0,0.)/H*-1.)*(1.-b.exp(b.max(L*dz/H*-1.,-40.))); T=b.exp(b.max(tau,0.)*-1.)
    c=b.clamp(b.dot(d,env(b,'ldir')),-1.,1.); S=env(b,'amb')+env(b,'lcol')*(smooth_hg(b,c,env(b,'fogg'))*env(b,'fogv')); b.t.links.new((1.-T).s,go.inputs[0]); b.put(go.inputs[1],S); nk.layout(t); return t
def world(fog,atlas,ridge):
    w=bpy.data.worlds.new('立木·天空'); w.use_nodes=True; t=w.node_tree; t.nodes.clear(); b=B(t); out=b.n('ShaderNodeOutputWorld'); g=b.n('ShaderNodeTexCoord'); d=b.norm(V(b,g.outputs['Generated'])); z=d.z; E=lambda n:env(b,n)
    sun,moon=E('sky_sun'),E('sky_moon'); A=lambda q:atm(b,q,sun,E('sky_sunc'),atlas)+atm(b,q,moon,E('sky_moonc'),atlas)
    b.lab='大气'; base=A(d)+E('sky_base'); hd=b.norm(b.vec(d.x,d.y,1e-5)); hz=A(b.norm(b.vec(hd.x,hd.y,.016)))+E('sky_base'); ld=E('ldir'); m=b.clamp(b.dot(d,ld),-1.,1.)
    # ---- 漫反射光线用的简版：大气 + 一层平均云 ----
    b.lab='云'; cov=E('cover'); ds=1./(b.max(z,0.)+.085); q=b.vec(d.x*ds*1.05+E('wind')*.012,d.y*ds*1.05+E('wind')*.005,0.); tz=E('wind')*.007+3.; X0,X1=E('cloudc'),E('amb'); th=1.-cov*.85
    def shade(n,lite,den): fw=.55*hg(b,m,.80)+.45*hg(b,m,.35); return X0*(lite*(1.-den*.35)*.080+fw*(.62-den*.44)*(.6+lite*.4))+X1*(.95-den*.38*(1.-lite*.5))
    fade=b.exp(ds*-.050)*b.ss(.006,.05,z)
    w_=b.vec(b.vn(b.vec(q.x*.8,q.y*.8,tz)),b.vn(b.vec(q.x*.8+19.,q.y*.8+19.,tz)),0.)-(.5,.5,0.); qq=q+w_*.75; k2=lambda p:b.vec(p.x*.82,p.y*1.45,tz); n=b.fbm(k2(qq),6); den=b.ss(th-.16,th+.30,n*1.25); sd=b.norm(b.vec(ld.x,ld.y,1e-4))*.16; n2=b.fbm(k2(qq+sd),4); lite=b.clamp((n-n2)*3.4+.62,.05,1.5); clouds=shade(n,lite,den); cw=den*fade
    simple=b.mix(base,X0*(.6*.05+.62*.05)+X1*.8,cov*.55*fade)
    # ---- 星、月、日轮 ----
    b.lab='星月'; p=d*150.; i=b.floor(p); r=b.white(i); o=b.white(i+(7.,7.,7.),True)*.6+(.2,.2,.2); dd=b.len(b.fract(p)-o); mg=b.white(i+(3.,3.,3.)); hue=b.white(i+(5.,5.,5.)); star=b.mix((.75,.88,1.2),(1.15,.95,.75),hue)*(b.gt(r,.985)*b.exp(dd*dd*-90.)*(.22+3.4*b.pow(mg,7.))*b.ss(0.,.25,z)*b.gt(z,0.)); mb=b.dot(d,tuple(np.array([.62,-.35,.70])/np.linalg.norm([.62,-.35,.70]))); band=b.exp(mb*mb*-17.64); milky=(.35+1.3*b.fbm(d*7.,4))*band
    stars=(star+b.vm('SCALE',(.030,.034,.048),scale=milky))*E('stars'); mm=b.dot(d,E('moond')); moonc=b.vm('SCALE',(1.,.97,.88),scale=b.ss(.999918,.999938,mm)*(.70+.55*b.vn(d*210.))*2.4)+b.vm('SCALE',(.035,.042,.056),scale=b.pow(b.max(mm,1e-3),900.)); ca=E('discc'); disc=E('lcol')*(E('disc')*16.*b.ss(ca,ca+(1.-ca)*.35,m))
    c=b.mix(base+stars+disc+moonc*E('moonb'),clouds,cw)
    # ---- 远山：四层轮廓，越远越淡，山脚化进雾里 ----
    b.lab='远山'; az=b.atan2(d.y,d.x)/(2*PI)+.5; rq=teximg(b,ridge,b.vec(az,.5,0.),'REPEAT'); rs=b.n('ShaderNodeSeparateColor'); b.t.links.new(rq.outputs[0],rs.inputs[0]); hh=[F(b,rs.outputs[j]) for j in range(3)]+[F(b,rq.outputs[1])]; dark=X1*.085+E('lcol')*.004; bn=b.lt(z,.17)*E('mount')
    for j in range(4): e=b.ss(-.0005,.0005,hh[j]-z)*bn; up=b.clamp(z/b.max(hh[j],1e-3),0.,1.); T=(.30+.17*j)*(.25+.75*b.pow(up,1.1)); c=b.mix(c,b.mix(hz,dark,T),e)
    b.lab='雾'; low=b.lt(z,0.); down=b.sat(z*-5.); gc=E('gndc'); c=b.mix(c,b.mix(hz,gc,down),low); simple=b.mix(simple,b.mix(hz,gc,down),low)
    fg=b.n('ShaderNodeGroup',node_tree=fog); cz=b.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name='camz'); b.put(fg.inputs[0],F(b,cz.outputs['Fac'])); b.put(fg.inputs[1],d); fg.inputs[2].default_value=6000.; c=b.mix(c,V(b,fg.outputs[1]),F(b,fg.outputs[0]))
    lp=b.n('ShaderNodeLightPath'); see=b.max(F(b,lp.outputs['Is Camera Ray']),F(b,lp.outputs['Is Glossy Ray'])); B1=b.n('ShaderNodeBackground'); b.put(B1.inputs[0],simple); B2=b.n('ShaderNodeBackground'); b.put(B2.inputs[0],c); mx=b.n('ShaderNodeMixShader'); b.put(mx.inputs[0],see); L=t.links; L.new(B1.outputs[0],mx.inputs[1]); L.new(B2.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0]); nk.layout(t); return w
