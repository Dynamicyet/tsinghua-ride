"""bpy 小测试：建模 → Cycles CPU 渲染+降噪 → AO 烘焙 → 导出 GLB。输出到 logs/blender_test/"""
import bpy,time,os,json
O='logs/blender_test';os.makedirs(O,exist_ok=True);r={'version':bpy.app.version_string}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_plane_add(size=12);bpy.ops.mesh.primitive_cube_add(size=2,location=(0,0,1));c=bpy.context.object
m=bpy.data.materials.new('m');m.use_nodes=True;c.data.materials.append(m)
bpy.ops.object.light_add(type='SUN',rotation=(.9,0,.6));bpy.context.object.data.energy=3
bpy.ops.object.camera_add(location=(7,-7,5),rotation=(1.1,0,.785));s=bpy.context.scene;s.camera=bpy.context.object
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.resolution_x,s.render.resolution_y=480,270;s.render.filepath=os.path.abspath(O+'/r.png')
t=time.time();bpy.ops.render.render(write_still=True);r['render_s']=round(time.time()-t,2)
bpy.context.view_layer.objects.active=c;bpy.ops.object.select_all(action='DESELECT');c.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project();bpy.ops.object.mode_set(mode='OBJECT')
for n in(256,512):
  i=bpy.data.images.new(f'ao{n}',n,n);nd=m.node_tree.nodes.new('ShaderNodeTexImage');nd.image=i;m.node_tree.nodes.active=nd
  t=time.time();bpy.ops.object.bake(type='AO',margin=4);r[f'bake_{n}_s']=round(time.time()-t,2)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(O+'/t.glb'),use_selection=True);r['glb_bytes']=os.path.getsize(O+'/t.glb')
print('RESULT',json.dumps(r))
