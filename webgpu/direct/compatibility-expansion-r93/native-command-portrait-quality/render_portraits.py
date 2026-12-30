"""Offline licensed actual source model studio icon renders, not gameplay frames."""
import bpy, mathutils,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
W=D.parent; P=W/'vc-r92-four-contact-courtyard-aim-source/project'
MODELS={
 'villager':(Path('/tmp/vc-r55-prep/character-art/source-viking-farmer.glb'),'Idle'),
 'spearman':(P/'art/frontier_units/spearman-role-art.glb','idle'),
 'archer':(P/'art/frontier_units/archer-role-art.glb','idle')
}
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def point(obj,at):obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler()
def light(n,loc,power,color,size,at):
 data=bpy.data.lights.new(n,'AREA');data.energy=power;data.color=color;data.shape='DISK';data.size=size
 obj=bpy.data.objects.new(n,data);bpy.context.collection.objects.link(obj);obj.location=loc;point(obj,at)
def apply_cloth():
 linen=bpy.data.images.load(str(D/'source-temp/linen.png'));normal=bpy.data.images.load(str(D/'source-temp/linen-normal.jpg'));normal.colorspace_settings.name='Non-Color'
 for mat in bpy.data.materials:
  if mat.name not in ['Wool_Cream','Wool_Green']:continue
  mat.use_nodes=True;ns=mat.node_tree.nodes;ls=mat.node_tree.links
  p=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
  for socket in [p.inputs['Base Color'],p.inputs['Normal']]:
   for l in list(socket.links):ls.remove(l)
  t=ns.new('ShaderNodeTexImage');t.image=linen
  mul=ns.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
  # Source native field tint in linear color; meaningful weave, not
  # enlarging a prior icon or assigning invented UVs.
  mul.inputs[2].default_value=(.188,.279,.270,1) if mat.name=='Wool_Cream' else (.061,.094,.112,1)
  ls.new(t.outputs['Color'],mul.inputs[1]);ls.new(mul.outputs['Color'],p.inputs['Base Color'])
  q=ns.new('ShaderNodeTexImage');q.image=normal;n=ns.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.40
  ls.new(q.outputs['Color'],n.inputs['Color']);ls.new(n.outputs['Normal'],p.inputs['Normal'])
  p.inputs['Metallic'].default_value=0.;p.inputs['Roughness'].default_value=.95
def render(name,path,clip):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(path))
 scene=bpy.context.scene;scene.render.fps=30
 # Exact existing source authored pose, not invented action.
 arms=[o for o in scene.objects if o.type=='ARMATURE']
 actions=[a for a in bpy.data.actions if a.name.casefold()==clip.casefold() or a.name.casefold().startswith(clip.casefold()+'_')]
 if not arms or not actions:raise RuntimeError((name,[a.name for a in bpy.data.actions]))
 act=actions[0]
 for arm in arms:
  arm.animation_data_create()
  for t in arm.animation_data.nla_tracks:t.mute=True
  arm.animation_data.action=act
 frame=int(act.frame_range[0]+(act.frame_range[1]-act.frame_range[0])*.35);scene.frame_set(frame);bpy.context.view_layer.update()
 if name=='villager':apply_cloth()
 if name in ['archer','spearman']:
  for mat in bpy.data.materials:
   if mat.name=='team_blue' and mat.use_nodes:
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.088,.208,.25,1)
 deps=bpy.context.evaluated_depsgraph_get();lo=Vector((1e9,1e9,1e9));hi=-lo;meshrows=[]
 for obj in scene.objects:
  if obj.type!='MESH' or obj.find_armature() is None:continue
  e=obj.evaluated_get(deps);mesh=e.to_mesh()
  for v in mesh.vertices:
   p=e.matrix_world@v.co
   lo=Vector(tuple(min(a,b) for a,b in zip(lo,p)));hi=Vector(tuple(max(a,b) for a,b in zip(hi,p)))
  mesh.calc_loop_triangles();meshrows.append({'name':obj.name,'triangles':len(mesh.loop_triangles)})
  e.to_mesh_clear()
 assert len(meshrows)==1 and meshrows[0]['triangles']>1000
 height=hi.z-lo.z;center=(lo+hi)*.5
 # Same studio visual language, crop upper-body on exact model to make
 # commands legible at 36px; no image scaling/upscaling.
 at=Vector((0.,0.,lo.z+height*.72))
 direction=Vector((.9,-2.7,.55)).normalized()
 cam_data=bpy.data.cameras.new('Portrait Camera');cam=bpy.data.objects.new('Portrait Camera',cam_data);scene.collection.objects.link(cam)
 cam.location=at+direction*height*3.0;point(cam,at);cam.data.type='ORTHO';cam.data.ortho_scale=height*.80;scene.camera=cam
 H=height
 light('Warm key',at+Vector((-1.4,-2.2,2.4))*H,170*H*H,(1,.90,.77),1.5*H,at)
 light('Cool fill',at+Vector((2.1,-1.0,.8))*H,85*H*H,(.72,.85,1),1.7*H,at)
 light('Rim',at+Vector((.6,1.8,2.0))*H,215*H*H,(1,.87,.63),1.25*H,at)
 scene.world=bpy.data.worlds.new('Studio ambient');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.20,.24,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.25
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=48;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=2
 scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.film_transparent=True
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.view_settings.view_transform='AgX'
 out=D/'ui/portraits/r93'/f'{name}.png';scene.render.filepath=str(out);bpy.ops.render.render(write_still=True)
 return {'source':str(path.relative_to(W)) if path.is_relative_to(W) else path.name,'source_sha256':h(path),'actual_model_pose':act.name,'frame':frame,'output_sha256':h(out),'actual_meshes':meshrows,'bounds':[list(lo),list(hi)],'studio_camera_direction':list(direction),'output_pixels':[512,512],'no_upscale':True,'not_native_gameplay_capture':True}
if __name__=='__main__':
 results={}
 for name,(path,clip) in MODELS.items():
  results[name]=render(name,path,clip)
  (D/'render-receipt.json').write_text(json.dumps(results,sort_keys=True,indent=2)+'\n')
