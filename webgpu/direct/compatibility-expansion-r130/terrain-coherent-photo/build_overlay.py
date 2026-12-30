from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent;root=p.parent
base=root/'vc-r127-four-native-quality-hud-private-source/project'
H=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
shaders={'frontier_v14_civic_product_ground.gdshader':'4d39cb111700ebec276c1e2b43507572f0cfe843548fa5410e1ca0ec14d853f9','frontier_v14_civic_product_district_ground.gdshader':'998957800b310618e362e9d05549792ebdcf2ca2e84c6194387c3aff36e8d1ee','frontier_v19_timber_gate_forecourt_ground.gdshader':'0c0bad0630f282aa9590ddc8fe1b913f5d198da714cee7e10fcfc6769e2f06c9'}
pins={'frontier_r82_native_environment.gd':'44b1f2b296568cbe6dceff0cd00bcae7e1a7c560354c3eaee7637b3fa2e56df4','frontier_r70_native_four_hd.gd':'7583b77243ea59627eec3ea06938501abe9fbff2482740028105605d2acb0f50','frontier_r89_native_courtyard.gd':'69a93c554b04f5ecb53254df762c73de84325b8a585eb5e8c497ba29abdc8d72','frontier_r106_native_cobblestone.gd':'42e46f889e8925c05b71d0b58bb49f2069aba6a4696c68eebd00589bc62adf92'}
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
changes=[];new_sh={};shader_edits={}
for name,old in shaders.items():
 src=base/name;assert H(src)==old;s=src.read_text();edits=[]
 def edit(a,b):
  global s
  s=rep(s,a,b);edits.append({'before':a,'after':b})
 edit('''vec3 photo=palette_photo(texture(meadow_photo,p*.32).rgb);
	vec2 rp=vec2(.9063*p.x-.4226*p.y,.4226*p.x+.9063*p.y);
	vec3 broad=palette_photo(texture(meadow_photo,rp*.123+vec2(.37,.64)).rgb);''','''// R130: same genuine texture and world wavelengths. Match the
	// photometric detail and normal footprint; macro tint samples a
	// wider real source footprint rather than amplify per-pixel RGB noise.
	bool r130_photo_filter=r98_natural_landscape && r82_native_detail && !staff_overview && sight_at(p)>=.75 && !hex_layout;
	vec2 rp=vec2(.9063*p.x-.4226*p.y,.4226*p.x+.9063*p.y);
	vec2 r130_dx=vec2(.9063*surface_dx.x-.4226*surface_dx.y,.4226*surface_dx.x+.9063*surface_dx.y);
	vec2 r130_dy=vec2(.9063*surface_dy.x-.4226*surface_dy.y,.4226*surface_dy.x+.9063*surface_dy.y);
	vec3 photo;
	vec3 broad;
	if(r130_photo_filter){
		photo=palette_photo(textureGrad(meadow_photo,p*.32,surface_dx*.32*1.65,surface_dy*.32*1.65).rgb);
		broad=palette_photo(textureGrad(meadow_photo,rp*.123+vec2(.37,.64),r130_dx*.123*6.,r130_dy*.123*6.).rgb);
	}else{
		// Same unbiased original derivatives in the non-current
		// branch, explicit to avoid implicit derivatives at fog edges.
		photo=palette_photo(textureGrad(meadow_photo,p*.32,surface_dx*.32,surface_dy*.32).rgb);
		broad=palette_photo(textureGrad(meadow_photo,rp*.123+vec2(.37,.64),r130_dx*.123,r130_dy*.123).rgb);
	}''')
 edit('vec3 grit=palette_photo(texture(track_photo,rp*.41+vec2(.29,.71)).rgb);','''vec3 grit;
	if(r130_photo_filter)grit=palette_photo(textureGrad(track_photo,rp*.41+vec2(.29,.71),r130_dx*.41*1.65,r130_dy*.41*1.65).rgb);
	else grit=palette_photo(textureGrad(track_photo,rp*.41+vec2(.29,.71),r130_dx*.41,r130_dy*.41).rgb);''')
 if name!='frontier_v14_civic_product_ground.gdshader':edit('vec3 original_photo=palette_photo(textureGrad(meadow_photo,rp*.18+vec2(.21,.49),surface_dx*.22,surface_dy*.22).rgb);','''vec2 original_dx=r130_photo_filter?r130_dx*.18*3.0:surface_dx*.22;
  vec2 original_dy=r130_photo_filter?r130_dy*.18*3.0:surface_dy*.22;
  vec3 original_photo=palette_photo(textureGrad(meadow_photo,rp*.18+vec2(.21,.49),original_dx,original_dy).rgb);''')
 edit('bool r101_broad_allowed=r98_natural_landscape && r82_native_detail && !staff_overview && sight_at(p)>=.75 && !hex_layout;','bool r101_broad_allowed=r130_photo_filter;')
 edit('''// Source-led broad pasture response: actual existing 8.13m
  // meadow sample participates in the moisture field rather than
  // letting the two regular color waves dominate the real photograph.
  float photo_cover=clamp(.50+(broad_lum-.510)*2.1,.15,.85);
  float undulation=mix(.50+.28*sin(phase_a)+.17*sin(phase_b),photo_cover,.52);
  float damp=smoothstep(.19,.81,mix(undulation,meadow,.23));
  float dry=smoothstep(.30,.79,mix(1.-undulation,fallow,.38))*(1.-damp*.62);''','''// Broad biome reflectance is rooted in the real smooth authored
  // meadow/fallow atlas and lower-frequency photograph response. Only a
  // weak non-authoritative coordinate variation prevents a repeated tile
  // from defining entire biomes. No legal mask gates the broad turf tone.
  float photo_cover=smoothstep(.38,.64,broad_lum);
  float slow_weather=rolling(p*.063+vec2(8.1,3.7));
  float damp=smoothstep(.18,.80,meadow*.46+(1.-photo_cover)*.22+(1.-fallow)*.16+slow_weather*.16);
  float dry=smoothstep(.20,.82,fallow*.48+photo_cover*.25+(1.-meadow)*.12+(1.-slow_weather)*.15)*(1.-damp*.65);''')
 edit('''// Broad directional tone suggests softly rolling pasture without
  // putting any geometry or fake impassable hill on the playable world.
  float grade=cos(phase_a)*.56+cos(phase_b)*.44;
  composed*=1.+grade*.032;
  // R125: preserve actual original 2K photograph chroma and reflectance.
  // RGB normalization is from measured genuine source means, not a
  // generated grass painting. Existing two already sampled wavelengths
  // stay unchanged (3.125m and 8.13m), no extra sample/sharpening.
  vec3 source_mean=vec3(.591,.515,.350);
  vec3 close_response=clamp(photo/source_mean,vec3(.76),vec3(1.24));
  vec3 broad_response=clamp(broad/source_mean,vec3(.80),vec3(1.20));
  composed*=mix(vec3(1.),close_response,.72)*mix(vec3(1.),broad_response,.53);''','''// Genuine source scales, not a blanket low-resolution palette:
  // low-frequency source contributes chromatic biome variation, while
  // matching fine leaf normals use mostly luminance reflectance. This
  // intentionally removes the R125 per-channel pixel-scale grit.
  vec3 source_mean=vec3(.591,.515,.350);
  float macro_luma=clamp(broad_lum/.510,.80,1.20);
  float micro_luma=clamp(lum/.510,.88,1.12);
  vec3 macro_chroma=clamp((broad/source_mean)/max(macro_luma,.45),vec3(.91),vec3(1.09));
  composed*=mix(1.,macro_luma,.58)*mix(1.,micro_luma,.52);
  composed*=mix(vec3(1.),macro_chroma,.48);''')
 edit('field=mix(field,composed,.78);','field=mix(field,composed,.86);')
 edit('vec3 worn_photo=palette_photo(textureGrad(track_photo,rp*.27+vec2(.29,.71),route_dx,route_dy).rgb);','''float road_footprint=r130_photo_filter?1.65:1.;
			vec3 worn_photo=palette_photo(textureGrad(track_photo,rp*.27+vec2(.29,.71),route_dx*road_footprint,route_dy*road_footprint).rgb);''')
 edit('''// Keep actual photographed dirt/gravel as the dominant
				// wheel-wear surface, inside the same existing route mask.
				compacted=mix(vec3(.394,.335,.257),worn_photo*vec3(.85,.82,.77),.74);''','''// Same real track photo and exact reserved support. Use the
				// photographed fine earth/gravel luminance with restrained
				// chroma and the same mip footprint as its actual normal.
				float road_luma=dot(worn_photo,vec3(.22,.70,.08));
				vec3 road_scan=mix(worn_photo,road_luma*vec3(1.10,1.,.77),.36);
				compacted=mix(vec3(.394,.335,.257),road_scan*vec3(.85,.82,.77),.67);''')
 edit('source_n=textureGrad(r82_track_normal,rp*.27+vec2(.29,.71),ndx,ndy).rgb*2.-1.;','''float road_footprint=r98_natural_landscape?1.65:1.;
						source_n=textureGrad(r82_track_normal,rp*.27+vec2(.29,.71),ndx*road_footprint,ndy*road_footprint).rgb*2.-1.;''')
 edit('source_n=textureGrad(r82_leaf_normal,p*.32,surface_dx*.32,surface_dy*.32).rgb*2.-1.;','''float leaf_footprint=r98_natural_landscape?1.65:1.;
						source_n=textureGrad(r82_leaf_normal,p*.32,surface_dx*.32*leaf_footprint,surface_dy*.32*leaf_footprint).rgb*2.-1.;''')
 edit('if(r98_natural_landscape)strength=road_sample?.48:.32;','if(r98_natural_landscape)strength=road_sample?.46:.30;')
 q=p/name;q.write_text(s);new=H(q);new_sh[old]=new
 changes.append({'target':name,'source':str(q.relative_to(root)),'before':old,'after':new})
 shader_edits[name]=edits
