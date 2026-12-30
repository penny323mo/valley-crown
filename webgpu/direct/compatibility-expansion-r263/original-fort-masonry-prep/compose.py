from pathlib import Path
import hashlib,json,difflib
from PIL import Image
W=Path(__file__).resolve().parent.parent
D=Path(__file__).resolve().parent
S=W/'vc-r258-integrated-private-source/project'
OLD=W/'vc-r69-startup-private-stage/assets/hd-material-r54'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def textsha(s): return hashlib.sha256(s.encode()).hexdigest()
def replace_once(s,a,b): 
    assert s.count(a)==1, (a,s.count(a))
    return s.replace(a,b,1)
R78='frontier_r78_native_detailed_keep.gd'
R82='frontier_r82_native_architecture.gd'
CRED='art/native-r70-hd/SOURCE-CREDITS.json'
NORMAL='modular_fort_01_wall_nor_gl_2k.jpg'
ARM='modular_fort_01_wall_arm_2k.jpg'
PINS={
    'normal':(NORMAL,4606374,'86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f'),
    'arm':(ARM,3485850,'41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de'),
}
SOURCE_SHA='6b309fc06e6d1533e87f19b09da756175e0d8403e06f23cfa08849c70a1d2aea'
assert sha(S.parent/'source-receipt.json')==SOURCE_SHA
assert sha(S/R78)=='e198961cd29539f7af1b3a02f89727d01c6182ce9bd5a3dd8cbe7bb88f4dd606'
assert sha(S/R82)=='ef9326f697fde9830495cf6b6c5d3b0693a8823ad3eb094b371cce74c1c4ec39'
old_credits=json.loads((OLD/'SOURCE-CREDITS.json').read_text())
orig_credits=json.loads((S/CRED).read_text())
source_notice={}
for role,(file,size,hashvalue) in PINS.items():
    p=OLD/file
    source=old_credits['modes']['full-2k']['rows']['assets/hd-material-r54/'+file]
    derived=next(x for x in orig_credits['rows'] if x['role']=='fort_wall_'+role)
    assert p.stat().st_size==size and sha(p)==hashvalue==source['sha256']==source['officialSha256']==derived['officialSha256']
    assert source['derived']==False and source['license']=='CC0 1.0' and source['creator']=='Rico Cilliers' and source['sourceDimensions']==[2048,2048]
    with Image.open(p) as im: assert im.size==(2048,2048) and im.format=='JPEG'
    source_notice[role]={**source,'role':'r263_original_fort_wall_'+role,'native_path':'art/native-r70-hd/'+file+'.bin','already_admitted_derived_native_path':derived['native_path'],'already_admitted_derived_sha256':derived['sha256']}
