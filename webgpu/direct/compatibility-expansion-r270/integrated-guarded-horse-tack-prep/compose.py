#!/usr/bin/env python3
"""Pin actual R269 + exact guarded R267 source. No materialization or engine."""
from pathlib import Path
import hashlib,json,struct,subprocess,re,os
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r269-integrated-private-source';P=B/'project';PREP=W/'vc-r267-horse-tack-guarded-integration-prep'
def need(x,why): 
 if not x:raise ValueError('HOLD '+why)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def scan(p):
 need(p.is_dir(),'project missing');out={}
 for f in p.rglob('*'):
  need(not f.is_symlink(),'unexpected symlink '+str(f))
  if f.is_file():out[f.relative_to(p).as_posix()]=sha(f)
 return out
I='453cc88b3f6085fe01353dc061d193b75ddd885a4d9d650ee56dfea5054b17ad';S='88c6399a3b85aeffb3b2cab577f619f5c83cd52971fc1392c4f76025d17e81f3'
bi=load(B/'actual-import-receipt.json',I);need(bi['source_receipt_sha256']==S and bi['actual_import_exit']==0 and not bi['changed_imports'] and bi['shared_mutable_inode_count']==0 and not bi['new_source_sidecars'],'actual R269 import')
actual=load(B/'source-receipt.json',S);need(actual['actual_materialization'] and actual['candidate_overlay_receipt_sha256']==bi['candidate_overlay_receipt_sha256'],'actual R269 source')
old=load(B/'actual-full-files.json',bi['full_files_sha256']);source=load(B/'actual-source-files.json',bi['source_files_sha256']);imports=load(B/'actual-import-files.json',bi['import_files_sha256'])
need(len(source)==2618 and len(imports)==804 and len(old)==3511 and source=={k:v for k,v in old.items() if not k.startswith('.godot/')} and imports=={k:v for k,v in old.items() if k.startswith('.godot/imported/')} and scan(P)==old,'actual R269 exact original ledger')
priorp=W/'vc-r269-integrated-original-masonry-prep/source-receipt.json';prior=load(priorp,bi['candidate_overlay_receipt_sha256'])
need(prior['private_web_admitted']==[2,4] and prior['optional_flags_default_off'] and prior['r261_strict_age_max_ms']==1500,'existing private defaults')
castle_path=B/'actual-native-masonry-receipt.json';castle=load(castle_path,'6b59f1028e4cf487548ed155a0b57d7808a5e4714176ab9b68d4c26772e92295')
need(castle['actual']['actual_model_same'] and len(castle['actual']['actual_material_rows'])==3 and sum(row['triangles'] for row in castle['actual']['actual_material_rows'])==9766,'actual castle three current slot witness')
rp=PREP/'source-receipt.json';r267=load(rp,'ff6216a29adf9a1ef289e8fafdd86ec853b29c94af14087ed23ffc2f033fc913')
need(r267['actual_forward_and_reverse_patch_exact'] and not r267['actual_import'] and not r267['actual_native_runtime'] and not r267['actual_visual'] and not r267['actual_browser'] and not r267['public'] and r267['ordinary_original_R219_restored_on_chart_HOLD'] and r267['new_duplicate_texture_bytes']==0,'source-only R267')
changes={};raw={};guards={}
def add(rel,p,before,after,n):
 need(rel not in changes and source.get(rel)==before and sha(p)==after and p.stat().st_size==n and (before is None or sha(P/rel)==before),'overlay '+rel)
 need(p.is_file() and not p.is_symlink(),'regular overlay '+rel)
 changes[rel]={'before':before,'after':after,'bytes':n,'from':str(p.relative_to(W))}
def guard(rel,expected=None,n=None):
 need(rel in source and rel not in changes and sha(P/rel)==source[rel] and (expected is None or source[rel]==expected) and (n is None or (P/rel).stat().st_size==n),'unchanged source '+rel)
 guards[rel]=source[rel]
helper='frontier_r219_native_horse_detail.gd';patch=PREP/'frontier_r219_native_horse_detail.patch'
need(sha(patch)==r267['source_patch']['sha256'],'R267 patch pin')
expected_new={'art/native-r267-mounted/SOURCE-CREDITS.md','art/native-r267-mounted/SOURCE-RECEIPT.json','art/native-r267-mounted/native-r267-horse-tack-shared-coat.glb','frontier_r259_native_tack_pbr.gd','frontier_r259_native_tack_pbr.gdshader'}
need(set(r267['source_overlay'])==expected_new|{helper},'closed R267 source overlay')
for rel,row in r267['source_overlay'].items():
 dst=PREP/row['candidate_file']
 if rel==helper:
  need(source[rel]==r267['original_unchanged_R219_helper']['sha256'],'exact preexisting helper')
  need(subprocess.run(['patch','--silent','--output','-','--input',str(patch),str(P/rel)],check=True,capture_output=True).stdout==dst.read_bytes(),'forward actual R269 patched helper')
  need(subprocess.run(['patch','--silent','-R','--output','-','--input',str(patch),str(dst)],check=True,capture_output=True).stdout==(P/rel).read_bytes(),'inverse actual R269 helper')
  add(rel,dst,source[rel],row['sha256'],row['bytes']);changes[rel]['exact_forward_inverse_restores_r269']=True
 else:
  need(rel not in old,'new overlay path preexists')
  add(rel,dst,None,row['sha256'],row['bytes'])
