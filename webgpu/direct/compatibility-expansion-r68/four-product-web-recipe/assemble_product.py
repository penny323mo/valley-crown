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
SOURCE_RECEIPT=WEB/'source-overlay-receipt.json'
SOURCE_SHA='7e5210dc411777cd2dc151f8ff9d37a5e00ef10841ae303061319e95178ecbbd'
BASE_MANIFEST_SHA='34796e6de344e50dba98b495493de079186e6bc7e79fbb0ba6bac2c78d5ba8fd'
STEM=native.STEM
PACK=None
WIRE='vc-r61-four-presentation-lease/1'
PROFILE='vc-r51-spacing-four/1'
MODEL='vc-r50-timber-reserved-contacts/1'
GEOMETRY='v15_civic_crossroads_4p_geometry_v1'
LEASE='vc-r61-native-3d-lease/1'
ENTRY='frontier-four-r68-product-private.html'
HOST='runtime/r65-lease-admission.mjs'
BOOT='runtime/boot-verified-r65-lease.mjs'
MANIFEST='r65-lease-manifest.json'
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
 p=proof/'post-export-product-native-proof.json'
 need(p.is_file() and not p.is_symlink() and re.fullmatch('[0-9a-f]{64}',proof_sha) and sha(p)==proof_sha,'exact actual post-export product proof')
 q=json.loads(p.read_text());need(q['schema']=='vc-r68-actual-post-export-four-product-native-proof/1' and q['pass'] and q['actual_native_run'] and q['process_exit']==0 and q['export_receipt_sha256']==export_sha and q['pack_sha256']==r['pack_sha256'] and not q['actual_gpu'] and not q['browser'] and not q['public'],'actual product proof only')
 need(json.loads((proof/'post-export-byte-audit.json').read_text())==audit and sha(proof/'post-export-byte-audit.json')==q['byte_audit_sha256'] and sha(proof/'native.log')==q['raw_native_log_sha256'] and (proof/'native.exit').read_text().strip()=='0' and native.rows(proof/'project',all_files=True)=={**full,product.FIXTURE.name:product.FIXTURE_SHA},'actual exact post-export proof data')
 mark=[x.split('R68_FOUR_PRODUCT_NATIVE_PROOF ',1)[1] for x in (proof/'native.log').read_text().splitlines() if x.startswith('R68_FOUR_PRODUCT_NATIVE_PROOF ')]
 need(len(mark)==1 and json.loads(mark[0])==q['actual'] and q['actual']['pass'] and q['actual']['actual_gpu'] is False and q['actual']['squad']['arrived']==12 and q['actual']['motion']['actual_attack_clip']=='attack','actual product runtime marker')
 return proof_sha,audit,r
def prepare_sources():
 need(sha(SOURCE_RECEIPT)==SOURCE_SHA and sha(BASE/'r56-four-manifest.json')==BASE_MANIFEST_SHA,'exact source template receipts')
 r=json.loads(SOURCE_RECEIPT.read_text());need(r['source_only'] is True and r['activated'] is False and r['actual_new_pack'] is False,'source template honest')
 final=r['resulting_renderer_template_files'];changed=r['changed_overlay_files']
 need(len(final)==1033 and len(changed)==31 and set(r['old_modules_excluded'])=={'runtime/r53-spacing-integrate.mjs','runtime/r53-spacing-render-admission.mjs'} and not set(r['old_modules_excluded'])&set(final),'exact new direct wire module graph')
 for n,v in final.items():
  need(not Path(n).is_absolute() and all(x not in ('','.','..') for x in n.split('/')),'safe renderer path')
  exact((WEB/'overlay' if n in changed else BASE)/n,v)
 exact(WEB/'boot-verified-r65-lease.mjs',r['boot_template']);exact(WEB/'entry.template.html',r['entry_template'])
 return r,final,changed
