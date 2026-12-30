from pathlib import Path
import json,hashlib,os,re
P=Path('../vc-r175-helmet-berry-integrated-source-prep');Q=Path('../vc-r174-progressive-native-quality-prep');O=Path('overlay')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def emit(p,d):p.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');return sha(p)
base=json.loads((P/'receipt.json').read_text()); q=json.loads((Q/'receipt.json').read_text())
source=json.loads((P/'expected-source-files.json').read_text()); full=json.loads((P/'expected-pre-import-full-files.json').read_text()); imp=json.loads((P/'expected-import-files.json').read_text())
for f in sorted((P/'overlay').rglob('*')):
 if not f.is_file():continue
 rel=f.relative_to(P/'overlay')
 if str(rel)=='frontier_r51_spacing_view.gd':continue
 to=O/rel;to.parent.mkdir(parents=True,exist_ok=True)
 if not to.exists():os.link(f,to)
 assert sha(f)==sha(to)
k='frontier_r161_native_render_quality.gd';row=next(x for x in q['changed'] if x['path']==k)
assert source[k]==row['base_sha256'] and sha(Q/k)==row['candidate_sha256']
if not (O/k).exists():os.link(Q/k,O/k)
view='frontier_r51_spacing_view.gd'
assert sha(O/view)=='e4f3aa2f333dbf1e323cede8a119fc3268747310716b10e3d866d496a57653fc'
base['changed_source'][view]['after']=sha(O/view)
base['changed_source'][view]['scope']='R171 four additive hooks exact + R174 seven exact patch hunks zero fuzz + reverse equality to R175; existing R168 production/R167 ridge/R165 AI and all latest R169 source preserved'
base['changed_source'][k]={'before':source[k],'after':sha(O/k)}
for x in [view,k]:source[x]=sha(O/x);full[x]=sha(O/x)
base['schema']='vc-r177-source-only-helmet-berry-progressive-quality-integrated/1'
base['r175_source_receipt_sha256']=sha(P/'receipt.json')
base['r174_source_receipt_sha256']=sha(Q/'receipt.json')
base['r174_patch_sha256']=sha(Path('r174-exact.patch'));base['r174_patch_zero_fuzz_reverse_equality']=True;base['r174_pending_not_integrated']=False;base['r173_direct_rally_not_integrated']=True
base['expected_source_files_sha256']=emit(Path('expected-source-files.json'),source);base['expected_import_files_sha256']=emit(Path('expected-import-files.json'),imp);base['expected_pre_import_full_files_sha256']=emit(Path('expected-pre-import-full-files.json'),full)
base['source_count_preimport']=len(source);base['import_count_preimport']=len(imp);base['full_count_preimport']=len(full)
s=(P/'proof_r175_native_six_role_current.gd').read_text()
old=json.loads((P/'expected-source-files.json').read_text())[view]
assert s.count(old)==1;s=s.replace(old,source[view])
s=s.replace('const PINS={','const PINS={\n "'+k+'":"'+source[k]+'",',1)
s=s.replace('R175_NATIVE_CURRENT_SIX_ROLE_PROOF','R177_NATIVE_CURRENT_SIX_ROLE_PROOF').replace('R175_HELMET_ORIGINAL','R177_HELMET_ORIGINAL').replace('R175_HELMET_CURRENT','R177_HELMET_CURRENT').replace('vc-r175-native-current-six-role/1','vc-r177-native-current-six-role/1').replace('exact R175 source','exact R177 source').replace('exact R175 concurrent source','exact R177 concurrent source')
fix=Path('proof_r177_native_six_role_current.gd');fix.write_text(s)
pins=dict(re.findall(r'"([^"\n]+\.(?:gd|gdshader|bin|json|glb|md))":"([0-9a-f]{64})"',s));assert all(source[k]==v for k,v in pins.items())
base['fixture_sha256']=sha(fix);base['actual_fixture_pins']=len(pins);base['fixture_success_marker']='R177_NATIVE_CURRENT_SIX_ROLE_PROOF'
base['fixture_scope']+=' R174 startup source pinned but no quality progression or GPU proof claimed; fixture headless source/mesh only.'
assert len(base['changed_source'])==14
for k,row in base['changed_source'].items():assert sha(O/k)==row['after']
print('receipt',emit(Path('receipt.json'),base),'fixture',sha(fix),'source',base['expected_source_files_sha256'],'full',base['expected_pre_import_full_files_sha256'],'pins',len(pins))
