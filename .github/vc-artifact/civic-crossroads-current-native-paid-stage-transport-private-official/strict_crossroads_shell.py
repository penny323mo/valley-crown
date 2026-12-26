"""Dormant Royal unified command desk exact site proof. No publication.
Keep all 14 actual River donor shell config modes, no added shell.
"""
import hashlib,json,re,stat,zipfile,sys
from pathlib import Path
import strict_crossroads_pack as gate
from strict_crossroads_pack import load_donor as load_exact_donor,row,H,CREDIT,ART_CREDIT
gate.load_config(); S=gate.S; P=gate.P
D=Path(__file__).resolve().parent
# Exact runtime shell/tool pins from prior actual, not new guessed engine.
OLD=D/'runtime-pins.json'
N=json.loads(OLD.read_bytes())
pattern=re.compile(r'const GODOT_CONFIG = (\{[^\n]*\});')
def config(raw):
 s=raw.decode();m=pattern.findall(s);assert len(m)==1
 return s,json.loads(m[0])
def planned_configs(files,p,new_pack_bytes):
 size={'index.pck':new_pack_bytes,'index.wasm':len(files['index.wasm'])};shells={};new={}
 for k in p['shells']:
  old=files[k];text,oc=config(old);assert oc['persistentPaths']==[] and oc['args']==p['shells'][k]['args']
  nc=oc|{'fileSizes':size}
  result=pattern.sub('const GODOT_CONFIG = '+json.dumps(nc,separators=(',',':'))+';',text)
  assert config(result.encode())[1]==nc and pattern.sub('const GODOT_CONFIG = '+json.dumps(oc,separators=(',',':'))+';',result)==text
  new[k]=result.encode();shells[k]={'args':oc['args'],'persistentPaths':[],'fileSizes':size}
 assert len(new)==14 and shells['index-v5.html']['args']==[] and shells['index.html']['args']==['--','--compact-v9-satellite-ui']
 assert new['index-regional-product.html']==new['index-v5.html'] and new['index-regional-royal.html']==new['index-v5.html'] and shells['index-regional-royal.html']['persistentPaths']==[]
 return new,shells
def final_site(official,donor,pack_audit,out):
 a=json.loads(pack_audit.read_bytes());p,files,oldraw,base,t,e,scene=load_exact_donor(donor);raw=(official/'index.pck').read_bytes()
 assert row(raw)==a['pack'] and a['entry_count']==1757 and a['uid_count']==847 and a['old_uid_exact_unchanged'] and not a['old_uid_exact_plus2'] and not a['old_uid_exact_plus1'] and a['exact_other_old_entries']==1756 and a['all_22_notice_bytes_unchanged'] and a['art_credit_exact_unchanged'] and a['notice_semantic_sha256']==gate.C['notice_semantic_order_independent']['candidate_semantic_sha256'] and a['notice_donor_actual_audit_sha256']==gate.C['notice_donor_actual_exact']['actual_donor_audit_sha256'] and a['all_prior_46_scene_raw_exact'] and a['old_uid_raw_records_exact'] and a['changed_and_added_first_second_raw_exact'] and a['candidate_notice_exact_bounded_semantics'] and a['notice_block_anchored_same_neighbors'] and a['outside_offsets_exact_aligned_delta_only'] and a['candidate_notice_contiguous_offsets_exact'] and a['notice_block_aligned_delta']==0 and set(a['notice_order'])==set(gate.C['notice_order_exact']) and len(a['notice_order'])==22 and a['donor_notice_order_exact']==gate.C['notice_order_exact'] and not a['publish']

 names=set(x.name for x in official.iterdir() if x.is_file());assert names==set(N['official_runtime_names'])
 for k in names-{'index.html','index.pck'}:assert (official/k).read_bytes()==files[k],k
 txt,cfg=config((official/'index.html').read_bytes())
 assert H(pattern.sub('const GODOT_CONFIG = CONFIG;',txt).encode())==N['official_shell_normalized_sha256']
 assert cfg==N['official_shell_config']|{'fileSizes':{'index.pck':len(raw),'index.wasm':len(files['index.wasm'])}}
 shells,configs=planned_configs(files,p,len(raw));assert not out.exists();out.mkdir();site=out/'site';site.mkdir()
 license_path='licenses/'+CREDIT; assert license_path in files
 credit=gate.parse(raw)[-1][CREDIT]; assert row(credit)==S[CREDIT] and credit==files[license_path]
 art_path='licenses/'+ART_CREDIT;art=gate.parse(raw)[-1][ART_CREDIT];assert art_path in files and row(art)==S[ART_CREDIT] and art==files[art_path]
 all_files=files|shells|{'index.pck':raw,license_path:credit,art_path:art};assert len(all_files)==len(files)==60
 for k,b in all_files.items():
  if k.startswith('licenses/'):assert row(b)==S[k.removeprefix('licenses/')]
  dest=site/k;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 rows={k:row((site/k).read_bytes()) for k in all_files}
 assert all(rows[k]==p['files'][k] for k in files if k not in ('index.pck',) and k not in p['shells'])
 z=out/'reference.zip'
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zz:
  for k in sorted(rows):
   zi=zipfile.ZipInfo(k,date_time=(2026,12,25,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16
   zz.writestr(zi,(site/k).read_bytes(),compresslevel=6)
 with zipfile.ZipFile(z) as zz:assert zz.testzip() is None and {k:row(zz.read(k)) for k in zz.namelist()}==rows
 result=a|{'source_manifest_sha256':P['source_manifest_sha256'],'source_overlay_binding':gate.C['source_overlay'],'source_overlay_binding_sha256':P['source_overlay_binding_sha256'],'source_count':1764,'source_commit':P['source_commit'],'source_tree':P['source_tree'],'native_and_headless_scope_proof_sha256':P['native_and_headless_scope_proof_sha256'],'source_integration_delta_sha256':P['source_integration_delta_sha256'],'actual_native_stage_transport_admission_sha256':H((D/'actual-native-stage-transport-admission.json').read_bytes()),'scope_note':'private exact current native unfinished own barracks paid-stage transport telemetry bridge-only source; preserve prior fully verified paid perimeter subtype, prices, model and raw assets; actual current compiled browser validation pending; actual new telemetry and mounted browser pending; prior safe viewport preserved; all46 scenes/22 notices and847 prior UID raw exact; current browser native draw, shader and namespace/rendering remain pending. Actual Web rendering pending. Actual Web callback/renderer QA pending; no public/release claim.','files':rows,'archive':row(z.read_bytes()),'shells':{k:configs[k]|{'same_pck_sha256':H(raw),'sha256':H(shells[k])} for k in configs},'old_shell_configs_preserved':True,'credit_exact_external_and_pack':True,'art_credit_external_and_pack_exact_unchanged':True,'ordinary_primary_shell':'index-regional-royal.html','ordinary_primary_args':[],'release_ready':False,'publish':False}
 (out/'reference-audit.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 if sys.argv[1]=='donor-shell-dry':
  p,files,*_=load_exact_donor(Path(sys.argv[2]));shells,configs=planned_configs(files,p,p['pack']['bytes'])
  assert all(shells[k]==files[k] for k in p['shells']) and shells['index-regional-product.html']==files['index-v5.html'] and shells['index-regional-royal.html']==files['index-v5.html']
  print('Actual donor all 14 shell reconstruction byte-exact with unchanged size; retained ordinary noargs alias equals prior index-v5 actual. Future pack not created.')
 elif sys.argv[1]=='final-site':final_site(*map(Path,sys.argv[2:]))
 else:raise SystemExit(2)
