#!/usr/bin/env python3
"""Version-bound private transport-only staging from new actual export/stage.
Requires explicit frozen receipt/boot SHA pins. No runtime/export/network.
"""
import pathlib,json,hashlib,base64,re,os,argparse,shutil,ast
from known_r179_patch import patch_js,patch_boot
W=pathlib.Path('/workspace/scratch/539b1a9434de')
D=pathlib.Path(__file__).resolve().parent
TMP=pathlib.Path("/tmp").resolve()
KNOWN_GLUE='e3f56ee40e6f84371053db06692cfac15e2c8659547b11c6b2dfa1996dabd981'
PATCHED_GLUE='d80a790382fc2318058decd3c04413a2b310f430c28fdff3a5d5ffdd70159de3'
PATCH_SHA='9156af9782c3eb0ecbfae46fa71c526bcf7ff650aaa07d45ba272ac20b51450f'
NATIVE_VERSION='4.6.3.stable.official.7d41c59c4'
OLD_ACTUAL_PROOF='7a535564ef0fc95a796e88591debc6a297fd4786003558fe813afa15ac14ce2a'
OLD_ACTUAL_STAGE='88a4a305465af58d10c0ba318ca007471b54275eaa6adb54fb8594fae6430c1e'
TRANSPORT='r179-exclusive-verified-mainpack-adoption'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return {'sha256':sha(p),'bytes':p.stat().st_size}
def load(p):return json.loads(p.read_text())
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def sri_bytes(b):return 'sha256-'+base64.b64encode(bytes.fromhex(digest(b))).decode()
def sri_sha(h):return 'sha256-'+base64.b64encode(bytes.fromhex(h)).decode()
def rep(t,a,b):
 need(t.count(a)==1,'exact unique anchor '+a[:100]);return t.replace(a,b,1)
def pin(p,h):
 need(re.fullmatch('[a-f0-9]{64}',h) is not None and sha(p)==h,'exact explicit pin '+str(p))
def safe(n):
 p=pathlib.PurePosixPath(n)
 need(n and not p.is_absolute() and '\\' not in n and all(x not in ('','.','..') for x in n.split('/')),'safe stage relative path')
 return p
def strip_template_pins(t,manifest_sha,n):
 return rep(rep(t,"MANIFEST_SHA=''","MANIFEST_SHA='"+manifest_sha+"'"),'MANIFEST_BYTES=0','MANIFEST_BYTES='+str(n))
