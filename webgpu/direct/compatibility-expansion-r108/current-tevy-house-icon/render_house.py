import bpy,sys,hashlib,json,tempfile
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;P=D.parent/'vc-r105-four-civic-gameplay-private-source/project'
sys.path.insert(0,str(D.parent/'vc-r104-native-building-portrait-studio'))
import render_buildings
render_buildings.P=P
from render_buildings import point,light,bounds,texmaterial
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=D/'tevy-timber-frame-house-lod2-standard.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src))
objs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(objs)==14
maps=[]
with tempfile.TemporaryDirectory(dir=D) as temp:
 r=P/'art/native-r82-architecture';paths=[r/'medieval_blocks_03_diff_2k.jpg.bin',r/'medieval_blocks_03_nor_gl_r82_1k.jpg.bin',r/'medieval_blocks_03_arm_r82_1k.jpg.bin']
 for m in bpy.data.materials:
  if m.name in ['stone_l2','dressed_l2']:maps.append(texmaterial(m,paths,(.5,.5),(1.,1.,1.),temp,.28))
 lo,hi,rows=bounds(objs);assert sum(x['triangles'] for x in rows)==2054
 scene=bpy.context.scene;center=(lo+hi)*.5;diam=max(hi-lo);camera=bpy.data.cameras.new('Icon Camera');cam=bpy.data.objects.new('Icon Camera',camera);scene.collection.objects.link(cam);cam.location=center+Vector((1.1,-1.7,1.65)).normalized()*diam*3;point(cam,center);cam.data.type='ORTHO';scene.camera=cam
 bpy.context.view_layer.update();inv=cam.matrix_world.inverted();pts=[inv@(o.matrix_world@v.co) for o in objs for v in o.data.vertices];span=max(max(p.x for p in pts)-min(p.x for p in pts),max(p.y for p in pts)-min(p.y for p in pts));cam.data.ortho_scale=span/.875
 shift=Vector(((max(p.x for p in pts)+min(p.x for p in pts))*.5,(max(p.y for p in pts)+min(p.y for p in pts))*.5,0.));cam.location+=cam.matrix_world.to_3x3()@shift
 light('Warm key',center+Vector((-1.4,-2.2,2.4))*diam,170*diam*diam,(1,.92,.79),1.5*diam,center);light('Cool fill',center+Vector((2.1,-1.,.8))*diam,65*diam*diam,(.78,.87,1),1.6*diam,center);light('Rim',center+Vector((.6,1.8,2.))*diam,175*diam*diam,(1,.89,.72),1.25*diam,center)
 scene.world=bpy.data.worlds.new('Studio ambient');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.21,.25,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.25
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=64;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.15
 out=D/'house.png';scene.render.filepath=str(out);bpy.ops.render.render(write_still=True)
 (D/'render-receipt.json').write_text(json.dumps({'schema':'vc-r108-current-tevy-house-original-source-icon/1','source_current_native_asset':'art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn','current_native_scene_sha256':sha(P/'art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn'),'original_current_donor_source_sha256':'be0ed9e3f126adf698ac0a1eeecc067e55adc6bba2e4dedbd607c0bdd69c328f','decoded_asset_sha256':sha(src),'actual_meshes':rows,'original_author_geometry_retained':True,'source_material_overrides':maps,'scope':'Exact current route documented original Tevy Timber Frame House LOD2 licensed donor; native packed scene repairs/merges and precise roof UV are not reproduced, studio source icon only. Current native .scn not opened/rendered. Existing native source notices identify same LOD2 donor. Existing 2K Medieval Blocks photo same native material lineage, studio UV scale only.','output_sha256':sha(out),'output_pixels':[512,512],'actual_native_raster':False,'no_upscale':True},indent=2)+'\n')
