"""Offline source-only 512 action artwork from actual R105 native assets."""
import bpy,sys,math,hashlib,json
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent/'vc-r105-four-civic-gameplay-private-source/project'
sys.path.insert(0,str(D.parent/'vc-r104-native-building-portrait-studio'))
from render_buildings import point,light,bounds
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(path):
 bpy.ops.import_scene.gltf(filepath=str(path))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def tint(mat,color,roughness=None,normal_strength=None):
 if not mat.use_nodes:return
 n=mat.node_tree.nodes;l=mat.node_tree.links;bs=next(x for x in n if x.type=='BSDF_PRINCIPLED')
 bc=bs.inputs['Base Color'];link=list(bc.links)
 if link:
  old=link[0].from_socket;l.remove(link[0]);mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;mul.inputs[2].default_value=(*color,1.);l.new(old,mul.inputs[1]);l.new(mul.outputs['Color'],bc)
 else:
  before=tuple(bc.default_value);bc.default_value=tuple(before[i]*color[i] for i in range(3))+(before[3],)
 if roughness is not None:
  for link in list(bs.inputs['Roughness'].links):l.remove(link)
  bs.inputs['Roughness'].default_value=roughness
 if normal_strength is not None:
  for node in n:
   if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=normal_strength
def farm_ground():
 # Exact native PlaneMesh 3.90x2.90 at y=.045, Blender z up.
 bpy.ops.mesh.primitive_plane_add(size=2.,location=(0,0,.045));o=bpy.context.object;o.name='Native exact photographed cultivated furrows';o.scale=(1.95,1.45,1.)
 m=bpy.data.materials.new('Native source furrows');m.use_nodes=True;o.data.materials.append(m);n=m.node_tree.nodes;l=m.node_tree.links;bs=next(x for x in n if x.type=='BSDF_PRINCIPLED')
 base=P/'art/settlement/realm-furrows-diffuse.jpg';norm=P/'art/settlement/realm-furrows-normal.jpg'
 img=n.new('ShaderNodeTexImage');img.image=bpy.data.images.load(str(base));mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;mul.inputs[2].default_value=(1.06,1.01,.92,1.);l.new(img.outputs['Color'],mul.inputs[1]);l.new(mul.outputs['Color'],bs.inputs['Base Color'])
 im=n.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(norm));im.image.colorspace_settings.name='Non-Color';nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.28;l.new(im.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
 bs.inputs['Roughness'].default_value=.96;bs.inputs['Metallic'].default_value=0.
 return o,{'diffuse':sha(base),'normal':sha(norm)}
def farm_alpha_mask(mat):
 # Exact source glTF alpha MASK .5 in Cycles; preserve image alpha, no
 # invented wheat blades or enlarged old icon.
 mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;bs=next(x for x in n if x.type=='BSDF_PRINCIPLED');alpha=bs.inputs['Alpha'];links=list(alpha.links)
 if not links:raise RuntimeError('actual source alpha missing')
 old=links[0].from_socket;l.remove(links[0]);cmp=n.new('ShaderNodeMath');cmp.operation='GREATER_THAN';cmp.inputs[1].default_value=.5;l.new(old,cmp.inputs[0]);l.new(cmp.outputs[0],alpha)
def render(role):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 paths={};scope={}
 if role=='farm':
  src=P/'art/settlement/realm-drilled-wheat.glb';objs=load(src);assert len(objs)==1;objs[0].data.calc_loop_triangles();assert len(objs[0].data.loop_triangles)==252
  for mat in objs[0].data.materials:tint(mat,(.86,.92,.78),.91,.34);farm_alpha_mask(mat)
  # True native alpha cards don't cast excessive fake shadows. Cycles
  # studio disables shadow for canopy, matching runtime draw semantics.
  objs[0].visible_shadow=False
  ground,pins=farm_ground();objs.append(ground);paths.update(pins);scope={'actual_wheat_triangles':252,'actual_alpha_mask':.5,'native_soil_dimensions':[3.9,2.9],'native_soil_height':.045,'scope':'exact authored wheat row patch and scanned native soil bed only; outer occupied headland omitted from command emblem'}
 else:
  src=P/'art/settlement/storehouse.glb';objs=load(src);assert len(objs)==1 and len(objs[0].data.materials)==6
  for mat in objs[0].data.materials:
   if mat.name.split('.')[0]=='Tile_Red':tint(mat,(.82,.88,.96))
  scope={'scope':'exact existing native authored GranaryBody 6 surfaces, original source material; native Warden roof tint'}
 paths[str(src.relative_to(P))]=sha(src)
 lo,hi,rows=bounds(objs);center=(lo+hi)*.5;extent=hi-lo;diam=max(extent)
 scene=bpy.context.scene;camera=bpy.data.cameras.new('Source Icon Camera');cam=bpy.data.objects.new('Source Icon Camera',camera);scene.collection.objects.link(cam)
 direction=Vector((1.1,-1.7,1.65 if role=='storehouse' else 2.2)).normalized();cam.location=center+direction*diam*3;point(cam,center);cam.data.type='ORTHO';scene.camera=cam
 bpy.context.view_layer.update();inv=cam.matrix_world.inverted();pts=[inv@(o.matrix_world@v.co) for o in objs for v in o.data.vertices];span=max(max(p.x for p in pts)-min(p.x for p in pts),max(p.y for p in pts)-min(p.y for p in pts));cam.data.ortho_scale=span/.875
 shift=Vector(((max(p.x for p in pts)+min(p.x for p in pts))*.5,(max(p.y for p in pts)+min(p.y for p in pts))*.5,0.));cam.location+=cam.matrix_world.to_3x3()@shift
 light('Warm key',center+Vector((-1.4,-2.2,2.4))*diam,170*diam*diam,(1,.92,.79),1.5*diam,center);light('Cool fill',center+Vector((2.1,-1.,.8))*diam,65*diam*diam,(.78,.87,1),1.6*diam,center);light('Rim',center+Vector((.6,1.8,2.))*diam,175*diam*diam,(1,.89,.72),1.25*diam,center)
 scene.world=bpy.data.worlds.new('Studio ambient');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.21,.25,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.25
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=64;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=2
 scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.15
 out=D/'asset-studio'/(role+'.png');scene.render.filepath=str(out);bpy.ops.render.render(write_still=True)
 return {'source_paths_sha256':paths,'actual_meshes':rows,'scope':scope,'output_sha256':sha(out),'output_pixels':[512,512],'not_native_gameplay_capture':True,'no_upscale':True}
result={}
for role in ['storehouse','farm']:
 result[role]=render(role);(D/'asset-studio/render-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
