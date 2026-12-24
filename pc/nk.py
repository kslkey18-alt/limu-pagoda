# 节点小工具：用普通算式直接搭 Blender 节点（着色器与几何节点通用）
import bpy
def _is(x): return isinstance(x,(F,V))
class B:
    """一棵节点树的搭建器"""
    def __init__(s,tree): s.t=tree; s.c={}; s.lab=None; s.made=[]
    def n(s,ty,**kw):
        x=s.t.nodes.new(ty); s.made.append(x)
        for k,v in kw.items(): setattr(x,k,v)
        if s.lab: x.label=s.lab
        return x
    def put(s,sock,v):
        if v is None: return
        if isinstance(v,(F,V)): s.t.links.new(v.s,sock)
        elif isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,sock)
        elif isinstance(v,(tuple,list)):
            d=sock.default_value; L=len(d); sock.default_value=(tuple(v)+(1.,))[:L] if len(v)<L else tuple(v)[:L]
        else:
            try: sock.default_value=v
            except TypeError: sock.default_value=(v,)*len(sock.default_value)
    # ---- 数学 ----
    def m(s,op,*a,clamp=False):
        if not any(_is(x) for x in a): raise ValueError('常数运算应在 Python 里算')
        k=(op,clamp)+tuple(id(x.s) if _is(x) else x for x in a)
        if k in s.c: return s.c[k]
        q=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); [s.put(q.inputs[i],x) for i,x in enumerate(a)]; r=F(s,q.outputs[0]); r.keep=a; s.c[k]=r; return r
    def vm(s,op,*a,out=0,scale=None):
        k=('v',op,out,id(scale.s) if _is(scale) else scale)+tuple(id(x.s) if _is(x) else x for x in a)
        if k in s.c: return s.c[k]
        q=s.n('ShaderNodeVectorMath',operation=op); [s.put(q.inputs[i],x) for i,x in enumerate(a)]
        if scale is not None: s.put(q.inputs['Scale'],scale)
        r=(F if out==1 else V)(s,q.outputs[out]); r.keep=(a,scale); s.c[k]=r; return r
    def sin(s,x): return s.m('SINE',x)
    def cos(s,x): return s.m('COSINE',x)
    def exp(s,x): return s.m('EXPONENT',x)
    def sqrt(s,x): return s.m('SQRT',x)
    def abs(s,x): return s.m('ABSOLUTE',x)
    def pow(s,x,y): return s.m('POWER',x,y)
    def min(s,x,y): return s.m('MINIMUM',x,y)
    def max(s,x,y): return s.m('MAXIMUM',x,y)
    def floor(s,x): return s.vm('FLOOR',x) if isinstance(x,V) else s.m('FLOOR',x)
    def fract(s,x): return s.vm('FRACTION',x) if isinstance(x,V) else s.m('FRACT',x)
    def atan2(s,y,x): return s.m('ARCTAN2',y,x)
    def sat(s,x): return s.m('MULTIPLY',x,1.0,clamp=True)
    def clamp(s,x,a,b): return s.min(s.max(x,a),b)
    def lt(s,a,b): return s.m('LESS_THAN',a,b)
    def gt(s,a,b): return s.m('GREATER_THAN',a,b)
    def mix(s,a,b,t):
        vec=isinstance(a,(V,tuple,list)) or isinstance(b,(V,tuple,list)); q=s.n('ShaderNodeMix',data_type='VECTOR' if vec else 'FLOAT',clamp_factor=True); s.put(q.inputs[0],t); i=4 if vec else 2; s.put(q.inputs[i],a); s.put(q.inputs[i+1],b); return V(s,q.outputs[1]) if vec else F(s,q.outputs[0])
    def ss(s,a,b,x):
        """smoothstep(a,b,x)，a、b 可以是节点；a>b 时反向"""
        q=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP',clamp=True); s.put(q.inputs[0],x); s.put(q.inputs[1],a); s.put(q.inputs[2],b); q.inputs[3].default_value=0; q.inputs[4].default_value=1; return F(s,q.outputs[0])
    def lin(s,a,b,x,c=0.,d=1.,clamp=True):
        q=s.n('ShaderNodeMapRange',interpolation_type='LINEAR',clamp=clamp); [s.put(q.inputs[i],v) for i,v in enumerate((x,a,b,c,d))]; return F(s,q.outputs[0])
    def vec(s,x,y,z):
        q=s.n('ShaderNodeCombineXYZ'); [s.put(q.inputs[i],v) for i,v in enumerate((x,y,z))]; return V(s,q.outputs[0])
    def sep(s,v):
        k=('sep',id(v.s))
        if k not in s.c: q=s.n('ShaderNodeSeparateXYZ'); s.put(q.inputs[0],v); s.c[k]=[F(s,o) for o in q.outputs]; s.c[k][0].keep=v
        return s.c[k]
    def dot(s,a,b): return s.vm('DOT_PRODUCT',a,b,out=1)
    def cross(s,a,b): return s.vm('CROSS_PRODUCT',a,b)
    def len(s,a): return s.vm('LENGTH',a,out=1)
    def norm(s,a): return s.vm('NORMALIZE',a)
    # ---- 噪声：按原着色器“数值噪声”的均值和幅度校准过 ----
    CAL=None
    def fbm(s,v,o,w=None):
        q=s.n('ShaderNodeTexNoise',noise_dimensions='4D' if w is not None else '3D'); s.put(q.inputs['Vector'],v); q.inputs['Scale'].default_value=1; q.inputs['Detail'].default_value=o-1; q.inputs['Roughness'].default_value=.5; q.inputs['Lacunarity'].default_value=2.03; q.inputs['Distortion'].default_value=0
        if w is not None: s.put(q.inputs['W'],w)
        k,c=CAL['fbm%d'%o]; return F(s,q.outputs[0])*k+c
    def vn(s,v):
        """单层数值噪声，0..1"""
        q=s.n('ShaderNodeTexNoise',noise_dimensions='3D'); s.put(q.inputs['Vector'],v); q.inputs['Scale'].default_value=1; q.inputs['Detail'].default_value=0; q.inputs['Roughness'].default_value=.5; q.inputs['Distortion'].default_value=0; k,c=CAL['vn']; return F(s,q.outputs[0])*k+c
    def white(s,v,color=False):
        q=s.n('ShaderNodeTexWhiteNoise',noise_dimensions='3D'); s.put(q.inputs['Vector'],v); return V(s,q.outputs[1]) if color else F(s,q.outputs[0])
