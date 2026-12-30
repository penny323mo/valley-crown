from pathlib import Path as P
import json,hashlib,struct,numpy as np,zstandard
from PIL import Image
D=P(__file__).resolve().parent;root=D.parent;A=D/'art/native-r96-forest';A.mkdir(parents=True,exist_ok=False)
source=root/'vc-r204-integrated-private-source/project';old=source/'art/native-r96-forest';sha=lambda x:hashlib.sha256(x).hexdigest()
def glb(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),b[28+n:],sha(b)
def image(g,b,t):
 i=g['images'][t.get('source',t.get('extensions',{}).get('KHR_texture_basisu',{}).get('source'))];v=g['bufferViews'][i['bufferView']];o=v.get('byteOffset',0);return i,b[o:o+v['byteLength']]
pins={};rows={}
for role,slug,lod,src,ktx,prior in [('beech','european-beech',2,'f0dc876f2eaebc9ee71777e3f459f9e0d4e5b70996e402db4b435d99d09fc526','b2880306372846d338910d7c7e27ea4a787dbb52ab1fc7034ea726d1c590a30c','7e7ed1a99b871a2fa8f9e286f70e9e84875f917904eb45740792a8a1b48cf754'),('spruce','norway-spruce',1,'63d364cdec9bbcef366c25ed0397d17f3cff57d3e62cf8aff2ce06fc987fbbf7','1771fb4ae445b9bb721afa4185ed617380f9ce3100b2f21d4860600876dee24d','f9892fb7ce0b59001f79530b392341dd31f4f6122adf1079c052f6ad4735d96b')]:
 p=old/f'tevy-{slug}-lod{lod}-standard_{role}_bark_normal_128.png';assert sha(p.read_bytes())==prior
 og,ob,oh=glb(old/f'tevy-{slug}-lod{lod}-standard.glb');ng,nb,nh=glb(root/'vc-r107-official-tree-sources'/f'{slug}-v1-lod0.glb');assert nh==src
 def audit(g,b,expect):
  seen=[];sm=[]
  for idx,m in enumerate(g['materials']):
   if m.get('alphaMode')=='MASK':continue
   nt=m['normalTexture'];bt=m['pbrMetallicRoughness']['baseColorTexture']
   assert nt.get('texCoord',0)==bt.get('texCoord',0)==0 and not nt.get('extensions') and not bt.get('extensions') and nt.get('scale',1)==1
   t=g['textures'][nt['index']]; im,data=image(g,b,t);assert sha(data)==expect
   samp=g['samplers'][t.get('sampler',0)];assert samp=={'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}
   for me in g['meshes']:
    for primitive in me['primitives']:
     if primitive.get('material')!=idx:continue
     uv=primitive['attributes']['TEXCOORD_0']; assert g['accessors'][uv]['type']=='VEC2'
     sm.append({'mesh':me.get('name'),'uv0_accessor':uv,'uv0_count':g['accessors'][uv]['count'],'material':m['name']})
   seen.append({'material':m['name'],'image':im['name'],'texture_coordinate':0,'normal_scale':1,'sampler':samp})
  return {'source_materials':seen,'mesh_uv0':sm}
 oldaudit=audit(og,ob,prior);newaudit=audit(ng,nb,ktx)
 assert ('process/normal_map_invert_y=false' in p.with_suffix('.png.import').read_text())
 dec=json.loads((D/f'{role}.decode.json').read_text());raw=(D/f'{role}.raw').read_bytes();assert dec['sourceSha256']==src and dec['ktx2Sha256']==ktx and sha(raw)==dec['sha256']
 w,h=dec['width'],dec['height'];b=np.array(Image.open(p).convert('RGBA'));arr=np.frombuffer(raw,np.uint8).reshape(-1,4);a=arr[:w*h].reshape(h,w,4)
 assert np.all(arr[:,3]==255) and np.min(a[:,:,2])>127
 assert len(raw)==sum(max(1,w>>i)*max(1,h>>i)*4 for i in range(dec['levels']))
 at=0;levels=[]
 for m in dec['metrics']:
  n=m['width']*m['height']*4;x=raw[at:at+n];assert sha(x)==m['sha256'];at+=n;levels.append(m)
 assert at==len(raw)
 c=np.array(Image.fromarray(a).resize((b.shape[1],b.shape[0]),Image.Resampling.BOX))
 assert w/h==b.shape[1]/b.shape[0]
 def metrics(aa):
  return {'pearson':[float(np.corrcoef(aa[:,:,i].ravel(),b[:,:,i].ravel())[0,1]) for i in range(3)],'mae':[float(x) for x in np.mean(np.abs(aa[:,:,:3].astype(float)-b[:,:,:3]),axis=(0,1))]}
 tr={'same_no_flip':metrics(c),'flip_v':metrics(c[::-1]),'flip_u':metrics(c[:,::-1]),'flip_uv':metrics(c[::-1,::-1]),'invert_green':metrics(c*np.array([1,-1,1,1])+np.array([0,255,0,0]))}
 assert min(tr['same_no_flip']['pearson'][:2])>.90 and max(tr['same_no_flip']['mae'][:2])<5
 assert all(min(z['pearson'][:2])<.15 for name,z in tr.items() if name!='same_no_flip')
 # exact original normal maps all authored mip bytes retained (linear, tangent-space glTF)
 payload=zstandard.ZstdCompressor(level=8).compress(raw);assert zstandard.ZstdDecompressor().decompress(payload,max_output_size=len(raw))==raw
 fn=f'{role}-bark-normal-original-mips.bin';(A/fn).write_bytes(payload)
 path='res://art/native-r96-forest/'+p.name
 pins[role]={'file':fn,'mip_sha':sha(payload),'mip_bytes':len(payload),'raw_sha':sha(raw),'raw_bytes':len(raw),'width':w,'height':h,'mip_count':dec['levels']-1,'old_width':b.shape[1],'old_height':b.shape[0],'old_path':path}
 rows[role]={'exact_original_lod0_sha256':src,'exact_original_ktx2_sha256':ktx,'old_lod_standard_glb_sha256':oh,'old_extracted_normal_png_sha256':prior,'actual_original_decoded_dimensions':[w,h],'old_dimensions':[b.shape[1],b.shape[0]],'native_pixel_count_ratio':float(w*h/(b.shape[1]*b.shape[0])),'old_uv_and_material':oldaudit,'source_uv_and_material':newaudit,'direct_resize_comparison_metrics':tr,'opaque_alpha_all_authored_mips':True,'top_positive_z_min':int(a[:,:,2].min()),'top_normal_no_flip_no_green_inversion':True,'native_import_old_normal_invert_y':False,'no_resize_recompress_image_grade_or_normal_channel_edits':True,'all_source_mip_sha256':levels,'source_license':'CC0-1.0 Tevy.dev','source_page':'https://tevy.dev/models/'+slug}
receipt={'schema':'vc-r208-authentic-original-bark-normal-evidence/1','sources':rows,'pins':pins,'local_decoder_js_sha256':'8478b5b6d6b74e7d3082b89f6417321d8d1dc0307f2b30d4484bb11b441696a1','local_decoder_wasm_sha256':'6cf17dc889352c42e9acf8897107978d127005fe3386c36a0e3845e27967630a','actual_source_decoded':True,'actual_native_render':False,'no_upscale':True,'actual_gpu_mip_measured':False}
prov=A/'R208-BARK-NORMAL-ORIGINAL-CC0.json';prov.write_text(json.dumps(receipt,indent=2)+'\n')
p=source/'frontier_r82_native_environment.gd';base=sha(p.read_bytes());assert base=='4c68bf1027c8482e02aebb85bda748149f056bb6809243f582c8e8c76d906ecf'
s=p.read_text()
s=s.replace('const GROVE_TRIANGLES=37114','const R208_BARK_NORMALS:Dictionary='+json.dumps(pins,separators=(',',':'))+'\nconst GROVE_TRIANGLES=37114',1)
s=s.replace('var bark_textures:Dictionary={}','var bark_textures:Dictionary={}\nvar r208_bark_normals:Dictionary={}\nvar r208_bark_normal_errors:Dictionary={}',1)
s=s.replace('bark_textures.clear();bark_materials.clear()','bark_textures.clear();r208_bark_normals.clear();r208_bark_normal_errors.clear();bark_materials.clear()')
s=s.replace('const FOREST_LOAD_ORDER=["spruce_leaf","spruce_bark","beech_leaf","beech_bark"]','const FOREST_LOAD_ORDER=["spruce_leaf","spruce_bark","beech_leaf","beech_bark","spruce_bark_normal","beech_bark_normal"]',1)
s=s.replace('var pin:Dictionary=TREES[role] if leaf else BARKS[role]','var is_normal:bool=item.ends_with("_normal")\n\tvar pin:Dictionary=TREES[role] if leaf else R208_BARK_NORMALS[role] if is_normal else BARKS[role]',1)
s=s.replace('if leaf:leaf_textures[role]=tex\n\t\t\telse:bark_textures[role]=tex','if leaf:leaf_textures[role]=tex\n\t\t\telif is_normal:r208_bark_normals[role]=tex\n\t\t\telse:bark_textures[role]=tex',1)
s=s.replace('# Original normal/PBR properties and donor geometry/UV stay original.','# Original geometry/UV and scalar normal strength/PBR stay original.\n\t# R208 shares the same genuine normalized source atlas normal, no flip.',1)
anchor='bark.albedo_texture=bark_textures[role]'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'''
	var np:Dictionary=R208_BARK_NORMALS[role]
	var normal:Texture2D=r208_bark_normals.get(role)
	if normal!=null:
		if original.normal_enabled and original.normal_texture!=null and original.normal_texture.resource_path==np.old_path and original.normal_texture.get_size()==Vector2(np.old_width,np.old_height) and normal.get_size()==Vector2(np.width,np.height):
			bark.normal_texture=normal
		else:r208_bark_normal_errors[role]="actual original native normal texture identity/dimensions mismatch; prior normal retained"''',1)
