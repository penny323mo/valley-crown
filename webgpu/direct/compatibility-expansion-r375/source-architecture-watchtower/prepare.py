#!/usr/bin/env python3
"""Exact source-only current own watchtower material candidate. No engine or asset writes."""
import json,struct,hashlib,math,difflib,subprocess,tempfile
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r366-integrated-private-source';P=B/'project';F='frontier_r345_six_paid_barracks_masonry.gd'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,m):
 if not v:raise ValueError('HOLD '+m)
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
A='3d89bfbe73dac4910a0805ec793df36bf0c20ab7626a42368db77afc5c1a74db';S='fbd5004a8a8a4e822fd45f1f924cc948632a9b72bbda84a575bb1a3a4c29e241';R374='fdbc569d93977cb78663a06f215fde38ca0ef6a03083f5628d7f929cfc7ff7d2'
assert sha(B/'actual-import-receipt.json')==A and sha(B/'actual-source-files.json')==S
r=W/'vc-r374-integrated-product-prep/source-receipt.json';need(sha(r)==R374,'actual-R366-bound reviewed R374');rr=json.loads(r.read_text());need(F not in rr['changed_source'],'unchanged exact R374 target baseline')
led=json.loads((B/'actual-source-files.json').read_text()); imports=json.loads((B/'actual-import-files.json').read_text());need(led[F]==sha(P/F),'exact source')
asset='art/settlement/realm-lookout.glb';imp=asset+'.import';scn='.godot/imported/realm-lookout.glb-284a4075250fe657a8323d6d3c63cd57.scn'
assetpins={asset:'7a7d769a37b253cdcb9639bbaf894e9ec8cc9075c50f468c98e65781307a0e46',imp:'d0630958dd222647e7540d6e33d53b0a10db7457061831f8fc22fa1c14a12fc9',scn:'add1ad134eed46672ac68601f87fd6fed75a51233b2bfc53fac5856877f8298c'}
need(all(sha(P/k)==h and (led|imports)[k]==h for k,h in assetpins.items()),'exact original donor/import')
# Independent authored UV/world density analysis, no synthetic mesh.
raw=(P/asset).read_bytes();n,t=struct.unpack_from('<II',raw,12);need(t==0x4e4f534a,'source glb JSON chunk');j=json.loads(raw[20:20+n]);binary=raw[28+n:]; need(len(j['nodes'])==1 and j['nodes'][0]=={'name':'RTS_Watchtower','mesh':0},'exact original untransformed donor node')
def accessor(i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];typ={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']];w={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];width=struct.calcsize('<'+typ*w);base=v.get('byteOffset',0)+a.get('byteOffset',0);step=v.get('byteStride',width)
 return [struct.unpack_from('<'+typ*w,binary,base+step*k) for k in range(a['count'])]
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
roles={};excluded={'Ground_Dirt','Grass'};densities={};material_specs={};bands={'Masonry':('stone',.68,'masonry',False),'Timber':('timber',1.59,'oak',True),'Boards':('timber',1.59,'boards',True),'Planks_Floor':('timber',1.59,'boards',True),'Roof_Team':('slate',.55,'teamroof',True)}
for primitive in j['meshes'][0]['primitives']:
 m=j['materials'][primitive['material']];role=m['name'];ids=[q[0] for q in accessor(primitive['indices'])];need(len(ids)%3==0,'indexed original triangles');count=len(ids)//3
 if role not in excluded:roles[role]=count
 if role not in bands:continue
 v=accessor(primitive['attributes']['POSITION']);uv=accessor(primitive['attributes']['TEXCOORD_0']);sa=ua=0;deg=0
 for i in range(0,len(ids),3):
  a,b,c=ids[i:i+3];area=math.sqrt(sum(x*x for x in cross(sub(v[b],v[a]),sub(v[c],v[a]))))*.5*.296**2
  if area<=1e-7:deg+=1;continue
  u,w=sub(uv[b],uv[a]),sub(uv[c],uv[a]);sa+=area;ua+=abs(u[0]*w[1]-u[1]*w[0])*.5
 density=math.sqrt(ua/sa); band,target,tail,normal=bands[role];need(bool(m.get('normalTexture'))==normal,'original normal material role '+role)
 filename=f'art/settlement/realm-lookout_{tail}.jpg';nn=filename.replace('.jpg','_normal.jpg');orig={filename:{'sha256':sha(P/filename),'pixels':Image.open(P/filename).size}};need(orig[filename]['pixels']==(512,512),'source original 512 color')
 if normal:orig[nn]={'sha256':sha(P/nn),'pixels':Image.open(P/nn).size};need(orig[nn]['pixels']==(512,512),'source original 512 normal')
 material_specs[role]={'band':band,'triangles':count,'native_repeat':density,'target_repeat':target,'degenerate_source_triangles':deg,'native_area_m2':sa,'uv_area':ua,'source_original_maps':orig,'old_normal_enabled':normal,'new_original_2k_repeats_per_metre':target,'uv_override_factor':target/density};need(.12<target/density<1.,'new physical scale within reviewed bound')
need(roles=={'Masonry':44,'Timber':954,'Boards':290,'Planks_Floor':44,'Roof_Team':16,'Team_Blue':32,'Gold':180,'Iron':144,'Fire':68,'Coal':132},'exact ten native retained role partition')
need(sum(roles.values())==1904 and sum(x['triangles'] for x in material_specs.values())==1348,'exact role closure')
# Same PBR sources already loaded by R263/R351/R359 and reused by R366 paid halls.
map_paths={'stone':['art/native-r70-hd/modular_fort_01_wall_diff_2k.jpg.bin','art/native-r70-hd/modular_fort_01_wall_nor_gl_2k.jpg.bin','art/native-r70-hd/modular_fort_01_wall_arm_2k.jpg.bin'],'timber':['art/native-r80-paid-halls/medieval_wood_diff_2k.jpg.bin','art/native-r80-paid-halls/medieval_wood_nor_gl_2k.jpg.bin','art/native-r80-paid-halls/medieval_wood_arm_2k.jpg.bin'],'slate':['art/native-r80-paid-halls/roof_slates_02_diff_2k.jpg.bin','art/native-r80-paid-halls/roof_slates_02_nor_gl_2k.jpg.bin','art/native-r80-paid-halls/roof_slates_02_arm_2k.jpg.bin']}
# R70 original wall photo path may retain its exact shipped asset basename only.
for band,paths in map_paths.items():
 for p in paths:need((P/p).is_file() and sha(P/p)==led[p] and Image.open(P/p).size==(2048,2048),'exact original physical 2K '+p)
map_specs={band:[{'path':p,'sha256':sha(P/p),'bytes':(P/p).stat().st_size,'pixels':[2048,2048]} for p in paths] for band,paths in map_paths.items()}
# Donor roof override old slate is exactly existing licensed 512 texture/maps.
for tail in ['castle-keep-lod_slate.jpg','castle-keep-lod_slate_normal.jpg']:
 p=P/'art/strongholds'/tail;need(Image.open(p).size==(512,512) and sha(p)==led[str(p.relative_to(P))],'old actual slate lineage')
source=(P/F).read_text();candidate=source
old='const HD=preload("res://frontier_r70_native_four_hd.gd")';need(candidate.count(old)==1,'existing dependency');candidate=candidate.replace(old,old+'\nconst Lookout=preload("res://frontier_realm_lookout.gd")',1)
old='\tfinish_held.clear();finish_reason="not_attempted";finish_next_probe=0';need(candidate.count(old)==1,'reset owner');candidate=candidate.replace(old,old+'\n\t_r375_tower_reset()',1)
old='\t_finish_tick(v,frame)';need(candidate.count(old)==1,'one normal scheduler slot');candidate=candidate.replace(old,old+'\n\tif last_frame!=frame:_r375_tower_tick(v,frame,maps)',1)
old='"r366_original_roof_door":_finish_receipt(v),';need(candidate.count(old)==1,'existing public native readback nested');candidate=candidate.replace(old,old+'"r375_native_watchtower_roles":_r375_tower_receipt(v),',1)
append=(D/'watchtower-lane.gdpart').read_text();candidate+='\n'+append
need(all(not(line.startswith(' ')) for line in candidate.splitlines() if line.strip()),'exact mixed indentation guard')
need(not (D/F).exists(),'fresh source candidate');(D/F).write_text(candidate)
patch=''.join(difflib.unified_diff(source.splitlines(keepends=True),candidate.splitlines(keepends=True),fromfile='a/'+F,tofile='b/'+F));(D/'r375.patch').write_text(patch)
with tempfile.TemporaryDirectory(dir=D) as tmp:
 p=Path(tmp)/F;p.write_text(source)
 for args,expected in [(['--forward'],candidate),(['-R'],source)]:
  q=subprocess.run(['patch','--batch','--fuzz=0','-p1',*args,'-i',str(D/'r375.patch')],cwd=tmp,capture_output=True,text=True)
  need(q.returncode==0 and 'offset' not in q.stdout and 'fuzz' not in q.stdout and p.read_text()==expected,'exact reversible patch '+q.stdout+q.stderr)
dump(D/'source-receipt.json',{'schema':'vc-r375-six-own-native-watchtower-authored-2k-source-only/1','source_only':True,'actual_parser':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'public':False,'base_actual_import_sha256':A,'base_source_ledger_sha256':S,'conditional_direct_r374_parent_source_receipt_sha256':R374,'changed_source':{F:{'before':led[F],'after':sha(D/F),'path':str((D/F).relative_to(W)),'patch_sha256':sha(D/'r375.patch'),'exact_forward_inverse':True}},'licensed_donor':{'asset':'RTS Watchtower','author':'vinish.dev','license':'CC BY 4.0','credits':'art/settlement/REALM-LOOKOUT-CREDITS.txt','pins':assetpins,'retained_roles':roles,'retained_triangles':1904,'targeted_triangles':1348,'unmodified_triangles':556,'authored_geometry_unchanged':True,'actual_source_only_verified_roles':material_specs},'original_native_2k_map_roles':map_specs,'original_map_license':'CC0 1.0 Poly Haven','new_raw_paths':[],'new_imports':[],'new_uid':[],'new_texture_uploads':0,'scope':'current player 0 team0 paid complete six R218 current full native+render footprint and current model; max2; exact imported retained source and old active cached material before atomic override; reuse original live native keep photo textures; inactive if any guard missing','no_gameplay_query_pose_shadow_geometry_changes':True,'full_tower_2k_claim':False,'not_phone_verified':True})
print('R375 SOURCE-ONLY',sha(D/'source-receipt.json'),sha(D/F),sha(D/'r375.patch'))
