import bpy,bmesh,math,random,sys
from mathutils import Vector
from pathlib import Path
src,out=map(Path,sys.argv[sys.argv.index('--')+1:][:2]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
props=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.parent==rig or o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers))
# Preserve the working weapon mount and gloved hands. Keep only their bone-weighted faces.
keep={'prop_spear','hand_l','hand_r'}
bm=bmesh.new();bm.from_mesh(props.data);bm.verts.ensure_lookup_table();layer=bm.verts.layers.deform.active
vg={g.index:g.name for g in props.vertex_groups}
rm=[]
for v in bm.verts:
 ws=dict(v[layer]); dominant=vg[max(ws,key=ws.get)] if ws else ''
 if dominant not in keep:rm.append(v)
bmesh.ops.delete(bm,geom=rm,context='VERTS');bm.to_mesh(props.data);bm.free()
props.name='Proven held weapons and gloves'
for o in list(bpy.context.scene.objects):
 if o.type=='MESH' and o!=props:bpy.data.objects.remove(o,do_unlink=True)
verts=[];faces=[];slots=[];groups=[]
skin=0;linen=1;cloth=2;leather=3;iron=4;brass=5;trim=6
colors=[(.43,.245,.155),(.29,.255,.206),(.13,.185,.174),(.13,.067,.037),(.32,.33,.32),(.38,.245,.123),(.205,.157,.107)]
def loft(rows, n=12):
 # row: center, radii along X-like and second axis, bone weights, palette; ring planes derive from row tangent.
 base=len(verts)
 for k,(p,r,g,c) in enumerate(rows):
  u=Vector(rows[max(k-1,0)][0]);v=Vector(rows[min(k+1,len(rows)-1)][0]);axis=(v-u).normalized()
  t=Vector((1,0,0)) if abs(axis.x)<.89 else Vector((0,1,0))
  x=(t-axis*axis.dot(t)).normalized();y=axis.cross(x).normalized()
  for j in range(n):
   a=math.tau*j/n;pad=1+(.025*math.sin(3*a+.45*k))
   verts.append(tuple(Vector(p)+(x*r[0]*math.cos(a)+y*r[1]*math.sin(a))*pad));groups.append(g if isinstance(g,dict) else {g:1})
  if k:
   o=base+(k-1)*n;w=o+n
   for j in range(n):i=(j+1)%n;faces.append((o+j,o+i,w+i,w+j));slots.append(c)
  if k==0:faces.append(tuple(reversed(range(base,base+n))));slots.append(c)
 faces.append(tuple(range(base+(len(rows)-1)*n,base+len(rows)*n)));slots.append(rows[-1][3])
def sph(p,rx,ry,rz,g,c,n=10):
 loft([((p[0],p[1],p[2]+rz*math.sin(t)),(rx*max(.002,math.cos(t)),ry*max(.002,math.cos(t))),g,c) for t in [-1.57,-.95,-.4,.1,.54,1.,1.57]],n)
loft([((0,.03,z),(x,y),g,c) for z,x,y,g,c in [
(.82,.159,.119,{'pelvis':.62,'thigh_l':.19,'thigh_r':.19},cloth),(.91,.162,.145,'pelvis',cloth),
(1.009,.175,.141,{'pelvis':.42,'spine_01':.58},cloth),(1.045,.182,.15,'spine_01',leather),
(1.105,.158,.132,'spine_01',linen),(1.205,.174,.138,'spine_02',linen),
(1.315,.205,.148,{'spine_02':.28,'spine_03':.72},linen),(1.431,.223,.147,'spine_03',cloth),
(1.515,.15,.106,'spine_03',cloth),(1.555,.078,.075,'neck_01',linen)]],16)
for sign,side in [(-1,'r'),(1,'l')]:
 loft([((sign*x, y, z),(r,s),g+side,c) for x,y,z,r,s,g,c in [
 (.149,.058,1.451,.092,.090,'upperarm_',linen),(.237,.067,1.456,.085,.084,'upperarm_',linen),
 (.354,.069,1.459,.081,.077,'upperarm_',linen),(.428,.073,1.459,.065,.069,'lowerarm_',linen),
 (.467,.073,1.46,.075,.074,'lowerarm_',linen),(.572,.068,1.46,.062,.059,'lowerarm_',trim),
 (.624,.064,1.456,.056,.054,'lowerarm_',leather),(.69,.065,1.457,.052,.046,'hand_',leather)]],12)
 loft([((sign*x,y,z),(r,s),g+side,c) for x,y,z,r,s,g,c in [
 (.094,.086,.09,.059,.058,'foot_',leather),(.092,.084,.168,.063,.064,'calf_',leather),
 (.092,.063,.293,.071,.074,'calf_',leather),(.095,.044,.444,.074,.078,'calf_',leather),
 (.096,.035,.529,.078,.074,'calf_',leather),(.092,.035,.574,.076,.074,'thigh_',linen),
 (.097,.033,.692,.083,.088,'thigh_',cloth),(.099,.03,.827,.098,.103,'thigh_',cloth),
 (.093,.031,.943,.106,.106,'thigh_',cloth)]],12)
 sph((sign*.092,-.007,.059),.065,.134,.053,'foot_'+side,leather)
 sph((sign*.092,-.078,.036),.065,.113,.028,'ball_'+side,leather)