for name,old in pins.items():
 src=base/name;assert H(src)==old;s=src.read_text();edits=[]
 for old_shader,new_shader in new_sh.items():
  if old_shader in s:
   edits.append({'before':old_shader,'after':new_shader,'count':s.count(old_shader)});s=s.replace(old_shader,new_shader)
 assert edits
 if name=='frontier_r82_native_environment.gd':
  a='vc-r125-original-photo-forward/1';b='vc-r130-authentic-biome-material-footprint/1';s=rep(s,a,b);edits.append({'before':a,'after':b,'count':1})
 q=p/name;q.write_text(s);changes.append({'target':name,'source':str(q.relative_to(root)),'before':old,'after':H(q),'exact_anchor_replacements':edits})
# Verify R127 exact existing assets unchanged, no new files beyond source overlay.
a=json.loads((root/'vc-r125-ground-source-forward/source-photo-audit.json').read_text())['source_assets']
for x in a:assert H(base/x['path'])==x['sha256']
receipt={'schema':'vc-r130-native-authentic-biome-material-footprint-overlay/1','base_r127_import_receipt_sha256':H(base.parent/'actual-import-receipt.json'),'actual_r125_raster_diagnostic_sha256':H(p/'actual-r125-raster-diagnostic.json'),'source_only':True,'changes':changes,'exact_shader_anchors':shader_edits,'genuine_existing_2k_assets':a,'binary_additions':0,'actual_source_profile':'vc-r130-authentic-biome-material-footprint/1','material_sampling':{'meadow_detail_world_tile_m':3.125,'meadow_low_frequency_world_tile_m':1/.123,'track_wear_world_tile_m':1/.27,'matched_detail_gradient_multiplier':1.65,'macro_gradient_multiplier':6.,'new_texture_samples':0,'actual_selected_mip_unverified':True},'scope':'Existing current-visible R98/R101 native ground art gate. R125 fixed matched screenshot revealed gritty chroma high-pass; R130 separates coherent biome atlas and low-frequency source chroma from fine luma and matched normal sample footprint. No new photo, upscaling, material geometry, road/stock mask, fog/query, path or model mutation. Exact source hashes only in current R127 helpers, preserve R126 leaf art and R127 HUD. Candidate actual raster quality/performance unknown until matched screenshot; ground remains flat terrain geometry by design.'}
q=p/'overlay-receipt.json';q.write_text(json.dumps(receipt,indent=2)+'\n');print(H(q));print(new_sh)
