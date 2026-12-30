from pathlib import Path
import hashlib,re
d=Path(__file__).parent
s=(d.parent/'vc-r105-native-civic-gameplay-web/recipe.py').read_text().replace('R105','R108').replace('r105','r108').replace('vc-r108-four-civic-gameplay-private-source','vc-r108-four-hd-materials-private-source')
s=s.replace("frontier-r108-native-playable-private","frontier-r108-native-playable-private")
# Replace all exact source receipt pins only after parent finalizes.
a=s.index('S=W/');b=s.index('ENGINE=',a)
s=s[:a]+'''S=W/'vc-r108-four-hd-materials-private-source'
# Exact frozen pins completed after actual import/receipt; intentionally HOLD until present.
PINFILE=D/'frozen-pins.json'
PINDATA=json.loads(PINFILE.read_text()) if PINFILE.is_file() else {}
SRC_SHA=PINDATA.get('source_receipt_sha256','')
IMPORT_SHA=PINDATA.get('import_receipt_sha256','')
B=W/'vc-r106-art-quality-private-source'
'''+s[b:]
s=s.replace("BOOT:'c97157e3a5f7a400fdb73136992eb8c624732c373123b6dec6aa8c205660f673'","BOOT:'"+hashlib.sha256((d/'native-only-boot.template.mjs').read_bytes()).hexdigest()+"'")
a=s.index('def audit_source():');b=s.index('def fresh(',a)
s=s[:a]+'''def audit_source():
 for p,h in PINS.items():need(sha(p)==h,'exact tool/source '+str(p))
 need(SRC_SHA and IMPORT_SHA and sha(S/'source-receipt.json')==SRC_SHA and sha(S/'actual-import-receipt.json')==IMPORT_SHA,'exact frozen R108 actual import receipt')
 r=scan(S/'project');a=get(S/'source-receipt.json');imp=get(S/'actual-import-receipt.json')
 need(a['schema']=='vc-r108-hd-materials-private-source/1' and imp['schema']=='vc-r108-hd-materials-actual-import/1' and not a['public'] and not imp['public'] and imp['source_receipt_sha256']==SRC_SHA,'private exact source/actual import')
 for n in ['source','import','full']:
  f=S/f'actual-{n}-files.json';need(sha(f)==imp[n+'_files_sha256'] and get(f)==sub(r,n),'exact frozen imported '+n)
  f=S/f'pre-import-{n}-files.json';need(sha(f)==a['exact_'+n+'_hashes_sha256'],'exact preimport '+n)
 pre=get(S/'pre-import-full-files.json');old=sub(pre,'source')
 need(imp['actual_import_exit']==0 and (S/'actual-import.exit').read_text().strip()=='0' and sha(S/'actual-import.log')==imp['actual_import_log_sha256'] and imp['godot_version']=='4.6.3.stable.official.7d41c59c4' and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',(S/'actual-import.log').read_text()),'actual clean native target importer')
 need(sub(r,'source')==old|imp['new_source_sidecars'],'unchanged preexisting source bytes except actual new sidecars')
 oldimp=sub(pre,'import');newimp=sub(r,'import');changes={k:{'before':oldimp.get(k),'after':v} for k,v in newimp.items() if oldimp.get(k)!=v}
 need(set(oldimp)<=set(newimp) and changes==imp['changed_imports'] and all(k.startswith('.godot/imported/house.png-') for k in changes),'actual exact corrected icon cache delta only')
 need(r['frontier_r50_timber_reserved_contacts_candidate.gd']=='cc6b3048d8598f78ed547999f611940ebe029a08773f38f1b3a6d587940249d6' and r['frontier_r78_native_detailed_keep.gd']=='94b6a10f569f6a61daed1074dea4d1eda278102ee1299c75c50427d887ede6a3' and r['frontier_r102_private_civic_precinct.gd']=='fa473c3f98b67b10ae35feaac7b18a7487ae6522f46b27ea140b0ce8b454ede9','actual crop authority and scoped castle/held alternate')
 paid=W/'vc-r104-paid-crop-contact-native-source/actual-native-receipt.json';need(sha(paid)=='4a81ba5839fd0fee5a1d856ecb9e63b9a1ed490ed9c2e010d80a8d3d2c85eddb' and get(paid)['actual']['pass'] and get(paid)['actual_model_sha256']==r['frontier_r50_timber_reserved_contacts_candidate.gd'],'actual earlier paid native crop proof retained')
 old=W/'vc-r105-native-only-browser-proof/receipt.json';need(sha(old)=='d22676aed25af9ff304b0662289cd4845be1fd2ce4716e87f6505f8d9ff9ac65' and get(old)['screenshot']['qualified'],'actual R105 rejected visual evidence retained')
 return r
'''+s[b:]
s=s.replace("'exact inherited 666 import bytes'","'exact actual R108 import bytes'")
s=s.replace("'frontier_r102_private_civic_precinct.gd','frontier_r66","'frontier_r102_private_civic_precinct.gd','frontier_r78_native_detailed_keep.gd','frontier_r106_native_cobblestone.gd','frontier_r66")
a=s.index(" raw={k:v for k,v in source.items()");b=s.index(" need(not any(re.search",a)
s=s[:a]+''' raw={k:v for k,v in source.items() if k.startswith(('art/native-r70-hd/','art/native-r80-paid-halls/','art/native-r82-architecture/','art/native-r82-environment/','art/native-r83-workers/','art/native-r95-lead/','art/native-r96-forest/','art/native-r102-civic/','art/native-r106-cobblestone/')) and k.endswith(('.bin','.json','.md'))}
 need('art/native-r95-lead/SOURCE-CREDITS.md' in raw and 'art/native-r95-lead/SOURCE-RECEIPT.json' in raw and 'art/native-r106-cobblestone/SOURCE-CREDITS.md' in raw and 'art/native-r106-cobblestone/SOURCE-RECEIPT.json' in raw and 'art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json' in raw,'actual source notices and new official foliage attribution')
 need(sum(k.endswith('.bin') for k in raw)==42 and all(bsha(p.read(k))==v for k,v in raw.items()),'actual forty-two exact raw native HD maps and credits')
 packed={k:bsha(p.read(k)) for k in p.entries if k.startswith('.godot/imported/')}
 need(packed and all(source.get(k)==v for k,v in packed.items()),'actual imported resource byte closure')
 remaps={}
 for k in sorted(source):
  if not k.endswith('.import') or not k.startswith(('ui/portraits/r93/','ui/portraits/r104/','art/native-r96-forest/','art/native-r102-civic/')):continue
  raw_src=(project/k).read_bytes();need(bsha(raw_src)==source[k] and raw_src.count(b'[deps]')==1,'exact source import metadata '+k)
  expected=raw_src.split(b'[deps]',1)[0].rstrip(b'\\n')+b'\\n\\x00'
  targets=re.findall(rb'path(?:\\.[a-z]+)?="res://(\\.godot/imported/[^"]+)"',expected)
  need(targets and all(t.decode() in packed for t in targets) and k in p.entries and p.read(k)==expected,'actual runtime import remap and imported resources '+k)
  remaps[k]={'remap_sha256':bsha(expected),'packed_imports':{t.decode():packed[t.decode()] for t in targets}}
 need(sum(k.startswith('ui/portraits/r93/') for k in remaps)==2 and sum(k.startswith('ui/portraits/r104/') for k in remaps)==5 and sum(k.startswith('art/native-r96-forest/') for k in remaps)==15 and sum(k.startswith('art/native-r102-civic/') for k in remaps)==47,'exact 69 relevant runtime remaps, archived civic retained')
 credits={}
 for k in ['ui/portraits/r93/SOURCE-CREDITS.md','ui/portraits/r104/SOURCE-CREDITS.md','ui/portraits/r104/SOURCE-RECEIPT.json']:
  need(bsha(p.read(k))==source[k],'exact portrait credit/source receipt '+k);credits[k]=source[k]
 for body in ['tevy-castle-keep-lod1-standard','vinish-farmer-detail-body']:
  need(any(k.startswith('.godot/imported/'+body+'.glb-') and k.endswith('.scn') for k in packed),'actual imported source scene '+body)
 need(not any(k.startswith('art/native-r86-forest/') for k in p.entries),'old R88 forest pilot not packed')
'''+s[b:]
a=s.index(" return {'compiled_resources':proof,");b=s.index('def export(',a)
s=s[:a]+''' return {'compiled_resources':proof,'raw_native_hd_sources':raw,'packed_imports':packed,'runtime_remaps':remaps,'portrait_credits':credits,'all_fixture_scripts_excluded':True}
'''+s[b:]
a=s.index('NATIVE_RECEIPT=');b=s.index('def stage(',a)
s=s[:a]+'''NATIVE_RECEIPT=PINDATA.get('native_receipt_sha256','')
def verify_native_art(proof,psha):
 need(NATIVE_RECEIPT and psha==NATIVE_RECEIPT and sha(proof/'actual-native-receipt.json')==psha,'exact actual R108 native proof receipt')
 v=get(proof/'actual-native-receipt.json')
 need(v['schema']=='vc-r108-native-hd-materials-proof-receipt/1' and v['source_receipt_sha256']==SRC_SHA and v['actual_import_receipt_sha256']==IMPORT_SHA and v['actual_project_bytes_unchanged'] and v['actual_native_run'] and v['actual_native_exit']==0 and not v['actual_raster'] and not v['public'],'actual private exact native product observation')
 log=proof/v['raw_native_log_file'];text=log.read_text()
 need(v['raw_native_log_sha256']==sha(log) and not re.search(r'(?mi)^(SHADER ERROR|SCRIPT ERROR|ERROR|FAIL)[: ]',text),'actual clean native log')
 need(v['actual_native_engine'] in text and v['target_import_export_engine']=='Godot 4.6.3.stable.official.7d41c59c4','native observation engine distinguished from exact target')
 markers=[json.loads(l.split('R108_NATIVE_MATERIALS_PROOF ',1)[1]) for l in text.splitlines() if l.startswith('R108_NATIVE_MATERIALS_PROOF ')]
 need(len(markers)==1 and markers[0]==v['actual'],'actual exact native observation marker')
 a=v['actual'];need(a['pass'] and not a['failures'] and a['native_state_unchanged_after_tick40'] and not a['actual_raster'] and not a['release_qualified'],'actual native no-raster private proof')
 c=a['actual_castle'];p=a['actual_paver'];e=a['actual_environment']
 need(c['actual_visible_detail'] and c['source_triangles']==15600 and c['original_visible_query_body_retained'] and len(c['actual_curtain_masonry'])==2 and not a['held_alternate']['actual_view_active'] and not a['held_alternate']['normal_match_replacement_allowed'],'actual private castle and curtain restoration')
 need(p['actual_bound'] and p['same_material_shader_and_legal_masks'] and len(p['actual_rows'])==3 and e['actual_active_grove_count']==2 and e['actual_leaf_source_dimensions']=={'spruce':2048,'beech':2048} and e['actual_hd_bark_mip_textures_bound'],'actual current original HD foliage and cobble')
 fixture=W/'vc-r108-prep/actual-material-proof/proof_r108_native_materials.gd'
 need(v['fixture_sha256']==sha(fixture) and scan(S/'project')==audit_source(),'actual exact external fixture and frozen source')
 return {'native_current_castle_foliage_cobble_pass':True,'native_observation_engine':v['actual_native_engine'],'target_engine':v['target_import_export_engine'],'actual_target_native_runtime_verified':v['actual_native_engine']==v['target_import_export_engine'],'native_receipt_sha256':psha,'quality_admitted':False,'actual_native_raster':False,'combined_browser_actual_proof_required':True}
'''+s[b:]
s=s.replace("old=W/'vc-r102-native-only-browser-proof/receipt.json'","old=W/'vc-r105-native-only-browser-proof/receipt.json'")
(d/'recipe.py').write_text(s)
