import bpy,sys,json,numpy as np; sys.path.insert(0,'.'); import nk
rng=np.random.default_rng(1); N=120000; P=rng.uniform(-60,60,(N,3)).astype(np.float32)
def hu(p):
    p=p.astype(np.int64)&0xFFFFFFFF; h=((p[:,0]*0x8da6b343)^(p[:,1]*0xd8163841)^(p[:,2]*0xcb1ab31f))&0xFFFFFFFF; h^=h>>13; h=h*0x9E3779B1&0xFFFFFFFF; h^=h>>15; h=h*0x85ebca6b&0xFFFFFFFF; return ((h^(h>>16))>>8)/16777216.
def vn(x):
    i=np.floor(x); f=x-i; f=f*f*(3-2*f); r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+hu(i+[a,b,c])*(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
    return r
def fbm(p,o):
    a,s=.5,0
    for _ in range(o): s=s+a*vn(p); p=p*2.03+[17.1,9.2,5.7]; a*=.5
    return s
me=bpy.data.meshes.new('p'); me.from_pydata(P.tolist(),[],[]); ob=bpy.data.objects.new('p',me); bpy.context.collection.objects.link(ob)
t=bpy.data.node_groups.new('g','GeometryNodeTree'); t.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); t.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); b=nk.B(t); gi=b.n('NodeGroupInput'); go=b.n('NodeGroupOutput'); pos=nk.V(b,b.n('GeometryNodeInputPosition').outputs[0]); g=gi.outputs[0]
for o in range(1,7):
    st=b.n('GeometryNodeStoreNamedAttribute',data_type='FLOAT',domain='POINT'); st.inputs['Name'].default_value='f%d'%o; b.put(st.inputs['Value'],b.fbm(pos,o)); b.t.links.new(g,st.inputs[0]); g=st.outputs[0]
b.t.links.new(g,go.inputs[0]); md=ob.modifiers.new('g','NODES'); md.node_group=t
e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; cal={}
for o in range(1,7):
    a=np.zeros(N,np.float32); e.attributes['f%d'%o].data.foreach_get('value',a); r=fbm(P.astype(float),o); k=r.std()/a.std(); c=r.mean()-k*a.mean(); cal['fbm%d'%o]=(float(k),float(c)); q=[5,25,50,75,95]; print('倍频',o,'原 均值%.3f 标差%.3f'%(r.mean(),r.std()),np.percentile(r,q).round(3),'| Blender 均值%.3f 标差%.3f'%(a.mean(),a.std()),'校准后',np.percentile(a*k+c,q).round(3))
r=vn(P.astype(float)); a=np.zeros(N,np.float32); e.attributes['f1'].data.foreach_get('value',a); k=r.std()/a.std(); cal['vn']=(float(k),float(r.mean()-k*a.mean())); json.dump(cal,open('cal.json','w')); print(cal)
