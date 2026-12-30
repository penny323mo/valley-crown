from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent; B=Path('/workspace/scratch/539b1a9434de/vc-r108-four-hd-materials-private-source/project')
p=B/'frontier_r82_native_environment.gd'; raw=p.read_bytes(); sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)=='01eed59510f6ff414a21f72ae831b4f86bce3d457bad39ad7e7d33dc0b072c42'
s=raw.decode();r=json.loads((D/'art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json').read_text())
def rep(a,b):
 global s
 assert s.count(a)==1,a;s=s.replace(a,b,1)
rep('FOREST_QUALITY_HOLD="r101_lush_mixed_woodland_private_pending_real_raster"','FOREST_QUALITY_HOLD="r107_official_2k_mapped_lush_woodland_private_pending_real_raster"')
rep('FOREST_PROFILE="vc-r101-native-lush-overlapping-woodland/1"','FOREST_PROFILE="vc-r107-native-official-2k-lush-woodland/1"')
rep('const LEAF_CUTOFF=.42','const LEAF_CUTOFF=.36 # Authored alpha unchanged; threshold-only coverage adjustment.')
start=s.index('const TREES=');end=s.index('\nconst GROVE_TRIANGLES=',start)
trees=json.loads(s[start:end].split('=',1)[1].replace('FOREST_ROOT+',''));barks={}
for role,v in trees.items():
 f=r['files'][v['leaf_mips']];v['prior_pixels']=v['pixels'];v.update({'pixels':2048,'mip_count':f['mip_count'],'mip_sha':f['sha256'],'mip_bytes':f['bytes'],'raw_bytes':f['raw_bytes'],'raw_sha':f['raw_sha256'],'width':f['width'],'height':f['height']})
 n=role+'-bark-high-source-mips.bin';q=r['files'][n];m=r['assets'][role]['bark'];assert m['compatible_layout_candidate'];barks[role]={'file':n,'mip_sha':q['sha256'],'mip_bytes':q['bytes'],'raw_bytes':q['raw_bytes'],'raw_sha':q['raw_sha256'],'width':q['width'],'height':q['height'],'mip_count':q['mip_count'],'old_width':m['old_pixels'][0],'old_height':m['old_pixels'][1],'roles':m['old_material_names']}
tr=json.dumps(trees,separators=(',',':'))
for v in trees.values():tr=tr.replace('"path":"'+v['path']+'"','"path":FOREST_ROOT+"'+v['path']+'"')
s=s[:start]+'const TREES='+tr+'\nconst BARKS='+json.dumps(barks,separators=(',',':'))+s[end:]
rep('var leaf_textures:Dictionary={}\n','var leaf_textures:Dictionary={}\nvar bark_textures:Dictionary={}\nvar bark_materials:Dictionary={}\n')
rep('normals.clear();species.clear();leaf_textures.clear();variants.clear();installed.clear();attempted.clear();beech_shade=null','normals.clear();species.clear();leaf_textures.clear();bark_textures.clear();bark_materials.clear();variants.clear();installed.clear();attempted.clear();beech_shade=null')
rep('original.albedo_texture.get_width()!=pin.pixels or original.albedo_texture.get_height()!=pin.pixels','original.albedo_texture.get_width()!=pin.prior_pixels or original.albedo_texture.get_height()!=pin.prior_pixels')
a=s.index('\tvar path:String=FOREST_ROOT+pin.leaf_mips');z=s.index('\tvar leaf:=original.duplicate()',a)
s=s[:a]+'''	# Genuine authored 2048² source, exact original alpha at ALL mips.
	var tex:=_r107_source_texture(pin,FOREST_ROOT+pin.leaf_mips)
	if tex==null:return null
'''+s[z:]
anchor='func _qualified_leaf(role:String,original:StandardMaterial3D)->StandardMaterial3D:\n'
helper='''# Lossless compressed transport of exact decoded official authored mips.
# No generated opacity, resize, UV or source geometry change.
func _r107_source_texture(pin:Dictionary,path:String)->Texture2D:
	var compressed:=FileAccess.get_file_as_bytes(path)
	if compressed.size()!=pin.mip_bytes or FileAccess.get_sha256(path)!=pin.mip_sha:return null
	var raw:=compressed.decompress(int(pin.raw_bytes),FileAccess.COMPRESSION_ZSTD)
	if raw.size()!=pin.raw_bytes:return null
	var ctx:=HashingContext.new()
	if ctx.start(HashingContext.HASH_SHA256)!=OK or ctx.update(raw)!=OK or ctx.finish().hex_encode()!=pin.raw_sha:return null
	var im:=Image.create_from_data(int(pin.width),int(pin.height),true,Image.FORMAT_RGBA8,raw)
	if im==null or not im.has_mipmaps() or im.get_mipmap_count()!=pin.mip_count:return null
	var tex:=ImageTexture.create_from_image(im)
	if tex==null or tex.get_width()!=pin.width or tex.get_height()!=pin.height:return null
	return tex

func _r107_qualified_bark(role:String,original:StandardMaterial3D)->StandardMaterial3D:
	# Exact known opaque texture band, shared same mapped high-res color.
	# Original normal/PBR properties and donor geometry/UV stay original.
	var pin:Dictionary=BARKS[role]
	if original.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or original.resource_name not in pin.roles or original.albedo_texture==null or original.albedo_texture.get_width()!=pin.old_width or original.albedo_texture.get_height()!=pin.old_height:return null
	if bark_materials.has(original):return bark_materials[original]
	if not bark_textures.has(role):
		var tex:=_r107_source_texture(pin,FOREST_ROOT+pin.file)
		if tex==null:return null
		bark_textures[role]=tex
	var bark:=original.duplicate() as StandardMaterial3D
	if bark==null:return null
	bark.albedo_texture=bark_textures[role]
	bark.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	bark_materials[original]=bark
	return bark

'''
rep(anchor,helper+anchor)
rep('if source_attempted:return species.size()==2 and beech_shade!=null','if source_attempted:return species.size()==2 and beech_shade!=null and bark_textures.size()==2')
rep('''				row.material=leaf
				alpha_count+=1
			for corner''','''				row.material=leaf
				alpha_count+=1
			else:
				var bark:=_r107_qualified_bark(role,row.material)
				if bark==null:forest_error="actual exact bark material/atlas unavailable "+role;return false
				row.material=bark
			for corner''')