CAL={'fbm%d'%i:(1.,0.) for i in range(1,8)}; CAL['vn']=(1.,0.)
class F:
    def __init__(s,b,sock): s.b=b; s.s=sock
    def __add__(s,o): return s.b.vm('ADD',s,o) if isinstance(o,V) else s if (not _is(o) and o==0) else s.b.m('ADD',s,o)
    __radd__=__add__
    def __sub__(s,o): return s.b.m('SUBTRACT',s,o)
    def __rsub__(s,o): return s.b.m('SUBTRACT',o,s)
    def __mul__(s,o): return s.b.vm('SCALE',o,scale=s) if isinstance(o,(V,tuple)) else s if (not _is(o) and o==1) else s.b.m('MULTIPLY',s,o)
    __rmul__=__mul__
    def __truediv__(s,o): return s.b.m('DIVIDE',s,o)
    def __rtruediv__(s,o): return s.b.m('DIVIDE',o,s)
    def __neg__(s): return s.b.m('MULTIPLY',s,-1.)
class V:
    def __init__(s,b,sock): s.b=b; s.s=sock
    def __add__(s,o): return s.b.vm('ADD',s,o)
    __radd__=__add__
    def __sub__(s,o): return s.b.vm('SUBTRACT',s,o)
    def __rsub__(s,o): return s.b.vm('SUBTRACT',o,s)
    def __mul__(s,o): return s.b.vm('MULTIPLY',s,o) if isinstance(o,(V,tuple,list)) else s.b.vm('SCALE',s,scale=o)
    __rmul__=__mul__
    def __truediv__(s,o): return s.b.vm('DIVIDE',s,o) if isinstance(o,(V,tuple,list)) else s.b.vm('SCALE',s,scale=1./o)
    @property
    def x(s): return s.b.sep(s)[0]
    @property
    def y(s): return s.b.sep(s)[1]
    @property
    def z(s): return s.b.sep(s)[2]
def layout(tree,dx=190,dy=165):
    """按依赖深度自动排开，编辑器里看得清"""
    import collections
    ins=collections.defaultdict(list); 
    for l in tree.links: ins[l.to_node.name].append(l.from_node.name)
    outs=[n for n in tree.nodes if not any(l.from_node==n for l in tree.links)] if len(tree.nodes)<60 else None
    dep={}; ch=collections.defaultdict(list); indeg=collections.Counter()
    for l in tree.links: ch[l.from_node.name].append(l.to_node.name); indeg[l.to_node.name]+=1
    to=collections.defaultdict(int); order=[]; q=collections.deque([n.name for n in tree.nodes if indeg[n.name]==0]); seen=collections.Counter()
    while q:
        a=q.popleft(); order.append(a)
        for c in ch[a]:
            seen[c]+=1
            if seen[c]==indeg[c]: q.append(c)
    for a in reversed(order): dep[a]=max([dep.get(c,0)+1 for c in ch[a]] or [0])
    row=collections.Counter()
    for a in reversed(order): n=tree.nodes[a]; d=dep[a]; n.location=(-d*dx,-row[d]*dy); row[d]+=1; n.hide=n.bl_idname in('ShaderNodeMath','ShaderNodeVectorMath')
