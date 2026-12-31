from pathlib import Path
from PIL import Image
import hashlib,json,subprocess,sys,difflib,tempfile,shutil
D=Path(__file__).resolve().parent; W=D.parent; P=W/'vc-r361-integrated-private-source/project'
sha=lambda b:hashlib.sha256(b).hexdigest()
F='frontier_r82_native_architecture.gd'
BASE=W/'vc-r368-production-building-art-prep'/F
old=BASE.read_text()
assert sha(BASE.read_bytes())=='fdeb65a3766825f5732d9119512958a032303d349494e1260902246fad72599e'
src=old
def sub(a,b):
 global src
 assert src.count(a)==1,a
 src=src.replace(a,b)
sub('func _r368_holder(v,id:int,onscreen:bool=true)->Node3D:\n','func _r368_holder(v,id:int,onscreen:bool=true)->Node3D:\n\tif id>=0 and id<v.sim.sites.size() and v.sim.sites[id].kind=="storehouse":return _r375_granary_holder(v,id,onscreen)\n')
sub('func _r368_maps(v,band:String)->Array:\n','func _r368_maps(v,band:String)->Array:\n\tif band=="stone":return _r375_granary_stone(v)\n')
sub('func _r368_rows(h:Node3D,band:String)->Array:\n','func _r368_rows(h:Node3D,band:String)->Array:\n\tif h.get_node_or_null("GranaryBody") is MeshInstance3D:return _r375_granary_rows(h,band)\n')
sub('m.normal_scale=.32\n\tm.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC\n\treturn m\n\nfunc _r368_same','m.normal_scale=.30 if band=="stone" else .32\n\tm.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC\n\treturn m\n\nfunc _r368_same')
sub('var current_ids:Dictionary={}\n\tfor key:String in r368_bound.keys():','var current_ids:Dictionary={}\n\tfor key:String in r368_bound.keys():')
sub('else:current_ids[rec.id]=true\n\t\t\tcontinue\n\t\tvar t:Array=_r368_maps(v,rec.band)','else:current_ids[rec.id]=rec.kind\n\t\t\tcontinue\n\t\tvar t:Array=_r368_maps(v,rec.band)')
sub('else:current_ids[rec.id]=true\n\t# Limit current visual owners to two paid stables; one band/one upload','else:current_ids[rec.id]=rec.kind\n\t# Limit current visual owners to two paid buildings per native kind; one band/one upload')
sub('if not current_ids.has(id) and current_ids.size()>=2:continue\n\t\tvar h:=_r368_holder(v,id)','if id<0 or id>=v.sim.sites.size():continue\n\t\tvar kind:String=v.sim.sites[id].kind\n\t\tif kind not in ["stable","storehouse"]:continue\n\t\tif not current_ids.has(id) and current_ids.values().count(kind)>=2:continue\n\t\tvar h:=_r368_holder(v,id)')
sub('for band:String in ["wood","roof"]:\n\t\t\tvar key:String="%d:%s"%[id,band]','var bands:Array[String]=["wood","stone","roof"] if kind=="storehouse" else ["wood","roof"]\n\t\tfor band:String in bands:\n\t\t\tvar key:String="%d:%s"%[id,band]')
sub('if band=="wood":\n\t\t\t\t\tr368_reason="awaiting shared original 2K timber color/normal/ARM";continue','if band!="roof":\n\t\t\t\t\tr368_reason="awaiting shared original 2K "+band+" color/normal/ARM";continue')
sub('r368_bound[key]={"id":id,"band":band,"holder":h,"rows":rows}','r368_bound[key]={"id":id,"kind":kind,"band":band,"holder":h,"rows":rows}')
sub('var actual:Array=[];var errors:Array=[]\n\tif _r368_scope(v)','var actual:Array=[];var errors:Array=[];var granary:Array=[];var granary_errors:Array=[]\n\tif _r368_scope(v)')
sub('for row:Dictionary in rec.rows:\n\t\t\t\troles.append({"role":row.role,"triangles":row.triangles,"previous_color_normal_pixels":[128,128] if rec.band=="roof" else [512,512],"actual_color_normal_arm_pixels":maps.map(func(t):return t.get_width()),"actual_source_sha256":R368WoodPins if rec.band=="wood" else [PINS.clay_diff.sha,PINS.clay_normal.sha,PINS.clay_arm.sha],"source_uv_repeats_per_metre":row.density,"actual_uv_sampling":[row.uv.x,row.uv.y],"same_mesh_pose_layers_shadow":true})','for row:Dictionary in rec.rows:\n\t\t\t\tvar old_size:Array=[512,0] if rec.band=="stone" else [128,128] if rec.kind=="stable" and rec.band=="roof" else [512,512]\n\t\t\t\tvar pins:Array=R368WoodPins if rec.band=="wood" else R375StonePins if rec.band=="stone" else [PINS.clay_diff.sha,PINS.clay_normal.sha,PINS.clay_arm.sha]\n\t\t\t\troles.append({"role":row.role,"triangles":row.triangles,"previous_color_normal_pixels":old_size,"actual_color_normal_arm_pixels":maps.map(func(t):return t.get_width()),"actual_source_sha256":pins,"source_uv_repeats_per_metre":row.density,"actual_uv_sampling":[row.uv.x,row.uv.y],"same_mesh_pose_layers_shadow":true})')
sub('actual.append({"site":rec.id,"band":rec.band,"roles":roles,"actual_geometry_role_count":roles.size(),"actual_existing_refinement_proof":R368Refinement.proof.duplicate(true),"all_three_maps_original_2k":rec.band=="wood","clay_normal_and_arm_are_1k_derivatives":rec.band=="roof"})','if rec.kind=="stable":actual.append({"site":rec.id,"band":rec.band,"roles":roles,"actual_geometry_role_count":roles.size(),"actual_existing_refinement_proof":R368Refinement.proof.duplicate(true),"all_three_maps_original_2k":rec.band=="wood","clay_normal_and_arm_are_1k_derivatives":rec.band=="roof"})\n\t\t\telse:granary.append({"site":rec.id,"band":rec.band,"roles":roles,"actual_native_locked_granary":true,"original_donor_cc_by4":true,"all_three_maps_original_2k":rec.band!="roof","clay_normal_and_arm_are_1k_derivatives":rec.band=="roof"})')
sub('if _r368_holder(v,id)!=null:errors.append({"site_band":key,"reason":r368_held[key]})','if _r368_holder(v,id)!=null:\n\t\t\t\tvar e:Dictionary={"site_band":key,"reason":r368_held[key]}\n\t\t\t\tif v.sim.sites[id].kind=="storehouse":granary_errors.append(e)\n\t\t\t\telse:errors.append(e)')
sub('"actual_current_held_bands":errors,"actual_reason":r368_reason','"actual_current_held_bands":errors,"r375_current_granary_bands":granary,"r375_current_granary_holds":granary_errors,"r375_full_granary_2k_claim":false,"actual_reason":r368_reason')
src+='\n'+(D/'granary.inc').read_text()
roles=json.loads(subprocess.check_output([sys.executable,str(D/'donor.py')],text=True))
assert sum(roles[k]['triangles'] for k in ['Timber','Boards','Door_Wood'])==982
assert roles['Stone_Trim']['triangles']==1296 and roles['Tile_Red']['triangles']==62
assert all(x['uv_degenerate_faces']==0 for x in roles.values())
# Prove source bytes and actual decode dimensions against existing official retained hashes.
stable=json.loads((W/'vc-r368-production-building-art-prep/source-receipt.json').read_text()); maps=stable['map_inputs_verified']
for name,hashv in [('medieval_blocks_03_diff_2k.jpg.bin','63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902'),('medieval_blocks_03_nor_gl_2k.jpg.bin','16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe'),('medieval_blocks_03_arm_2k.jpg.bin','50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c')]:
 k='art/native-r82-architecture/'+name; raw=(P/k).read_bytes(); assert sha(raw)==hashv and Image.open(P/k).size==(2048,2048)
 maps[k]={'sha256':hashv,'pixels':[2048,2048],'bytes':len(raw),'original_2k':True}
