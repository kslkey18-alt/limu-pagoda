# 材质：木（原木里锯出来的年轮）、瓦、石、墙、漆、铁、铜、金、纸、地面、松、衣……全部程序化，不用贴图，放多大都清楚
import bpy,numpy as np,nk
from nk import B,F,V
from sky import env
NAME={0:'地面',1:'石',2:'梁枋木',3:'斗木',4:'柱木',5:'灰瓦',6:'铁',7:'红墙',8:'窗纸',9:'朱漆',10:'铜',11:'板木',12:'砖',13:'鎏金',14:'雨燕',15:'浮尘',16:'衣',17:'肤',18:'灯笼',19:'松',20:'竹笠'}
VIEW={0:(.17,.16,.13),1:(.33,.31,.28),2:(.6,.38,.2),3:(.45,.26,.13),4:(.58,.37,.2),5:(.13,.14,.15),6:(.2,.19,.18),7:(.32,.1,.06),8:(.8,.7,.45),9:(.28,.06,.035),10:(.6,.4,.19),11:(.5,.31,.16),12:(.24,.2,.17),13:(.95,.64,.24),14:(.02,.02,.02),15:(.9,.9,.95),16:(.08,.09,.12),17:(.45,.3,.21),18:(1.,.5,.17),19:(.04,.07,.03),20:(.1,.07,.05)}
def ia(b,name,vec=False):
    k=('ia',name)
    if k not in b.c: q=b.n('ShaderNodeAttribute',attribute_type='INSTANCER',attribute_name=name); q.label='零件·'+name; b.c[k]=V(b,q.outputs['Vector']) if vec else F(b,q.outputs['Fac'])
    return b.c[k]
class Ctx:
    def __init__(s,b,inst=True):
        s.b=b; s.op=V(b,b.n('ShaderNodeTexCoord').outputs['Object']); g=b.n('ShaderNodeNewGeometry'); s.g=g; s.wp=V(b,g.outputs['Position']); s.n=V(b,g.outputs['Normal']); s.inc=V(b,g.outputs['Incoming']); lp=b.n('ShaderNodeLightPath'); s.cam=F(b,lp.outputs['Is Camera Ray']); cd=b.n('ShaderNodeCameraData'); s.dist=F(b,cd.outputs['View Distance']); s.foot=s.dist*env(b,'px'); s.age=env(b,'age')
        s.p=s.op*ia(b,'scl',True) if inst else s.op
def lerp(b,a,c,t): return a+(c-a)*t
def wood(x,ax,c0,c1):
    """把零件当成从一根原木里锯出来的：年轮在三维空间里算，端面是弧、侧面是山纹"""
    b=x.b; r=ia(b,'rnd',True); p=x.p; p=b.vec(p.z,p.x,p.y) if ax==2 else p; qx=p.x+r.x*40.; qy,qz=p.y,p.z
    b.lab='年轮'; cy=qy+(r.y-.5)*.34+(b.vn(b.vec(qx*.9,qy*3.,qz*3.))-.5)*.060; cz=qz+(r.z-.5)*.5+.10+(b.vn(b.vec(qx*.9+31.,qy*3.,qz*3.))-.5)*.060
    rr=b.sqrt(cy*cy+cz*cz)+.006*b.vn(b.vec(qx*2.,cy*22.,cz*22.)); ph=rr/(.0075+.004*r.x); f=b.fract(ph); i=b.floor(ph); ring=b.ss(.05,.80,f)*(1.-b.ss(.90,1.,f))*(.55+.65*b.white(b.vec(i,ia(b,'h')*97.,9.))); k=b.ss(.030,.004,x.foot)
    col=b.mix(b.mix(c0,c1,.30+0.*r.x),b.mix(c0,c1,ring*.95),k)
    b.lab='木丝'; k2=b.ss(.004,.0008,x.foot); fb=b.vn(b.vec(qx*9.,qy*420.,qz*420.)); f2=b.vn(b.vec(qx*26.,qy*900.,qz*900.)); col=col*b.mix(1.,.80+.26*fb+.14*f2,k2)*(1.-k2*b.ss(.80,.93,b.vn(b.vec(qx*14.,qy*560.+7.,qz*560.+7.)))*.30); bump=ring*k+(fb*.5+f2*.3)*k2
    b.lab='色斑'; bl=b.fbm(b.vec(qx*.7,qy*5.,qz*5.)+r*9.,3); col=col*(.84+.34*bl); b.lab=None
    return col*(.86+.30*r.y)*b.vec(1.+.05*(r.z-.5),1.,1.-.10*(r.z-.5)),bump,k2
