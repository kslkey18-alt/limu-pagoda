import bpy,sys,time
print('版本',bpy.app.version_string,'构建',bpy.app.build_platform,bpy.app.build_commit_date)
print('引擎',[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] if 'engine' in bpy.types.RenderSettings.bl_rna.properties else '')
for n in ('cycles','ocio','oiio','compositor_cpu','openvdb','sdl','alembic','usd','codec_ffmpeg'):
    print(n,getattr(bpy.app.build_options,n,'?'),end=' ')
print()
try:
    import cycles; bpy.context.scene.render.engine='CYCLES'; print('Cycles 可用'); c=bpy.context.scene.cycles; print('降噪',[e.identifier for e in c.bl_rna.properties['denoiser'].enum_items] )
except Exception as e: print('Cycles 不可用',e)
import _cycles; print('embree',_cycles.with_embree,'oidn',getattr(_cycles,'with_openimagedenoise',None),'osl',_cycles.with_osl)
import numpy; print('numpy',numpy.__version__,'python',sys.version.split()[0])
print('视图变换',[e.identifier for e in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items][:20], [e.identifier for e in bpy.types.ColorManagedViewSettings.bl_rna.properties['look'].enum_items][:20])
