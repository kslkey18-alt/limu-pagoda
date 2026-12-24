# 试渲：blender -b x.blend -P shot.py -- 引擎 秒数,秒数 宽 采样 前缀
import bpy,sys,time; a=sys.argv[sys.argv.index('--')+1:]; s=bpy.context.scene; r=s.render; en,ts,w,sp,pre=a[0],a[1],int(a[2]),int(a[3]),a[4]
r.engine={'E':'BLENDER_EEVEE_NEXT','C':'CYCLES'}[en]; r.resolution_x=w; r.resolution_y=w*9//16; r.resolution_percentage=100; r.image_settings.file_format='PNG'
s.cycles.samples=sp; s.cycles.use_denoising=False; s.eevee.taa_render_samples=sp; r.use_motion_blur='M' in a[5:]; s.cycles.use_adaptive_sampling=False
for t in ts.split(','):
    t0=time.time(); f=int(round(float(t)*24)); s.frame_set(f); t1=time.time(); r.filepath='%s_%s.png'%(pre,t); bpy.ops.render.render(write_still=True); print('时刻',t,'帧',f,'机位',s.camera.name,'求值 %.1fs 渲染 %.1fs'%(t1-t0,time.time()-t1),flush=True)
