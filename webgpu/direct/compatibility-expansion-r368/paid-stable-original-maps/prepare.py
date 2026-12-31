from pathlib import Path
import json,hashlib,difflib,subprocess,sys,io
from PIL import Image
D=Path(__file__).resolve().parent;W=D.parent;P=W/'vc-r361-integrated-private-source/project'
sha=lambda b:hashlib.sha256(b).hexdigest()
bases={'frontier_r82_native_architecture.gd':'7fdd1cfbbaf61466ddc72caa97894c96c82bdfcf2444ad64ebcda7338b6f9278','frontier_v15_civic_crossroads_product_preview_view.gd':'58eaa2aaa16fa9fa6b851178907541c79759c259e14098e649d59b13c2b7a9c0','frontier_r301_six_native_hud.gd':'f90b185621a29d8900ebc25bf18c65be10ec823b188590ceeabf8707fba95775'}
src={}
for k,h in bases.items():
 assert sha((P/k).read_bytes())==h,k
 src[k]=(P/k).read_text()
src['frontier_r82_native_architecture.gd']+='\n'+(D/'stable.inc').read_text()
def replace(k,a,b):
 assert src[k].count(a)==1,(k,a)
 src[k]=src[k].replace(a,b)
v='frontier_v15_civic_crossroads_product_preview_view.gd'
replace(v,'var r350_six_ore\n','var r350_six_ore\nvar r368_stable_arch\n')
replace(v,'\tr350_six_ore.tick(self)\n','\tr350_six_ore.tick(self)\n\tif r368_stable_arch==null:r368_stable_arch=R82NativeArchitecture.new()\n\tr368_stable_arch.r368_stable_tick(self)\n')
src[v]+='\nfunc r368_native_stable_receipt()->Dictionary:\n\treturn r368_stable_arch.r368_stable_receipt(self) if r368_stable_arch!=null else {}\n'
u='frontier_r301_six_native_hud.gd'
replace(u,'"r359_paid_batch_training":_r359_batch_receipt(v),','"r368_native_paid_stable":v.r368_native_stable_receipt() if v.has_method("r368_native_stable_receipt") else {},"r359_paid_batch_training":_r359_batch_receipt(v),')
roles=json.loads(subprocess.check_output([sys.executable,str(D/'donor.py')],text=True))
assert sum(x['refined']['triangles'] for k,x in roles.items() if k!='Tile_Red')==747 and roles['Tile_Red']['refined']['triangles']==62
assert all(x['refined']['uv_degenerate_faces']==0 for x in roles.values())
pins={
 'art/native-r80-paid-halls/medieval_wood_diff_2k.jpg.bin':('90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413',2048),
 'art/native-r80-paid-halls/medieval_wood_nor_gl_2k.jpg.bin':('499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56',2048),
 'art/native-r80-paid-halls/medieval_wood_arm_2k.jpg.bin':('73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2',2048),
 'art/native-r82-architecture/clay_roof_tiles_02_diff_2k.jpg.bin':('570e1878985993bf81433d785b4fa2d4ab9f6d32447706193089b11ff0851731',2048),
 'art/native-r82-architecture/clay_roof_tiles_02_nor_gl_r82_cw90_1k.jpg.bin':('c1a0398d0b93eb7e5572ca154d867924d1f5da044467e307d72b796cf2a0dbd7',1024),
 'art/native-r82-architecture/clay_roof_tiles_02_arm_r82_cw90_1k.jpg.bin':('731d534a5d1a92c2f8b63c7a3726f042c5c401e118cf92d85b23a4958a0b74a5',1024)}
maps={}
for k,(pin,side) in pins.items():
 raw=(P/k).read_bytes();im=Image.open(io.BytesIO(raw));assert sha(raw)==pin and im.size==(side,side)
 maps[k]={'sha256':pin,'pixels':[side,side],'bytes':len(raw),'original_2k':side==2048}
files=[]
for k,s in src.items():
 assert all(not l.startswith(' ') for l in s.splitlines() if l.strip()),k
 candidate=D/k;candidate.write_text(s);patch=D/(k+'.patch')
 patch.write_text(''.join(difflib.unified_diff((P/k).read_text().splitlines(True),s.splitlines(True),fromfile='a/'+k,tofile='b/'+k)))
 files.append({'path':k,'before':bases[k],'after':sha(candidate.read_bytes()),'candidate':str(candidate.relative_to(W)),'patch':str(patch.relative_to(W)),'patch_sha256':sha(patch.read_bytes())})
rec={'schema':'vc-r368-six-authored-stable-source/1','status':'SOURCE_ONLY','files':files,'exact_stable_glb_sha256':'4539422edfadb091a1394f16952b0a0013b075e7a91a0fe4f70b4e69a2fb7694','donor_credit':'Vinish.dev Stable CC BY 4.0; original geometry with existing R132b refinement','offline_exact_role_uv_and_refined_geometry':roles,'wood_original_2k_triangles':747,'roof_original_2k_diffuse_only_triangles':62,'roof_original_aux_dimensions':[1024,1024],'map_inputs_verified':maps,'wood_uploads':0,'max_existing_clay_map_uploads_per_frame':1,'max_current_paid_stables':2,'new_source_raw_count':0,'new_uid_paths':0,'gameplay_or_mesh_mutation':False,'actual_runtime':False,'actual_material_bound':False,'actual_raster':False,'physical_phone':False,'limitations':'2K authentic CC0 Medieval Wood color/normal/ARM for four current native stable timber roles. Existing compatible original Clay Roof Tiles 02 2K diffuse; normal/ARM exact consistently rotated 1K derivatives from R82, not original 2K. No claim of full 2K stable or live image. Source gate requires actual paid completed owner Warden onscreen full native fog visibility, exact original donor/refinement source paths, physical fit, original active maps and UV/triangle pins.'}
(D/'source-receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
print(json.dumps(rec,indent=2))