assert 'art/native-r70-hd/*.bin' in (S/'export_presets.cfg').read_text()
def patch_r78(s):
    s=replace_once(s,'var reason:=""\n','''var reason:=""
# R263 private original masonry detail. Two exact old 1K derivative
# auxiliaries remain fallback; no new diffuse, geometry or visibility data.
const R263_FLAG="--r263-original-fort-masonry-private"
const R263_SOURCE_ROOT="res://art/native-r70-hd/"
const R263_MAPS:Dictionary={"normal":{"file":"modular_fort_01_wall_nor_gl_2k.jpg.bin","bytes":4606374,"sha":"86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f"},"arm":{"file":"modular_fort_01_wall_arm_2k.jpg.bin","bytes":3485850,"sha":"41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de"}}
var r263_textures:Dictionary={}
var r263_rows:Array[Dictionary]=[]
var r263_failed:=""
var r263_committed:=false
''')
    s=replace_once(s,'\tfit_scale=0.;model_id=0;attempted=false;reason=""','''\tfit_scale=0.;model_id=0;attempted=false;reason=""
\tr263_rows.clear();r263_textures.clear();r263_committed=false;r263_failed=""''')
    # Only actual current castle/complete curtain material identities are admitted.
    # Rows hold exact original overrides; merge material change atomically after
    # both genuine maps exist.
    anchor='func _curtain_receipt(v,current:bool)->Array:\n'
    new='''func _r263_requested()->bool:
\treturn "--r126-native-quality-private" in OS.get_cmdline_user_args() and R263_FLAG in OS.get_cmdline_user_args()

func _r263_masonry(v)->Array[Dictionary]:
\tif not current_visible_detail(v) or actual_stone.size()!=1 or curtain_rows.size()!=2:return []
\tif v.camera==null or v.camera.is_position_behind(donor.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(donor.global_position)):return []
\tvar diffuse:Texture2D=v.r70_native_hd.textures.get("fort_wall_diff")
\tvar normal:Texture2D=v.r70_native_hd.textures.get("fort_wall_normal")
\tvar arm:Texture2D=v.r70_native_hd.textures.get("fort_wall_arm")
\tif diffuse==null or normal==null or arm==null or diffuse.get_size()!=Vector2(2048,2048) or normal.get_size()!=Vector2(1024,1024) or arm.get_size()!=Vector2(1024,1024):return []
\tvar rows:Array[Dictionary]=[]
\tvar castle:Dictionary=actual_stone[0]
\tvar sm:MeshInstance3D=castle.mesh
\tvar st:StandardMaterial3D=castle.mat
\tif not is_instance_valid(sm) or not sm.is_visible_in_tree() or sm.layers==0 or not sm.mesh is ArrayMesh or sm.mesh.get_surface_count()!=1 or sm.mesh.surface_get_material(0).resource_name!="stone_l1" or (sm.mesh as ArrayMesh).surface_get_array_index_len(0)!=7232*3:return []
\trows.append({"mesh":sm,"slot":0,"mat":st,"row":castle,"role":"stone_l1","material_key":"mat","triangles":7232})
\tfor r:Dictionary in curtain_rows:
\t\tvar cm:MeshInstance3D=r.mesh
\t\tvar slot:int=r.slot
\t\tif not is_instance_valid(cm) or not cm.is_visible_in_tree() or cm.layers==0 or cm.mesh!=Curtain.merged or cm.mesh.get_surface_count()!=2 or Curtain.triangle_count(cm.mesh)!=2534 or cm.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or slot not in [0,1]:return []
\t\tvar count:int=int((cm.mesh as ArrayMesh).surface_get_array_index_len(slot)/3)
\t\tif count<=0:return []
\t\trows.append({"mesh":cm,"slot":slot,"mat":r.material,"row":r,"role":"curtain_wall" if slot==0 else "curtain_cap","material_key":"material","triangles":count})
\tif rows[1].slot==rows[2].slot or int(rows[1].triangles)+int(rows[2].triangles)!=2534:return []
\tfor r:Dictionary in rows:
\t\tvar orig:StandardMaterial3D=r.mat
\t\tif not is_instance_valid(orig) or r.mesh.get_active_material(r.slot)!=orig or orig.albedo_texture!=diffuse or orig.normal_texture!=normal or orig.roughness_texture!=arm or orig.ao_texture!=arm or not orig.normal_enabled or not orig.ao_enabled or not orig.uv1_triplanar or not orig.uv1_world_triplanar or orig.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN or orig.ao_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_RED:return []
\treturn rows

func _r263_load(role:String)->bool:
\tvar pin:Dictionary=R263_MAPS[role]
\tvar path:String=R263_SOURCE_ROOT+pin.file
\tvar bytes:=FileAccess.get_file_as_bytes(path)
\tif bytes.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return false
\tvar image:=Image.new()
\tif image.load_jpg_from_buffer(bytes)!=OK or image.get_width()!=2048 or image.get_height()!=2048:return false
\tif image.generate_mipmaps(role=="normal")!=OK:return false
\tvar texture:=ImageTexture.create_from_image(image)
\tif texture==null or texture.get_size()!=Vector2(2048,2048):return false
\ttexture.resource_name="R263 original CC0 masonry "+role+" "+str(pin.sha)
\tr263_textures[role]=texture
\treturn true

# Called only in existing R82 architecture work loop, after normal castle
# stages finish. Shared upload frame budget prevents a second R82 decode
# the same frame. Returns true only when an operation actually ran.
func r263_tick(v)->bool:
\tif not _r263_requested() or r263_committed or not r263_failed.is_empty() or v.sim.ticks<40:return false
\tvar rows:=_r263_masonry(v)
\tif rows.size()!=3:return false
\tvar frame:int=Engine.get_process_frames()
\tif v.r82_native_architecture.last_upload_frame==frame:return false
\tfor role:String in ["normal","arm"]:
\t\tif not r263_textures.has(role):
\t\t\tv.r82_native_architecture.last_upload_frame=frame
\t\t\tif not _r263_load(role):
\t\t\t\tr263_failed="exact original 2K source unavailable: "+role
\t\t\t\tr263_textures.clear()
\t\t\treturn true
\tvar staged:Array[Dictionary]=[]
\tfor r:Dictionary in rows:
\t\tvar replacement:=r.mat.duplicate() as StandardMaterial3D
\t\tif replacement==null:
\t\t\tr263_failed="masonry material clone unavailable"
\t\t\tr263_textures.clear()
\t\t\treturn true
\t\treplacement.normal_texture=r263_textures.normal
\t\treplacement.roughness_texture=r263_textures.arm
\t\treplacement.ao_texture=r263_textures.arm
\t\tr["replacement"]=replacement
\t\tr["prior_override"]=r.mesh.get_surface_override_material(r.slot)
\t\tr["original_mesh"]=r.mesh.mesh
\t\tr["original_pose"]=r.mesh.global_transform
\t\tr["original_shadow"]=r.mesh.cast_shadow
\t\tr["original_layers"]=r.mesh.layers
\t\tstaged.append(r)
\tfor r:Dictionary in staged:r.mesh.set_surface_override_material(r.slot,r.replacement)
\tfor r:Dictionary in staged:
\t\tif r.mesh.get_active_material(r.slot)!=r.replacement or r.mesh.mesh!=r.original_mesh or not r.mesh.global_transform.is_equal_approx(r.original_pose) or r.mesh.cast_shadow!=r.original_shadow or r.mesh.layers!=r.original_layers:
\t\t\tfor prior:Dictionary in staged:prior.mesh.set_surface_override_material(prior.slot,prior.prior_override)
\t\t\tr263_failed="actual current masonry assignment held"
\t\t\tr263_textures.clear()
\t\t\treturn true
\tfor r:Dictionary in staged:
\t\tvar native_row:Dictionary=r.row
\t\tnative_row[r.material_key]=r.replacement
\tr263_rows=staged
\tr263_committed=true
\treturn true

func _r263_current(v)->bool:
\tif not r263_committed or not current_visible_detail(v) or r263_rows.size()!=3 or r263_textures.size()!=2:return false
\tvar diffuse:Texture2D=v.r70_native_hd.textures.get("fort_wall_diff")
\tfor r:Dictionary in r263_rows:
\t\tvar n:MeshInstance3D=r.mesh
\t\tvar m:StandardMaterial3D=r.replacement
\t\tif not is_instance_valid(n) or not n.is_visible_in_tree() or n.get_active_material(r.slot)!=m or n.mesh!=r.original_mesh or not n.global_transform.is_equal_approx(r.original_pose) or n.cast_shadow!=r.original_shadow or n.layers!=r.original_layers or m.albedo_texture!=diffuse or m.normal_texture!=r263_textures.normal or m.roughness_texture!=r263_textures.arm or m.ao_texture!=m.roughness_texture:return false
\treturn true

func _r263_expected_aux(v,role:String)->Texture2D:
\tif r263_committed:return r263_textures.get(role)
\treturn v.r70_native_hd.textures.get("fort_wall_"+role)

func _r263_receipt(v)->Dictionary:
\tvar ready:bool=_r263_current(v)
\tvar rows:Array=[]
\tif ready:
\t\tfor r:Dictionary in r263_rows:rows.append({"role":r.role,"triangles":r.triangles,"diffuse_pixels":2048,"normal_pixels":2048,"arm_pixels":2048,"same_original_mesh_pose_layers_shadows":true})
\treturn {"schema":"vc-r263-native-original-fort-masonry-private/1","actual_requested":_r263_requested(),"actual_current_bound":ready,"actual_roles":rows,"actual_source_aux_sha256":[R263_MAPS.normal.sha,R263_MAPS.arm.sha] if ready else [],"prior_derived_aux_pixels":1024,"actual_existing_diffuse_reused":ready,"error":r263_failed,"actual_raster":false,"phone_verified":false}

'''
    s=replace_once(s,anchor,new+anchor)
    # Current receipt must report truthful actual dimensions in opt-in, no
    # default receipt changes other than additive explicit candidate evidence.
    s=s.replace('m.normal_texture!=v.r70_native_hd.textures.get("fort_wall_normal") or m.ao_texture!=v.r70_native_hd.textures.get("fort_wall_arm")','m.normal_texture!=_r263_expected_aux(v,"normal") or m.ao_texture!=_r263_expected_aux(v,"arm")')
    s=s.replace('m.normal_texture==v.r70_native_hd.textures.get("fort_wall_normal") and m.ao_texture==v.r70_native_hd.textures.get("fort_wall_arm")','m.normal_texture==_r263_expected_aux(v,"normal") and m.ao_texture==_r263_expected_aux(v,"arm")')
    s=replace_once(s,'"curtain_binding_error":curtain_reason,"actual_raster_verified"','"curtain_binding_error":curtain_reason,"r263_original_fort_masonry":_r263_receipt(v),"actual_raster_verified"')
    return s
