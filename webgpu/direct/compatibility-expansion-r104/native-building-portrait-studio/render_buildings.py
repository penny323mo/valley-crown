"""Offline source-only actual licensed building art, not gameplay screenshots."""
import bpy,bmesh,json,math,hashlib,tempfile,shutil
from mathutils import Vector,Matrix
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent; P=D.parent/'vc-r102-four-lush-continuous-private-source/project'
OUT=D/'ui/portraits/r104'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def god(v):return Vector((v.x,v.z,-v.y))
def blend(v):return Vector((v.x,-v.z,v.y))
def point(obj,at):obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler()
def load(p):
 before=set(bpy.context.scene.objects)
 bpy.ops.import_scene.gltf(filepath=str(p))
 return [o for o in bpy.context.scene.objects if o not in before]
def image(src,temp,rotate=False):
 # Existing raw native source suffix .bin only. Studio copies for Blender
 # decoding, exact source digest is recorded. Clay rotation mirrors native.
 if src.suffix=='.bin':
  dst=Path(temp)/src.name.removesuffix('.bin')
  if rotate:
   im=Image.open(src).transpose(Image.Transpose.ROTATE_270);dst=dst.with_suffix('.png');im.save(dst)
  else:shutil.copyfile(src,dst)
 else:dst=src
 return bpy.data.images.load(str(dst),check_existing=True)
def texmaterial(mat,paths,scale,tint,temp,normal_scale=.32,rotate=False):
 mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links
 bs=next(x for x in n if x.type=='BSDF_PRINCIPLED')
 for sock in [bs.inputs['Base Color'],bs.inputs['Normal'],bs.inputs['Roughness']]:
  for link in list(sock.links):l.remove(link)
 coord=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(*scale,1.);l.new(coord.outputs['UV'],mapping.inputs[0])
 imgs=[]
 for role,path in zip(['diff','normal','arm'],paths):
  i=image(path,temp,rotate and role=='diff')
  if role!='diff':i.colorspace_settings.name='Non-Color'
  t=n.new('ShaderNodeTexImage');t.image=i;t.extension='REPEAT';l.new(mapping.outputs['Vector'],t.inputs['Vector']);imgs.append(t)
 mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;mul.inputs[2].default_value=(*tint,1.);l.new(imgs[0].outputs['Color'],mul.inputs[1]);l.new(mul.outputs['Color'],bs.inputs['Base Color'])
 nor=n.new('ShaderNodeNormalMap');nor.inputs['Strength'].default_value=normal_scale;l.new(imgs[1].outputs['Color'],nor.inputs['Color']);l.new(nor.outputs['Normal'],bs.inputs['Normal'])
 sep=n.new('ShaderNodeSeparateColor');l.new(imgs[2].outputs['Color'],sep.inputs['Color']);l.new(sep.outputs['Green'],bs.inputs['Roughness'])
 bs.inputs['Metallic'].default_value=0.
 return {'role':mat.name,'source_sha256':[sha(p) for p in paths],'source_paths':[str(p.relative_to(P)) for p in paths],'uv_scale':list(scale),'clay_diff_rotate_cw90':rotate}
def band(n):
 root=P/'art/native-r80-paid-halls'
 if n=='timber':return [root/'medieval_wood_diff_2k.jpg.bin',root/'medieval_wood_nor_gl_r66_1k.jpg.bin',root/'medieval_wood_arm_r66_1k.jpg.bin']
 if n=='slate':return [root/'roof_slates_02_diff_2k.jpg.bin',root/'roof_slates_02_nor_gl_r66_1k.jpg.bin',root/'roof_slates_02_arm_r66_1k.jpg.bin']
 if n=='clay':
  root=P/'art/native-r82-architecture';return [root/'clay_roof_tiles_02_diff_2k.jpg.bin',root/'clay_roof_tiles_02_nor_gl_r82_cw90_1k.jpg.bin',root/'clay_roof_tiles_02_arm_r82_cw90_1k.jpg.bin']
 # Existing official modular-fort texture family used in native stone
 # source lineage. Exact source photographic 2K, not native .res pixels.
 root=P/'art/native-r70-hd';return [root/'modular_fort_01_wall_diff_2k.jpg.bin',root/'modular_fort_01_wall_nor_gl_derived_1k.png.bin',root/'modular_fort_01_wall_arm_derived_1k.png.bin']