# Independently verify the actual compact derivative and actual native original coat + donor paths.
der='art/native-r267-mounted/native-r267-horse-tack-shared-coat.glb';orig='art/native-r219-mounted/original-author-horse-lod1.glb'
compactrec=load(PREP/'shared-coat-receipt.json',r267['compact_model_source_independently_verified']['sha256'])
need(r267['source_overlay'][der]['sha256']==compactrec['compact_sha256'] and compactrec['duplicate_image_bytes_embedded']==False and compactrec['compact_bytes']==871924,'compact exact source')
guard(orig,compactrec['source_r219_sha256'],3813704)
def glb(p):
 b=p.read_bytes();magic,version,total,jlen,jtag=struct.unpack_from('<4sIIII',b);need((magic,version,total,jtag)==(b'glTF',2,len(b),0x4e4f534a),'glb header')
 j=json.loads(b[20:20+jlen]);n,t=struct.unpack_from('<II',b,20+jlen);need(t==0x004e4942 and 28+jlen+n==total,'glb payload')
 return j,b[28+jlen:]
o,ob=glb(P/orig);c,cb=glb(PREP/'native-r267-horse-tack-shared-coat.glb')
for k in ['nodes','materials','scenes','skins','textures','samplers','animations']:
 need(o[k]==c[k],'exact authored '+k)
need(len(o['skins'])==len(c['skins'])==1 and len(c['skins'][0]['joints'])==56 and len(c['animations'])==6 and len(c['images'])==3,'56 bones and 6 original clips, 3 coat resources')
def view(j,b,i):
 v=j['bufferViews'][i];need(v['buffer']==0,'base view');return b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