def patch_r82(s):
    return replace_once(s,'\t# A single candidate per refresh. Old scene stays rendered until all\n','\t# Private original 2K main masonry, one existing architecture operation.\n\tif v.r78_detailed_keep.r263_tick(v):return\n\t# A single candidate per refresh. Old scene stays rendered until all\n')
rows=[]
for p,fn in ((R78,patch_r78),(R82,patch_r82)):
    before=(S/p).read_text()
    after=fn(before)
    target=D/p;target.write_text(after)
    patch=''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),'a/'+p,'b/'+p))
    (D/(p+'.patch')).write_text(patch)
    rows.append({'path':p,'before_sha256':textsha(before),'after_sha256':sha(target),'patch_sha256':sha(D/(p+'.patch'))})
# Exact pre-existing credit source remains preserved; append the candidate
# section separately into already-exported credit JSON.
credits={**orig_credits,'r263_original_fort_aux_candidate':[source_notice[x] for x in ('normal','arm')]}
out=D/'SOURCE-CREDITS-r263.json';out.write_text(json.dumps(credits,ensure_ascii=False,indent=2)+'\n')
rows.append({'path':CRED,'before_sha256':sha(S/CRED),'after_sha256':sha(out),'overlay_file':out.name})
raw=[]
for role,(file,size,hashvalue) in PINS.items():
    raw.append({'source_path':str((OLD/file).relative_to(W)),'target_path':'art/native-r70-hd/'+file+'.bin','bytes':size,'sha256':hashvalue,'license':'CC0 1.0','width':2048,'height':2048,'no_resample':True})
