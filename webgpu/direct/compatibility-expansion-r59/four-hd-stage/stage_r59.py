#!/usr/bin/env python3
"""One isolated R59 exact native 4P+HD source candidate. No browser/export/deploy."""
import json, pathlib, os, hashlib, re, base64, subprocess, posixpath
from urllib.parse import urlsplit
P=pathlib.Path
OLD=P('/tmp/vc-r58-four-private-aaf880380c856951')
PORT=P('/tmp/vc-r58-prep/four-hd-port')
HD=P('/tmp/vc-r54-prep/hd-assets')
OUT=P('/tmp/vc-r59-prep/four-hd-stage/candidate')
OLD_RECEIPT='b545d24da9e81c509b41bd32e549ae16c03c7051d30cc87e15e3b5faf35308f8'
HOST='runtime/r53-spacing-render-admission.mjs';BOOT='runtime/boot-verified-r56-four.mjs'
MAN='r56-four-manifest.json';CLOSURE='r56-render-source-closure.json';NEW_ROUTE='frontier-four-r59-HD-private.html'
AUDIT='r59-hd-asset-url-closure.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def row(b):return {'bytes':len(b),'sha256':sha(b)}
def frow(p):return row(p.read_bytes())
def canonical(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def ck(x,m):
 if not x:raise ValueError(m)
def once(b,a,z):
 ck(b.count(a)==1,'one exact replacement '+repr(a));return b.replace(a,z)
def sri(h):return 'sha256-'+base64.b64encode(bytes.fromhex(h)).decode()
def manifest_url(raw,rows):
 u=urlsplit(raw)
 if u.scheme or u.netloc or u.fragment or not u.path.startswith('/') or u.path.startswith('//') or '%' in u.path or chr(92) in u.path:return None
 k=u.path[1:]
 if k not in rows or any(p in ('','.','..') for p in k.split('/')):return None
 if raw not in ('/'+k,'/'+k+'?vc_asset_sha256='+rows[k]['sha256']):return None
 return k
def main():
 ck(not OUT.exists(),'new immutable candidate')
 r=json.loads((OLD/'stage-receipt.json').read_text());ck(frow(OLD/'stage-receipt.json')['sha256']==OLD_RECEIPT,'exact corrected R58 receipt')
 old=r['verified_at_stage'];ck(all(frow(OLD/k)==v for k,v in old.items()),'unchanged exact corrected base')
 for k,v in json.loads((PORT/'source-pins.json').read_text()).items():ck(old['runtime/'+k]['sha256']==v,'source-pin '+k)
 # Additive original files only, with hardlink across both tiers, no duplicate diffuse.
 h=json.loads((HD/'hd-source-manifest-r54.json').read_text());profiles={'full-2k':['wall:full','ground:full'],'mobile-balanced-2k-diffuse':['wall:balanced','ground:balanced']}
 assets={};modes={};sources={}
 for mode,presets in profiles.items():
  selected={}
  for p in presets:
   for item in h['profiles'][p]['pins']:
    key='assets/'+item['file'];s=HD/item['local_file'];pin={'bytes':item['bytes'],'sha256':item['sha256']}
    ck(frow(s)==pin,'authentic source row '+key);ck(key not in assets or assets[key]==pin,'same shared map immutable')
    assets[key]=pin;sources[key]=s
    selected[key]={k:v for k,v in item.items() if k!='local_file'}
  ck(len(selected)==7,'seven exact maps')
  modes[mode]={'source_transfer_bytes':sum(x['bytes'] for x in selected.values()),'rows':selected,'selected_profiles':presets}
 ck(modes['full-2k']['source_transfer_bytes']==27968322 and modes['mobile-balanced-2k-diffuse']['source_transfer_bytes']==19791633,'exact transfer budgets')
 ck(len(assets)==11,'shared diffuse no duplicate')
 for f in sorted((PORT/'runtime').glob('*.mjs')):
  key='runtime/'+f.name;ck(key not in old,'additive '+key);sources[key]=f
  subprocess.run(['node','--check',str(f)],check=True)
 modules={k:frow(p) for k,p in sources.items() if k.startswith('runtime/')}
 credits={'schema':'vc-r59-selected-hd-material-credits/1','original_schema':h['schema'],'scope':h['scope'],'modes':modes}
 creditkey='assets/hd-material-r54/SOURCE-CREDITS.json';creditbytes=canonical(credits)
 addons={**assets,**modules,creditkey:row(creditbytes)}
 allfiles={**old,**addons}
 # Carry forward and validate all exact catalog and CSS closure rows; new imports must resolve.
 oldaudit=json.loads((OLD/'r58-asset-url-closure.json').read_text())
 for obj in oldaudit['actual_404s']:ck(manifest_url(obj['actual_old_404'],allfiles)==obj['path'],'prior HTTP failures now exactly map')
 for obj in oldaudit['catalog_rows']:ck(manifest_url(obj['exact_digest_query'],allfiles)==obj['path'],'catalog query pin')
 for k in assets:ck(manifest_url('/'+k+'?vc_asset_sha256='+assets[k]['sha256'],allfiles)==k,'new digest mapping')
 edges=[]
 for k,p in sources.items():
  if not k.endswith('.mjs'):continue
  s=p.read_text()
  for x in re.findall(r"""(?:\bfrom\s*|\bimport\s*\(\s*|\bimport\s*)['"]([^'"]+)['"]""",s):
   if not x.startswith('.'):continue # Three bare package via inherited importmap.
   dst=posixpath.normpath(posixpath.join(posixpath.dirname(k),x));ck(dst in allfiles,'exact new module import '+k+' '+dst);edges.append({'from':k,'target':dst})
  for x in re.findall(r"""new URL\s*\(\s*['"]([^'"]+)['"]\s*,\s*import\.meta\.url""",s):
   dst=posixpath.normpath(posixpath.join(posixpath.dirname(k),x));ck(dst in allfiles or (x.endswith('/') and any(q.startswith(dst+'/') for q in allfiles)),'new module literal asset '+dst);edges.append({'from':k,'target':dst})
 for x in ['/assets/../assets/test','//'+next(iter(assets)),'/'+next(iter(assets))+'?wrong=1','/'+next(iter(assets))+'?vc_asset_sha256='+'0'*64]:
  ck(manifest_url(x,allfiles) is None,'strict path/query rejection')
 audit={'schema':'vc-r59-exact-hd-url-closure/1','r58_asset_url_closure_sha256':r['r58_asset_url_closure_sha256'],'base_stage_receipt_sha256':OLD_RECEIPT,'prior_actual_404s_verified':7,'inherited_css_exact':{k:old[k] for k in oldaudit['css_modules_scanned']},'new_file_rows':addons,'additional_module_edges':edges,'modes':modes,'union_unique_tex_files':len(assets),'union_texture_bytes':sum(v['bytes'] for v in assets.values()),'query_transport':'exact path or sole matching vc_asset_sha256 query, no aliases','actual_render_verified':False}
 ab=canonical(audit);ah=sha(ab)
 t=json.loads((OLD/CLOSURE).read_text());m=json.loads((OLD/MAN).read_text())
 oldsource=m['renderSourceSha256'];ck(oldsource==frow(OLD/CLOSURE)['sha256'],'source closure pin')
 t['schema']='vc-r59-exact-hd-render-source-closure/1';t['exact_template_rows'].update(addons);t['r59_hd_asset_url_closure_sha256']=ah;t['runtime_closure_modules']=sorted(set(t['runtime_closure_modules'])|set(modules));t['explicit_extra_modules']=sorted(set(t['explicit_extra_modules'])|set(modules));tb=canonical(t);th=sha(tb)
 host=once((OLD/HOST).read_bytes(),oldsource.encode(),th.encode())
 m.update(schema='vc-r59-private-four-hd-stage-manifest/1',renderSourceSha256=th,hostModuleSRI=sri(sha(host)),r59HDAssetURLClosureSha256=ah,r59PriorStageReceiptSha256=OLD_RECEIPT,hdModes={k:{'source_transfer_bytes':v['source_transfer_bytes'],'rows':list(v['rows'])} for k,v in modes.items()})
 m['finalRendererFiles'].update(addons);m['finalRendererFiles'][HOST]=row(host)
 mb=canonical(m);mh=sha(mb)
 boot=(OLD/BOOT).read_bytes()
 for a,z in [(r['manifest_sha256'],mh),('MANIFEST_BYTES='+str(old[MAN]['bytes'])+';','MANIFEST_BYTES='+str(len(mb))+';'),(oldsource,th),('vc-r58-private-spacing-three-stage-manifest/1','vc-r59-private-four-hd-stage-manifest/1')]:boot=once(boot,a.encode(),z.encode())
 ck(boot.count(b'r53-spacing-integrate.mjs')==3,'exact prior import scope')
 boot=boot.replace(b'r53-spacing-integrate.mjs',b'r58-four-hd-integrate.mjs')
 boot=once(boot,b"entryNote=document.getElementById('r56-three-note')",b"balancedEntry=document.getElementById('r59-balanced-toggle'),entryNote=document.getElementById('r56-three-note')")
 boot=once(boot,b'entry.disabled=entry.hidden;',b'entry.disabled=entry.hidden;balancedEntry.hidden=entry.hidden;balancedEntry.disabled=entry.disabled;')
 boot=once(boot,b'async function openThree(e,m){',b'async function openThree(e,m,mode){')
 boot=once(boot,b"attempted=true;state='opening-three';",b"ck(Object.hasOwn(m.hdModes,mode),'explicit HD mode; no auto fallback');attempted=true;state='opening-three';")
 boot=once(boot,b'openSpacingThreeGame({client,nativeCanvas,assetBase:',b'openSpacingThreeGame({client,nativeCanvas,r58HDMode:mode,assetBase:')
 boot=once(boot,b"v.kind==='actual-r53-three-first-frame'&&state==='opening-three'",b"v.kind==='actual-r58-four-hd-three-first-frame'&&v.r58HDMode===mode&&state==='opening-three'")
 boot=once(boot,b"entry.addEventListener('click',e=>openThree(e,m));",b"entry.addEventListener('click',e=>openThree(e,m,'full-2k'));balancedEntry.addEventListener('click',e=>openThree(e,m,'mobile-balanced-2k-diffuse'));")
 route=(OLD/r['route']).read_bytes()
 route=once(route,sri(r['final_host_sha256']).encode(),m['hostModuleSRI'].encode());route=once(route,sri(r['actual_boot_sha256']).encode(),sri(sha(boot)).encode())
 route=once(route,b'#r56-three-toggle,#r56-three-note{',b'#r56-three-toggle,#r59-balanced-toggle,#r56-three-note{')
 route=once(route,b'#r56-three-note{bottom:',b'#r59-balanced-toggle{top:max(116px,calc(env(safe-area-inset-top) + 104px));min-width:44px;min-height:44px;touch-action:manipulation} #r56-three-note{bottom:')
 route=once(route,b'#r56-three-toggle[hidden],#r56-three-note[hidden]',b'#r56-three-toggle[hidden],#r59-balanced-toggle[hidden],#r56-three-note[hidden]')
 route=once(route,'試用 3D 戰場</button>'.encode(),'試用 3D 戰場 · 完整 2K</button>\n<button id="r59-balanced-toggle" type="button" hidden disabled>省資源 · 2K 色圖／1K 細節</button>'.encode())
 exports={HOST:host,MAN:mb,CLOSURE:tb,BOOT:boot,NEW_ROUTE:route,AUDIT:ab,creditkey:creditbytes}
 changed={HOST,MAN,CLOSURE,BOOT,r['route']}
 OUT.mkdir();rows={}
 for k,p in {**{k:OLD/k for k in old if k not in changed},**sources}.items():
  d=OUT/k;d.parent.mkdir(exist_ok=True,parents=True);os.link(p,d);rows[k]=frow(d)
 for k,b in exports.items():
  p=OUT/k;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(b);rows[k]=row(b)
 for k in [HOST,BOOT]:subprocess.run(['node','--check',str(OUT/k)],check=True)
 ck(all(frow(OUT/k)==v for k,v in rows.items()),'new exact stage')
 ck(all(frow(OLD/k)==v for k,v in old.items()) and frow(OLD/'stage-receipt.json')['sha256']==OLD_RECEIPT,'original preserved')
 ck(rows[m['pack']['path']]==old[m['pack']['path']],'same admitted actual native pack')
 ck(all(rows[k]==v for k,v in m['finalRendererFiles'].items()),'complete actual manifest rows')
 r.update(schema='vc-r59-private-four-hd-stage/1',route=NEW_ROUTE,stage_path=str(OUT),manifest_sha256=mh,render_source_sha256=th,final_host_sha256=sha(host),actual_boot_sha256=sha(boot),verified_at_stage=rows,r59_hd_asset_url_closure_sha256=ah,r59_old_stage_receipt_sha256=OLD_RECEIPT,source_closure_modules=len(t['runtime_closure_modules']),source_only=True,actual_browser_qualification_pending=True,actual_render_verified=False,r59_hd_modes=m['hdModes'])
 (OUT/'stage-receipt.json').write_bytes(canonical(r))
 summary={'stage':str(OUT),'route':NEW_ROUTE,'stage_receipt_sha256':frow(OUT/'stage-receipt.json')['sha256'],'manifest_sha256':mh,'render_source_sha256':th,'hd_url_closure_sha256':ah,'file_count':len(rows),'hardlinked_texture_count':len(assets),'transfer_bytes':{k:v['source_transfer_bytes'] for k,v in modes.items()},'full_and_balanced_separate_explicit_buttons':True,'actual_browser_qualification_pending':True,'actual_render_verified':False,'no_public_write':True}
 (OUT.parent/'summary.json').write_bytes(canonical(summary));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
