#!/usr/bin/env python3
"""One private stage correcting R53 integrator's missing hexadecimal character.
Native bytes, assets, previous import hold, and old stage remain unchanged."""
import pathlib,hashlib,json,os,base64,re,subprocess
P=pathlib.Path
OLD=P('/tmp/vc-r56-four-private-aaf880380c856951')
OUT=P('/tmp/vc-r57-four-private-aaf880380c856951')
ORIG=P('/tmp/vc-r48-qualified/package')
BAD='ee59b1e6318f51d2867bb9bc805df4c47f9bd67e9d15bc3563c74bad603c5f9'
GOOD='ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9'
OLD_RECEIPT='5d657965e33d9f0f6bd8c2d0944a9a2eae4ad254872619f04484de615da2e4ba'
OLD_SMOKE='62fc19fa45f2350d9202e6a9211d16fbc13c637d8dead0d593c035b7fe662594'
MOD='runtime/r53-spacing-integrate.mjs'
HOST='runtime/r53-spacing-render-admission.mjs'
BOOT='runtime/boot-verified-r56-four.mjs'
MAN='r56-four-manifest.json'
CLOSURE='r56-render-source-closure.json'
NEW_ROUTE='frontier-four-r57-spacing-three-pilot.html'
ASSET='assets/barracks/barracks-source.json'
def hashb(b):return hashlib.sha256(b).hexdigest()
def sha(p):return hashb(p.read_bytes())
def row(b):return {'bytes':len(b),'sha256':hashb(b)}
def frow(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def canonical(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def ck(x,m): 
 if not x:raise ValueError(m)
def once(b,a,z):
 ck(b.count(a)==1,'one exact replacement '+repr(a));return b.replace(a,z)
def sri(h):return 'sha256-'+base64.b64encode(bytes.fromhex(h)).decode()
def main():
 ck(not OUT.exists(),'distinct fresh candidate only')
 ck(sha(OLD/'stage-receipt.json')==OLD_RECEIPT,'exact old stage receipt')
 ck(sha(P('/tmp/vc-r56-four-gameplay-smoke/receipt.json'))==OLD_SMOKE,'exact failed browser receipt')
 smoke=json.loads(P('/tmp/vc-r56-four-gameplay-smoke/receipt.json').read_text())
 ck(smoke['native_pass'] and not smoke['renderer_pass'] and 'R53 asset bytes differ barracks-source.json' in json.dumps(smoke),'prior failure exact')
 r=json.loads((OLD/'stage-receipt.json').read_text());old_rows=r['verified_at_stage']
 ck(set(old_rows)=={str(p.relative_to(OLD)) for p in OLD.rglob('*') if p.is_file() and p.name!='stage-receipt.json'},'old exact inventory')
 ck(all(frow(OLD/k)==v for k,v in old_rows.items()),'old exact bytes')
 ck(len(BAD)==63 and len(GOOD)==64 and frow(OLD/ASSET)==frow(ORIG/ASSET)=={'bytes':46898,'sha256':GOOD},'original art bytes exact')
 original_manifest=json.loads((ORIG.parent/'manifest.json').read_text())
 ck(original_manifest['files'][ASSET]==frow(OLD/ASSET),'R48 original manifest exact row')
 ck(GOOD in (OLD/'runtime/complete-barracks-loader.mjs').read_text(),'same downstream Barracks pin')
 m=json.loads((OLD/MAN).read_text());t=json.loads((OLD/CLOSURE).read_text())
 ck(r['render_source_sha256']==sha(OLD/CLOSURE)==m['renderSourceSha256'],'old closure')
 ck(t['exact_template_rows'][MOD]==old_rows[MOD],'old precise integrator row')
 mod=once((OLD/MOD).read_bytes(),BAD.encode(),GOOD.encode())
 # Every integrator pin resolves exactly to its sited unchanged asset.
 expected_paths={'catalog':'assets/assembled-catalog.json','barracks':ASSET,'barracksAudit':'assets/barracks/independent-barracks-source-audit.json','portraits':'assets/portraits/command-portraits.json','storehouse':'assets/completed-storehouse/storehouse-source-manifest.json','stage':'assets/construction-stage/manifest.json','prototypes':'assets/construction-stage/actual-stage-prototypes-v2.json'}
 actual_pins={}
 for k,file,n,h in re.findall(r"(\w+):\{file:'([^']+)',bytes:(\d+),sha256:'([^']+)'\}",mod.decode()):
  path=expected_paths[k];ck(P(path).name==file and frow(OLD/path)=={'bytes':int(n),'sha256':h} and len(h)==64,'exact named pin '+k);actual_pins[k]={'path':path,'bytes':int(n),'sha256':h}
 ck(set(actual_pins)==set(expected_paths),'all seven pins')
 correction={'path':MOD,'old_sha256':old_rows[MOD]['sha256'],'new_sha256':hashb(mod),'old_barracks_pin':BAD,'correct_barracks_pin':GOOD,'original_r48_asset_row':frow(ORIG/ASSET),'asset_pins':actual_pins,'prior_stage_receipt_sha256':OLD_RECEIPT,'failed_browser_receipt_sha256':OLD_SMOKE}
 t['schema']='vc-r57-exact-render-source-closure/1';t['exact_template_rows'][MOD]=row(mod);t['r57_pin_correction']=correction
 tb=canonical(t);th=hashb(tb)
 old_source=m['renderSourceSha256']
 host=once((OLD/HOST).read_bytes(),old_source.encode(),th.encode())
 m['schema']='vc-r57-private-spacing-three-stage-manifest/1';m['renderSourceSha256']=th;m['hostModuleSRI']=sri(hashb(host));m['finalRendererFiles'][MOD]=row(mod);m['finalRendererFiles'][HOST]=row(host);m['priorStageReceiptSha256']=OLD_RECEIPT
 mb=canonical(m);mh=hashb(mb)
 boot=(OLD/BOOT).read_bytes()
 boot=once(boot,r['manifest_sha256'].encode(),mh.encode())
 boot=once(boot,('MANIFEST_BYTES='+str(old_rows[MAN]['bytes'])+';').encode(),('MANIFEST_BYTES='+str(len(mb))+';').encode())
 boot=once(boot,old_source.encode(),th.encode())
 boot=once(boot,b'vc-r56-private-spacing-three-stage-manifest/1',b'vc-r57-private-spacing-three-stage-manifest/1')
 route=(OLD/r['route']).read_bytes()
 route=once(route,sri(r['final_host_sha256']).encode(),m['hostModuleSRI'].encode())
 route=once(route,sri(r['actual_boot_sha256']).encode(),sri(hashb(boot)).encode())
 exports={MOD:mod,HOST:host,MAN:mb,CLOSURE:tb,BOOT:boot,NEW_ROUTE:route}
 changed={MOD,HOST,MAN,CLOSURE,BOOT,r['route']}
 OUT.mkdir()
 rows={}
 for k,v in old_rows.items():
  if k in changed:continue
  d=OUT/k;d.parent.mkdir(exist_ok=True,parents=True);os.link(OLD/k,d);rows[k]=v
 for k,b in exports.items():
  p=OUT/k;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(b);rows[k]=row(b)
 for k in [MOD,HOST,BOOT]:
  subprocess.run(['node','--check',str(OUT/k)],check=True)
 ck(all(frow(OUT/k)==v for k,v in rows.items()),'new stage closure')
 ck(all(frow(OLD/k)==v for k,v in old_rows.items()) and sha(OLD/'stage-receipt.json')==OLD_RECEIPT,'old stage immutable')
 r.update(schema='vc-r57-private-native-spacing-three-stage/1',route=NEW_ROUTE,stage_path=str(OUT),manifest_sha256=mh,render_source_sha256=th,final_host_sha256=hashb(host),actual_boot_sha256=hashb(boot),verified_at_stage=rows,r57_integrator_pin_correction=correction)
 (OUT/'stage-receipt.json').write_bytes(canonical(r))
 print(json.dumps({'stage':str(OUT),'route':NEW_ROUTE,'stage_receipt_sha256':sha(OUT/'stage-receipt.json'),'manifest_sha256':mh,'render_source_sha256':th,'integrator_sha256':hashb(mod),'file_count':len(rows),'pack':r['pack'],'browser':False},indent=2))
if __name__=='__main__':main()
