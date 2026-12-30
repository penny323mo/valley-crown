#!/usr/bin/env python3
"""Future stage of exact new 2P native canvas export; no existing route touched.
Only after one actual target native proof and independently inspected PCK."""
import argparse,base64,hashlib,importlib.util,json,os,re,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
# Pins filled from final reviewed source below; fail closed if changed.
EXPORT_TOOL_SHA='8da86dded9c69c123a9cefca81196b6f7080e564e80e48253171318ebd0c77e0'
WEB_PINS={'boot-verified-duel-r48.mjs': '10b5d1bd809343847873614b28c3652f0bbe80c6946e91a9459b66a45c747ded', 'duel-authority-r48.mjs': '1cc554af30c69b8b9b23a8e6dd6d0579ad88591a80e38b1fb7b9aad3e8f13881', 'duel-host-r48.mjs': '547b84e8f6b152d8bcc19e02c65b00b75a58f22fbe3084297c6f8e969533590c', 'duel-pack-admission-r48.mjs': '52c80272f7ecc93d007b51ffdf4d3b76b6849e1cb0ad67a4db5c825512832573'}
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rec(p):return {'bytes':Path(p).stat().st_size,'sha256':sha(p)}
def dump(p,d):Path(p).write_text(json.dumps(d,sort_keys=True,separators=(',',':'))+'\n')
def require(x,m):
 if not x:raise ValueError(m)
def once(s,a,b):
 require(s.count(a)==1,'exact anchor '+a);return s.replace(a,b,1)