def weather(x,a,rough):
    """木头变老：发灰、发褐、变糙"""
    b=x.b; b.lab='风化'; h=ia(b,'h'); s=b.fbm(x.wp*(1.3,1.3,.8)+(3.,3.,3.),4); old=b.mix((.135,.083,.050),(.175,.145,.115),b.ss(.42,.66,s))*(.55+.85*h); lum=b.dot(a,(.35,.5,.15)); a=b.mix(a,old*(.45+1.7*lum),x.age); b.lab=None; return a,b.mix(rough,.8,x.age),.5*(1.-.5*x.age)
def snow(x,a,rough,metal,opn=None,ground=False):
    b=x.b; b.lab='积雪'; sn=env(b,'snow'); 
    if ground: c=b.sat(sn*1.5-.35+.9*(b.fbm(x.wp*.35+(5.,5.,5.),4)-.45))*b.gt(sn,.001)
    else: c=b.ss(.35,.75,x.n.z)*b.ss(1.02-sn*1.05,1.02-sn*.75,.25+.6*b.fbm(x.wp*1.7+(5.,5.,5.),3)+.12*ia(b,'h'))*b.ss(.05,.5,opn if opn is not None else ia(b,'open'))*b.gt(sn,.001)
    a=b.mix(a,(.84,.87,.93),c); rough=b.mix(rough,.9,c); metal=metal*(1.-c) if metal is not None else None; b.lab=None; return a,rough,metal,c
def finish(mat,b,x,fog,a,rough,spec=.5,metal=None,emit=None,normal=None,lite=(.3,.3,.3),lemit=None):
    """主体 + 间接光用的简版 + 大气透视"""
    t=mat.node_tree; L=t.links; pb=b.n('ShaderNodeBsdfPrincipled'); I=pb.inputs; b.put(I['Base Color'],a); b.put(I['Roughness'],rough); b.put(I['Specular IOR Level'],spec); b.put(I['Metallic'],metal if metal is not None else 0.)
    if emit is not None: b.put(I['Emission Color'],emit); I['Emission Strength'].default_value=1.
    if normal is not None: b.put(I['Normal'],normal)
    df=b.n('ShaderNodeBsdfDiffuse'); b.put(df.inputs[0],lite); s2=df.outputs[0]
    if lemit is not None: em=b.n('ShaderNodeEmission'); b.put(em.inputs[0],lemit); ad=b.n('ShaderNodeAddShader'); L.new(s2,ad.inputs[0]); L.new(em.outputs[0],ad.inputs[1]); s2=ad.outputs[0]
    fg=b.n('ShaderNodeGroup',node_tree=fog); fg.label='大气透视'; d=x.inc*-1.; b.put(fg.inputs[0],x.wp.z-d.z*x.dist); b.put(fg.inputs[1],d); b.put(fg.inputs[2],x.dist); fe=b.n('ShaderNodeEmission'); L.new(fg.outputs[1],fe.inputs[0]); m1=b.n('ShaderNodeMixShader'); L.new(fg.outputs[0],m1.inputs[0]); L.new(pb.outputs[0],m1.inputs[1]); L.new(fe.outputs[0],m1.inputs[2])
    m2=b.n('ShaderNodeMixShader'); m2.label='相机光线看细节，其余用简版'; b.put(m2.inputs[0],x.cam); L.new(s2,m2.inputs[1]); L.new(m1.outputs[0],m2.inputs[2]); o=b.n('ShaderNodeOutputMaterial'); L.new(m2.outputs[0],o.inputs[0]); nk.layout(t)
