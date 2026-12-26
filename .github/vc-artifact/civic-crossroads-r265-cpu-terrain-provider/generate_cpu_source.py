from pathlib import Path
import re,hashlib,json
D=Path(__file__).resolve().parent; O=D/'original'; P=D/'payload';P.mkdir(exist_ok=True)
H=lambda b:hashlib.sha256(b).hexdigest()
def read(n):return (O/n).read_text()
def write(n,s): (P/n).write_text(s)
def exact(s,a,b):
 assert s.count(a)==1,(a[:80],s.count(a));return s.replace(a,b,1)
def funcs(s,names):
 starts=list(re.finditer(r'(?m)^(?:static )?func (\w+)\(',s)); found={}
 for i,m in enumerate(starts):
  end=starts[i+1].start() if i+1<len(starts) else len(s)
  body=s[m.start():end]
  # Keep comments trailing function and before next, harmless exact lineage.
  found[m.group(1)]=body
 return '\n'.join(found[n].rstrip()+'\n' for n in names)
# CPU-only static atlas: unchanged legal/routes/macro/raster/wheel algorithms.
s=read('frontier_spacious_civic_atlas.gd')
s=exact(s,'var image:Image\n','var image:Image\nvar legal_cpu_image:Image\n')
s=exact(s,'\tatlas=ImageTexture.create_from_image(image);legal_mask=ImageTexture.create_from_image(legality)','\tlegal_cpu_image=legality # CPU provider; never constructs GPU ImageTexture')
s=exact(s,'\tmature_atlas=ImageTexture.create_from_image(mature_image)','\t# CPU provider retains the exact raster image, not a GPU texture.')
s=exact(s,'\t\tif projected_wheel_image!=null:projected_wheel_atlas=ImageTexture.create_from_image(projected_wheel_image)','\t\tif projected_wheel_image==null:return false')
s=exact(s,'\treturn mature_atlas!=null','\treturn mature_image!=null')
assert 'ImageTexture.create_from_image(' not in s
write('frontier_r265_cpu_civic_atlas.gd',s)
s=read('frontier_v15_civic_crossroads_product_atlas.gd')
s=exact(s,'extends "res://frontier_spacious_civic_atlas.gd"','extends "res://frontier_r265_cpu_civic_atlas.gd"')
write('frontier_r265_cpu_regional_atlas.gd',s)
# CPU sparse contact: extract only exact raster methods. Raw CPU surfaces
# are generated from reference donor exact Mesh.surface_get_arrays, not art guesses.
s=read('frontier_v15_civic_crossroads_product_district_contact.gd')
s=funcs(s,['current','full','_axis','_world','_cell','_point_points','source_sparse','bake','edge_mask','keep_boundary','keep_yard_sparse'])
s=exact(s,'''  var m:Mesh=row.mesh;var t:Transform3D=row.transform
  var normal_basis:=t.basis.inverse().transposed()
  # Scan only actual low mesh vertices. Strip horizontal pad geometry:
  # real contact geometry is vertical/bark and below 0.44 world units.
  for i:int in (1 if row.stock else m.get_surface_count()):
   if m is ArrayMesh and (m as ArrayMesh).surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES:continue
   var a:Array=m.surface_get_arrays(i)
   if a.is_empty() or a[Mesh.ARRAY_VERTEX]==null or a[Mesh.ARRAY_NORMAL]==null:continue
   var verts:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]''','''  var t:Transform3D=row.transform
  var normal_basis:=t.basis.inverse().transposed()
  # Exactly same ordered vertex/normal surfaces, captured from genuine
  # reference donor only. No Mesh, material, rendering RID or node required.
  for a:Dictionary in row.cpu_surfaces:
   var verts:PackedVector3Array=a.vertices;var normals:PackedVector3Array=a.normals''')
s='''extends RefCounted
const SUB=3
const KERNEL=.55
var layout
var cell_size:float
var authority_bytes:PackedByteArray
var sparse_cache:Dictionary={}
var last_cached_sources:=0
var last_new_sources:=0
var last_points:=0
'''+s
assert 'ImageTexture' not in s and 'ShaderMaterial' not in s and 'MeshInstance3D' not in s
write('frontier_r265_cpu_district_contact.gd',s)
s=read('frontier_v19_timber_gate_forecourt.gd')
s=funcs(s,['bake_apron','source_sparse'])
s=exact(s,''' apron_texture.update(Image.create_from_data(size,size,false,Image.FORMAT_RG8,apron_bytes))
 apron_authority.update(Image.create_from_data(layout.width,layout.width,false,Image.FORMAT_R8,apron_cells))
 apron_uploads+=1''',''' # Exact physical raster bytes are the output; no upload or material.
 apron_uploads+=1''')