# Profiled head; Blender front faces -Y. Nose, brow, jaw and ears provide a real silhouette.
loft([((0,y,z),(x,r),'Head',c) for z,y,x,r,c in [
(1.536,.024,.074,.076,skin),(1.599,.011,.082,.092,skin),(1.648,.003,.086,.102,skin),
(1.705,.007,.096,.101,skin),(1.759,.017,.08,.083,skin),(1.803,.019,.024,.039,skin)]],16)
sph((0,-.099,1.661),.023,.036,.036,'Head',skin)
for x in [-.083,.083]:sph((x,.015,1.649),.018,.028,.033,'Head',skin)
# Rolled brim, riveted band and rounded crown.
loft([((0,y,z),(x,r),'Head',c) for z,y,x,r,c in [
(1.663,.013,.131,.137,iron),(1.674,.014,.139,.148,iron),(1.689,.014,.132,.143,iron),
(1.717,.014,.100,.107,iron),(1.745,.018,.097,.10,trim),(1.793,.026,.082,.084,iron),
(1.833,.031,.052,.058,iron),(1.853,.034,.006,.008,iron)]],20)
for j in range(8):
 a=math.tau*j/8;sph((.10*math.cos(a),.016+.110*math.sin(a),1.718),.012,.012,.012,'Head',brass,6)
# Rounded eyes/brows under the brim, lower jaw and moustache tones.
for x in [-.033,.033]:
 sph((x,-.093,1.691),.018,.008,.010,'Head',linen,8)
 sph((x,-.101,1.690),.007,.006,.007,'Head',leather,8)
 sph((x,-.095,1.706),.023,.008,.008,'Head',leather,8)
sph((0,-.101,1.628),.044,.012,.011,'Head',trim,10)
# Sewn split gambeson: separate front/back left and right panels with credible rigid/soft skin weights.
def gambeson():
 for back in [False,True]:
  for right in [False,True]:
   zrows=[(1.100,.15,.139),(1.041,.171,.145),(.96,.184,.146),(.84,.205,.158),(.73,.213,.168),(.654,.202,.165)]
   n=10;base=len(verts);start=(.14 if right else math.pi/2+.05)
   stop=(math.pi/2-.045 if right else math.pi-.13)
   for r,(z,rad,depth) in enumerate(zrows):
    for j in range(n):
     a=start+(stop-start)*(j/(n-1));xs=math.cos(a);ys=math.sin(a)
     pleat=.010*math.cos(j*math.pi)+.006*math.cos(3*a-1.3*r)
     verts.append(((rad+pleat)*xs,(1 if back else -1)*(depth+pleat)*ys+.019,z+(.018*math.sin(3*a) if r>3 else 0.0)))
     leg=('thigh_l' if xs>0 else 'thigh_r')
     groups.append({'pelvis':.30,leg:.70} if r>=4 else ({'pelvis':.62,leg:.38} if r==3 else {'spine_01':.44,'pelvis':.56}))
   for r in range(len(zrows)-1):
    for j in range(n-1):
     u=base+r*n+j
     faces.append((u,u+n,u+n+1,u+1) if back else (u+1,u+n+1,u+n,u))
     slots.append(trim if r==len(zrows)-2 else (linen if j%4==0 else cloth))
