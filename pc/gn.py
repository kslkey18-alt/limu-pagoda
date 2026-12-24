# 几何节点：零件飞行落位、铃铛、地震摇摆、松林、雨燕、浮尘。公式与原渲染器一致
import bpy,numpy as np,nk
from nk import B,F,V
PI=np.pi
def group(name,inputs=(),out=True):
    t=bpy.data.node_groups.new(name,'GeometryNodeTree'); t.is_modifier=True; I=t.interface
    I.new_socket('几何',in_out='INPUT',socket_type='NodeSocketGeometry')
    for n,ty,d,desc in inputs:
        k=I.new_socket(n,in_out='INPUT',socket_type=ty); k.description=desc
        if d is not None: k.default_value=d
    I.new_socket('几何',in_out='OUTPUT',socket_type='NodeSocketGeometry'); b=B(t); gi=b.n('NodeGroupInput'); go=b.n('NodeGroupOutput'); return t,b,gi,go
def attr(b,name,ty='FLOAT'):
    k=('attr',name)
    if k not in b.c: q=b.n('GeometryNodeInputNamedAttribute',data_type=ty); q.inputs['Name'].default_value=name; b.c[k]=(V if ty=='FLOAT_VECTOR' else F)(b,q.outputs[0])
    return b.c[k]
def now(b,gi,fixed='固定时刻'):
    """当前时刻（秒）：默认跟时间轴走；“固定时刻”填 0 以上就停在那一刻"""
    q=b.n('GeometryNodeInputSceneTime'); t=F(b,q.outputs['Seconds']); x=F(b,gi.outputs[fixed]); return b.mix(t,x,b.gt(x,-.5))
def sm(b,x): x=b.sat(x); return x*x*x*(x*(x*6.-15.)+10.)
def rot_axis(b,ax,an):
    q=b.n('FunctionNodeAxisAngleToRotation'); b.put(q.inputs['Axis'],ax); b.put(q.inputs['Angle'],an); return q.outputs[0]
def rot_mul(b,q0,by,space='GLOBAL'):
    q=b.n('FunctionNodeRotateRotation',rotation_space=space); b.t.links.new(q0,q.inputs[0]); b.t.links.new(by,q.inputs[1]); return q.outputs[0]
def rot_mix(b,p,q,t):
    x=b.n('ShaderNodeMix',data_type='ROTATION'); b.put(x.inputs[0],t); b.t.links.new(p,x.inputs[8]); b.t.links.new(q,x.inputs[9]); return x.outputs[3]
def instance(b,geo,coll,idx,sel,rot,scl):
    ci=b.n('GeometryNodeCollectionInfo',transform_space='ORIGINAL'); ci.inputs['Collection'].default_value=coll; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    q=b.n('GeometryNodeInstanceOnPoints'); L=b.t.links; L.new(geo,q.inputs['Points']); L.new(ci.outputs[0],q.inputs['Instance']); q.inputs['Pick Instance'].default_value=True; b.put(q.inputs['Selection'],sel); b.put(q.inputs['Instance Index'],idx); L.new(rot,q.inputs['Rotation']) if rot is not None else None; b.put(q.inputs['Scale'],scl); return q.outputs[0]
def int_attr(b,name): q=b.n('GeometryNodeInputNamedAttribute',data_type='INT'); q.inputs['Name'].default_value=name; return q.outputs[0]
def quat_attr(b,name): q=b.n('GeometryNodeInputNamedAttribute',data_type='QUATERNION'); q.inputs['Name'].default_value=name; return q.outputs[0]
def setpos(b,geo,pos,sel=None):
    q=b.n('GeometryNodeSetPosition'); b.t.links.new(geo,q.inputs[0]); b.put(q.inputs['Position'],pos); b.put(q.inputs['Selection'],sel); return q.outputs[0]
def drop(b,geo,names):
    for n in names:
        q=b.n('GeometryNodeRemoveAttribute'); q.inputs['Name'].default_value=n; b.t.links.new(geo,q.inputs[0]); geo=q.outputs[0]
    return geo
