#!/usr/bin/env python3
"""Create one distinct R180 private TRANSPORT stage from actual R177 artifacts.
No export/engine/browser/network; parent runs once only. Existing stage unmodified.
"""
import pathlib,json,hashlib,base64,re,os,sys,shutil
W=pathlib.Path('/workspace/scratch/539b1a9434de')
D=pathlib.Path(__file__).resolve().parent
S=W/'vc-r177-native-only-stage'
EX=W/'vc-r177-native-only-export'
STEM='frontier-r177-native-playable-private'
ENTRY='frontier-four-r180-native-playable-private.html'
BASE_STAGE='baf6a8577298d07015c78b3ee6762a03f3441ac193a2274f54f4bdd866914be1'
BASE_EXPORT='245ca7da7e065fa2b7ca71fe948e10d69f7bb74c999a0386ca8da27979396135'
BASE_MANIFEST='c60ee6a3a961b75adbdd77f709941466c818f8de6e63ebf4a2e0040595b79fef'
ADOPTION_SOURCE='37fa3cbf34e26f9f8b4b1f277df5fa718a9ddce8d2c916ff6ee2521beaae6fe6'
NEW_JS='d80a790382fc2318058decd3c04413a2b310f430c28fdff3a5d5ffdd70159de3'
ADOPTION_BOOT='3460d6e8cd581f7625f78bcbd490f4c2999f54385461d42ac9cb3feb24afdd10'
PACK='84ae8aa1c79df1a5ac5ce8bfa986e9da30d9ffd323a63771145f761402488c7c'
FLAGS=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot']
def need(ok,m):
 if not ok:raise ValueError(m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def load(p):return json.loads(p.read_text())
def write(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sri(p):return 'sha256-'+base64.b64encode(bytes.fromhex(sha(p))).decode()
def rep(t,a,b):
 need(t.count(a)==1,'exact unique anchor '+a[:100]);return t.replace(a,b,1)
def stage(out):
 out=out.absolute()
 need(out.parent==W and out.name.startswith('vc-r180-') and not out.exists(),'fresh exact private scratch destination')
 need(shutil.disk_usage(W).free>32*1024*1024,'small transport overlay disk guard')
 need(sha(S/'stage-receipt.json')==BASE_STAGE and sha(EX/'export-receipt.json')==BASE_EXPORT and sha(S/'native-only-manifest.json')==BASE_MANIFEST,'exact R177 stage/export/manifest')
 need(sha(D/'source-receipt.json')==ADOPTION_SOURCE and sha(D/'engine.private-pack-adoption.js')==NEW_JS and sha(D/'native-only-boot.private-pack-adoption.template.mjs')==ADOPTION_BOOT,'exact R179 adoption overlay')
 prior=load(S/'stage-receipt.json');m=load(S/'native-only-manifest.json');ex=load(EX/'export-receipt.json')
 need(prior['schema']=='vc-r177-native-only-stage-receipt/1' and m['schema']=='vc-r177-private-native-only-stage/1' and prior['private'] and not prior['public'] and not prior['browser'] and m['private'] and not m['public'] and m['private_user_args']==FLAGS and m['stem']==STEM and m['pack']['sha256']==PACK and m['pack']['bytes']==251385776 and m['pack']['path']==STEM+'-'+PACK+'.pck' and m['wasm']['path']==STEM+'.wasm','preserved actual private native scope only')
 need(set(prior['files'])=={p.relative_to(S).as_posix() for p in S.rglob('*') if p.is_file() and p.name!='stage-receipt.json'},'exact R177 stage closure names')
 need(all(row(S/n)==r for n,r in prior['files'].items()),'exact R177 stage closure bytes')
 need(sha(S/'passive-host-source.json')==m['passive_host_source_sha256'],'prior exact passive host source')
 need(prior['files'][STEM+'.js']==ex['files'][STEM+'.js'] and ex['files'][STEM+'.js']['sha256']=='e3f56ee40e6f84371053db06692cfac15e2c8659547b11c6b2dfa1996dabd981','actual prior original Godot engine JS')
 # All untouched originals linked, not written. New host pin, boot, engine,
 # manifest and HTML are independent files. Retain same immutable native path.
 out.mkdir();(out/'runtime').mkdir()
 changed={prior['entry'],STEM+'.js','native-only-manifest.json','passive-host-source.json','runtime/native-only-boot.mjs','runtime/r83-startup-admission.mjs'}
 for n,r in prior['files'].items():
  if n in changed:continue
  os.link(S/n,out/n);need(row(out/n)==r and os.path.samefile(S/n,out/n),'exact immutable link '+n)
 shutil.copyfile(D/'engine.private-pack-adoption.js',out/(STEM+'.js'))
 need(not os.path.samefile(S/(STEM+'.js'),out/(STEM+'.js')) and sha(out/(STEM+'.js'))==NEW_JS,'independent patched glue file')
 boot=(D/'native-only-boot.private-pack-adoption.template.mjs').read_text()
 for a,b in [('vc-r177-private-native-only-stage/1','vc-r180-private-native-only-stage/1'),('vc-r177-native-only-private-visual-readback/1','vc-r180-native-only-private-visual-readback/1'),('ValleyCrownR177NativeOnlyReadback','ValleyCrownR180NativeOnlyReadback'),('ValleyCrownR177NativeScope','ValleyCrownR180NativeScope'),('R177 native only HOLD','R180 native only HOLD'),('r177-native-config','r180-native-config')]:boot=rep(boot,a,b)
 boot=rep(boot,"m.native_only_private===true&&JSON.stringify(m.private_user_args)","m.native_only_private===true&&m.transport_variant==='r179-exclusive-verified-mainpack-adoption'&&m.engine_glue?.path===m.stem+'.js'&&m.engine_glue?.sha256==='"+NEW_JS+"'&&JSON.stringify(m.private_user_args)")
 # Pin actual transport variant of passive host; no gameplay host behavior altered.
 h=load(S/'passive-host-source.json');old_h=sha(S/'passive-host-source.json');h['boot_template_sha256']=hashlib.sha256(boot.encode()).hexdigest();h['transport_variant']='r179-exclusive-verified-mainpack-adoption';h['engine_glue_source_sha256']=NEW_JS
 write(out/'passive-host-source.json',h);new_h=sha(out/'passive-host-source.json')
 host=(S/'runtime/r83-startup-admission.mjs').read_text();host=rep(host,"QUALIFIED_RENDER_SOURCE_SHA256='"+old_h+"'","QUALIFIED_RENDER_SOURCE_SHA256='"+new_h+"'")
 (out/'runtime/r83-startup-admission.mjs').write_text(host)
 m['schema']='vc-r180-private-native-only-stage/1';m['transport_variant']='r179-exclusive-verified-mainpack-adoption';m['engine_glue']={'path':STEM+'.js',**row(out/(STEM+'.js'))};m['passive_host_source_sha256']=new_h
 m['files']['runtime/r83-startup-admission.mjs']=row(out/'runtime/r83-startup-admission.mjs')
 mf=out/'native-only-manifest.json';write(mf,m)
 boot=rep(boot,"MANIFEST_SHA=''","MANIFEST_SHA='"+sha(mf)+"'");boot=rep(boot,'MANIFEST_BYTES=0','MANIFEST_BYTES='+str(mf.stat().st_size))
 bp=out/'runtime/native-only-boot.mjs';bp.write_text(boot)
 html=(S/prior['entry']).read_text();html=rep(html,'id="r177-native-config"','id="r180-native-config"')
 # Replace the exact two existing SRI values, preserving entire layout, engine
 # stem/config, icon and canvas; no JS runtime besides original + patched boot.
 html=rep(html,'integrity="'+sri(S/(STEM+'.js'))+'"','integrity="'+sri(out/(STEM+'.js'))+'"')
 html=rep(html,'integrity="'+sri(S/'runtime/native-only-boot.mjs')+'"','integrity="'+sri(bp)+'"')
 ep=out/ENTRY;ep.write_text(html)
 # Compare exact unchanged config and nine flags, no host authority/admission or
 # canvas budget changes. Pack/WASM links must equal old stage and original.
 old_cfg=re.search(r'id="r177-native-config">(.*?)</script>',(S/prior['entry']).read_text(),re.S);new_cfg=re.search(r'id="r180-native-config">(.*?)</script>',html,re.S)
 need(old_cfg and new_cfg and old_cfg[1]==new_cfg[1] and m['private_user_args']==FLAGS and m['pack']==load(S/'native-only-manifest.json')['pack'] and m['wasm']==load(S/'native-only-manifest.json')['wasm'],'exact original config/private pack/flags')
 for n in [m['pack']['path'],m['wasm']['path'],'runtime/r161-canvas-budget.mjs']:
  need(os.path.samefile(S/n,out/n) and row(out/n)==prior['files'][n],'retained actual native artifact '+n)
 need(all(row(S/n)==r for n,r in prior['files'].items()),'old stage bytes unchanged after overlay')
 files={x.relative_to(out).as_posix():row(x) for x in out.rglob('*') if x.is_file()}
 r={**prior,'schema':'vc-r180-native-only-stage-receipt/1','entry':ENTRY,'manifest_sha256':sha(mf),'files':files,'actual_prior_stage_sha256':BASE_STAGE,'adoption_source_receipt_sha256':ADOPTION_SOURCE,'transport_variant':'r179-exclusive-verified-mainpack-adoption','native_export_reused':True,'actual_original_engine_glue_sha256':prior['files'][STEM+'.js']['sha256'],'actual_private_engine_glue_sha256':NEW_JS,'actual_pack_adoption_runtime_proven':False,'actual_memory_rss_proven':False,'browser':False}
 write(out/'stage-receipt.json',r);print(sha(out/'stage-receipt.json'))
if __name__=='__main__':stage(pathlib.Path(sys.argv[1]))
