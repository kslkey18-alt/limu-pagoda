# ---------- 渲染设置与合成器 ----------
R=sc.render; R.engine='CYCLES'; R.resolution_x,R.resolution_y=1920,1080; R.image_settings.file_format='PNG'; R.filepath='//frames/f_'; R.use_motion_blur=True; R.motion_blur_shutter=.36; R.motion_blur_position='START'; R.use_persistent_data=True
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Base Contrast'; c=sc.cycles; c.device='GPU'; c.samples=32; c.use_adaptive_sampling=False; c.use_denoising=False; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=8; c.sample_clamp_indirect=6.; c.caustics_reflective=False; c.caustics_refractive=False
e=sc.eevee; e.taa_render_samples=32; e.use_raytracing=True; W.sun_threshold=0.
def compositor(s,vig=None,bloom=None):
    """辉光（三档半径）、饱和度、暗角"""
    s.use_nodes=True; t=s.node_tree; t.nodes.clear(); L=t.links
    def N(ty,lab=None,**k):
        n=t.nodes.new(ty); n.label=lab or ''
        for a,b in k.items(): setattr(n,a,b)
        return n
    def M(op,a,b,cl=False):
        n=N('CompositorNodeMath',operation=op,use_clamp=cl)
        for i,v in enumerate((a,b)): L.new(v,n.inputs[i]) if hasattr(v,'node') else setattr(n.inputs[i],'default_value',v)
        return n.outputs[0]
    rl=N('CompositorNodeRLayers'); img=rl.outputs['Image']; sp=N('CompositorNodeSeparateColor'); L.new(img,sp.inputs[0]); mx=M('MAXIMUM',M('MAXIMUM',sp.outputs[0],sp.outputs[1]),sp.outputs[2]); u=M('MULTIPLY',M('SUBTRACT',mx,.7),1/1.7,True); k=M('MULTIPLY',M('MULTIPLY',u,u),M('SUBTRACT',3.,M('MULTIPLY',u,2.))); lim=N('CompositorNodeMixRGB','只取亮部',blend_type='MULTIPLY'); lim.inputs[0].default_value=1.; L.new(img,lim.inputs[1]); L.new(k,lim.inputs[2]); cl=N('CompositorNodeMixRGB','封顶',blend_type='DARKEN'); cl.inputs[0].default_value=1.; L.new(lim.outputs[0],cl.inputs[1]); cl.inputs[2].default_value=(24.,24.,24.,1.)
    bs=N('CompositorNodeValue','辉光强度'); bs.name='辉光强度'; bs.outputs[0].default_value=.5; cur=img
    for pc,w in((.0082,.50),(.030,.32),(.096,.22)):
        b=N('CompositorNodeBlur','辉光',filter_type='FAST_GAUSS',use_relative=True,aspect_correction='Y',factor_x=pc*100*9/16,factor_y=pc*100); L.new(cl.outputs[0],b.inputs[0]); a=N('CompositorNodeMixRGB','加辉光',blend_type='ADD'); L.new(M('MULTIPLY',bs.outputs[0],w),a.inputs[0]); L.new(cur,a.inputs[1]); L.new(b.outputs[0],a.inputs[2]); cur=a.outputs[0]
    h=N('CompositorNodeHueSat','饱和度'); h.inputs['Saturation'].default_value=1.10; L.new(cur,h.inputs['Image']); W_,H_=480,270; y,x=np.mgrid[0:H_,0:W_]; r=np.hypot(((x+.5)/W_-.5)*16/9,(y+.5)/H_-.5); q=np.clip((r-.25)/.8,0,1); q=q*q*(3-2*q); im=bpy.data.images.get('暗角') or bpy.data.images.new('暗角',W_,H_,float_buffer=True,is_data=True); px=np.ones((H_,W_,4),np.float32); px[...,:3]=q[...,None]; im.pixels.foreach_set(px.ravel()); im.update(); im.pack()
    vi=N('CompositorNodeImage','暗角',image=im); vs=N('CompositorNodeScale',space='RENDER_SIZE',frame_method='STRETCH'); L.new(vi.outputs[0],vs.inputs[0]); vv=N('CompositorNodeValue','暗角强度'); vv.name='暗角强度'; vv.outputs[0].default_value=.25; f=M('SUBTRACT',1.,M('MULTIPLY',vs.outputs[0],vv.outputs[0])); m=N('CompositorNodeMixRGB','压暗四角',blend_type='MULTIPLY'); m.inputs[0].default_value=1.; L.new(h.outputs[0],m.inputs[1]); L.new(f,m.inputs[2]); o=N('CompositorNodeComposite'); L.new(m.outputs[0],o.inputs[0])
    for n,v in((bs,bloom),(vv,vig)):
        if v is not None: curve(t,'nodes["%s"].outputs[0].default_value'%n.name,None,v)
    nk.layout(t,210,190); return t
compositor(sc,A['post'][:,3],A['post'][:,4])
# ---------- 打开时的样子：停在完工画面，从摄影机看出去 ----------
sc.render.engine='BLENDER_EEVEE_NEXT'; sc.frame_set(1752); bpy.context.view_layer.update()
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces[0]; sp.shading.type='SOLID'; sp.shading.color_type='MATERIAL'; sp.shading.show_cavity=True; sp.shading.show_shadows=True; sp.clip_end=20000.; sp.region_3d.view_perspective='CAMERA'; sp.overlay.show_relationship_lines=False; sp.overlay.show_extras=False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,OUT),compress=True); log('已保存',OUT,'%.1f MB'%(os.path.getsize(OUT)/1e6))