rep('return beech_shade!=null\n\nfunc _grove','return beech_shade!=null and bark_textures.size()==2\n\nfunc _grove')
helper2='''# Read actual current mesh texture identities, not supposed resources.
func _r107_actual_surface_texture_groups(mesh:Mesh)->Dictionary:
	var leaf_groups:Dictionary={"beech":0,"spruce":0}
	var bark_groups:Dictionary={"beech":0,"spruce":0}
	for slot:int in mesh.get_surface_count():
		var m:=mesh.surface_get_material(slot) as StandardMaterial3D
		if m==null:continue
		for role:String in TREES:
			var t:Texture2D=leaf_textures.get(role)
			var q:Texture2D=bark_textures.get(role)
			var pin:Dictionary=BARKS[role]
			if t!=null and m.albedo_texture==t and t.get_width()==2048 and t.get_height()==2048 and m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR and absf(m.alpha_scissor_threshold-LEAF_CUTOFF)<.0001:leaf_groups[role]+=1
			if q!=null and m.albedo_texture==q and q.get_width()==pin.width and q.get_height()==pin.height and m.resource_name in pin.roles and m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED:bark_groups[role]+=1
	return {"leaf_groups":leaf_groups,"bark_groups":bark_groups,"actual_all_bound":leaf_groups=={"beech":2,"spruce":1} and bark_groups=={"beech":1,"spruce":2}}

'''
rep('func receipt(v)->Dictionary:\n',helper2+'func receipt(v)->Dictionary:\n')
rep('rows.append({"id":id,"triangles":GROVE_TRIANGLES,"surface_count":GROVE_SURFACES,"trees":GROVE_SPECIES.size(),"species":GROVE_SPECIES,"source_color_grade_alpha_preserved":true})','rows.append({"id":id,"triangles":GROVE_TRIANGLES,"surface_count":GROVE_SURFACES,"trees":GROVE_SPECIES.size(),"species":GROVE_SPECIES,"source_color_grade_alpha_preserved":true,"actual_2k_surface_texture_groups":_r107_actual_surface_texture_groups(r.mesh)})')
rep('{"spruce":1024,"beech":512} if not rows.is_empty() else {}','{"spruce":2048,"beech":2048} if not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound) else {}')
rep('"actual_leaf_mip_textures_bound":leaf_textures.size()==2 and beech_shade!=null and not rows.is_empty()','"actual_leaf_mip_textures_bound":leaf_textures.size()==2 and beech_shade!=null and not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound),"actual_bark_source_dimensions":{"spruce":[512,2048],"beech":[1024,2048]} if not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound) else {},"actual_hd_bark_mip_textures_bound":bark_textures.size()==2 and not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound)')
orig=raw.decode()
for a,z in [('const GROUND_SHAS=','const TREES='),('func _normal(','func _walk(')]:
 assert orig[orig.index(a):orig.index(z,orig.index(a))]==s[s.index(a):s.index(z,s.index(a))],a
assert orig[orig.index('func _grove('):orig.index('func receipt(v)->Dictionary:')]==s[s.index('func _grove('):s.index(helper2)],'unchanged complete placement/visibility/refresh'
(D/p.name).write_text(s)
print(sha((D/p.name).read_bytes()))