def prepare(a):
 s=a.base_stage.resolve();ex=a.export.resolve();sr=a.source_receipt.resolve();ir=a.import_receipt.resolve();bt=a.boot_template.resolve()
 for p in [ex,sr,ir,bt]:
  need(p.is_relative_to(W),'workspace frozen control/source inputs only')
 need(s.parent in (W,TMP) and not s.is_symlink() and s.name.startswith('vc-r'),'explicit frozen private source stage in authorized root')
 pin(D/'known_r179_patch.py',PATCH_SHA)
 pin(s/'stage-receipt.json',a.stage_sha);pin(ex/'export-receipt.json',a.export_sha);pin(sr,a.source_sha);pin(ir,a.import_sha);pin(bt,a.boot_sha)
 pin(W/'vc-r180-native-base-opening-browser-proof/receipt.json',OLD_ACTUAL_PROOF)
 pin(W/'vc-r180-native-only-stage/stage-receipt.json',OLD_ACTUAL_STAGE)
 old_proof=load(W/'vc-r180-native-base-opening-browser-proof/receipt.json')
 need(old_proof['pass'] and old_proof['actual_pack_adoption']['actualSameBackingBuffer'] is True and old_proof['stage_sha256']==OLD_ACTUAL_STAGE,'actual proven same glue adoption predecessor')
 pr=load(s/'stage-receipt.json');m=load(s/'native-only-manifest.json');e=load(ex/'export-receipt.json');source=load(sr);imp=load(ir)
 location=ex/'split-output-location.json';pin(location,e.get('split_output_location_sha256',''))
 loc=load(location);art=pathlib.Path(loc['artifact_root'])
 need(loc['schema']=='vc-private-native-split-storage/1' and loc['control_root']==str(ex) and loc['source_receipt_sha256']==a.source_sha and loc['import_receipt_sha256']==a.import_sha and art.parent==TMP and art.resolve()==art and not art.is_symlink() and art.name.startswith('vc-r') and art.stat().st_dev==loc['actual_artifact_root_device'] and ex.stat().st_dev==loc['actual_control_root_device'],'exact actual split storage ledger and source lineage')
 output=art/'output';need(output.is_dir() and output.resolve()==output and pr.get('actual_split_output_location_sha256')==sha(location),'actual original stage explicit artifact lineage')
 need({p.name:row(p) for p in output.iterdir() if p.is_file()}==e['files'],'all actual exported output bytes exactly preserved')

 need(pr['actual_export_sha256']==a.export_sha and e['source_receipt_sha256']==a.source_sha and e['actual_source_materialization_sha256']==a.source_sha and e['actual_import_receipt_sha256']==a.import_sha,'actual staged export-source-import lineage')
 need(source.get('public') is False and imp.get('public') is False and imp.get('actual_import_exit')==0 and imp.get('godot_version')==NATIVE_VERSION and (imp.get('source_receipt_sha256') or imp.get('materialization_sha256'))==a.source_sha,'actual private 4.6.3 import exact current source')
 need(e.get('actual_export') is True and e.get('public') is False and e.get('native_only_private') is True and e.get('browser') is False,'actual private output only')
 need(pr.get('private') is True and not pr.get('public') and pr.get('browser') is False and pr.get('native_only_private') is True and not pr.get('transport_variant'),'exact ORIGINAL stage only (not prior transport overlay)')
 need(m.get('private') is True and m.get('public') is False and m.get('native_only_private') is True and not m.get('transport_variant'),'exact native manifest only')
 mpath=s/'native-only-manifest.json'
 need(sha(mpath)==pr['manifest_sha256'] and m['native_art_proof_sha256']==pr['actual_native_art_proof_sha256'] and m['native_observation_pair']==pr['native_observation_pair'],'actual prior stage/manifest native provenance')
 stem=m['stem'];m_rev=re.fullmatch(r'frontier-r([0-9]+)-native-playable-private',stem);need(m_rev,'exact source native executable name')
 old='r'+m_rev[1];new='r'+str(a.revision)
 need(pr['schema']==f'vc-{old}-native-only-stage-receipt/1' and m['schema']==f'vc-{old}-private-native-only-stage/1' and pr['entry']==f'frontier-four-{old}-native-playable-private.html','actual source revision identity')
 need(m['pack']['path']==stem+'-'+m['pack']['sha256']+'.pck' and m['pack']['sha256']==pr['pack_sha256']==e['pack_sha256'] and m['wasm']['path']==stem+'.wasm','true manifest immutable pack identity')
 need(all(safe(n) for n in pr['files']),'all safe relative stage paths')
 actual={p.relative_to(s).as_posix() for p in s.rglob('*') if p.is_file() and p.name!='stage-receipt.json'}
 need(actual==set(pr['files']) and all(row(s/n)==r for n,r in pr['files'].items()),'complete prior actual stage byte closure')
 for n in [stem+'.js',m['pack']['path'],m['wasm']['path']]:
  export_n=stem+'.pck' if n==m['pack']['path'] else n
  need(pr['files'][n]==e['files'][export_n] and row(output/export_n)==e['files'][export_n],'exact actual original exported file '+n)
 need(pr['files'][stem+'.js']['sha256']==KNOWN_GLUE,'known exact Godot engine source only; incompatible builds HOLD')
 for entry in (m['pack'],m['wasm']):need(row(s/entry['path'])=={'bytes':entry['bytes'],'sha256':entry['sha256']},'actual asset count/digest')
 # Strict standalone Godot v3, 4.6.3 no encryption; no full body load.
 import struct
 with (s/m['pack']['path']).open('rb') as f:
  magic,version,maj,minor,patch,flags,base,directory=struct.unpack('<4s5I2Q',f.read(40))
 need((magic,version,maj,minor,patch,flags)==(b'GDPC',3,4,6,3,2) and 40<=base<directory<m['pack']['bytes'],'known actual 4.6.3 pack format')
 src_js=(s/(stem+'.js')).read_text();new_js=patch_js(src_js).encode();need(digest(new_js)==PATCHED_GLUE,'exact previously actual-tested patched JS bytes')
 base_boot=bt.read_text()
 need(strip_template_pins(base_boot,pr['manifest_sha256'],mpath.stat().st_size).encode()==(s/'runtime/native-only-boot.mjs').read_bytes(),'actual source boot template reconstructs exact original stage boot')
 oldpass=load(s/'passive-host-source.json');old_h=sha(s/'passive-host-source.json')
 need(old_h==m['passive_host_source_sha256'] and oldpass['boot_template_sha256']==a.boot_sha,'actual original passive host template lineage')
 # Confirm exact original stage literal private flags (no new args accepted here).
 match=re.findall(r'JSON\.stringify\(m\.private_user_args\)===JSON\.stringify\((\[[^\n]*?\])\)',base_boot)
 need(len(match)==1 and m['private_user_args']==ast.literal_eval(match[0]) and len(m['private_user_args'])==len(set(m['private_user_args'])) and all(isinstance(x,str) and x.startswith('--') for x in m['private_user_args']),'exact original source-bound native flags')
 boot=patch_boot(base_boot)
 for oldstr,newstr in [(f'vc-{old}-private-native-only-stage/1',f'vc-{new}-private-native-only-stage/1'),(f'vc-{old}-native-only-private-visual-readback/1',f'vc-{new}-native-only-private-visual-readback/1'),(f'ValleyCrown{old.upper()}NativeOnlyReadback',f'ValleyCrown{new.upper()}NativeOnlyReadback'),(f'ValleyCrown{old.upper()}NativeScope',f'ValleyCrown{new.upper()}NativeScope'),(f'{old.upper()} native only HOLD',f'{new.upper()} native only HOLD'),(f'{old}-native-config',f'{new}-native-config')]:
  boot=rep(boot,oldstr,newstr)
 boot=rep(boot,'m.native_only_private===true&&JSON.stringify(m.private_user_args)',f"m.native_only_private===true&&m.transport_variant==='{TRANSPORT}'&&m.engine_glue?.path===m.stem+'.js'&&m.engine_glue?.sha256==='{PATCHED_GLUE}'&&JSON.stringify(m.private_user_args)")
 oldpass['boot_template_sha256']=digest(boot.encode());oldpass['transport_variant']=TRANSPORT;oldpass['engine_glue_source_sha256']=PATCHED_GLUE
 pass_bytes=encoded(oldpass);host=rep((s/'runtime/r83-startup-admission.mjs').read_text(),f"QUALIFIED_RENDER_SOURCE_SHA256='{old_h}'",f"QUALIFIED_RENDER_SOURCE_SHA256='{digest(pass_bytes)}'").encode()
 m['schema']=f'vc-{new}-private-native-only-stage/1';m['transport_variant']=TRANSPORT;m['engine_glue']={'path':stem+'.js','bytes':len(new_js),'sha256':PATCHED_GLUE};m['passive_host_source_sha256']=digest(pass_bytes)
 m['files']['runtime/r83-startup-admission.mjs']={'bytes':len(host),'sha256':digest(host)}
 manifest=encoded(m);boot=strip_template_pins(boot,digest(manifest),len(manifest)).encode()
 html=(s/pr['entry']).read_text()
 html=rep(html,f'id="{old}-native-config"',f'id="{new}-native-config"')
 html=rep(html,'integrity="'+sri_sha(KNOWN_GLUE)+'"','integrity="'+sri_bytes(new_js)+'"')
 html=rep(html,'integrity="'+sri_sha(pr['files']['runtime/native-only-boot.mjs']['sha256'])+'"','integrity="'+sri_bytes(boot)+'"')
 oldcfg=re.search(r'id="'+old+r'-native-config">(.*?)</script>',(s/pr['entry']).read_text(),re.S);newcfg=re.search(r'id="'+new+r'-native-config">(.*?)</script>',html,re.S)
 need(oldcfg and newcfg and oldcfg[1]==newcfg[1],'exact unchanged actual native config, canvas policy and pack name')
 cfg=json.loads(newcfg[1]);need(cfg['executable']==stem and cfg['mainPack']==m['pack']['path'] and cfg['fileSizes']=={m['pack']['path']:m['pack']['bytes'],m['wasm']['path']:m['wasm']['bytes']} and cfg['persistentPaths']==[] and not cfg['experimentalVK'] and not cfg['ensureCrossOriginIsolationHeaders'],'exact actual native no-service/threads config')
 entry=f'frontier-four-{new}-native-playable-private.html'
 replacements={entry:html.encode(),stem+'.js':new_js,'native-only-manifest.json':manifest,'passive-host-source.json':pass_bytes,'runtime/native-only-boot.mjs':boot,'runtime/r83-startup-admission.mjs':host}
 oldchanged={pr['entry'],stem+'.js','native-only-manifest.json','passive-host-source.json','runtime/native-only-boot.mjs','runtime/r83-startup-admission.mjs'}
 linked={n:r for n,r in pr['files'].items() if n not in oldchanged}
 files=linked|{n:{'bytes':len(b),'sha256':digest(b)} for n,b in replacements.items()}
 result={**pr,'schema':f'vc-{new}-native-only-stage-receipt/1','entry':entry,'manifest_sha256':digest(manifest),'files':files,'actual_prior_stage_sha256':a.stage_sha,'actual_prior_r180_adoption_proof_sha256':OLD_ACTUAL_PROOF,'actual_current_source_receipt_sha256':a.source_sha,'actual_current_import_receipt_sha256':a.import_sha,'transport_variant':TRANSPORT,'transport_patch_sha256':PATCH_SHA,'native_export_reused':True,'actual_original_engine_glue_sha256':KNOWN_GLUE,'actual_private_engine_glue_sha256':PATCHED_GLUE,'actual_pack_adoption_runtime_proven':False,'actual_memory_rss_proven':False,'browser':False}
 return s,m,pr,replacements,linked,result