def make(m,fog):
    mat=bpy.data.materials.new('立木·'+NAME[m]); mat.use_nodes=True; mat.node_tree.nodes.clear(); mat.diffuse_color=(*VIEW[m],1.); b=B(mat.node_tree); x=Ctx(b,m not in(0,)); wp=x.wp; age=x.age; h=ia(b,'h') if m!=0 else None; kw={}
    if m==0: ground(mat,b,x,fog); return mat
    old=lambda a,c,k=1.: b.mix(a,c,age*k)
    if m in(2,3,4,11):
        c0,c1,r0=((.52,.315,.165),(.27,.130,.055),.48) if m==3 else ((.66,.445,.245),(.40,.205,.085),.5); a,bump,k2=wood(x,2 if m==4 else 0,c0,c1); a=a*.86 if m==11 else a; a,rough,spec=weather(x,a,r0); rough=b.clamp(rough+(.5-bump)*.12*k2,.2,1.)
        a,rough,_,_=snow(x,a,rough,None); base=(.43,.25,.125) if m==3 else (.565,.36,.188); lite=b.mix(base,(.105,.075,.055),age)*(.88+.24*h); finish(mat,b,x,fog,a,rough,spec,lite=lite); return mat
    if m in(1,12):
        s=b.fbm(wp*3.1+b.vec(h*50.,h*50.,h*50.),4); sp=b.mix(.5+0.*s,b.vn(wp*160.),b.ss(.012,.008,x.foot)); c=(.33,.315,.28) if m==1 else (.24,.20,.17); a=b.vm('SCALE',c,scale=(.72+.38*h)*(.70+.55*s)*(.86+.28*sp)); a=a*b.mix((1.,1.,1.),b.vm('SCALE',(.62,.62,.56),scale=.75+.5*s),age); a,rough,_,_=snow(x,a,.72+0.*s,None); finish(mat,b,x,fog,a,rough,lite=old((.30,.287,.255) if m==1 else (.22,.18,.155),(.19,.18,.14))); return mat
    if m==5:
        s=b.fbm(wp*2.,3); a=b.vm('SCALE',(.128,.136,.142),scale=(.78+.42*h)*(.75+.5*s)*b.mix(1.,.88+.24*b.vn(wp*90.),b.ss(.024,.016,x.foot))); o=b.mix((.15,.14,.115),(.13,.125,.06),b.ss(.45,.7,b.fbm(wp*.9+(3.,3.,3.),3)))*(.6+.7*h); a=b.mix(a,o,age*.8); a,rough,_,_=snow(x,a,.58+0.*s,None); finish(mat,b,x,fog,a,rough,lite=old((.115,.123,.130),(.12,.11,.08),.8)); return mat
    if m==6: s=b.fbm(wp*6.,3); a=b.mix((.20,.19,.18),(.22,.11,.055),age*b.ss(.35,.65,s)); finish(mat,b,x,fog,a,b.mix(.36,.62,age)+.1*s,metal=.9*(1.-.6*age),lite=(.10,.09,.08)); return mat
    if m==7: s=b.fbm(wp*(1.2,1.2,2.2),4); a=b.vm('SCALE',(.30,.092,.054),scale=.78+.45*s); a=b.mix(a,b.vm('SCALE',(.25,.135,.09),scale=.6+.8*s),age*.8); finish(mat,b,x,fog,a,.85,lite=old((.27,.085,.050),(.20,.11,.075),.8)); return mat
    if m==8:
        a=b.mix((.62,.56,.44),(.40,.35,.27),age*.6); on=b.ss(0.,.6,env(b,'lit')-ia(b,'lvl')); tm=env(b,'time'); fl=.90+.10*b.sin(tm*(5.+3.*h)+h*40.)*b.sin(tm*2.3+h*9.); e=on*env(b,'paper')*fl; finish(mat,b,x,fog,a,.9,emit=b.vm('SCALE',(1.,.47,.145),scale=e*(.55+.7*b.exp(b.abs(x.op.z+.1)*-2.6))),lite=(.55,.5,.4),lemit=b.vm('SCALE',(1.,.47,.145),scale=e*.85)); return mat
    if m==9: s=b.fbm(x.p*8.+b.vec(h*9.,h*9.,h*9.),3); a=b.vm('SCALE',(.235,.052,.030),scale=.78+.4*s); a=b.mix(a,b.vm('SCALE',(.13,.075,.05),scale=.6+.8*s),age*.85); finish(mat,b,x,fog,a,b.mix(.30,.7,age),lite=old((.21,.047,.028),(.10,.06,.042),.85)); return mat
    if m==10: finish(mat,b,x,fog,b.mix((.62,.40,.19),(.16,.20,.15),age*.8),.32+.3*age,metal=.95-.5*age,lite=(.25,.16,.08)); return mat
    if m==13: finish(mat,b,x,fog,b.mix((.95,.64,.24),(.42,.27,.12),age*.75),.24+.3*age,metal=1.,lite=(.4,.27,.1)); return mat
    if m==19: s=b.fbm(wp*1.3,3); a=b.mix((.030,.052,.028),(.062,.080,.032),s)*(.6+.8*h); a,rough,_,_=snow(x,a,.8+0.*s,None,opn=1.+0.*s); finish(mat,b,x,fog,a,rough,lite=(.045,.065,.03)); return mat
    if m==18: e=b.vm('SCALE',(1.,.50,.17),scale=env(b,'lamp')); finish(mat,b,x,fog,(.8,.6,.4),.6,emit=e,lite=(.8,.6,.4),lemit=e); return mat
    if m==16: finish(mat,b,x,fog,b.vm('SCALE',(.075,.085,.12),scale=.8+.4*b.fbm(x.op*20.,2)),.85,lite=(.075,.085,.12)); return mat
    c,r={14:((.018,.018,.022),.5),15:((.90,.91,.95),.9),17:((.45,.30,.21),.55),20:((.10,.070,.050),.9)}[m]; finish(mat,b,x,fog,c,r,lite=c); return mat