anchor='if not ok:_r113_source_hold(forest_error if not forest_error.is_empty() else "exact staged forest source unavailable "+label)'
assert s.count(anchor)==1;s=s.replace(anchor,'''if not ok:
		# Optional higher original normal never disables a healthy previously
		# admitted forest color/geometry; mark exact failure and retain old normal.
		if forest_load_index<FOREST_LOAD_ORDER.size() and String(FOREST_LOAD_ORDER[forest_load_index]).ends_with("_normal") and forest_load_phase not in ["species_spruce","species_beech","ready"]:
			var role:String=String(FOREST_LOAD_ORDER[forest_load_index]).get_slice("_",0)
			r208_bark_normal_errors[role]="exact original normal stage unavailable "+label
			forest_load_compressed.clear();forest_load_raw.clear()
			forest_load_index+=1
			forest_load_phase="species_spruce" if forest_load_index==FOREST_LOAD_ORDER.size() else "compressed"
		else:_r113_source_hold(forest_error if not forest_error.is_empty() else "exact staged forest source unavailable "+label)''',1)
s=s.replace('var wrap_rows:Array=[]','var wrap_rows:Array=[]\n\tvar r208_normal_rows:Array=[]',1)
oldline='if q!=null and m.albedo_texture==q and q.get_width()==pin.width and q.get_height()==pin.height and m.resource_name in pin.roles and m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED:bark_groups[role]+=1'
assert s.count(oldline)==1;s=s.replace(oldline,oldline[:-len('bark_groups[role]+=1')]+'''
				bark_groups[role]+=1
				var np:Dictionary=R208_BARK_NORMALS[role]
				var normal:Texture2D=r208_bark_normals.get(role)
				var actual:bool=normal!=null and m.normal_enabled and m.normal_texture==normal and normal.get_size()==Vector2(np.width,np.height)
				r208_normal_rows.append({"role":role,"slot":slot,"actual_original_higher_normal_bound":actual,"actual_normal_pixels":[m.normal_texture.get_width(),m.normal_texture.get_height()] if m.normal_enabled and m.normal_texture!=null else [],"prior_normal_pixels":[np.old_width,np.old_height],"actual_exact_source_mip_sha256":np.raw_sha if actual else null,"actual_normal_strength":m.normal_scale})''',1)
