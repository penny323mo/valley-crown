#!/usr/bin/env python3
"""Additive private R65 stage, only after actual post-export admission.
Copies exact verified assets and new export to independent scratch files.
No Godot, browser, network, push, deploy or mutation of source templates."""
from pathlib import Path
import argparse,base64,hashlib,json,re,shutil,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import qualify_product as product
import export_once as native
WEB=Path("/tmp/vc-r65-prep/native-lease-web")
BASE=Path('/tmp/vc-r60-prep/four-hd-progressive-stage/candidate')
R83=Path('/tmp/vc-r83-prep/native-watchdog-pulse')
R69=Path('/tmp/vc-r69-prep/startup-transition')
SOURCE_RECEIPT=HERE/'web-source-receipt-ab.json'
SOURCE_SHA='6a9cc7bef08941aeeba0ce6c2016dfd149bb1480b33a305ed30a0e9fb5310fa0'
BASE_MANIFEST_SHA='34796e6de344e50dba98b495493de079186e6bc7e79fbb0ba6bac2c78d5ba8fd'
STEM=native.STEM
PACK=None
WIRE='vc-r83-four-watchdog-pulse-transition/1'
PROFILE='vc-r51-spacing-four/1'
MODEL='vc-r50-timber-reserved-contacts/1'
GEOMETRY='v15_civic_crossroads_4p_geometry_v1'
LEASE='vc-r61-native-3d-lease/1'
ENTRY='frontier-four-r86-native-product-private.html'
HOST='runtime/r83-startup-admission.mjs'
BOOT='runtime/boot-verified-r83-startup.mjs'
MANIFEST='r83-startup-manifest.json'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):return native.sha(p)
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def sri(p):return 'sha256-'+base64.b64encode(bytes.fromhex(sha(p))).decode()
def write(path,data):
 with path.open('x') as f:json.dump(data,f,sort_keys=True,indent=2);f.write('\n')
def exact(p,r):need(p.is_file() and not p.is_symlink() and row(p)==r,'exact file '+str(p))
def fill(s,name,value):
 marker=f"{name}=''"
 need(s.count(marker)==1,'exact blank pin '+name)
 return s.replace(marker,f"{name}='{value}'")
def route(export_dir,export_sha,proof,proof_sha):
 audit,full,r=product.audit_export(export_dir,export_sha)
 p=proof/'post-export-native-product-proof.json'
 need(p.is_file() and not p.is_symlink() and re.fullmatch('[0-9a-f]{64}',proof_sha) and sha(p)==proof_sha,'exact actual post-export startup state proof')
 q=json.loads(p.read_text());need(q['schema']=='vc-r86-actual-post-export-native-product-proof/1' and q['pass'] and q['actual_native_run'] and q['process_exit']==0 and q['export_receipt_sha256']==export_sha and q['pack_sha256']==r['pack_sha256'] and not q['actual_gpu'] and not q['browser'] and not q['public'],'actual startup native state proof only')
 expected={**full,product.FIXTURE.name:product.FIXTURE_SHA,'export_presets.cfg':product.bsha(product.proof_config(export_dir/'project'))}
 need(q['byte_audit_path']=='post-export-byte-audit.json' and json.loads((proof/'post-export-byte-audit.json').read_text())==audit and sha(proof/'post-export-byte-audit.json')==q['byte_audit_sha256'] and sha(proof/'native.log')==q['raw_native_log_sha256'] and (proof/'native.exit').read_text().strip()=='0' and native.rows(proof/'project',all_files=True)==expected,'exact independent post-export proof data')
 mark=[x.split('R86_NATIVE_COMBINED_PRODUCT_PROOF ',1)[1] for x in (proof/'native.log').read_text().splitlines() if x.startswith('R86_NATIVE_COMBINED_PRODUCT_PROOF ')]
 need(len(mark)==1 and json.loads(mark[0])==q['actual'],'exact actual native marker');native.validate_actual(q['actual'])

 return proof_sha,audit,r
