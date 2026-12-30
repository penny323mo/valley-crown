"""Distinct barracks refinement: actual source native gate and two piers.
Uses exact existing authored geometry and source-native fit, no synthetic gate.
"""
import sys,math,json,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_buildings import *
C=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
def fit(obj,dimensions=None,scale=None,offset=(0,0,0),rotate=0.):
 obj.parent=None
 p=[god(v.co) for v in obj.data.vertices];lo=Vector(tuple(min(v[k] for v in p) for k in range(3)));hi=Vector(tuple(max(v[k] for v in p) for k in range(3)));anchor=Vector(((lo.x+hi.x)*.5,lo.y,(lo.z+hi.z)*.5))
 sc=Vector((scale,scale,scale)) if scale is not None else Vector(tuple(dimensions[k]/(hi[k]-lo[k]) for k in range(3)))
 basis=Matrix.Rotation(rotate,3,'Y')@Matrix.Diagonal(sc)
 translation=Vector(offset)-basis@anchor
 m=(C@basis@C.transposed()).to_4x4();m.translation=C@translation;obj.matrix_world=m
 return {'source_local_bounds':[list(lo),list(hi)],'native_scale':list(sc),'native_rotation_y_degrees':math.degrees(rotate),'native_offset':list(offset)}
def exact_object(path,name):
 imported=load(path);matches=[x for x in imported if x.type=='MESH' and x.name==name]
 assert len(matches)==1,(name,[x.name for x in imported if x.type=='MESH'])
 wanted=matches[0];wanted.parent=None
 for x in imported:
  if x!=wanted:bpy.data.objects.remove(x,do_unlink=True)
 return wanted
bpy.ops.wm.read_factory_settings(use_empty=True)
source=P/'art/settlement/barracks.glb';body=exact_object(source,'Tithe_Barn')
fitrows={'body':fit(body,scale=.145)}
gate_src=P/'art/fort/fort.gltf';gate=exact_object(gate_src,'wall_thin_gate_01');fitrows['gate']=fit(gate,dimensions=(.25,.96,.98),offset=(0,.01,.755),rotate=math.pi/2)
pier_src=P/'art/fort/fort_curtain_bastion.gltf';left=exact_object(pier_src,'modular_fort_01_wall_thick_end_01');fitrows['left_pier']=fit(left,dimensions=(.32,.80,.26),offset=(-.655,.01,.74))
right=left.copy();right.data=left.data;bpy.context.collection.objects.link(right);right.name='Native source right portal pier';fitrows['right_pier']=fit(right,dimensions=(.32,.80,.26),offset=(.655,.01,.74))
objs=[body,gate,left,right]
with tempfile.TemporaryDirectory(dir=D) as temp:
 maps=configure_hall('barracks',temp)
 for mat in set(m for o in [gate,left,right] for m in o.data.materials if m is not None):maps.append(texmaterial(mat,band('stone'),(.43,.43),(1.06,1.03,.97),temp,.14))
 lo,hi,rows=bounds(objs);center=(lo+hi)*.5;diam=max(hi-lo)
 scene=bpy.context.scene;camera=bpy.data.cameras.new('Icon Camera');cam=bpy.data.objects.new('Icon Camera',camera);scene.collection.objects.link(cam)
 direction=Vector((1.05,-1.75,1.30)).normalized();cam.location=center+direction*diam*3.;point(cam,center);cam.data.type='ORTHO';scene.camera=cam
 bpy.context.view_layer.update();inv=cam.matrix_world.inverted();pts=[inv@(o.matrix_world@v.co) for o in objs for v in o.data.vertices];span=max(max(p.x for p in pts)-min(p.x for p in pts),max(p.y for p in pts)-min(p.y for p in pts));cam.data.ortho_scale=span/.875
 shift=Vector(((max(p.x for p in pts)+min(p.x for p in pts))*.5,(max(p.y for p in pts)+min(p.y for p in pts))*.5,0.));cam.location+=cam.matrix_world.to_3x3()@shift
 light('Warm key',center+Vector((-1.4,-2.2,2.4))*diam,170*diam*diam,(1,.92,.79),1.5*diam,center);light('Cool fill',center+Vector((2.1,-1.,.8))*diam,65*diam*diam,(.78,.87,1),1.6*diam,center);light('Rim',center+Vector((.6,1.8,2.))*diam,175*diam*diam,(1,.89,.72),1.25*diam,center)
 scene.world=bpy.data.worlds.new('Studio ambient');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.21,.25,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.25
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=64;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=2
 scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.35
 out=D/'barracks-refined/barracks.png';scene.render.filepath=str(out);bpy.ops.render.render(write_still=True)
 result={'source_paths':{str(p.relative_to(P)):sha(p) for p in [source,gate_src,pier_src,P/'art/fort/modular_fort_01.bin']},'actual_meshes':rows,'exact_native_fit':fitrows,'source_material_overrides':maps,'scope':'authored hall body, native guard portal and two native stone piers; original signal cote and gable heraldry absent from icon','output_sha256':sha(out),'output_pixels':[512,512],'no_upscale':True,'not_native_gameplay_capture':True}
 (D/'barracks-refined/receipt.json').write_text(json.dumps(result,indent=2)+'\n')