def main():
 parser=argparse.ArgumentParser()
 for n in ['base-stage','export','source-receipt','import-receipt','boot-template']:parser.add_argument('--'+n,type=pathlib.Path,required=True)
 for n in ['stage-sha','export-sha','source-sha','import-sha','boot-sha']:parser.add_argument('--'+n,required=True)
 parser.add_argument('--revision',type=int,required=True);parser.add_argument('--out',type=pathlib.Path);parser.add_argument('--check-only',action='store_true')
 a=parser.parse_args();need(a.revision>=180,'private transport revision')
 s,m,pr,replacements,linked,result=prepare(a)
 if a.check_only:
  need(a.out is None,'check-only never writes stage')
  print(json.dumps({'check_only':True,'expected_stage_receipt_sha256':digest(encoded(result)),'actual_pack_sha256':m['pack']['sha256'],'actual_pack_bytes':m['pack']['bytes'],'new_private_stage_schema':result['schema'],'entry':result['entry'],'retained_immutable_artifact_count':len(linked),'expected_replacement_count':len(replacements),'actual_stage_created':False,'public':False},sort_keys=True));return
 need(a.out is not None,'explicit fresh stage destination')
 out=a.out.absolute();need(out.parent==s.parent and out.parent in (W,TMP) and out.resolve()==out and out.name.startswith(f'vc-r{a.revision}-') and not out.exists(),'fresh transport stage only')
 need(shutil.disk_usage(out.parent).free>=64*1024**2,'small independent transport stage guard')
 out.mkdir()
 for n,r in linked.items():
  dst=out/safe(n);dst.parent.mkdir(parents=True,exist_ok=True);os.link(s/n,dst);need(os.path.samefile(s/n,dst),'actual immutable artifact link')
 for n,b in replacements.items():
  dst=out/safe(n);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
 need(all(row(out/n)==r for n,r in result['files'].items()),'actual generated independent stage closure')
 need(all(row(s/n)==r for n,r in pr['files'].items()),'actual prior stage unchanged')
 (out/'stage-receipt.json').write_bytes(encoded(result));print(sha(out/'stage-receipt.json'))
if __name__=='__main__':main()