def prepare_sources():
 need(sha(SOURCE_RECEIPT)==SOURCE_SHA and sha(BASE/'r56-four-manifest.json')==BASE_MANIFEST_SHA,'exact new R86 source templates')
 r=json.loads(SOURCE_RECEIPT.read_text())
 R83=Path('/tmp/vc-r83-prep/native-watchdog-pulse');R81=Path('/tmp/vc-r81-prep/four-combined-web')
 r83p=R83/'web-source-receipt.json';need(sha(r83p)==r['prior_r83_web_graph_sha256'],'exact R83 web graph')
 r83=json.loads(r83p.read_text());p81=R81/'web-source-receipt.json';need(sha(p81)==r83['prior_r81_graph_sha256'],'exact R81 source')
 old81=json.loads(p81.read_text());r69p=R69/'source-receipt.json';need(sha(r69p)=='04febb209b5fb4d53d8190454dbaa9c5a32a61a6f8d81608ca88cdce312c2bde','exact R69 source')
 old69=json.loads(r69p.read_text());old=WEB/'source-overlay-receipt.json';need(sha(old)=='7e5210dc411777cd2dc151f8ff9d37a5e00ef10841ae303061319e95178ecbbd','exact R65 source')
 prior=json.loads(old.read_text())
 need(r['actual_runtime'] is False and r['actual_gpu'] is False and r['actual_export'] is False and r['native_wire']==WIRE and not r['shared_original_byte_reader_integrated'] and not r['unproven_pck_alias_integrated'],'exact R86 separate source-only renderer, R83 native wire')
 final=r['resulting_renderer_template_files'];changed=r['new_web_overlay'];retained=prior['changed_overlay_files']
 need(len(final)==1033 and len(changed)==3 and HOST in final and 'runtime/r77-startup-admission.mjs' not in final,'direct exact R83 native protocol graph')
 paths={}
 for n,v in final.items():
  need(not Path(n).is_absolute() and all(x not in ('','.','..') for x in n.split('/')),'safe renderer path')
  src=(HERE/'web-overlay' if n in changed else R83/'web-overlay' if n in r83['new_web_overlay'] else R81/'web-overlay' if n in old81['new_web_overlay'] else R69/'web-overlay' if n in old69['new_web_overlay'] else WEB/'overlay' if n in retained else BASE)/n;exact(src,v);paths[n]=src
 exact(HERE/'boot.ab-template.mjs',r['boot_template']);exact(WEB/'entry.template.html',prior['entry_template'])
 return r,final,paths
