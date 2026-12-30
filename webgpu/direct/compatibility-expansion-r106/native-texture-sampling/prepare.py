from pathlib import Path
import hashlib,json,struct,re,collections
from PIL import Image
P=Path('/workspace/scratch/539b1a9434de/vc-r105-four-civic-gameplay-private-source/project')
D=Path(__file__).parent
O=D/'overlay';O.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def old(n,h):
 b=(P/n).read_bytes();assert sha(b)==h,(n,sha(b));return b.decode()
def change(s,a,b):assert s.count(a)==1,a;return s.replace(a,b,1)
patches={}
def put(n,s):
 b=s.encode();(O/n).write_bytes(b);patches[n]={'old_sha256':sha((P/n).read_bytes()),'new_sha256':sha(b),'old_bytes':(P/n).stat().st_size,'new_bytes':len(b)}
# The three genuine source shader hashes are admitted by real native path guards.
# Change texture sampling only: no fog, visibility, atlas, shader math, UVs or authority.
shaders={'frontier_v14_civic_product_ground.gdshader':'d7bb174a2acfe073ccabc48b44e86fbdd09f76d69e5401557772efd71fd05ceb','frontier_v14_civic_product_district_ground.gdshader':'aca605978b8d3f40c7c73df29175b0980960fddcaa47c9737d4d986fed73f3db','frontier_v19_timber_gate_forecourt_ground.gdshader':'6571f7366ce5e4ca351c7553ecaaa97c34654a4b2bb6ff0f24b6ad591f0792b1'}
for n,h in shaders.items():
 s=old(n,h)
 for a in ['uniform sampler2D town_pavers_normal : hint_normal, filter_linear_mipmap, repeat_enable;','uniform sampler2D town_pavers_arm : filter_linear_mipmap, repeat_enable;']:
  s=change(s,a,a.replace('filter_linear_mipmap,','filter_linear_mipmap_anisotropic,'))
 put(n,s)
for n,h in {'frontier_r70_native_four_hd.gd':'b578a4aab16fa067c459fb9fa1e74066769f9d845aba0c65294b5558b309fb78','frontier_r82_native_environment.gd':'df874128837a11cc39cb9bb4ed2179ca298420504a014f8c2160e74d9ab44ceb','frontier_r89_native_courtyard.gd':'3148e47335addfdd068b082d605397626f4e86c23550b19a1211e11e057c9198'}.items():
 s=old(n,h);original=s
 for name,pin in shaders.items():
  if pin in s:s=change(s,pin,patches[name]['new_sha256'])
 assert s!=original
 put(n,s)
# Original untouched role materials borrow exact existing textures; clone private
# material only, not texture data. No atlas color-space, UV, LOD, normal strength
# or geometry mutation. Existing mapped HD overrides untouched.
n='frontier_r102_private_civic_precinct.gd';s=old(n,'4d5bfd7a049d5d5fb2af77bbc39bb47091558a603ae69c082ca008c1601b93d5')
s=change(s,'var rows:Array[Dictionary]=[]','var rows:Array[Dictionary]=[]\nvar sampling_rows:Array[Dictionary]=[]')
s=change(s,'old_nodes.clear();rows.clear();new_assets.clear()','old_nodes.clear();rows.clear();sampling_rows.clear();new_assets.clear()')
s=change(s,'var candidate:Array[Dictionary]=[]','var candidate:Array[Dictionary]=[]\n var native_sampler_rows:Array[Dictionary]=[]')
s=change(s,'   if band.is_empty():continue','''   if band.is_empty():
    if s[0] in ["iron","ember","sack"]:
     # Preserve every authored channel and UV; sampler-only private clone.
     # Source dimensions remain unchanged, never manufacture HD detail.
     var sampled:=original.duplicate() as StandardMaterial3D
     if sampled==null or original.albedo_texture==null:g.free();return false
     sampled.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
     n.set_surface_override_material(0,sampled)
     if n.get_active_material(0)!=sampled:g.free();return false
     native_sampler_rows.append({"mesh":n,"material":sampled,"original":original,"kind":kind,"name":mesh_name,"role":s[0]})
    continue''')
s=change(s,'group=g;old_nodes=prior_nodes;rows=candidate;actual_bounds=bound;g.visible=true','group=g;old_nodes=prior_nodes;rows=candidate;sampling_rows=native_sampler_rows;actual_bounds=bound;g.visible=true')
s=change(s,' var actual:Array=[]\n if active:',' var actual:Array=[]\n var sampled_actual:Array=[]\n var sampling_current:=active\n if active:')
s=change(s,' return {"schema":"vc-r102-private-native-civic-preview/1",','''  for row:Dictionary in sampling_rows:
   var body:MeshInstance3D=row.mesh;var sample:StandardMaterial3D=row.material;var old:StandardMaterial3D=row.original
   if not is_instance_valid(body) or not body.is_visible_in_tree() or body.layers==0 or body.get_active_material(0)!=sample or sample.texture_filter!=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC or sample.albedo_texture!=old.albedo_texture or sample.normal_texture!=old.normal_texture or sample.roughness_texture!=old.roughness_texture or sample.metallic_texture!=old.metallic_texture or sample.ao_texture!=old.ao_texture or sample.uv1_scale!=old.uv1_scale:
    sampling_current=false;break
   sampled_actual.append({"component":row.kind,"node":row.name,"role":row.role,"actual_original_diffuse_pixels":[sample.albedo_texture.get_width(),sample.albedo_texture.get_height()],"actual_sampler_filter":sample.texture_filter,"original_texture_objects_retained":true})
 return {"schema":"vc-r102-private-native-civic-preview/1","actual_unmapped_sampler_current":active and sampling_current and sampled_actual.size()==sampling_rows.size() and not sampled_actual.is_empty(),"actual_unmapped_sampler_rows":sampled_actual if active and sampling_current else [],''')
put(n,s)
# Actual source + CTEX header dimensions for every imported civic image.
audit=[]
for p in sorted((P/'art/native-r102-civic').glob('*.png')):
 s=p.with_suffix('.png.import').read_text();path=re.search(r'^path="res://(.+)"$',s,re.M)[1];c=P/path
 b=c.open('rb').read(32);assert b[:4]==b'GST2';wh=struct.unpack_from('<II',b,8)
 with Image.open(p) as im:assert wh==im.size,(p,wh,im.size)
 assert all(x in s for x in ['compress/mode=0','mipmaps/generate=true','mipmaps/limit=-1','process/size_limit=0'])
 audit.append({'source':str(p.relative_to(P)),'source_sha256':sha(p.read_bytes()),'imported':path,'ctex_sha256':sha(c.read_bytes()),'exact_dimensions':list(wh),'mipmaps_configured':True,'no_size_limit':True,'lossless_import_mode0':True})
output={'schema':'vc-r106-native-sampling-source-only/1','base_r105_actual_import_receipt_sha256':'cd898e601100a38af9db3da0ed83edeb879858c4387445df9ee9b50dddb87ab2','actual_civic_source_ctex_header_dimensions':audit,'patches':patches,'source_asset_changes':0,'source_bytes_delta':sum(x['new_bytes']-x['old_bytes'] for x in patches.values()),'no_shader_math_or_mask_change':True,'no_global_resolution_or_lod_change':True,'actual_runtime_or_raster':False,'public':False}
(D/'source-receipt.json').write_text(json.dumps(output,sort_keys=True,indent=2)+'\n')
print(json.dumps({'patches':patches,'source_bytes_delta':output['source_bytes_delta'],'source_import_dimensions_verified':len(audit)},indent=2))
