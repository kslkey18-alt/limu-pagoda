# 局部试渲：-- 引擎 秒 宽 采样 输出 x0 x1 y0 y1(0..1，y 从下往上) [表达式]
import bpy,sys,time; a=sys.argv[sys.argv.index('--')+1:]; s=bpy.context.scene; r=s.render; w=int(a[2]); r.engine={'E':'BLENDER_EEVEE_NEXT','C':'CYCLES'}[a[0]]; r.resolution_x=w; r.resolution_y=w*9//16; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,a[5:9]); s.cycles.samples=int(a[3]); s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False; s.eevee.taa_render_samples=int(a[3]); r.use_motion_blur=False
s.frame_set(int(round(float(a[1])*24)))
if len(a)>9: exec(a[9])
t0=time.time(); r.filepath=a[4]; bpy.ops.render.render(write_still=True); print('渲染 %.1fs'%(time.time()-t0),flush=True)
