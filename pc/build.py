# 总装：geo.npz + anim.npz → limu.blend
import bpy,sys,os,json,time,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE)
import nk,gn,sky,mats; nk.CAL=nk.CAL=json.load(open('cal.json')); T0=time.time()
def log(*a): print('[%.1fs]'%(time.time()-T0),*a,flush=True)
G=np.load('geo.npz'); A=np.load('anim.npz'); PI=math.pi; OUT=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'limu.blend'
bpy.ops.wm.read_factory_settings(use_empty=False)
for c in(bpy.data.objects,bpy.data.meshes,bpy.data.materials,bpy.data.lights,bpy.data.cameras,bpy.data.worlds):
    for x in list(c): c.remove(x)
sc=bpy.context.scene; sc.name='影片'; root=sc.collection
for c in list(root.children): root.children.unlink(c); bpy.data.collections.remove(c)
def coll(n,parent=root):
    c=bpy.data.collections.new(n)
    if parent is not None: parent.children.link(c)
    return c
def obj(n,data,c): o=bpy.data.objects.new(n,data); c.objects.link(o); return o
# ---------- 图、雾、天空、材质 ----------
atlas,ridge=sky.load_images(); fog=sky.fog_group(); W=sky.world(fog,atlas,ridge); sc.world=W; M={m:mats.make(m,fog) for m in mats.NAME}; log('材质',len(M))
# ---------- 零件库 ----------
V,T,NN,off=G['V'],G['T'],G['NN'],G['off']; NN=NN.reshape(-1,3,3)
def mesh(name,i,m):
    vo,nv,to,nt=off[i]; me=bpy.data.meshes.new(name); v=V[vo:vo+nv]; t=T[to:to+nt].astype(np.int32); me.vertices.add(nv); me.vertices.foreach_set('co',v.ravel()); me.loops.add(nt*3); me.loops.foreach_set('vertex_index',t.ravel()); me.polygons.add(nt); me.polygons.foreach_set('loop_start',np.arange(0,nt*3,3,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(nt,3,np.int32)); me.update(calc_edges=True); me.validate(); n=NN[to:to+nt].reshape(-1,3).astype(float); l=np.linalg.norm(n,axis=1,keepdims=True); 
    if len(me.loops)==len(n): me.normals_split_custom_set((n/np.maximum(l,1e-9)).tolist())
    else: print('  网格清理过',name,len(me.loops),len(n))
    me.materials.append(M[m]); return me
lib=coll('零件库（246 种原型）',None); LIBS=[]
for j,(i,m,n) in enumerate(zip(G['proto_mesh'],G['proto_mat'],G['proto_name'])): o=obj(str(n),mesh(str(n),i,int(m)),lib); LIBS.append(o)
ex=G['ex']; lt=coll('松（3 种）',None); lb=coll('雨燕部件',None); lm=coll('浮尘部件',None)
for k in range(3): obj(f'松{k}',mesh(f'松{k}',ex[7+k],19),lt)
obj('0燕身',mesh('燕身',ex[0],14),lb); obj('1燕翼',mesh('燕翼',ex[1],14),lb); obj('浮尘',mesh('浮尘',ex[10],15),lm); log('零件库',len(LIBS))
# ---------- 点云 + 几何节点 ----------
def points(name,pos,at,c):
    me=bpy.data.meshes.new(name); me.vertices.add(len(pos)); me.vertices.foreach_set('co',np.asarray(pos,np.float32).ravel())
    for k,(ty,v) in at.items():
        a=me.attributes.new(k,ty,'POINT'); v=np.asarray(v); f='vector' if ty=='FLOAT_VECTOR' else 'value'; a.data.foreach_set(f,v.astype(np.int32 if ty=='INT' else np.float32).ravel())
    return obj(name,me,c)
def modifier(o,tree,**kw):
    md=o.modifiers.new(tree.name,'NODES'); md.node_group=tree
    for k,v in kw.items(): md[ident(tree,k)]=v
    return md
def ident(tree,k): return next(i.identifier for i in tree.interface.items_tree if i.name==k and i.in_out=='INPUT')
cT=coll('01 塔'); n=len(G['pos']); C3=lambda *a:np.stack(a,1); far=lambda v:np.clip(v,-1e6,1e6)
tw_attr={'id':('INT',np.arange(n)),'proto':('INT',G['proto']),'quat':('QUATERNION',G['quat']),'scl':('FLOAT_VECTOR',G['scl']),'rnd':('FLOAT_VECTOR',G['rnd']),'h':('FLOAT',G['h']),'lvl':('FLOAT',G['lvl']),'open':('FLOAT',G['open']),'lvf':('FLOAT',np.interp(G['pos'][:,2],[0,4,14,22,31,39,46,67],[0,0,1,2,3,4,5,7])),
 'a_t':('FLOAT_VECTOR',far(C3(G['tShow'],G['tDep'],G['tLand']))),'a_cyl':('FLOAT_VECTOR',G['cyl'][:,:3]),'a_bob':('FLOAT_VECTOR',C3(G['bob'][:,0],G['bob'][:,1],G['cyl'][:,3])),'a_ax':('FLOAT_VECTOR',G['ax']),'a_ang':('FLOAT_VECTOR',C3(G['ang'][:,0],G['ang'][:,1],G['hop'])),'a_app':('FLOAT_VECTOR',G['app']),'a_hop':('FLOAT',G['hop']),'a_mode':('FLOAT',G['mode']),'a_ex':('FLOAT_VECTOR',C3(G['ex0'],G['ex1'],G['mode']))}
gt=gn.tower(lib); tower=points('木塔',G['pos'],tw_attr,cT); mt=modifier(tower,gt); log('塔',n,'个零件')
gr=gn.trees(lt); nt=len(G['tree_pos']); tree_at={'id':('INT',np.arange(nt)),'proto':('INT',G['tree_id']),'a_rot':('FLOAT',G['tree_rot']),'scl':('FLOAT_VECTOR',G['tree_scl']),'h':('FLOAT',G['tree_h']),'a_t':('FLOAT_VECTOR',far(C3(G['tree_show'],G['tree_hide'],G['tree_grow']))),'a_grow':('FLOAT',G['tree_grow'])}
cL=coll('02 地面与松林'); forest=points('松林',G['tree_pos'],tree_at,cL); modifier(forest,gr)
me=bpy.data.meshes.new('地面'); r=6000.; me.from_pydata([(-r,-r,0),(r,-r,0),(r,r,0),(-r,r,0)],[],[(0,1,2,3)]); me.materials.append(M[0]); land=obj('地面',me,cL)
cF=coll('03 雨燕、行人、浮尘'); nb=len(A['b_g']); rep=lambda v:np.repeat(np.asarray(v),3,0); birds=points('雨燕',np.zeros((nb*3,3)),{'id':('INT',np.arange(nb*3)),'proto':('INT',np.tile([0,1,1],nb)),'part':('FLOAT',np.tile([0,1,2],nb)),'g':('FLOAT',rep(A['b_g'])),'bp':('FLOAT',rep(A['b_p'])),'bs':('FLOAT',rep(A['b_s'])),'bo':('FLOAT_VECTOR',rep(A['b_o']))},cF); mb=modifier(birds,gn.birds(lb,nb))
nm=len(A['m_p']); motes=points('浮尘',A['m_p'],{'id':('INT',np.arange(nm)),'proto':('INT',np.zeros(nm,int)),'mv':('FLOAT_VECTOR',A['m_v']),'ms':('FLOAT',A['m_s']),'mf':('FLOAT',A['m_f'])},cF); mm=modifier(motes,gn.motes(lm))
# 行人与手提灯
from mathutils import Matrix,Quaternion,Vector
wk=Vector(A['WALK']); X=Vector((.18,1.,0)).normalized(); Z=Vector((0,0,1)); Y=Z.cross(X); Rw=Matrix((X,Y,Z)).transposed().to_quaternion(); walker=[]
for nme,k,m,p,s in(('行人',2,16,wk,1.),('行人·头',3,17,wk+Z*1.60,1.),('行人·斗笠',4,20,wk+Z*1.655,1.),('手提灯',5,18,wk+X*.42-Y*.30+Z*.95,.9),('手提灯·盖',6,20,wk+X*.42-Y*.30+Z*.95,.9)):
    o=obj(nme,mesh(nme,ex[k],m),cF); o.location=p; o.rotation_mode='QUATERNION'; o.rotation_quaternion=Rw; o.scale=(s,)*3; walker.append(o)
for o in LIBS+walker+list(lt.objects)+list(lb.objects)+list(lm.objects): o['scl']=(1.,1.,1.); o['rnd']=(.37,.52,.61); o['h']=.5; o['lvl']=0.; o['open']=0.
log('点云与角色')
# ---------- 灯 ----------
cS=coll('04 灯光'); w4=4*PI
def light(n,ty,data=None,**kw):
    d=data or bpy.data.lights.new(n,ty)
    for k,v in kw.items(): setattr(d,k,v)
    return obj(n,d,cS)
sun=light('太阳（或月亮）','SUN',angle=math.radians(1.1)); sun.rotation_mode='QUATERNION'; sun.location=(0,0,90)
spot=light('影棚主光','SPOT',spot_size=2*math.atan(3.4/60),spot_blend=.75,shadow_soft_size=60*math.tan(math.radians(6))); HP=Vector(A['HP']); stl=[light('影棚轮廓光','POINT',shadow_soft_size=.6),light('影棚补光','POINT',shadow_soft_size=1.)]
for o,p in zip(stl,A['stp']): o.location=p[:3]
ed=[bpy.data.lights.new(f'檐灯·第{i+1}层','POINT') for i in range(5)]
for i,p in enumerate(A['evp']): d=ed[i//8]; d.shadow_soft_size=.12; o=obj(f'檐灯 {i//8+1}-{i%8+1}',d,cS); o.location=p
hand=light('手提灯光','POINT',shadow_soft_size=.10); hand.location=A['hlp'][:3]; shell=[]
for i,p in enumerate(A['shp']): o=light(f'炮火光 {i+1}','POINT',shadow_soft_size=.8); o.location=p; b=obj(f'炮火 {i+1}',mesh('炮火',ex[5],18),cF); b.location=p; b.scale=(0,0,0); shell.append((o,b)); b['scl']=(1.,1.,1.); b['h']=.5
# ---------- 关键帧：能用直线代替的就删掉中间的 ----------
ST=[int(v) for v in A['start']]; EN=[int(v) for v in A['end']]; NF=EN[-1]; nk_=[0]
def simplify(y,tol):
    keep=[0]; i=0; n=len(y); 
    while i<n-1:
        lo,hi=-np.inf,np.inf; j=i+1; best=i+1
        while j<n:
            s=(y[j]-y[i])/(j-i)
            if lo<=s<=hi: best=j
            lo=max(lo,(y[j]-tol-y[i])/(j-i)); hi=min(hi,(y[j]+tol-y[i])/(j-i))
            if lo>hi: break
            j+=1
        keep.append(best); i=best
    return keep
def curve(idb,path,idx,y,tol=None,const=False):
    y=np.asarray(y,float); idb.animation_data or idb.animation_data_create(); ad=idb.animation_data; ad.action=ad.action or bpy.data.actions.new(idb.name); fc=ad.action.fcurves.new(path,index=idx) if idx is not None else ad.action.fcurves.new(path); tol=max(np.ptp(y)*8e-4,1e-7) if tol is None else tol; ks=[]; ip=[]
    if const: k=np.r_[0,np.flatnonzero(np.diff(y)!=0)+1]; ks=list(k); ip=[0]*len(k)
    else:
        for a,b in zip(ST,EN): k=[a+q for q in simplify(y[a:b],tol)]; ks+=k; ip+=[1]*(len(k)-1)+[0]      # 换镜头处不插值
    K=fc.keyframe_points; K.add(len(ks)); co=np.empty(len(ks)*2,np.float32); co[0::2]=ks; co[1::2]=y[ks]; K.foreach_set('co',co); K.foreach_set('interpolation',ip); fc.update(); nk_[0]+=len(ks); return fc
def anim(o,path,Y,tol=None,const=False):
    Y=np.asarray(Y,float)
    if Y.ndim==1: curve(o,path,None,Y,tol,const)
    else:
        for i in range(Y.shape[1]): curve(o,path,i,Y[:,i],tol,const)
def lit(d,rgb,k=w4):
    m=np.maximum(rgb.max(1),1e-9); on=rgb.max(1)>1e-7; col=np.where(on[:,None],rgb/m[:,None],1.); 
    if on.any():
        f=np.flatnonzero(on); idx=np.clip(np.searchsorted(f,np.arange(len(m))),0,len(f)-1); col=col[f[idx]]
    anim(d,'energy',rgb.max(1)*k); anim(d,'color',col,2e-3)
out=A['out']; D=A['D']; lit(sun.data,np.where(out[:,None],D,0),1.); lit(spot.data,np.where(out[:,None],0,D),w4*3600)
def aim(v):
    q=[]; p=None
    for x in v:
        k=Vector((0,0,1)).rotation_difference(Vector(x)); 
        if p is not None and p.dot(k)<0: k.negate()
        q.append(tuple(k)); p=k
    return np.array(q)
ld=A['E_ldir']; anim(sun,'rotation_quaternion',aim(ld),2e-5); spot.rotation_mode='QUATERNION'; anim(spot,'rotation_quaternion',aim(ld),2e-5); anim(spot,'location',np.array(A['HP'])+[0,-.45,.75]+ld*60,1e-3)
for i in(0,1): lit(stl[i].data,A['st'][:,i])
for i in range(5): lit(ed[i],A['ev'][:,i])
lit(hand.data,A['hl'])
for i,(o,b) in enumerate(shell): lit(o.data,A['sh'][:,i]); anim(b,'scale',np.stack([A['ss'][:,i]*k for k in(1.15,1.,.95)],1),const=True); anim(b,'hide_render',(A['ss'][:,i]<=0)*1.,const=True)
fr=np.arange(NF); t=fr/24.
for o in walker: anim(o,'hide_render',(t<88.75)*1.,const=True); anim(o,'hide_viewport',(t<88.75)*1.,const=True)
def mod(o,md,k,y,const=False): curve(o,'modifiers["%s"]["%s"]'%(md.name,ident(md.node_group,k)),None,y,None,const)
mod(birds,mb,'出现',((t>=88.75)&(t<100))*1.,True); mod(motes,mm,'出现',(t<25.4)*1.,True); mod(tower,mt,'摇摆X',A['sway'][:,0]); mod(tower,mt,'摇摆Y',A['sway'][:,1]); mod(tower,mt,'铃铛摆幅',A['bell'])
# 环境量 → 场景自定义属性
def env_props(s,get,desc=True):
    for k,(v,d) in list(sky.ENV.items())+[('camz',(10.,'相机高度（天空里的雾要用）'))]:
        x=get(k,v); s[k]=tuple(float(q) for q in x) if isinstance(v,tuple) else float(x)
        try: s.id_properties_ui(k).update(description=d,**({'min':0.,'max':8.,'soft_max':1.} if k in('age','snow','cover') else {}))
        except Exception as e: print(k,e)
env_props(sc,lambda k,v:A['E_'+k][1800]); 
for k in list(sky.ENV)+['camz']: anim(sc,'["%s"]'%k,A['E_'+k],const=False)
log('关键帧',nk_[0])
# ---------- 摄影机：一个镜头一台，时间轴标记自动切换 ----------
cC=coll('05 摄影机'); cams=[]
for i,(nme,a,b) in enumerate(zip(A['names'],ST,EN)):
    cd=bpy.data.cameras.new(f'{i+1:02d} {nme}'); c=obj(cd.name,cd,cC); cams.append(c); cd.sensor_fit='VERTICAL'; cd.sensor_height=24.; cd.clip_start=.03; cd.clip_end=20000.; cd.display_size=2.; c.rotation_mode='QUATERNION'; ad=c.animation_data_create(); ad.action=bpy.data.actions.new(c.name); f=np.arange(a,b); q=[]; p=None
    for j in f:
        k=Matrix((A['R'][j],A['U'][j],-A['F'][j])).transposed().to_quaternion(); 
        if p is not None and p.dot(k)<0: k.negate()
        q.append(tuple(k)); p=k
    def cam(idb,path,Y,tol):
        Y=np.asarray(Y,float); Y=Y[:,None] if Y.ndim==1 else Y; idb.animation_data or idb.animation_data_create(); ad=idb.animation_data; ad.action=ad.action or bpy.data.actions.new(idb.name)
        for e in range(Y.shape[1]): fc=ad.action.fcurves.new(path,index=e) if Y.shape[1]>1 else ad.action.fcurves.new(path); k=simplify(Y[:,e],tol) if tol else list(range(len(Y))); K=fc.keyframe_points; K.add(len(k)); co=np.empty(len(k)*2,np.float32); co[0::2]=a+np.array(k); co[1::2]=Y[k,e]; K.foreach_set('co',co); K.foreach_set('interpolation',[1]*len(k)); fc.update(); nk_[0]+=len(k)
    cam(c,'location',A['pos'][a:b],1e-4); cam(c,'rotation_quaternion',np.array(q),2e-6); lens=12./A['tanf'][a:b]; cam(cd,'lens',lens,1e-3); ap=A['ap'][a:b]
    if ap.max()>1e-5: cd.dof.use_dof=True; cam(cd.dof.id_data,'dof.focus_distance',A['fd'][a:b],1e-3); cam(cd,'dof.aperture_fstop',np.minimum(lens/1000/(2*np.maximum(ap,1e-6)),512.),1e-3)
    mk=sc.timeline_markers.new(c.name,frame=a); mk.camera=c
sc.camera=cams[11]; sc.frame_start=0; sc.frame_end=NF-1; sc.render.fps=24; log('摄影机',len(cams),'关键帧合计',nk_[0])
exec(open('finish.py').read())