def configure_hall(kind,temp):
 rows=[]
 for mat in bpy.data.materials:
  name=mat.name.split('.')[0]
  if kind=='barracks' and name in ['Stone','Stone_Trim']:rows.append(texmaterial(mat,band('stone'),(.43,.43),(1.06,1.03,.97),temp,.14))
  elif kind=='barracks' and name=='Tile_Red':rows.append(texmaterial(mat,band('slate'),(.30,.30),(.91,.94,.96),temp,.42))
  elif kind=='stable' and name=='Tile_Red':rows.append(texmaterial(mat,band('clay'),(.192,.263),(.83,.91,.98),temp,.32,True))
  elif name=='Door_Wood' or (kind=='stable' and name in ['Boards','Timber']):
   rows.append(texmaterial(mat,band('timber'),(1.,1.),(.91,.89,.83),temp,.26))
 return rows
def stable_refine(obj):
 # Same native R132b source geometry masks and authored front-wall UV affine.
 mesh=obj.data;bm=bmesh.new();bm.from_mesh(mesh)
 bm.faces.ensure_lookup_table();bm.verts.ensure_lookup_table();uv=bm.loops.layers.uv.active
 assert uv is not None
 mats=[m.name.split('.')[0] for m in mesh.materials]
 roles={v:set(mats[f.material_index] for f in v.link_faces) for v in bm.verts}
 count={'roof':0,'lower_doors':0,'lower_iron':0,'window':0,'front_removed':0,'new_board_faces':0,'threshold_faces':0}
 # Capture untouched original front board triangles before mutation.
 front=[]
 for f in bm.faces:
  if mats[f.material_index]!='Boards' or len(f.verts)!=3:continue
  vs=[god(v.co) for v in f.verts];xs=[v.x for v in vs];ys=[v.y for v in vs]
  if max(xs)-min(xs)>8.8 and max(ys)-min(ys)>2.8 and all(abs(v.z-2.25)<.003 for v in vs):
   front.append(f)
 assert len(front)==2,len(front)
 f=front[0];src=[god(l.vert.co) for l in f.loops];src_uv=[l[uv].uv.copy() for l in f.loops];matindex=f.material_index
 for v in bm.verts:
  p=god(v.co);r=roles[v]
  if 'Tile_Red' in r and p.z>.15:
   assert r=={'Tile_Red'},r
   t=max(0.,min(1.,(p.z-.15)/2.8));d=.42*t*t*(3.-2.*t);p.z-=d;p.y+=1.145*d;v.co=blend(p);count['roof']+=1
  elif r.intersection({'Door_Wood','Iron'}):
   iron='Iron' in r
   if p.y<.03 or p.y>(1.18 if iron else 1.36) or p.z<2.245 or p.z>2.345:continue
   for x in [-3.,0.,3.]:
    if abs(p.x-x)>.77:continue
    assert len(r)==1,r
    hinge=Vector((x-.75,0.,2.283))
    # Exact Godot +Y rotation -48, equivalent here in source axes.
    p=hinge+Matrix.Rotation(math.radians(-48),3,'Y')@(p-hinge);v.co=blend(p)
    count['lower_iron' if iron else 'lower_doors']+=1;break
  elif 'Window_Dark' in r and 2.24<=p.z<=2.27:
   assert r=={'Window_Dark'},r
   p.z-=.60;v.co=blend(p);count['window']+=1
 bmesh.ops.delete(bm,geom=front,context='FACES_ONLY');count['front_removed']=2
 def source_uv(p):
  a,b,c=src;ux,uy=p.x-a.x,p.y-a.y;vx,vy=b.x-a.x,b.y-a.y;wx,wy=c.x-a.x,c.y-a.y;den=vx*wy-vy*wx
  return src_uv[0]+(src_uv[1]-src_uv[0])*((ux*wy-uy*wx)/den)+(src_uv[2]-src_uv[0])*((vx*uy-vy*ux)/den)
 def quad(x0,x1,y0,y1,z,threshold=False):
  if threshold:
   pts=[Vector((x0,.025,y0)),Vector((x1,.025,y0)),Vector((x1,.025,y1)),Vector((x0,.025,y1))]
  else:pts=[Vector((x1,y1,z)),Vector((x0,y1,z)),Vector((x0,y0,z)),Vector((x1,y0,z))]
  verts=[bm.verts.new(blend(p)) for p in pts];f=bm.faces.new(verts);f.material_index=mats.index('Hay') if threshold else matindex
  for loop,p in zip(f.loops,pts):loop[uv].uv=(p.x*.55,p.z*.55) if threshold else source_uv(p)
  count['threshold_faces' if threshold else 'new_board_faces']+=1
 for x0,x1 in [(-4.4856,-3.75),(-2.25,-.75),(.75,2.25),(3.75,4.4856)]:quad(x0,x1,.0144,2.8856,2.25)
 for x in [-3.,0.,3.]:
  quad(x-.75,x+.75,2.30,2.8856,2.25);quad(x-.75,x+.75,.0144,1.42,.85);quad(x-.74,x+.74,.86,2.75,0.,True)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update()
 assert min(count['roof'],count['lower_doors'],count['lower_iron'],count['window'])>0,count
 return count
