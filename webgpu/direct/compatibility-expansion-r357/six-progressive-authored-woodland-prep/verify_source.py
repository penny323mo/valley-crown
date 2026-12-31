#!/usr/bin/env python3
import json,hashlib,re,pathlib,sys,subprocess,math
D=pathlib.Path(__file__).resolve().parent;W=D.parent;P=W/'vc-r354-integrated-private-source/project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(x):return hashlib.sha256(x).hexdigest()
def exact(p,s):
 assert sha(p)==s,p
 return json.loads(p.read_text()) if p.suffix=='.json' else None
L=exact(P.parent/'actual-source-files.json','d2091137bcfe21ff37359072f88f846ba445e6164e454cb24bda41fcf7e157f7')
I=exact(P.parent/'actual-import-receipt.json','63e223d93545d4bb0520a15793bc95e06fc46b87ab5d41a6c3489e819e9b73b6')
E=exact(W/'vc-r346-split-native-only-export/export-receipt.json','d3b1f9bf1211129a9f4fea45b7b403c327d2d6b0a4c542477fd2378309f4fbed')
B=exact(W/'vc-r346-six-live-house-roof-browser-proof/receipt.json','33064b8d280e546d39ccbee43e18d7a23504ac94842c7d1c580fa775ea4375cf')
G=exact(W/'vc-r353-six-authored-dense-grove-prep/source-receipt.json','689436b3311e6eb0e044e9011b79849a2f545314c77fda44a5fc9e29c45a5041')
file='frontier_r293_six_woodland.gd';old=P/file;new=D/file;patch=D/(file+'.patch');exact(old,L[file]);orig=old.read_text();candidate=new.read_text()
assert subprocess.run(['patch','-s','--fuzz=0','-o','-','--',str(old),str(patch)],check=True,capture_output=True).stdout==new.read_bytes()
assert subprocess.run(['patch','-s','--fuzz=0','-R','-o','-','--',str(new),str(patch)],check=True,capture_output=True).stdout==old.read_bytes()
sys.path.insert(0,str(W/'vc-r114-main-source-repo/webgpu/direct/compatibility-expansion-r52/spacing-web-export'))
from inspect_spacing_pck import Pack
pack_path=pathlib.Path('/tmp/vc-r346-native-export-artifacts/output/frontier-r346-native-playable-private.pck');assert sha(pack_path)==E['pack_sha256']==B['pack_sha256'];pack=Pack(pack_path)
oldpins=re.findall(r'\{"path":"res://([^\"]+)","sha":"([a-f0-9]+)"\}',orig);pins=re.findall(r'\{"path":"res://([^\"]+)","sha":"([a-f0-9]+)","bytes":(\d+)\}',candidate)
assert len(pins)==10==len(oldpins) and [(p,s) for p,s,_ in pins]==oldpins
packed=[];groups=[];now=[];total=0
for path,s,size in pins:
 raw=pack.read(path);sz=int(size);assert len(raw)==sz and h(raw)==s
 category='actual_packed_import' if path.startswith('.godot/imported/') else 'actual_packed_runtime_remap_not_editor_import'
 if category=='actual_packed_import':assert E['audit']['packed_imports'][path]==s and sha(P/path)==s
 else:assert E['audit']['runtime_remaps'][path]['remap_sha256']==s
 row={'path':path,'sha256':s,'bytes':sz,'kind':category};packed.append(row)
 if len(now)>=4 or total+sz>393216:groups.append({'count':len(now),'bytes':total,'paths':[q['path'] for q in now]});now=[];total=0
 now.append(row);total+=sz
if now:groups.append({'count':len(now),'bytes':total,'paths':[q['path'] for q in now]})
assert len(groups)==3 and [x['count'] for x in groups]==[4,4,2] and [x['bytes'] for x in groups]==[324766,173643,226665]
# All current exact authored geometry/fog/query predicates unchanged, and
# actual high source compressed-byte/dimension pins unchanged.
def func(text,name):
 start=text.index('func '+name+'(');end=text.find('\nfunc ',start+1);return text[start:] if end<0 else text[start:end]
unchanged={}
for n in ['_r293_scope','_r293_restore','_r293_stock','_r293_prepare_source_hull','_r293_fit','_r348_plan']:
 assert func(orig,n)==func(candidate,n),n;unchanged[n]=h(func(orig,n).encode())
for const in ['R293_MAX_GROVES','R353_DENSE_TREES','R353_DENSE_HEIGHTS','R353_DENSE_ROOTS','R353_TREE_TRIANGLES']:
 pat=r'^const '+const+r'[:=].*$';a=re.search(pat,orig,re.M)[0];b=re.search(pat,candidate,re.M)[0];assert a==b;unchanged[const]=h(a.encode())
