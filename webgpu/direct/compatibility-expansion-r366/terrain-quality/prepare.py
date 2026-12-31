from pathlib import Path
import hashlib, difflib, json
from PIL import Image
import numpy as np
base=Path('vc-r358-integrated-private-source/project')
out=Path('vc-r366-terrain-quality-prep')
def sha(b):return hashlib.sha256(b).hexdigest()
def replace_once(s, old,new):
 assert s.count(old)==1,(old[:100],s.count(old))
 return s.replace(old,new,1)
shader='frontier_r142_six_ground.gdshader'
binder='frontier_r142_six_materials.gd'
oldshader=(base/shader).read_text()
src=oldshader
# Enabled only by existing exact six-native R218 binder and only current legal sight branch.
src=replace_once(src,'uniform bool r331_authored_tracks=false;', '''uniform bool r331_authored_tracks=false;
// R366: calibrated original scan reflectance at close gameplay camera,
// not high-frequency noise, upscaled terrain or a new terrain authority.
uniform bool r366_six_scan_relief=false;''')
src=replace_once(src,'float footprint=r289_six_photo_parity?1.18:1.65;\n\t\tphoto=', '''float footprint=r289_six_photo_parity?1.18:1.65;
		// Use the original derivative footprint near camera. Do not
		// sharpen a coarse mip, introduce detail maps or alter distant LOD.
		if(r366_six_scan_relief && r331_authored_tracks)
			footprint=mix(footprint,1.,1.-smoothstep(.04,.18,grain));
		photo=''')
src=replace_once(src,'float footprint=r289_six_photo_parity?1.18:1.65;\n\t\tgrit=', '''float footprint=r289_six_photo_parity?1.18:1.65;
		if(r366_six_scan_relief && r331_authored_tracks)
			footprint=mix(footprint,1.,1.-smoothstep(.04,.18,grain));
		grit=''')
src=replace_once(src,'composed*=mix(vec3(1.),macro_chroma,.48);', '''composed*=mix(vec3(1.),macro_chroma,.48);
  if(r366_six_scan_relief && r331_authored_tracks && r101_broad_allowed){
   // The untouched CC0 leafy grass JPEG has median luma .510,
   // 5/95 percentiles .389/.683; transfer that genuine source
   // contrast to grass greens rather than amplify synthetic noise or
   // let grass become muddy brown. Suppress fine contrast on far views.
   float near_scan=1.-smoothstep(.045,.21,grain);
   float source_leaf=clamp((lum-.510)/.17,-.72,.92);
   float leaf_shadow=smoothstep(.18,.72,-source_leaf);
   float leaf_tip=smoothstep(.10,.85,source_leaf);
   vec3 fresh=composed*vec3(1.04,1.065,.94);
   vec3 thatch=composed*vec3(1.16,1.05,.87);
   // Actual source texture determines local leaf shadow/tip; existing
   // meadow/fallow controls broad damp/dry variation, no invented relief.
   vec3 scan_tone=mix(fresh,thatch,dry*.55);
   scan_tone*=1.-leaf_shadow*.17+leaf_tip*.19;
   scan_tone=mix(scan_tone,scan_tone*vec3(.90,1.03,.88),damp*.34);
   composed=mix(composed,scan_tone,near_scan*.74);
  }''')
src=replace_once(src,'ground=mix(ground,dust,main*.27*irregular);\n\t\tground=mix(ground,compact,cart*.91);\n\t\tground=mix(ground,dust,minor*.30*(1.-lane)*irregular);\n\t\tground=mix(ground,compact,foot*.70);','''if(r366_six_scan_relief){
			// Distinguish the grassy median, compacted earth and worn
			// wheels. Existing authored R331 channels alone admit wear;
			// at intersections max-composited coverage still cannot
			// exceed the nearest-cell road/walkable legal gate.
			float near_scan=1.-smoothstep(.045,.21,grain);
			float real_relief=clamp((grit_lum-.502)/.21,-.80,.92);
			vec3 worn_earth=mix(vec3(.33,.285,.225),grit*vec3(.79,.75,.67),.64);
			worn_earth*=1.+real_relief*.12*near_scan;
			vec3 packed=mix(compact,worn_earth,.75);
			// Broad bed remains legible but no blanket ochre stripe.
			ground=mix(ground,dust,main*.17*irregular);
			ground=mix(ground,packed,cart*.98);
			ground=mix(ground,dust,minor*.23*(1.-lane)*irregular);
			ground=mix(ground,mix(worn_earth,dust,.31),foot*.77);
		}else{
			ground=mix(ground,dust,main*.27*irregular);
			ground=mix(ground,compact,cart*.91);
			ground=mix(ground,dust,minor*.30*(1.-lane)*irregular);
			ground=mix(ground,compact,foot*.70);
		}''')
src=replace_once(src,'float road_footprint=r98_natural_landscape?(r289_six_photo_parity?1.18:1.65):1.;\n\t\t\t\t\t\tsource_n=', '''float road_footprint=r98_natural_landscape?(r289_six_photo_parity?1.18:1.65):1.;
						if(r366_six_scan_relief && r331_authored_tracks)
							road_footprint=mix(road_footprint,1.,1.-smoothstep(.04,.18,grain));
						source_n=''')