for k,rec in maps.items():
 assert sha((P/k).read_bytes())==rec['sha256'] and list(Image.open(P/k).size)==rec['pixels']
assert all(not l.startswith(' ') for l in src.splitlines() if l.strip())
candidate=D/F;candidate.write_text(src);patch=D/(F+'.patch')
patch.write_text(''.join(difflib.unified_diff(old.splitlines(True),src.splitlines(True),fromfile='a/'+F,tofile='b/'+F)))
with tempfile.TemporaryDirectory(dir='/tmp') as stage:
 shutil.copyfile(BASE,Path(stage)/F)
 subprocess.run(['git','apply','--check',str(patch)],cwd=stage,check=True,capture_output=True)
 subprocess.run(['git','apply',str(patch)],cwd=stage,check=True,capture_output=True)
 assert (Path(stage)/F).read_bytes()==candidate.read_bytes()
rec={'schema':'vc-r375-native-granary-art-source/1','status':'SOURCE_ONLY','depends_on_exact_prior_lane_receipt':sha((W/'vc-r368-production-building-art-prep/source-receipt.json').read_bytes()),'files':[{'path':F,'before':sha(BASE.read_bytes()),'after':sha(candidate.read_bytes()),'candidate':str(candidate.relative_to(W)),'patch':str(patch.relative_to(W)),'patch_sha256':sha(patch.read_bytes())}],'exact_retained_granary_sha256':'8b1b608c2245e12d8ee603f50abef1712e3356717443a3ae75cf149b24da116f','credit':'Vinish.dev Granary source CC BY 4.0; independent Poly Haven CC0 Medieval Wood, Medieval Blocks 03, Clay Roof Tiles 02 existing original bytes','donor_roles_verified':roles,'wood_original_2k_triangles':982,'stone_original_2k_triangles':1296,'clay_original_2k_color_only_triangles':62,'clay_aux_original_2k':False,'map_inputs_verified':maps,'existing_shared_original_wood_and_stone_uploads_reused':True,'new_raw_count':0,'new_uid_paths':0,'max_paid_storehouses':2,'max_paid_stables_unchanged':2,'once_per_idle_frame_inherited_guard':True,'patch_apply_exact':True,'unchanged_native_geometry_authority':True,'actual_runtime':False,'actual_material_bound':False,'actual_raster':False,'physical_phone':False,'limitations':'Existing source only, dependent on exact R368 stable candidate. Original 2K wood and masonry PBR replaces exact 512² source groups (ashlar lacked normal map); clay original 2K diffuse and matching already-rotated 1K normal/ARM; remaining Iron intentionally retained. Future actual six owner Warden paid complete visible granary route only; no rendered or screenshot claim.'}
(D/'source-receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
print(json.dumps(rec,indent=2))