receipt={'schema':'vc-r263-original-fort-masonry-source-only/1','exact_actual_base_source_receipt_sha256':SOURCE_SHA,'actual_base_project':'vc-r258-integrated-private-source/project','source_changes':rows,'existing_exact_raw_assets_to_link_only_on_integration':raw,'extra_raw_source_bytes':sum(x['bytes'] for x in raw),'new_diffuse_bytes':0,'actual_source_original_bytes_verified':True,'source_credit_manifest_sha256':sha(OLD/'SOURCE-CREDITS.json'),'r263_private_flags':['--r126-native-quality-private','--r263-original-fort-masonry-private'],'source_triangle_scope':{'main_stone':7232,'curtain_two_materials':2534,'total':9766},'source_material_binding_candidate_only':True,'actual_runtime':False,'new_raw_copied':False,'actual_raster':False,'actual_phone':False,'public':False,'preserved_query_mesh_and_fog':True,'source_loader_staged_existing_r82_upload_frame':True,'known_limitations':['Only actual current own visible Warden castle and exterior curtain, not paid halls, enemy, 2P or 6P.','Normal and ARM top 2K source fidelity increases; no raster or perceived clarity claim.','Requires exact original two assets inserted at indicated paths; existing .bin include glob covers raw files.','Raw archive transfer adds 8.09 MB, two live 2K RGBA+mip textures can increase working-set; no mobile performance estimate.','Atomic three material mount waits if existing R78 curtain incomplete.']}
(D/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(sha(D/'source-receipt.json'), rows)