def assemble(export_dir,export_sha,proof,proof_sha,out):
 global PACK
 route_sha,byte_audit,export=route(export_dir,export_sha,proof,proof_sha);PACK=export['pack_sha256'];r,final,paths=prepare_sources()
 out=out.absolute();need(not out.exists() and out.parent.is_dir() and str(out.resolve()).startswith('/workspace/scratch/'),'fresh independent cloud scratch stage only')
 for old in (export_dir,proof,BASE,HERE,WEB,R83):need(not out.resolve().is_relative_to(old.resolve()) and not old.resolve().is_relative_to(out.resolve()),'stage isolated from evidence trees')
 need(shutil.disk_usage(out.parent).free>=sum(x['bytes'] for x in final.values())+sum(x['bytes'] for x in export['files'].values())+128*1024**2,'disk guard for independent stage')
 out.mkdir()
 # Byte audit is separate from native process receipt and GPU proof.
 (out/'evidence').mkdir();write(out/'evidence/post-export-byte-audit.json',byte_audit)
 final_actual={}
 for n,v in sorted(final.items()):
  src=paths[n];dst=out/n;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);exact(dst,v)
  need((src.stat().st_dev,src.stat().st_ino)!=(dst.stat().st_dev,dst.stat().st_ino),'no source hardlinks')
  final_actual[n]=v
 # Fill actual newly qualified host constants in this independent stage only.
 h=out/HOST;s=h.read_text()
 for name,value in [('QUALIFIED_PACK_SHA256',PACK),('QUALIFIED_ROUTE_PROOF_SHA256',route_sha),('QUALIFIED_RENDER_SOURCE_SHA256',SOURCE_SHA)]:s=fill(s,name,value)
 h.write_text(s);final_actual[HOST]=row(h)
 # Every executable export byte comes from the exact newly exported pack.
 packpath=STEM+'-'+PACK+'.pck';copied={}
 for n,v in sorted(export['files'].items()):
  if n==STEM+'.html':continue
  dst=out/(packpath if n==STEM+'.pck' else n)
  shutil.copy2(export_dir/'output'/n,dst);exact(dst,v);copied[dst.name]=v
 # New boot manifests are content-addressed, with actual route proof identity.
 base=json.loads((BASE/'r56-four-manifest.json').read_text())
 m={'schema':'vc-r83-private-startup-lease-stage/1','private':True,'public':False,'profile':PROFILE,'model':MODEL,'geometry':GEOMETRY,'wire':WIRE,'nativeCanvasRequired':True,'nativePresentationLease':LEASE,'nativeStartupTransition':'vc-r83-pulse-ack-frozen-visible-scene/1','nativeDrawLeaseCapable':True,'saveMode':'fresh_only_codec_unqualified','mainScene':'res://frontier_r51_spacing_view.tscn','stem':STEM,'newExport':True,'postExportRouteProof':True,'actualGpuProofPending':True,'actualCombinedSourceReceiptSha256':native.PINS[native.PROOF],'actualNativeHDHUDEvidence':True,'admissionReceiptSha256':export_sha,'actualPostExportNativeProofSha256':route_sha,'renderSourceSha256':SOURCE_SHA,'finalRendererFiles':final_actual,'hostModuleSRI':sri(h),'hdModes':base['hdModes'],'pack':{'path':packpath,**row(out/packpath)},'engineJS':{'path':STEM+'.js',**row(out/(STEM+'.js')),'sri':sri(out/(STEM+'.js'))},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))}}
 write(out/MANIFEST,m)
 boot=(HERE/'boot.ab-template.mjs').read_text().replace('frontier-r83-startup-lease',STEM)
 for name,value in [('MANIFEST_SHA',sha(out/MANIFEST)),('ADMISSION_SHA',export_sha),('PACK_SHA',PACK),('NATIVE_PROOF',route_sha),('RENDER_SOURCE',SOURCE_SHA)]:boot=fill(boot,name,value)
 need(boot.count('MANIFEST_BYTES=0')==1,'exact manifest byte placeholder');boot=boot.replace('MANIFEST_BYTES=0',f'MANIFEST_BYTES={(out/MANIFEST).stat().st_size}')
 (out/BOOT).write_text(boot)
 cfg=dict(export['config']);cfg['mainPack']=packpath;cfg['fileSizes']={packpath:m['pack']['bytes'],m['wasm']['path']:m['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 need(cfg['executable']==STEM and cfg['experimentalVK'] is False and cfg['gdextensionLibs']==[] and not cfg.get('serviceWorker'),'exact current nonthread no-save configuration')
 entry=(WEB/'entry.template.html').read_text().replace('frontier-spacing-three-r55.',STEM+'.').replace('frontier-r61-native-presentation-lease.',STEM+'.').replace('runtime/r65-lease-admission.mjs',HOST).replace('runtime/boot-verified-r65-lease.mjs',BOOT)
 for marker,value in [('__EXACT_R65_HOST_SRI__',m['hostModuleSRI']),('__EXACT_R65_ENGINE_SRI__',m['engineJS']['sri']),('__EXACT_R65_BOOT_SRI__',sri(out/BOOT)),('__EXACT_R65_NATIVE_CONFIG_JSON__',json.dumps(cfg,sort_keys=True,separators=(',',':')))]:
  need(entry.count(marker)==1,'exact entry placeholder '+marker);entry=entry.replace(marker,value)
 need('__EXACT_' not in entry and 'frontier-spacing-three-r55' not in entry and 'r53-spacing-render-admission.mjs' not in entry,'actual entry excludes old launcher/pack')
 (out/ENTRY).write_text(entry)
 # Exact final closure, including final qualified host and actual entry.
 expected={**final_actual,**copied,'evidence/post-export-byte-audit.json':row(out/'evidence/post-export-byte-audit.json'),MANIFEST:row(out/MANIFEST),BOOT:row(out/BOOT),ENTRY:row(out/ENTRY)}
 actual={str(p.relative_to(out)):row(p) for p in out.rglob('*') if p.is_file()}
 need(actual==expected,'exact additive stage file closure')
 need(not any(p.endswith('.pck') and p!=packpath for p in expected),'one actual new PCK only')
 need(sha(SOURCE_RECEIPT)==SOURCE_SHA,'template receipt unchanged')
 receipt={'schema':'vc-r86-private-native-product-stage-receipt/1','private':True,'public':False,'actual_new_export':True,'actual_post_export_native_route_proof':True,'actual_gpu_proof_pending':True,'prior_r65_renderer_hold_preserved':True,'actual_native_hd_hud_proof':True,'browser':False,'deployment':False,'stage':str(out),'entry':ENTRY,'pack':m['pack'],'manifest_sha256':sha(out/MANIFEST),'manifest_bytes':(out/MANIFEST).stat().st_size,'native_route_proof_sha256':route_sha,'export_receipt_sha256':export_sha,'post_export_byte_audit_sha256':sha(out/'evidence/post-export-byte-audit.json'),'render_source_template_sha256':SOURCE_SHA,'host_sha256':sha(h),'boot_sha256':sha(out/BOOT),'stage_file_count_excluding_receipt':len(expected),'stage_bytes_excluding_receipt':sum(v['bytes'] for v in expected.values()),'stage_files':expected}
 write(out/'stage-receipt.json',receipt)
 return {k:v for k,v in receipt.items() if k!='stage_files'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--candidate-sha');p.add_argument('--export',type=Path);p.add_argument('--export-sha256');p.add_argument('--proof-target',type=Path);p.add_argument('--proof-sha256');p.add_argument('--out',type=Path);a=p.parse_args()
 if not any((a.export,a.export_sha256,a.proof_target,a.proof_sha256,a.out)):
  r,f,paths=prepare_sources();result={'source_audit_pass':True,'source_template_files':len(f),'changed':len(r['new_web_overlay']),'actual_stage':False,'actual_gpu':False}
 else:
  need(all((a.candidate_sha,a.export,a.export_sha256,a.proof_target,a.proof_sha256,a.out)),'actual export, exact receipts and fresh destination required');native.load_pin(a.candidate_sha);result=assemble(a.export,a.export_sha256,a.proof_target,a.proof_sha256,a.out)
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
