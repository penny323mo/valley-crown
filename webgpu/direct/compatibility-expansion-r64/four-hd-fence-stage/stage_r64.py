#!/usr/bin/env python3
"""One isolated R64 full HD actual fence handoff source stage; frozen R61 untouched."""
import argparse,base64,hashlib,json,os,pathlib,posixpath,re,subprocess
P=pathlib.Path
OLD=P('/tmp/vc-r61-prep/four-hd-handoff-stage/candidate')
READY=P('/tmp/vc-r64-prep/four-fence-handoff')
OUT=P(__file__).parent/'candidate'
OLD_RECEIPT='259af0820d147c875a815a17dd4136e3cc87f382ef74cb7e55cada0e093fe861'
HOST='runtime/r53-spacing-render-admission.mjs'; BOOT='runtime/boot-verified-r56-four.mjs'
MAN='r56-four-manifest.json'; CLOSURE='r56-render-source-closure.json'; ROUTE='frontier-four-r64-HD-fence-handoff-private.html'
AUDIT='r64-hd-fence-source-receipt.json'; OVERRIDES=['r58-four-hd-integrate.mjs']
def sha(b):return hashlib.sha256(b).hexdigest()
def row(b):return {'bytes':len(b),'sha256':sha(b)}
def frow(p):return row(p.read_bytes())
def canonical(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def ck(x,m):
 if not x:raise ValueError(m)
def once(b,a,z):
 ck(b.count(a)==1,'one exact replacement '+repr(a));return b.replace(a,z)
def sri(h):return 'sha256-'+base64.b64encode(bytes.fromhex(h)).decode()
def main():
 p=argparse.ArgumentParser();p.add_argument('--integrator-sha',required=True);a=p.parse_args()
 expected={OVERRIDES[0]:a.integrator_sha}
 ck(not OUT.exists(),'new immutable candidate')
 ck(frow(OLD/'stage-receipt.json')['sha256']==OLD_RECEIPT,'exact R61 receipt')
 r=json.loads((OLD/'stage-receipt.json').read_text());old=r['verified_at_stage']
 ck(all(frow(OLD/k)==v for k,v in old.items()),'exact R61 files')
 newfiles={};diffs={};edges=[]
 for name in OVERRIDES:
  k='runtime/'+name;src=READY/name;raw=src.read_bytes();pin=row(raw)
  ck(pin['sha256']==expected[name] and old[k]!=pin,'frozen final startup override '+name)
  subprocess.run(['node','--check',str(src)],check=True)
  newfiles[k]=raw;diffs[k]={'old':old[k],'new':pin}
  for x in re.findall(r"""(?:\bfrom\s*|\bimport\s*\(\s*|\bimport\s*)['"]([^'"]+)['"]""",raw.decode()):
   if not x.startswith('.'):continue
   dst=posixpath.normpath(posixpath.join(posixpath.dirname(k),x));ck(dst in old,'existing relative module '+dst);edges.append({'from':k,'target':dst})
 scene=(OLD/'runtime/r58-four-hd-scene.mjs').read_bytes();integ=newfiles['runtime/'+OVERRIDES[0]]
 for token in [b'prepareCurrentPaidAssets',b'progressivePaidAssets',b'paid_sources_initial_gate',b'actualProgressivePaidSources']:
  ck(token in scene,'progressive scene source marker '+token.decode())
 for token in [b'progressivePaidAssets:true',b'prepareCurrentPaidAssets',b'actual-r58-four-hd-three-first-frame',b'r58HDMode',b'nativeCanvas.style.pointerEvents',b'HANDOFF_WALL_MS=45000,HANDOFF_MAX_DRAWS=3',b'actualFreshNativeHandoff',b'actualHostFresh1500ms',b'firstCurrentFrame',b'native_packet_stale_after_gpu',b'awaitActualFenceReady',b'actualSoftwareFenceRetired',b'waiting_for_actual_gpu_fence',b'actualCompletedFences',b'actualFencePending']:
  ck(token in integ,'progressive fresh handoff integrator source marker '+token.decode())
 audit={'schema':'vc-r64-actual-fence-four-hd-source-only/1','base_stage_receipt_sha256':OLD_RECEIPT,'inherited_hd_asset_url_closure_sha256':r['r59_hd_asset_url_closure_sha256'],'inherited_progressive_source_receipt_sha256':r['r60_progressive_source_receipt_sha256'],'inherited_handoff_source_receipt_sha256':r['r61_handoff_source_receipt_sha256'],'overrides':diffs,'additional_module_edges':edges,'qualification':'source-only; genuine current WebGL2 HD frame and deferred paid-art transitions not yet verified','known_base_blocker':'R61 native and full 2K initial sync passed; first GPU frame stale, new seq150 acquired then actual software GPU fence still pending caused HOLD in-flight GPU frame gate; no genuine visible HD frame','native_pack':r['pack'],'mode':r['r59_hd_modes'],'no_export':True,'no_deploy':True}
 ab=canonical(audit);ah=sha(ab)
 t=json.loads((OLD/CLOSURE).read_text());m=json.loads((OLD/MAN).read_text())
 oldsource=m['renderSourceSha256'];ck(oldsource==frow(OLD/CLOSURE)['sha256'],'source closure pin')
 t['schema']='vc-r64-exact-hd-actual-fence-render-source-closure/1';t['exact_template_rows'].update({k:row(v) for k,v in newfiles.items()});t['r64_fence_source_receipt_sha256']=ah;tb=canonical(t);th=sha(tb)
 host=once((OLD/HOST).read_bytes(),oldsource.encode(),th.encode())
 m.update(schema='vc-r64-private-four-hd-fence-stage-manifest/1',renderSourceSha256=th,hostModuleSRI=sri(sha(host)),r64FenceSourceReceiptSha256=ah,r64PriorStageReceiptSha256=OLD_RECEIPT)
 m['finalRendererFiles'].update({k:row(v) for k,v in newfiles.items()});m['finalRendererFiles'][HOST]=row(host)
 mb=canonical(m);mh=sha(mb)
 boot=(OLD/BOOT).read_bytes()
 for oldv,newv in [(r['manifest_sha256'],mh),('MANIFEST_BYTES='+str(old[MAN]['bytes'])+';','MANIFEST_BYTES='+str(len(mb))+';'),(oldsource,th),('vc-r61-private-four-hd-handoff-stage-manifest/1','vc-r64-private-four-hd-fence-stage-manifest/1')]:
  boot=once(boot,oldv.encode(),newv.encode())
 ck(b"v.kind==='actual-r58-four-hd-three-first-frame'&&v.r58HDMode===mode" in boot,'exact HD first-frame event and mode still gated')
 ck(b"openThree(e,m,'full-2k')" in boot and b"openThree(e,m,'mobile-balanced-2k-diffuse')" in boot,'explicit tier choices unchanged')
 route=(OLD/r['route']).read_bytes()
 route=once(route,sri(r['final_host_sha256']).encode(),m['hostModuleSRI'].encode());route=once(route,sri(r['actual_boot_sha256']).encode(),sri(sha(boot)).encode())
 exports={**newfiles,HOST:host,MAN:mb,CLOSURE:tb,BOOT:boot,ROUTE:route,AUDIT:ab}
 changed={HOST,MAN,CLOSURE,BOOT,r['route'],*newfiles}
 OUT.mkdir();rows={}
 for k in old:
  if k in changed:continue
  p=OUT/k;p.parent.mkdir(exist_ok=True,parents=True);os.link(OLD/k,p);rows[k]=old[k]
 for k,b in exports.items():
  p=OUT/k;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(b);rows[k]=row(b)
 for k in [HOST,BOOT,*newfiles]:subprocess.run(['node','--check',str(OUT/k)],check=True)
 ck(all(frow(OUT/k)==v for k,v in rows.items()),'exact staged files')
 ck(all(frow(OLD/k)==v for k,v in old.items()) and frow(OLD/'stage-receipt.json')['sha256']==OLD_RECEIPT,'R61 original preserved')
 ck(rows[m['pack']['path']]==old[m['pack']['path']],'same native pack')
 ck(all(rows[k]==v for k,v in m['finalRendererFiles'].items()),'complete exact manifest')
 r.update(schema='vc-r64-private-four-hd-fence-stage/1',route=ROUTE,stage_path=str(OUT),manifest_sha256=mh,render_source_sha256=th,final_host_sha256=sha(host),actual_boot_sha256=sha(boot),verified_at_stage=rows,r64_fence_source_receipt_sha256=ah,r64_old_stage_receipt_sha256=OLD_RECEIPT,source_only=True,actual_browser_qualification_pending=True,actual_render_verified=False)
 (OUT/'stage-receipt.json').write_bytes(canonical(r))
 summary={'stage':str(OUT),'route':ROUTE,'stage_receipt_sha256':frow(OUT/'stage-receipt.json')['sha256'],'manifest_sha256':mh,'render_source_sha256':th,'fence_source_receipt_sha256':ah,'file_count':len(rows),'overrides':diffs,'source_only':True,'actual_browser_qualification_pending':True,'actual_render_verified':False,'no_public_write':True}
 (OUT.parent/'summary.json').write_bytes(canonical(summary));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