src=replace_once(src,'float leaf_footprint=r98_natural_landscape?(r289_six_photo_parity?1.18:1.65):1.;\n\t\t\t\t\t\tsource_n=', '''float leaf_footprint=r98_natural_landscape?(r289_six_photo_parity?1.18:1.65):1.;
						if(r366_six_scan_relief && r331_authored_tracks)
							leaf_footprint=mix(leaf_footprint,1.,1.-smoothstep(.04,.18,grain));
						source_n=''')
src=replace_once(src,'if(r98_natural_landscape)strength=road_sample?.46:.30;', '''if(r98_natural_landscape)strength=road_sample?.46:.30;
					// Matched official normals, modest near-camera slope
					// response only; identical normal falloff/authority.
					if(r366_six_scan_relief && r331_authored_tracks)
						strength=mix(strength,road_sample?.56:.40,1.-smoothstep(.045,.21,grain));''')
shasha=sha(src.encode())
oldbind=(base/binder).read_text()
b=replace_once(oldbind, 'const SHADER_SHA="'+sha(oldshader.encode())+'"','const SHADER_SHA="'+shasha+'"')
b=replace_once(b,'material.set_shader_parameter("r331_authored_tracks",r331)','''material.set_shader_parameter("r331_authored_tracks",r331)
	# Exact original scans + physical road mask, no other route.
	material.set_shader_parameter("r366_six_scan_relief",r331)''')
b=replace_once(b,'if material.get_shader_parameter("r331_authored_tracks")!=r331:reason="exact authored cartway gate held";return false','''if material.get_shader_parameter("r331_authored_tracks")!=r331 or material.get_shader_parameter("r366_six_scan_relief")!=r331:reason="exact authored cartway/scan profile gate held";return false''')
b=replace_once(b,'return {"r331_actual_cartway_channels_bound":r331,','''var r366:bool=r331 and current.get_shader_parameter("r366_six_scan_relief")==true
	return {"r366_actual_original_scan_relief_bound":r366,"r366_original_diffuse_normal_dimensions":[2048,2048] if r366 else [],"r366_original_roughness_map_bound":false,"r366_terrain_geometry_changed":false,"r366_actual_raster_verified":false,"r331_actual_cartway_channels_bound":r331,''')
# Verify exact physical texture provenance directly from originals.
assets=[]
for rel,expected,sha_expected in [
 ('art/native-r70-hd/leafy_grass_diff_2k.jpg.bin',4766204,'8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113'),
 ('art/native-r70-hd/grass_path_2_diff_2k.jpg.bin',2788295,'e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79'),
 ('art/native-r82-environment/leafy_grass_nor_gl_2k.jpg.bin',6047262,'df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45'),
 ('art/native-r82-environment/grass_path_2_nor_gl_2k.jpg.bin',2506245,'e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e')]:
 p=base/rel; raw=p.read_bytes(); assert len(raw)==expected and sha(raw)==sha_expected
 im=Image.open(p); assert im.size==(2048,2048) and im.format=='JPEG'
 row={'path':rel,'sha256':sha(raw),'bytes':len(raw),'dimensions':list(im.size),'original_cc0':True}
 if '_diff_' in rel:
  a=np.asarray(im,dtype='float32')/255.; lum=a@np.array([.22,.70,.08]); row['luma_05_50_95']=np.quantile(lum,[.05,.5,.95]).tolist()
 assets.append(row)
rows=[]; patch=''
for name, before, after in [(shader,oldshader,src),(binder,oldbind,b)]:
 (out/name).write_text(after)
 patch+=''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),'a/'+name,'b/'+name))
 rows.append({'path':name,'before_sha256':sha(before.encode()),'after_sha256':sha(after.encode()),'candidate_bytes':len(after.encode())})
(out/'terrain-quality.patch').write_text(patch)
# Strong source-level invariants: existing authority calls/gates and exact physical coverage are unchanged.
assert src.count('float sight=sight_at(p);')==1
assert src.count('if (sight<0.25)')==1
assert src.count('float legal=texelFetch(civic_legal,ivec2(c+atlas_radius),0).r;')==oldshader.count('float legal=texelFetch(civic_legal,ivec2(c+atlas_radius),0).r;')
assert src.count('texture(r289_road_coverage,world_uv)')==oldshader.count('texture(r289_road_coverage,world_uv)')
assert 'material.set_shader_parameter("r366_six_scan_relief",r331)' in b
# Bound numeric contrast profile independent of unsupported rendering claims.
for l in np.linspace(0,1,101):
 leaf=np.clip((l-.510)/.17,-.72,.92); grit=np.clip((l-.502)/.21,-.80,.92)
 assert -.72<=leaf<=.92 and .904<=1.+grit*.12<=1.111
receipt={'schema':'vc-r366-six-native-scan-relief-source-only/1','base':'vc-r358-integrated-private-source/project','files':rows,'original_asset_pins':assets,'new_asset_bytes':0,'actual_import':False,'actual_parser':False,'actual_runtime':False,'actual_raster':False,'physical_phone':False,'static_source_checks_passed':True,'new_geometry':False,'fog_authority_changed':False,'legal_authority_changed':False,'original_roughness_map':False,'patch_sha256':sha(patch.encode()),'reason':'Source-only calibrated original photo reflectance and matching normals; enhanced worn/grass distinction inside exact old mask. No new raw or runtime claim.'}
(out/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