ANIM='a_t a_cyl a_bob a_ax a_ang a_app a_hop a_mode a_ex'.split()
def tower(coll):
    """塔：九万九千多个零件"""
    t,b,gi,go=group('立木·装配',[('固定时刻','NodeSocketFloat',-1.,'-1 = 跟时间轴走；填 0 以上 = 停在影片的第几秒（80 = 完工）'),('摇摆X','NodeSocketFloat',0.,'地震摇摆幅度（米）'),('摇摆Y','NodeSocketFloat',0.,'地震摇摆幅度（米）'),('铃铛摆幅','NodeSocketFloat',.35,'风铃摆动幅度'),('散开','NodeSocketFloat',0.,'0 = 按时间表装配；大于 0 时把整座塔沿轴线炸开看结构')])
    T=b.n('GeometryNodeInputPosition').outputs[0]; T=V(b,T); Q0=quat_attr(b,'quat'); scl=attr(b,'scl','FLOAT_VECTOR'); tm=now(b,gi)
    a=attr(b,'a_t','FLOAT_VECTOR'); tShow,tDep,tLand=a.x,a.y,a.z; cy=attr(b,'a_cyl','FLOAT_VECTOR'); R0,ph,z0=cy.x,cy.y,cy.z; bo=attr(b,'a_bob','FLOAT_VECTOR'); bobA,bobP,om=bo.x,bo.y,bo.z
    ax=attr(b,'a_ax','FLOAT_VECTOR'); an=attr(b,'a_ang','FLOAT_VECTOR'); ang0,angV,hop=an.x,an.y,an.z; app=attr(b,'a_app','FLOAT_VECTOR'); ex=attr(b,'a_ex','FLOAT_VECTOR'); ex0,ex1,mode=ex.x,ex.y,ex.z
    fly=b.lt(tm,tLand); s=(tm-tDep)/b.max(tLand-tDep,1e-4); s1=b.sat(s)
    # 散开的塔 → 落位：沿柱坐标收拢，始终朝着塔心
    b.lab='飞行'
    ea=1.-b.pow(1.-s1,1.9); eb=s1*s1*(3.-2.*s1); e=eb+(ea-eb)*sm(b,s1); pT=b.atan2(T.y,T.x); rT=b.len(b.vec(T.x,T.y,0.)); d=ph+om*tm-pT; d=d-2*PI*b.floor((d+PI)/(2*PI)); ez=sm(b,s1*1.15); R=R0+(rT-R0)*e; k=1.-e; th=pT+d*k
    P1=b.vec(R*b.cos(th),R*b.sin(th),z0+(T.z-z0)*ez+bobA*b.sin(bobP+tm*.8)*k+hop*4.*e*k*(1.-.5*e)+app.z*4.*e*k*k)
    q1=rot_mul(b,rot_mul(b,Q0,rot_axis(b,ax,(ang0*b.sin(bobP+tm*angV)+3.*app.x*e*k*k)*b.min(1.,k*6.))),rot_axis(b,(0,0,1),d*k))
    # 特写零件：悬停再落下 / 自由落体
    b.lab='特写落位'
    hero=b.gt(mode,4.5); free=b.gt(mode,5.5); u=(s1-.74)/.26; e5=b.mix(.945*sm(b,s1/.74),.945+.055*u*u,b.gt(s1,.74)); e2=b.mix(e5,s1*s1,free); P2=T+app*(1.-e2); q2=rot_mul(b,Q0,rot_axis(b,(0,0,1),ang0*(1.-e2)))
    # 落位以后：铃铛摆动、落定时的一颤
    b.lab='落定'
    bell=b.gt(mode,.5)*b.lt(mode,1.5); wob=F(b,gi.outputs['铃铛摆幅'])*(.10*b.sin(tm*(3.1+ex1)+bobP)+.05*b.sin(tm*(5.3+ex1*2.)+bobP*3.)); q3=rot_mul(b,Q0,rot_axis(b,ax,wob*bell))
    dt=b.max(tm-tLand,0.); near=b.lt(dt,.9); hopz=near*hero*b.mix(.0035*b.exp(dt*-16.)*b.sin(dt*70.),.030*b.abs(b.sin(dt*17.))*b.exp(dt*-6.5),free); P3=b.vec(T.x,T.y,T.z+hopz)
    b.lab='汇总'
    Pf=b.mix(P1,P2,hero); P=b.mix(P3,Pf,fly); rot=rot_mix(b,q3,rot_mix(b,q1,q2,hero),fly); grow=b.mix(1.,sm(b,(tm-tShow)/b.max(ex0,1e-3)),b.gt(ex0,1e-3)*fly)
    # 地震：越高摇得越多
    h=b.max(P.z-4.,0.); qh=h/63.; qh=.35*qh+.65*qh*qh; w=b.sin(h*.11+tm*9.)*.12; P=P+b.vec(F(b,gi.outputs['摇摆X'])*(qh+w*qh),F(b,gi.outputs['摇摆Y'])*(qh-w*qh),0.)
    # 爆炸图
    x=F(b,gi.outputs['散开']); lv=attr(b,'lvf'); P=P+b.vec(T.x*x*.55,T.y*x*.55,lv*x*6.)
    vis=1.-b.lt(tm,tShow); 
    geo=setpos(b,gi.outputs[0],P); 
    # 位置改过之后再读姿态：姿态只依赖原始位置，先存成匿名属性
    def cap(dt_,val,geo):
        c=b.n('GeometryNodeCaptureAttribute'); c.capture_items.new(dt_,'v'); b.t.links.new(geo,c.inputs[0]); b.put(c.inputs[1],val); return c.outputs[0],c.outputs[1]
    g0=gi.outputs[0]; g0,rc=cap('ROTATION',rot,g0); g0,sc=cap('VECTOR',scl*grow,g0); g0,vc=cap('BOOLEAN',vis,g0); g0,pc=cap('VECTOR',P,g0); geo=setpos(b,g0,V(b,pc)); geo=drop(b,geo,ANIM+['quat'])
    out=instance(b,geo,coll,int_attr(b,'proto'),V(b,vc),rc,V(b,sc)); b.t.links.new(out,go.inputs[0]); nk.layout(t); return t
