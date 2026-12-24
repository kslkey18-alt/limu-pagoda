# 手机成绩：用文件自带的设置，不改任何画质参数
import bpy,time,sys; s=bpy.context.scene; r=s.render; m=sys.argv[-1]; O='/data/user/0/cc.codroid/files/home/workspace/limu/pc/test/'
def go(f,name):
    s.frame_set(f); r.filepath=O+name; t=time.time(); bpy.ops.render.render(write_still=True); return time.time()-t
if m=='E':
    print('EEVEE',r.resolution_x,'×',r.resolution_y,'采样',s.eevee.taa_render_samples); print('第一张（含编译着色器） %.1f 秒'%go(1752,'b_e1752.png'),flush=True); print('同一张再渲 %.1f 秒'%go(1752,'b_e1752.png'),flush=True); T=[go(f,'b_e%d.png'%f) for f in(276,684,1032,1200,1440,1980,2232)]; print('各镜头',[round(x,1) for x in T],'平均 %.1f 秒/帧，全片 2496 帧约 %.1f 小时'%(sum(T)/len(T),sum(T)/len(T)*2496/3600),flush=True)
else: r.engine='CYCLES'; r.resolution_percentage=50; print('Cycles 960×540 采样',s.cycles.samples,'设备',s.cycles.device,'%.1f 秒'%go(1752,'b_c1752.png'),flush=True)