def assemble(export_dir,export_sha,proof,proof_sha,out):
 global PACK
 route_sha,byte_audit,export=route(export_dir,export_sha,proof,proof_sha);PACK=export['pack_sha256'];r,final,changed=prepare_sources()
 out=out.absolute();need(not out.exists() and out.parent.is_dir() and str(out.resolve()).startswith('/workspace/scratch/'),'fresh independent cloud scratch stage only')
 for old in (export_dir,proof,BASE,HERE,WEB):need(not out.resolve().is_relative_to(old.resolve()) and not old.resolve().is_relative_to(out.resolve()),'stage isolated from evidence trees')
 need(shutil.disk_usage(out.parent).free>=sum(x['bytes'] for x in final.values())+sum(x['bytes'] for x in export['files'].values())+128*1024**2,'disk guard for independent stage')
 out.mkdir()
 # Byte audit is separate from native process receipt and GPU proof.
 (out/'evidence').mkdir();write(out/'evidence/post-export-byte-audit.json',byte_audit)
 final_actual={}
 for n,v in sorted(final.items()):
  src=(WEB/'overlay' if n in changed else BASE)/n;dst=out/n;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);exact(dst,v)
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
 m={'schema':'vc-r65-private-native-lease-stage/1','private':True,'public':False,'profile':PROFILE,'model':MODEL,'geometry':GEOMETRY,'wire':WIRE,'nativeCanvasRequired':True,'nativePresentationLease':LEASE,'nativeDrawLeaseCapable':True,'saveMode':'fresh_only_codec_unqualified','mainScene':'res://frontier_r51_spacing_view.tscn','stem':STEM,'newExport':True,'postExportRouteProof':True,'actualGpuProofPending':True,'r67ProductSourceReceiptSha256':native.PINS[native.PROOF],'r65RendererResearchHeld':True,'admissionReceiptSha256':export_sha,'actualPostExportNativeProofSha256':route_sha,'renderSourceSha256':SOURCE_SHA,'finalRendererFiles':final_actual,'hostModuleSRI':sri(h),'hdModes':base['hdModes'],'pack':{'path':packpath,**row(out/packpath)},'engineJS':{'path':STEM+'.js',**row(out/(STEM+'.js')),'sri':sri(out/(STEM+'.js'))},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))}}
 write(out/MANIFEST,m)
 boot=(WEB/'boot-verified-r65-lease.mjs').read_text().replace('frontier-r61-native-presentation-lease',STEM)
 for name,value in [('MANIFEST_SHA',sha(out/MANIFEST)),('ADMISSION_SHA',export_sha),('PACK_SHA',PACK),('NATIVE_PROOF',route_sha),('RENDER_SOURCE',SOURCE_SHA)]:boot=fill(boot,name,value)
 need(boot.count('MANIFEST_BYTES=0')==1,'exact manifest byte placeholder');boot=boot.replace('MANIFEST_BYTES=0',f'MANIFEST_BYTES={(out/MANIFEST).stat().st_size}')
 (out/BOOT).write_text(boot)
 cfg=dict(export['config']);cfg['mainPack']=packpath;cfg['fileSizes']={packpath:m['pack']['bytes'],m['wasm']['path']:m['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 need(cfg['executable']==STEM and cfg['experimentalVK'] is False and cfg['gdextensionLibs']==[] and not cfg.get('serviceWorker'),'exact current nonthread no-save configuration')
 entry=(WEB/'entry.template.html').read_text().replace('frontier-spacing-three-r55.',STEM+'.').replace('frontier-r61-native-presentation-lease.',STEM+'.')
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
 receipt={'schema':'vc-r68-private-four-product-stage-receipt/1','private':True,'public':False,'actual_new_export':True,'actual_post_export_native_route_proof':True,'actual_gpu_proof_pending':True,'r65_renderer_research_held':True,'browser':False,'deployment':False,'stage':str(out),'entry':ENTRY,'pack':m['pack'],'manifest_sha256':sha(out/MANIFEST),'manifest_bytes':(out/MANIFEST).stat().st_size,'native_route_proof_sha256':route_sha,'export_receipt_sha256':export_sha,'post_export_byte_audit_sha256':sha(out/'evidence/post-export-byte-audit.json'),'render_source_template_sha256':SOURCE_SHA,'host_sha256':sha(h),'boot_sha256':sha(out/BOOT),'stage_file_count_excluding_receipt':len(expected),'stage_bytes_excluding_receipt':sum(v['bytes'] for v in expected.values()),'stage_files':expected}
 write(out/'stage-receipt.json',receipt)
 return {k:v for k,v in receipt.items() if k!='stage_files'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--export',type=Path);p.add_argument('--export-sha256');p.add_argument('--proof-target',type=Path);p.add_argument('--proof-sha256');p.add_argument('--out',type=Path);a=p.parse_args()
 if not any((a.export,a.export_sha256,a.proof_target,a.proof_sha256,a.out)):
  r,f,c=prepare_sources();result={'source_audit_pass':True,'source_template_files':len(f),'changed':len(c),'actual_stage':False,'actual_gpu':False,'r65_research_held':True}
 else:
  need(all((a.export,a.export_sha256,a.proof_target,a.proof_sha256,a.out)),'actual export, exact receipts and fresh destination required');result=assemble(a.export,a.export_sha256,a.proof_target,a.proof_sha256,a.out)
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