def trees(coll):
    t,b,gi,go=group('立木·松林',[('固定时刻','NodeSocketFloat',-1.,'-1 = 跟时间轴走；填 0 以上 = 停在影片的第几秒')]); tm=now(b,gi); a=attr(b,'a_t','FLOAT_VECTOR'); g=attr(b,'a_grow'); age=tm-a.x
    vis=(1.-b.lt(age,0.))*b.lt(tm,a.y); s=b.mix(1.,.15+.85*sm(b,age/1.3),b.gt(g,.5)); die=b.sat((a.y-tm)/.35); q=b.n('FunctionNodeAxisAngleToRotation'); b.put(q.inputs['Axis'],(0,0,1)); b.put(q.inputs['Angle'],attr(b,'a_rot'))
    c=b.n('GeometryNodeCaptureAttribute'); 
    out=instance(b,gi.outputs[0],coll,int_attr(b,'proto'),vis,q.outputs[0],attr(b,'scl','FLOAT_VECTOR')*(s*(.25+.75*die))); b.t.nodes.remove(c); b.made.remove(c); b.t.links.new(out,go.inputs[0]); nk.layout(t); return t
def birds(coll,n):
    """雨燕：一只三件（身、左翼、右翼），绕塔结群"""
    t,b,gi,go=group('立木·雨燕',[('固定时刻','NodeSocketFloat',-1.,'同上'),('出现','NodeSocketFloat',1.,'1 = 有，0 = 没有')]); tm=now(b,gi); g=attr(b,'g'); bp=attr(b,'bp'); bs=attr(b,'bs'); o=attr(b,'bo','FLOAT_VECTOR'); part=attr(b,'part'); sg=part*(3.-2.*part)   # 0→0, 1→1, 2→-2（下面另算）
    def pos(t_):
        th=(.62+.06*g)*t_*bs*.98+g*1.7+bp*.12; r=21.+5.*b.sin(.23*t_+g*2.)+1.8*g; z=47.+7.*b.sin(.31*t_+g*1.9)+2.1*g; q=t_*.55+bp; rr=r+o.x+1.5*b.sin(q); return b.vec(rr*b.cos(th),rr*b.sin(th),z+o.z+1.3*b.sin(q*1.7+1.))
    p=pos(tm); v=pos(tm+.03)-p; ac=pos(tm+.15)-p*2.+pos(tm-.15); up=ac*.9+(0.,0.,1.); X=b.norm(v); Y=b.norm(b.cross(up,X)); Z=b.cross(X,Y)
    fl=b.clamp(b.sin(tm*1.3+bp*3.)*1.6+.4,0.,1.); a=.10+.75*fl*b.sin(tm*2*PI*7.2+bp*5.); wing=b.gt(part,.5); side=b.mix(1.,-1.,b.gt(part,1.5)); L=Y*(b.cos(a)*side)+Z*b.sin(a); L=b.mix(Y,L,wing); N=b.cross(X,L); # 右翼：镜像靠负缩放
    q=b.n('FunctionNodeAxesToRotation',primary_axis='X',secondary_axis='Y'); b.put(q.inputs[0],X); b.put(q.inputs[1],L*b.mix(1.,side,wing)); sc=b.vec(2.6,b.mix(2.6,2.6*side,wing),2.6)
    def cap(dt_,val,geo):
        c=b.n('GeometryNodeCaptureAttribute'); c.capture_items.new(dt_,'v'); b.t.links.new(geo,c.inputs[0]); b.put(c.inputs[1],val); return c.outputs[0],c.outputs[1]
    geo,rc=cap('ROTATION',V(b,q.outputs[0]),gi.outputs[0]); geo,s2=cap('VECTOR',sc,geo); geo=setpos(b,geo,p); geo=drop(b,geo,['g','bp','bs','bo'])
    out=instance(b,geo,coll,int_attr(b,'proto'),b.gt(F(b,gi.outputs['出现']),.5)+0.*part,rc,V(b,s2)); b.t.links.new(out,go.inputs[0]); nk.layout(t); return t
def motes(coll):
    t,b,gi,go=group('立木·浮尘',[('固定时刻','NodeSocketFloat',-1.,'同上'),('出现','NodeSocketFloat',1.,'1 = 有，0 = 没有')]); tm=now(b,gi); p=V(b,b.n('GeometryNodeInputPosition').outputs[0]); v=attr(b,'mv','FLOAT_VECTOR'); f=attr(b,'mf'); s=attr(b,'ms'); geo=setpos(b,gi.outputs[0],p+v*tm+b.vec(b.sin(.5*tm+f),b.sin(.4*tm+f),b.sin(.3*tm+f))*.03)
    out=instance(b,geo,coll,int_attr(b,'proto'),b.gt(F(b,gi.outputs['出现']),.5)+0.*f,None,b.vec(s,s,s)); b.t.links.new(out,go.inputs[0]); nk.layout(t); return t