def bounds(objs):
 lo=Vector((1e9,1e9,1e9));hi=-lo;rows=[]
 bpy.context.view_layer.update()
 for o in objs:
  o.data.calc_loop_triangles();rows.append({'name':o.name,'triangles':len(o.data.loop_triangles)})
  for v in o.data.vertices:
   p=o.matrix_world@v.co;lo=Vector(tuple(min(a,b) for a,b in zip(lo,p)));hi=Vector(tuple(max(a,b) for a,b in zip(hi,p)))
 return lo,hi,rows
def light(n,loc,power,color,size,at):
 data=bpy.data.lights.new(n,'AREA');data.energy=power;data.color=color;data.shape='DISK';data.size=size
 o=bpy.data.objects.new(n,data);bpy.context.collection.objects.link(o);o.location=loc;point(o,at)
def render(name,source,temp):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 objs=[o for o in load(source) if o.type=='MESH']
 extras={};maps=[]
 if name=='stable':
  assert len(objs)==1;extras['native_refinement_port']=stable_refine(objs[0]);maps=configure_hall(name,temp)
 elif name=='barracks':
  assert len(objs)==1;maps=configure_hall(name,temp)
  extras['scope']='exact native authored Tithe Barn drill hall main body; supplementary portal/pillars/signal cote not represented in command emblem'
 else:
  extras['scope']='actual Warden 1779-triangle paid-house original donor body and materials; no invented generic house'
 lo,hi,rows=bounds(objs);extent=hi-lo;center=(lo+hi)*.5
 if name=='house':assert sum(x['triangles'] for x in rows)==1779
 scene=bpy.context.scene
 # Same 3/4 facade/roof viewpoint as RTS; 90% square framing measured
 # from actual camera-space extents, no resizing original icon.
 camera=bpy.data.cameras.new('Icon Camera');cam=bpy.data.objects.new('Icon Camera',camera);scene.collection.objects.link(cam)
 direction=Vector((1.1,-1.7,1.65)).normalized();diam=max(extent)
 cam.location=center+direction*diam*3.;point(cam,center);cam.data.type='ORTHO';scene.camera=cam
 bpy.context.view_layer.update();inv=cam.matrix_world.inverted();corners=[inv@(o.matrix_world@v.co) for o in objs for v in o.data.vertices]
 span=max(max(p.x for p in corners)-min(p.x for p in corners),max(p.y for p in corners)-min(p.y for p in corners))
 cam.data.ortho_scale=span/0.875
 # Camera-space re-center actual geometry silhouette.
 shift=Vector(((max(p.x for p in corners)+min(p.x for p in corners))*.5,(max(p.y for p in corners)+min(p.y for p in corners))*.5,0.))
 cam.location+=cam.matrix_world.to_3x3()@shift
 H=diam
 light('Warm key',center+Vector((-1.4,-2.2,2.4))*H,240*H*H,(1,.92,.79),1.5*H,center)
 light('Cool fill',center+Vector((2.1,-1.,.8))*H,100*H*H,(.78,.87,1),1.6*H,center)
 light('Rim',center+Vector((.6,1.8,2.))*H,220*H*H,(1,.89,.72),1.25*H,center)
 scene.world=bpy.data.worlds.new('Studio ambient');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.21,.25,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.35
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=2
 scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.film_transparent=True
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.view_settings.view_transform='AgX'
 out=OUT/(name+'.png');scene.render.filepath=str(out);bpy.ops.render.render(write_still=True)
 return {'source':str(source.relative_to(P)),'source_sha256':sha(source),'actual_meshes':rows,'bounds':[list(lo),list(hi)],'actual_source_material_overrides':maps,'studio':extras,'output_sha256':sha(out),'output_pixels':[512,512],'no_upscale':True,'not_native_gameplay_capture':True}
if __name__=='__main__':
 results={}
 for kind,name in [('barracks','barracks.glb'),('stable','stable.glb'),('house','guarded-half-timbered-house-mobile.glb')]:
  with tempfile.TemporaryDirectory(dir=D) as temp:results[kind]=render(kind,P/'art/settlement'/name,temp)
  (D/'render-receipt.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