def tool():
 require(sha(HERE/'duel-export-r48.py')==EXPORT_TOOL_SHA,'exact reviewed exporter source')
 sys.dont_write_bytecode=True
 spec=importlib.util.spec_from_file_location('exact_duel_exporter',HERE/'duel-export-r48.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def stage(export,inspector,out):
 m=tool();export,inspector,out=map(lambda x:Path(x).resolve(),(export,inspector,out))
 require(not out.exists() and not out.is_relative_to(export) and not export.is_relative_to(out),'fresh isolated stage only')
 for n,d in WEB_PINS.items():m.claim(HERE/n,d)
 r=export/'export-receipt.json';t=export/'target-native-qualification.json';pp=export/'packed-resource-proof.json'
 b=json.loads(r.read_text());q=json.loads(t.read_text())
 expected={'schema':'vc-r48-private-duel-native-export/1','actual_export':True,'private':True,'public':False,'browser':False,'stem':m.STEM,'main_scene':m.SCENE,'profile':m.PROFILE,'geometry':m.GEOMETRY,'model':m.MODEL,'save_mode':m.SAVE,'native_canvas_only':True,'terrain_pbr_admitted':False,'source_pins':m.PINS,'base_source_pins':m.BASE,'prior_audit_sha256':m.AUDIT,'target_native_qualification_sha256':sha(t),'packed_resource_proof_sha256':sha(pp),'r38_source_pin':list(m.SOURCE),'r38_import_pin':list(m.IMPORT),'tool_sha':m.GODOT,'template_sha':m.TEMPLATE,'native_proof_runs':1,'export_runs':1,'export_log_sha256':sha(export/'export.log')}
 require(all(b.get(k)==v for k,v in expected.items()),'exact actual export receipt')
 target={'schema':'vc-r48-target-duel-native-proof/1','actual_native':True,'engine_sha':m.GODOT,'process_exit':0,'source_pins':m.PINS,'base_source_pins':m.BASE,'prior_audit_sha256':m.AUDIT,'run_log_sha256':sha(export/'target-native-route.log')}
 require(all(q.get(k)==v for k,v in target.items()),'exact actual target-native receipt')
 lines=[l.split('R47_DUEL_ROUTE_PROOF ',1)[1] for l in (export/'target-native-route.log').read_text().splitlines() if 'R47_DUEL_ROUTE_PROOF ' in l]
 require(len(lines)==1 and json.loads(lines[0])==q.get('result'),'actual target stdout proof mismatch')
 m.validate_route(q['result'])
 files=b['outputs'];require(set(files)==m.OUTS,'exact export files')
 for n,row in files.items():require(not (export/n).is_symlink() and rec(export/n)==row,'export file hash '+n)
 ph=files[m.STEM+'.pck']['sha256'];require(ph not in m.OLD,'old pack rejected')
 require(m.inspect_pack(export/(m.STEM+'.pck'),inspector)==json.loads(pp.read_text()),'independent packed project/script reinspection')
 html=(export/(m.STEM+'.html')).read_text();cfg=m.generated_config(html,files)
 pack_name=m.STEM+'-'+ph+'.pck'
 manifest={'schema':'vc-r48-private-duel-native-canvas/1','private':True,'public':False,'browserQualified':False,'profile':m.PROFILE,'geometry':m.GEOMETRY,'model':m.MODEL,'saveMode':m.SAVE,'canvasMode':'native_only','terrainPbrAdmitted':False,'mainScene':m.SCENE,'executable':m.STEM,'pack':{**files[m.STEM+'.pck'],'path':pack_name},'targetNativeProofSha256':sha(t),'exportReceiptSha256':sha(r),'packedResourceProofSha256':sha(pp)}
 manifest_bytes=(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n').encode();mh=hashlib.sha256(manifest_bytes).hexdigest()
 frozen=(HERE/'duel-pack-admission-r48.mjs').read_text()
 for token,val in [('__DUEL_PACK_SHA__',ph),('__DUEL_MANIFEST_SHA__',mh),('__DUEL_TARGET_SHA__',sha(t)),('__DUEL_EXPORT_SHA__',sha(r)),('__DUEL_PACKED_SHA__',sha(pp))]:frozen=once(frozen,token,val)
 oldcfg=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);require(len(oldcfg)==1,'one actual loader config')
 sizes=cfg['fileSizes'].copy();sizes.pop(m.STEM+'.pck');sizes[pack_name]=files[m.STEM+'.pck']['bytes'];cfg['fileSizes']=sizes;cfg['mainPack']=pack_name
 html=once(html,oldcfg[0],json.dumps(cfg,separators=(',',':')))
 html=once(html,'engine.startGame({',"import('./runtime/boot-verified-duel-r48.mjs').then(({bootVerifiedDuel})=>bootVerifiedDuel(engine,{")
 html=once(html,'\t\t}).then(() => {','\t\t})).then(() => {')
 sri=base64.b64encode(bytes.fromhex(files[m.STEM+'.js']['sha256'])).decode()
 html=once(html,'<script src="'+m.STEM+'.js"></script>','<script src="'+m.STEM+'.js" integrity="sha256-'+sri+'"></script>')
 require('engine.startGame({' not in html and 'bootVerifiedDuel(engine,{' in html,'no implicit pack')
 # Only the newly isolated native files and new runtime source, no Three
 # package/assets, no old route copy or publication.
 out.mkdir(parents=True);(out/'runtime').mkdir()
 for n in sorted(files):
  if n.endswith('.html'):continue
  qn=pack_name if n==m.STEM+'.pck' else n
  os.link(export/n,out/qn)
 for n in WEB_PINS:
  if n=='duel-pack-admission-r48.mjs':(out/'runtime'/n).write_text(frozen)
  else:shutil.copyfile(HERE/n,out/'runtime'/n)
 (out/'duel-pilot-manifest-r48.json').write_bytes(manifest_bytes)
 route='frontier-two-r48-duel-pilot.html';(out/route).write_text(html)
 # Stage closure and all exact immutable byte hashes. No storage, native
 # drawing override, public URL or runtime admission implied.
 added={q.relative_to(out).as_posix():rec(q) for q in sorted(out.rglob('*')) if q.is_file()}
 receipt={'schema':'vc-r48-duel-native-canvas-stage/1','actual_export':True,'browser':False,'private':True,'public':False,'route':route,'manifest_sha256':mh,'pack':manifest['pack'],'target_native_proof_sha256':sha(t),'export_receipt_sha256':sha(r),'packed_resource_proof_sha256':sha(pp),'files':added}
 dump(out/'duel-stage-receipt-r48.json',receipt);return receipt
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('export');a.add_argument('inspector');a.add_argument('out');x=a.parse_args();print(json.dumps(stage(x.export,x.inspector,x.out),indent=2))