s='''extends "res://frontier_r265_cpu_district_contact.gd"
const FINE:=6
var apron_bytes:PackedByteArray
var apron_cells:PackedByteArray
var apron_uploads:=0
'''+s
write('frontier_r265_cpu_timber_contact.gd',s)
# Identical native current-only crop algorithm, sources provided as typed CPU
# byte arrays. Existing shader scope validated by reference adapter, not guessed.
s=read('frontier_v22_current_terrain_authority.gd')
start=s.index(' var design:=_src(mat,')
end=s.index(' if [design,legal,route,wheel,pa,pc,ga,gc]',start)
tail=s[end:]
# Keep exact map validator, physical hex checks, crop projection, and packet
# bytes; replace only source reads/validation in standalone private provider.
prefix=s[:s.index('static func snapshot(')]
startsrc=prefix.index('static func _src(');endsrc=prefix.index('static func _crop(',startsrc)
prefix=prefix[:startsrc]+prefix[endsrc:]
s=prefix+'''static func snapshot_arrays(v,requested_count:int,arrays:Dictionary)->Dictionary:
 if not exact_map_scope(v,requested_count):return _hold("exact count/map scope")
 var w:int=v.sim.map.width;var r:int=v.sim.map.radius
 if w!=int({2:197,4:257,6:337}[requested_count]):return _hold("exact map dimension")
 if arrays.keys().size()!=8:return _hold("exact eight source arrays")
 var design:PackedByteArray=arrays.get("civic_atlas",PackedByteArray())
 var legal:PackedByteArray=arrays.get("civic_legal",PackedByteArray())
 var route:PackedByteArray=arrays.get("mature_road_atlas",PackedByteArray())
 var wheel:PackedByteArray=arrays.get("projected_wheel_atlas",PackedByteArray())
 var pa:PackedByteArray=arrays.get("paid_court_authority",PackedByteArray())
 var pc:PackedByteArray=arrays.get("paid_court_atlas",PackedByteArray())
 var ga:PackedByteArray=arrays.get("timber_gate_authority",PackedByteArray())
 var gc:PackedByteArray=arrays.get("timber_gate_mask",PackedByteArray())
 if [design.size(),legal.size(),route.size(),wheel.size(),pa.size(),pc.size(),ga.size(),gc.size()]!=[w*w*4,w*w,w*w*36,w*w*9,w*w*2,w*w*36,w*w,w*w*72]:return _hold("exact eight source array sizes")
'''+tail
assert 'ShaderMaterial' not in s and 'Texture2D' not in s
write('frontier_r265_cpu_terrain_crop.gd',s)
# Machine-checkable retained exact function text hashes.
rows={}
for name,src,names in [('frontier_r265_cpu_district_contact.gd','frontier_v15_civic_crossroads_product_district_contact.gd',['_axis','_world','_cell','source_sparse','bake','edge_mask','keep_boundary','keep_yard_sparse']),('frontier_r265_cpu_timber_contact.gd','frontier_v19_timber_gate_forecourt.gd',['source_sparse'])]:
 rows[name]={}
 for fn in names:
  # Compare exact body lines ignoring trailing inter-function comment only
  # (source text captured whole body before next function).
  a=funcs(read(src),[fn]).rstrip(); b=funcs((P/name).read_text(),[fn]).rstrip()
  assert a==b,(name,fn)
  rows[name][fn]=H(a.encode())
(D/'source-algorithm-pins.json').write_text(json.dumps({'exact_git_ref':'54d298b','original':{p.name:H(p.read_bytes()) for p in sorted(O.glob('*.gd'))},'derived':{p.name:H(p.read_bytes()) for p in sorted(P.glob('*.gd'))},'retained_exact_function_sha256':rows,'actual_engine':False,'actual_browser':False,'public':False},indent=2)+'\n')