needle='"actual_r126_leaf_wrap_rows":wrap_rows}'
assert s.count(needle)==1;s=s.replace(needle,'"actual_r126_leaf_wrap_rows":wrap_rows,"r208_actual_bark_normal_rows":r208_normal_rows,"r208_all_current_bark_normal_rows_bound":not r208_normal_rows.is_empty() and r208_normal_rows.all(func(row):return row.actual_original_higher_normal_bound)}',1)
needle='"actual_active_grove_count":rows.size(),'
assert s.count(needle)==1;s=s.replace(needle,needle+'"r208_original_bark_normal":{"schema":"vc-r208-native-original-bark-normal/1","actual_loaded_species":r208_bark_normals.keys(),"actual_optional_errors":r208_bark_normal_errors.duplicate(),"actual_current_near_all_bound":not rows.is_empty() and rows.all(func(row):return row.actual_2k_surface_texture_groups.r208_all_current_bark_normal_rows_bound),"actual_gpu_mip_measured":false,"actual_raster_verified":false},',1)
q=D/p.name;q.write_text(s)
r={'schema':'vc-r208-authentic-original-bark-normal-source-overlay/1','status':'ACTUAL OFFLINE EXACT SOURCE DECODE AND UV/ORIENTATION AUDIT PASS; SOURCE ONLY native hold','base':str(p.resolve()),'base_sha256':base,'replacement':str(q.resolve()),'replacement_sha256':sha(q.read_bytes()),'add_assets':[{'from':str(x.resolve()),'to':'art/native-r96-forest/'+x.name,'sha256':sha(x.read_bytes()),'bytes':x.stat().st_size} for x in sorted(A.iterdir())],'actual_source_evidence_sha256':sha(prov.read_bytes()),'native_scope':'Exact R204/R200 current native authored woodland helper. One shared texture per species, loaded using existing actual per-process frame staged raw/mip/hash logic; no geometry, UV, scalar normal strength, terrain, source diffuse, alpha, fog or stock/query changes. Optional failed exact normal retains prior admitted lower map. R200 medium also shares same materials. Existing export filter already covers new *.bin *.json; no export/engine/Git.','unknown':'Actual native binding/renderer and pixel benefit unverified. No claim 2K normal; genuine source is 512x1024 and 256x1024. Source RG direct no inversion matches old imported map at normalized UV; actual GPU tangent raster not measured.','actual_transfer_added_compressed_bytes':sum(x.stat().st_size for x in A.glob('*.bin'))}
f=D/'source-receipt.json';f.write_text(json.dumps(r,indent=2)+'\n');print(sha(f.read_bytes()),sha(q.read_bytes()),r['actual_transfer_added_compressed_bytes'])
