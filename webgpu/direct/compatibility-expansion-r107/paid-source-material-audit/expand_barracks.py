from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent;P=D.parent/'vc-r105-four-civic-gameplay-private-source/project';src=D/'frontier_r82_native_architecture.gd'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=src.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a;s=s.replace(a,b)
rep('const R107StorehouseArt=preload("res://frontier_realm_storehouse_art.gd")','''const R107StorehouseArt=preload("res://frontier_realm_storehouse_art.gd")
const R107Stone=preload("res://frontier_r70_native_four_hd.gd")
const R107StoneForecourt=preload("res://frontier_realm_stone_forecourt.gd")''')
rep('func _band_ready(band:String)->bool:', '''# R70 already owns the original verified 2K fort wall and 1K matching
# maps. Borrow the same Texture2D instances; no duplicate GPU uploads.
func _r107_shared_stone(v)->bool:
	for role:String in ROLES:
		var key:String="stone_"+role
		if textures.has(key):continue
		var frame:int=Engine.get_process_frames()
		if frame==last_upload_frame:return true
		last_upload_frame=frame
		var tex:Texture2D=v.r70_native_hd.exact_texture("fort_wall_"+role)
		var pin:Dictionary=R107Stone.PINS["fort_wall_"+role]
		if tex==null or tex.get_size()!=Vector2(pin.size,pin.size):return false
		textures[key]=tex
		return true
	return true

func _r107_pin(band:String,role:String)->Dictionary:
	return R107Stone.PINS["fort_wall_"+role] if band=="stone" else PINS[band+"_"+role]

func _band_ready(band:String)->bool:''')
rep('var size:int=128 if band=="clay" else 512','''if src.resource_name in ["Stone","Stone_Trim"] and band in ["stone","dressed"]:
		return old.albedo_texture.get_size()==Vector2(512.,512.) and old.normal_texture.get_size()==Vector2(512.,512.) and old.albedo_texture.resource_path==R107StoneForecourt.WALL_DIFF and old.normal_texture.resource_path==R107StoneForecourt.WALL_NORMAL and old.ao_texture!=null and old.roughness_texture==old.ao_texture and old.ao_texture.resource_path==R107StoneForecourt.WALL_ARM and old.uv1_triplanar and old.uv1_world_triplanar and old.ao_enabled
	var size:int=128 if band=="clay" else 512''')
rep('if kind=="barracks" and role=="Tile_Red":band="roof"','''if kind=="barracks" and role=="Stone":band="stone"
			elif kind=="barracks" and role=="Stone_Trim":band="dressed"
			elif kind=="barracks" and role=="Tile_Red":band="roof"''')
rep('if tris<=0:return []\n\t\t\tvar key:String=str(node.name)+":"+role','''if tris<=0:return []
			if kind=="barracks" and (role=="Stone" and tris!=592 or role=="Stone_Trim" and tris!=408):return []
			var key:String=str(node.name)+":"+role''')
rep('var expected:Array=["AuthenticStoneDrillHall:Tile_Red","AuthenticStoneDrillHall:Door_Wood"] if kind=="barracks" else','var expected:Array=["AuthenticStoneDrillHall:Stone","AuthenticStoneDrillHall:Stone_Trim","AuthenticStoneDrillHall:Tile_Red","AuthenticStoneDrillHall:Door_Wood"] if kind=="barracks" else')
rep('if row.has("r107_uv_scale"):\n\t\t\t\t# Original physical maps:','''if i>=0 and row.role in ["Stone","Stone_Trim"]:
				# Preserve existing real world-triplanar masonry sampling on
				# matching broad stone. Dressed trim uses compatible 2m photo
				# and differentiated existing tint; no source UV deformation.
				m.uv1_scale=row.old.uv1_scale if band=="stone" else Vector3.ONE*.50
				m.normal_scale=.40
			elif row.has("r107_uv_scale"):
				# Original physical maps:''')
rep('if not _load_one(band):errors[i]="exact "+band+" resource unavailable"','if not (_r107_shared_stone(v) if band=="stone" else _load_one(band)):errors[i]="exact "+band+" resource unavailable"')
rep('"diffuse_sha256":PINS[band+"_diff"].sha,"normal_sha256":PINS[band+"_normal"].sha,"arm_sha256":PINS[band+"_arm"].sha','"diffuse_sha256":_r107_pin(band,"diff").sha,"normal_sha256":_r107_pin(band,"normal").sha,"arm_sha256":_r107_pin(band,"arm").sha')
out=D/'frontier_r82_native_architecture.storehouse-hall.gd';out.write_text(s)
r={'schema':'vc-r107-expanded-native-paid-hall-stone-source/1','base_r105_helper_sha256':sha(P/'frontier_r82_native_architecture.gd'),'storehouse_patch_sha256':sha(src),'expanded_patch_sha256':sha(out),'source_only':True,'no_new_raw_assets':True,'scope':'Storehouse exact four authored slots plus actual current completed barracks main authored 592-triangle Stone and 408-triangle Stone_Trim (existing R82 real role checks, old material exact 512 triplanar). Stone borrows actual R70 verified shared 2K modular fort wall PBR, trim existing shared 2K Medieval Blocks 03 PBR; original building geometry, UV/world sampling, precise current paid mask/query remain. No gate/pier geometry or material change. House held because current actual native packed Tevy .scn mesh role/texture closure not independently known.'}
(D/'expanded-receipt.json').write_text(json.dumps(r,indent=2)+'\n')
