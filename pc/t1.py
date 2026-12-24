import bpy,time,numpy as np
s=bpy.context.scene; v=s.view_settings
for n in ('AgX','Filmic','Standard','ACES 2.0'):
    try: v.view_transform=n; print('有',n)
    except Exception as e: print('无',n,str(e)[:150])
v.view_transform='AgX' if 'AgX' in str(v.view_transform) or True else ''
for n in ('AgX - Medium High Contrast','AgX - Punchy','AgX - High Contrast','AgX - Base Contrast','Medium High Contrast'):
    try: v.look=n; print('look 有',n)
    except Exception as e: print('look 无',n,str(e)[-300:])
try: v.keyframe_insert('exposure',frame=1); print('曝光可以打关键帧',s.animation_data.action.fcurves[0].data_path)
except Exception as e: print('曝光不能打关键帧',e)
s.render.engine='CYCLES'; c=s.cycles
print([p.identifier for p in c.bl_rna.properties if 'denois' in p.identifier or 'device' in p.identifier])
print('GN 节点', [n for n in ('GeometryNodeInputSceneTime','FunctionNodeAxisAngleToRotation','FunctionNodeRotateRotation','FunctionNodeQuaternionToRotation','FunctionNodeRotateVector','FunctionNodeCombineTransform','GeometryNodeSetInstanceTransform','FunctionNodeAxesToRotation','GeometryNodeInstanceOnPoints') if hasattr(bpy.types,n)])
print('属性类型',[e.identifier for e in bpy.types.Attribute.bl_rna.properties['data_type'].enum_items])
print('图片打包格式测试'); im=bpy.data.images.new('t',8,8,float_buffer=True); im.pixels.foreach_set(np.full(256,2.5,np.float32)); im.pack(); print(im.packed_file.size, im.packed_file.data[:4])
print('SEQ 声音',hasattr(s,'sequence_editor'))