def ground(mat,b,x,fog):
    """院子石板 → 草土 → 远处田块；可积水、可积雪"""
    wp=x.wp; X,Y=wp.x,wp.y; xy=b.vec(X,Y,0.); at=lambda k,z:b.vec(X*k,Y*k,z); b.lab='石板'; d=b.len(xy); gy=Y/1.05; gx=X/1.45+.5*b.m('FLOORED_MODULO',b.floor(gy),2.); i=b.vec(b.floor(gx),b.floor(gy),5.); fx,fy=b.fract(gx),b.fract(gy); hs=b.white(i); ed=b.min(b.min(fx,1.-fx)*1.45,b.min(fy,1.-fy)*1.05); foot=b.min(x.foot,1.); gap=b.ss(.004,.016+foot,ed); ns=b.fbm(at(2.3,1.),4)
    st=b.vm('SCALE',(.215,.205,.185),scale=(.68+.42*hs)*(.72+.55*ns)*b.mix(.32,1.,gap)); edge=b.ss(47.,62.,d+14.*(b.fbm(at(.12,4.),3)-.5)+5.*(hs-.5))
    b.lab='草土'; gn=b.fbm(at(.55,8.),5); gr=b.mix((.15,.120,.072),(.085,.10,.036),b.ss(.35,.62,gn))*(.6+.7*b.fbm(at(7.,2.),3))
    b.lab='田块'; u=(X*.94+Y*.34)/58.; v=(Y*.94-X*.34)/21.; u=u+b.floor(v)*.37; fu,fv=b.fract(u),b.fract(v); hh=b.white(b.vec(b.floor(u),b.floor(v),77.)); crop=b.mix(b.mix(b.mix((.092,.112,.036),(.165,.142,.058),b.gt(hh,.30)),(.066,.090,.032),b.gt(hh,.52)),(.150,.115,.070),b.gt(hh,.76)); rw=b.sin((fv*21.+.6*gn)*4.2); crop=crop*((.84+.16*rw*b.ss(.45,.10,foot))*(.72+.6*gn)); eb=b.min(b.min(fu,1.-fu)*58.,b.min(fv,1.-fv)*21.); crop=b.mix(b.vm('SCALE',(.120,.100,.062),scale=.7+.6*gn),crop,b.ss(.5,1.3+foot*2.,eb)); gr=b.mix(gr,crop,b.ss(98.,150.,d+24.*(gn-.5)))
    a=b.mix(st,gr,edge); b.lab='积水'; w=env(b,'wet'); wn=b.gt(w,.001); pud=b.ss(.60-.32*w,.68-.30*w,b.fbm(at(.17,21.),4)+.10*(1.-gap)+.03*(hs-.5))*wn; a=a*(1.-.45*w)*(1.-.55*pud); rough=b.mix(b.max(.75-.41*w,.05),.035,pud); fl=b.ss(.30,.46,b.fbm(at(.10,33.),4)+.35*(w-1.)+.05*(1.-gap))*b.gt(w,1.); a=b.mix(a,a*.35+(.004,.005,.006),fl); rough=b.mix(rough,.02,fl); spec=b.mix(b.mix(.5,.44,pud),.28,fl)
    b.lab='起伏与水纹'; tm=env(b,'wind'); nz=b.n('ShaderNodeTexNoise',noise_dimensions='4D'); b.put(nz.inputs['Vector'],at(.55,0.)); b.put(nz.inputs['W'],tm*.45); nz.inputs['Scale'].default_value=1.; nz.inputs['Detail'].default_value=4.; nz.inputs['Roughness'].default_value=.72; rip=(V(b,nz.outputs[1])-(.5,.5,.5))*.020; bb=b.fbm(at(9.,1.),3); n1=b.vec((hs-.5)*.03+.10*(bb-.5),(b.white(i+(0.,0.,3.))-.5)*.03,1.); n2=b.vec(rip.x,rip.y,1.); nn=b.norm(b.mix(n1,n2,b.max(pud,fl)))
    a,rough,_,c=snow(x,a,rough,None,ground=True); spec=b.mix(spec,.5,c); lite=b.mix(b.mix((.165,.158,.142),(.105,.095,.050),b.ss(47.,62.,d))*(1.-.45*b.min(w,1.6)),(.8,.83,.9),b.sat(env(b,'snow')*1.3-.2)*.85); b.lab=None; finish(mat,b,x,fog,a,rough,spec,normal=nn,lite=lite)