gambeson()
# Wrapped boot laces and sleeve seam: subtle, not bulky shoulder plates.
for sign,side in [(-1,'r'),(1,'l')]:
 for zz in [.33,.405,.482]:
  sph((sign*.095,-.031,zz),.074,.013,.012,'calf_'+side,trim,8)
 for x in [.315,.359,.401]:
  sph((sign*x,.02,1.455),.023,.056,.080,'upperarm_'+side,linen,8)
# Belt clasp, scabbard, asymmetric cross-strap and hip pouch.
sph((.005,-.122,1.049),.047,.023,.037,'spine_01',brass)
sph((.129,-.077,.93),.063,.064,.099,'pelvis',leather)
loft([((x,y,z),(.026,.016),g,leather) for x,y,z,g in [(.142,-.095,1.057,'spine_01'),(.082,-.119,1.189,'spine_02'),(-.019,-.131,1.321,'spine_03'),(-.117,-.09,1.475,'spine_03')]],8)
# Re-authored bent kite shield, exact existing prop_shield pivot/hand location.
def shield():
 outline=[(-.145,.235),(-.193,.14),(-.188,.016),(-.135,-.139),(-.051,-.228),(0.,-.264),
          (.051,-.228),(.135,-.139),(.188,.016),(.193,.14),(.145,.235),(.0,.258)]
 base=len(verts);count=len(outline)
 for factor,depth in [(0.99,-.021),(1.0,-.061),(.94,-.080),(.81,-.095),(.04,-.134)]:
  for x,z in outline:verts.append((.683+x*factor,depth+.29*x*x,1.554+z*factor));groups.append({'prop_shield':1.})
 for r in range(4):
  for j in range(count):
   k=(j+1)%count;i=base+r*count
   faces.append((i+j,i+k,i+count+k,i+count+j))
   slots.append(leather if r==0 else (iron if r==1 else (brass if r==2 else (cloth if j>=5 else linen))))
 faces.append(tuple(reversed(range(base,base+count))));slots.append(leather)
 faces.append(tuple(range(base+4*count,base+5*count)));slots.append(cloth)
 sph((.683,-.132,1.563),.057,.024,.058,'prop_shield',iron)
 # Original grip stays aligned behind the shell.
 sph((.683,-.016,1.453),.022,.034,.114,'prop_shield',leather)
shield()
mesh=bpy.data.meshes.new('Watch weighted cloth armor');mesh.from_pydata(verts,[],faces);mesh.update()
ob=bpy.data.objects.new('Watch infantry new anatomy',mesh);bpy.context.collection.objects.link(ob);ob.parent=rig
for name in sorted({k for row in groups for k in row}):ob.vertex_groups.new(name=name)
for i,row in enumerate(groups):
 for k,w in row.items():ob.vertex_groups[k].add([i],w,'REPLACE')
mod=ob.modifiers.new('Existing FieldRig animations','ARMATURE');mod.object=rig
for p in mesh.polygons:p.use_smooth=True
# Packed color weave. One draw surface for the new body, one preserved legacy surface.
atlas=bpy.data.images.new('Watch hand-loom atlas',width=256,height=256,alpha=False)
rng=random.Random(507); pixels=[]
for y in range(256):
 for x in range(256):
  c=colors[min(y//32,len(colors)-1)];n=rng.uniform(.85,1.15)
  v=n*(.95+.07*((x+y)%2))*(.89+.14*math.sin(x*.22)*math.sin(y*.31))
  if (y//32) in [1,2]:v*=.81+.22*(abs(math.sin(x*.28+(y%32)*.52))>.24)*1.0
  pixels.extend([min(k*v,1.) for k in c]+[1.])
atlas.pixels[:]=pixels;atlas.pack()
mat=bpy.data.materials.new('Watch: wool, worn iron, oiled leather');mat.use_nodes=True
node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=atlas
bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.87
mat.node_tree.links.new(node.outputs['Color'],bs.inputs['Base Color']);ob.data.materials.append(mat)
uv=mesh.uv_layers.new()
for poly,c in zip(mesh.polygons,slots):
 for li in poly.loop_indices:
  p=mesh.vertices[mesh.loops[li].vertex_index].co
  uv.data[li].uv=((math.atan2(p.y,p.x)/math.tau+.5)*.97+.015,(c*32+3+(p.z*42.0)%25.0)/256.0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'watch.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'spearman_watch.glb'),export_format='GLB',export_animations=True)
print('WATCH',len(verts),sum(len(p.vertices)-2 for p in mesh.polygons),len(props.data.polygons),list(bpy.data.actions.keys()))