raws={};root='art/native-r96-forest/'
for fn,dimensions,rawbytes in [('beech-leaf-rgba8-full-mips.bin',[2048,2048],22369620),('beech-bark-high-source-mips.bin',[1024,2048],11184812),('beech-bark-normal-original-mips.bin',[512,1024],2796204)]:
 p=root+fn;data=pack.read(p);d=h(data);assert d==L[p]==sha(P/p)==E['audit']['raw_native_hd_sources'][p];raws[p]={'bytes':len(data),'sha256':d,'source_dimensions':dimensions,'authored_RGBA_mip_raw_bytes':rawbytes}
assert sum(x['authored_RGBA_mip_raw_bytes'] for x in raws.values())==36350636
r={}
for name in ['actual_six_native_active','actual_immediate_six_opening_raster_bracket','actual_native_command_reopen','reopen_native_commands_events','actual_native_paid_house_button','actual_native_house_armed']:
 n=B['receipts'][name]['n'];q=n['r293_native_woodland'];r[name]={'native_tick':n['tick'],'state':q['source_state'],'packed_paths_verified':len(q['r299_actual_verified_packed_paths']),'actual_current_groves':len(q['actual_current_groves']),'pine_state':q['r332_native_pine_fallback']['state']}
assert r['actual_immediate_six_opening_raster_bracket']=={'native_tick':19,'state':'species_auth','packed_paths_verified':0,'actual_current_groves':0,'pine_state':'ready'} and r['actual_native_command_reopen']['packed_paths_verified']==7 and r['actual_native_paid_house_button']['actual_current_groves']==2
ss=B['actual_opening_raster_raw'];assert sha(W/'vc-r346-six-live-house-roof-browser-proof'/ss['path'])==ss['sha256']
# Explicit loading-job count only. No new runtime/time/memory measurement.
# Prior Web: 2 pine, 13 texture stages (leaf five+bark/normal four each),
# 10 packed hash jobs, species, source material, first native mount=28.
# R357 Web: 2 pine, 3 hash groups, 5 leaf, geometry, provisional=12;
# 4 bark + 4 normal + species material + R338 + in-place promotion=23.
receipt={'schema':'vc-r357-native-six-progressive-authored-beech/1','source_only':True,'base_actual_source_sha256':sha(P.parent/'actual-source-files.json'),'base_actual_import_receipt_sha256':sha(P.parent/'actual-import-receipt.json'),'base_existing_file':file,'before_sha256':sha(old),'after_sha256':sha(new),'patch':patch.name,'patch_sha256':sha(patch),'exact_forward_inverse':True,'source_new_files_or_uid':[],'actual_new_import_or_export':False,'actual_runtime_or_raster':False,'phone_verified':False,'R346_prior_actual_browser_receipt_sha256':sha(W/'vc-r346-six-live-house-roof-browser-proof/receipt.json'),'R346_prior_actual_opening_raster':ss,'actual_prior_R346_woodland_progress':r,'actual_prior_R346_pack_sha256':sha(pack_path),'exact_actual_packed_auth_pin_rows':packed,'actual_exact_packed_auth_total_bytes':sum(x['bytes'] for x in packed),'actual_static_group_plan':groups,'auth_group_cap_bytes':393216,'auth_group_cap_files':4,'actual_exact_inherited_raw_source_pins':raws,'unchanged_native_scope_fog_footprint_geometry_source_pins':unchanged,'R353_exact_source_receipt_sha256':sha(W/'vc-r353-six-authored-dense-grove-prep/source-receipt.json'),'planned_early_authored_tree_count':5,'planned_early_grove_cap':1,'planned_final_grove_cap':2,'planned_final_max_authored_triangles':57080,'planned_early_authored_triangles':28540,'planned_early_leaf_original_color_pixels':[2048,2048],'planned_early_leaf_original_normal_pixels':[512,512],'planned_provisional_bark_original_fallback_pixels':[128,256],'planned_final_bark_color_pixels':[1024,2048],'planned_final_bark_normal_pixels':[512,1024],'planned_early_not_final_HD':True,'actual_existing_high_texture_raw_mip_total_bytes':36350636,'planned_high_texture_raw_budget_unchanged':True,'planned_same_native_mesh_material_promotion_only':True,'bounded_one_heavy_work_per_frame':True,'work_paused_during_game_menu_touch_pending_or_orientation_suspension':True,'no_native_gameplay_or_query_change':True,'no_new_assets_downloads_copies':True,'source_schedule_job_counts_not_time_or_runtime':{'prior_first_final_grove':28,'new_provisional_first_grove':12,'new_first_final_promotion':23,'prior_second_final':29,'new_second_final':24},'source_failure_restores_exact_existing_pine_no_repeat':True,'full_quality_not_claimed_until_actual_R338_binding_and_raster':True,'release':False}
print(json.dumps(receipt,indent=2,sort_keys=True))