fmt={5121:'B',5123:'H',5125:'I',5126:'f'};comp={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def rows(j,b,i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];size=struct.calcsize('<'+fmt[a['componentType']]*comp[a['type']]);stride=v.get('byteStride',size);q=view(j,b,a['bufferView']);start=a.get('byteOffset',0)
 return [q[start+k*stride:start+k*stride+size] for k in range(a['count'])]
def inds(j,b,i):
 a=j['accessors'][i];return [struct.unpack('<'+fmt[a['componentType']],x)[0] for x in rows(j,b,i)]
needs=[8808,240,868,344,184]
need(len(o['meshes'])==len(c['meshes'])==1 and len(o['meshes'][0]['primitives'])==len(c['meshes'][0]['primitives'])==5,'role closure')
for slot,(a,b) in enumerate(zip(o['meshes'][0]['primitives'],c['meshes'][0]['primitives'])):
 ai=inds(o,ob,a['indices']);ci=inds(c,cb,b['indices']);need(len(ai)==len(ci)==3*needs[slot],'same triangulation count')
 for attr in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0'):
  ar=rows(o,ob,a['attributes'][attr]);cr=rows(c,cb,b['attributes'][attr]);need([ar[i] for i in ai]==[cr[i] for i in ci],'same original triangle '+str(slot)+' '+attr)
 au=rows(o,ob,a['attributes']['TEXCOORD_0']);cu=rows(c,cb,b['attributes']['TEXCOORD_0'])
 if slot not in (1,2):need([au[i] for i in ai]==[cu[i] for i in ci],'original non-tack UV')
 else:need('TANGENT' in b['attributes'] and [au[i] for i in ai]!=[cu[i] for i in ci],'real changed tack UV')
for i,img in enumerate(c['images']):
 need('bufferView' not in img and 'mimeType' not in img,'no duplicate embedded coat')
 fn=Path(img['uri']).name;row=compactrec['coat_original_existing_external_uris'][fn];need(img['uri']==row['uri']=='../native-r219-mounted/'+fn,'exact existing coat URI')
 rel='art/native-r219-mounted/'+fn;guard(rel,row['sha256'],row['bytes']);need((P/rel).read_bytes()==view(o,ob,o['images'][i]['bufferView']),'same actual original image payload')
for rel,row in r267['exact_existing_tack_texture_donor_bytes'].items():guard(rel,row['sha256'],row['bytes'])
for rel,row in r267['source_license_existing_notices'].items():guard(rel,row['sha256'],row['bytes'])
for rel in ['frontier_r83_native_worker_detail.gd','frontier_r193_native_worker_wool.gd','frontier_r224_native_worker_leather.gd','frontier_r193_worker_wool.gdshader','frontier_r224_worker_leather.gdshader','frontier_r50_timber_reserved_contacts_candidate.gd','frontier_r51_spacing_ai.gd','frontier_r51_spacing_view.gd','frontier_r83_startup_transition_bridge.gd','export_presets.cfg','candidate-layout-balanced-r218.json']:
 guard(rel)
for rel,h in prior['unchanged_critical_source_pins'].items():
 if rel not in changes:guard(rel,h)
for rel,row in prior['changed_source'].items():guard(rel,row['after'])
# All raw source additions are exact, and exporter preset remains unmodified. Ordinary
# source-remapped Web lacks raw bytes, therefore R267 guard must intentionally HOLD.
raw[der]={'bytes':changes[der]['bytes'],'sha256':changes[der]['after'],'source_path':changes[der]['from'],'target_path':der,'original_licensed_CC0':True,'no_duplicate_coat':True}
need(len(changes)==6 and len(raw)==1 and len(guards)>=35 and (P/'export_presets.cfg').read_text().find('art/native-r267-mounted')<0,'private-only source closure')
target=old|{k:v['after'] for k,v in changes.items()};ts={k:v for k,v in target.items() if not k.startswith('.godot/')};ti={k:v for k,v in target.items() if k.startswith('.godot/imported/')}
need(len(ts)==2623 and len(target)==3516 and ti==imports,'closed preimport full ledger')
sidecars=sorted([der+'.import','frontier_r259_native_tack_pbr.gd.uid','frontier_r259_native_tack_pbr.gdshader.uid'])
new_import_base='.godot/imported/'+Path(der).name+'-'+hashlib.md5(('res://'+der).encode()).hexdigest()
new_imports=sorted([new_import_base+'.md5',new_import_base+'.scn'])
for n,x in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
flags=prior['specialized_private_paid_horse_web_flags']+['--r259-native-horse-tack-pilot']
full=prior['r263_specialized_paid_horse_extended_ibl_and_masonry_flags']+['--r259-native-horse-tack-pilot']
need(set(r267['required_flags'])<=set(flags) and len(set(flags))==len(flags)==15 and len(set(full))==len(full)==19,'explicit private flags')
receipt={k:v for k,v in prior.items() if k not in {'schema','scope','changed_source','new_immutable_raw','unchanged_critical_source_pins','source_component_receipt_pins','base','base_actual_import_receipt_sha256','base_source_receipt_sha256','base_source_files_sha256','base_import_files_sha256','base_full_files_sha256','actual_expected_new_source_sidecars','expected_pre_import_source_count','expected_pre_import_import_count','expected_pre_import_full_count','expected_postimport_source_count','expected_postimport_import_count','expected_source_files_sha256','expected_import_files_sha256','expected_pre_import_full_files_sha256'}}
receipt.update({'schema':'vc-r270-integrated-guarded-native-horse-tack-source/1','base':str(P),'base_actual_import_receipt_sha256':I,'base_source_receipt_sha256':S,'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'base_full_files_sha256':bi['full_files_sha256'],'source_component_receipt_pins':{str(priorp.relative_to(W)):sha(priorp),str(rp.relative_to(W)):sha(rp),str(castle_path.relative_to(W)):sha(castle_path)},'changed_source':changes,'new_immutable_raw':raw,'unchanged_critical_source_pins':guards,'actual_expected_new_source_sidecars':sidecars,'actual_expected_new_import_paths':new_imports,'expected_pre_import_source_count':len(ts),'expected_pre_import_import_count':len(ti),'expected_pre_import_full_count':len(target),'expected_postimport_source_count':len(ts)+len(sidecars),'expected_postimport_import_count':len(ti)+len(new_imports),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'r270_explicit_private_native_horse_tack_flags':flags,'r270_explicit_private_native_horse_masonry_extended_ibl_flags':full,'r270_required_current_tack_shared_provider_flags':r267['required_flags'],'r270_native_only_raw_pins_required_no_web_remap_only_claim':True,'r270_candidate_compact_external_coat_uris':compactrec['coat_original_existing_external_uris'],'r270_actual_raw_original_donor_checked':True,'r270_same_original_triangle_roles':needs,'r266_ai_maintenance_not_integrated_no_actual_proof_yet':True,'scope':'Exact actual R269 source + guarded R267 private native horse tack. 240 cloth and 868 leather original authored faces get actual chart/tangents from source candidate; 56 bones, six clips and original actor/faction/body/skin selection/authority unchanged. Compact external 3 original existing coat URIs, six current original licensed 2K donor bytes pinned, no duplicate texture bytes. In actual runtime same live provider and imported coat identities are required, otherwise fail closed to original, not yet verified. R269 native masonry 9766-face current source remains exact, R262 authority/touch/save/IBL and route unchanged. R266 AI remains separate. No new actual import/render/native play or public claim.'})
# The opt-in flag is listed for explicit discovery only; default paths stay byte-exact.
receipt['explicit_optional_four_flags']=prior['explicit_optional_four_flags']+['--r259-native-horse-tack-pilot']
dump(D/'source-receipt.json',receipt)
print('R270_SOURCE_ONLY',sha(D/'source-receipt.json'),len(ts),len(ti),len(target),sidecars,new_imports)
