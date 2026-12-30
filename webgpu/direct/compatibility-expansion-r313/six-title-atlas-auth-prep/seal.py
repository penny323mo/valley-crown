from pathlib import Path
import json,hashlib,tempfile,subprocess,shutil,sys
D=Path(__file__).resolve().parent;W=D.parent;S=W/'vc-r308-integrated-private-source';P=S/'project';N='frontier_r158_native_title_modes.gd'
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
need=lambda x:None if x else (_ for _ in ()).throw(RuntimeError('HOLD exact source'))
s=S/'source-receipt.json';i=S/'actual-import-receipt.json';r=W/'vc-r309-six-title-paid-construction-browser-proof/receipt.json'
need(h(s)=='e772351b8367a475f6a51f026535fd391b3b9bfdfa693d1e8c5aab6c708b2857' and h(i)=='60b13b6bc0815a9a72f1819e944b3f71a26425b1e5c74c9da006f36a4d9dc6f0' and h(r)=='0d6dad38008ce29779cef03ee33a0f049edf52b7d7f888b8e72c86ef8a19fc34')
source=json.loads((S/'actual-source-files.json').read_text())
need(h(P/N)==source[N]=='1392b1e42dd12c9b70d39e3cc01e14e349203848669fd3abb48df790399cd1c2')
with tempfile.TemporaryDirectory(prefix='r313-exact-',dir=D) as tmp:
 q=Path(tmp);shutil.copy2(P/N,q/N)
 for args,expected in [([],h(D/N)),(['-R'],h(P/N))]:
  x=subprocess.run(['patch','--batch','--fuzz=0','-p1',*args,'-i',str(D/'r313.patch')],cwd=q,capture_output=True,text=True)
  need(x.returncode==0 and 'offset' not in x.stdout and 'fuzz' not in x.stdout and h(q/N)==expected)
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration');from inspect_spacing_pck import Pack
packpath=Path('/tmp/vc-r308-native-export-artifacts/output/frontier-r308-native-playable-private.pck')
need(h(packpath)=='d8f31c683fcf5967134dafebac61e0927d476a91392540c9b3f890b81e3fe019')
pack=Pack(packpath)
layouts={}
for n,geometry,identity,digest in [('r102','v102_parallel_fronts_equal_neutral_geometry_v1','v102_parallel_fronts_equal_neutral_model_v1','c7fa574901421f4dfe15f4d37d30956362c8204cd01a8dc6625680ec69c441c2'),('r218','v218_parallel_fronts_equal_service_geometry_v1','v218_parallel_fronts_equal_service_model_v1','8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf')]:
 k=f'candidate-layout-balanced-{n}.json';need(h(P/k)==source[k]==digest)
 # Model Godot JSON numeric representation, not a Godot runtime test.
 x=json.loads((P/k).read_text(),parse_int=float)
 cell=lambda q:len(q)==2 and all(v==int(v) and abs(v)<=168 for v in q) and abs(sum(q))<=168
 need(x['schema']==geometry and x['model_identity']==identity and x['map_size']==337 and x['radius']==168 and len(x['seats'])==6 and len(x['flags'])==7)
 need(all(cell(s['keep']) for s in x['seats']) and all(cell(q) for q in x['flags']) and sorted(int(s['seat']) for s in x['seats'])==list(range(6)) and sorted(int(s['team']) for s in x['seats'])==[0]*3+[1]*3 and len({tuple(s['keep']) for s in x['seats']})==6 and len({tuple(q) for q in x['flags']})==7)
 if n=='r218':need(hashlib.sha256(pack.read(k)).hexdigest()==digest)
 layouts[k]={'sha256':digest,'packed':k in pack.entries,'route_schema':geometry,'route_identity':identity,'seats':[{'seat':int(s['seat']),'team':int(s['team']),'keep':[int(v) for v in s['keep']]} for s in x['seats']],'flags':[[int(v) for v in q] for q in x['flags']],'static_integral_shape_verified':True}
old=(P/N).read_text();new=(D/N).read_text();a='func _r306_map_data()->Dictionary:';b='func _r306_label';oldprefix=old[:old.index('var r306_map_source_authenticated:=false')];newprefix=new[:new.index('var r306_map_source_authenticated:=false')]
need(oldprefix==newprefix and old[old.index(b):].split('func receipt')[0]==new[new.index(b):].split('func receipt')[0] if 'func receipt' in old else oldprefix==newprefix)
rdata=json.loads(r.read_text())
def collect(v):
 if isinstance(v,dict):
  if 'r306_static_six_map_authenticated' in v:yield v
  for x in v.values():yield from collect(x)
 if isinstance(v,list):
  for x in v:yield from collect(x)
actual=list(collect(rdata));need(len(actual)>=2 and any(x['actual_selected_count']==4 for x in actual) and any(x['actual_selected_count']==6 for x in actual) and all(x['r306_static_six_map_authenticated']==False for x in actual))
receipt={'schema':'vc-r313-six-title-atlas-json-integral-auth-source-only/1','base_actual_source_receipt_sha256':h(s),'base_actual_import_receipt_sha256':h(i),'actual_r309_hold_receipt_sha256':h(r),'actual_r309_selected_default4_then6':True,'actual_r309_static_auth_false':True,'actual_prior_R308_pack_sha256':h(packpath),'static_diagnosis':'Exact packed R218 verified, route identity and all numeric/source schema valid. Previous seat membership used JSON number (float) in integer Array; plausible strict Variant membership mismatch, not independently isolated in Godot. New validation normalizes only integral numeric values and reports exact stage of any future HOLD.','exact_original_layouts':layouts,'changed_source':{N:{'before':h(P/N),'after':h(D/N)}},'source_patch_sha256':h(D/'r313.patch'),'exact_forward_inverse':True,'source_only':True,'new_raw':False,'new_imports':False,'new_uid':False,'actual_import':False,'actual_runtime':False,'actual_browser':False,'actual_raster':False,'public':False}
(D/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(h(D/'receipt.json'))
