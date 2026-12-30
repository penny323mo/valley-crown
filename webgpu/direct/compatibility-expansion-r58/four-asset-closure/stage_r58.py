#!/usr/bin/env python3
"""R58 strict additive asset URL closure, no browser, export, public write."""
import pathlib,hashlib,json,os,re,subprocess,base64,struct,posixpath
from urllib.parse import urlsplit
P=pathlib.Path
OLD=P('/tmp/vc-r57-four-private-aaf880380c856951')
OUT=P('/tmp/vc-r58-four-private-aaf880380c856951')
ORIG=P('/tmp/vc-r48-qualified/package')
OLD_RECEIPT='4e3d209cd1188b0b1c1cd7093ba7f26a46d24f3811916df91ad4e5676d09ce57'
OLD_SMOKE='572aafdf0597eb292fdc14ad33aac14a61a60e442e8c4ab0f90f7a70c4b2b9c4'
ORIG_MAN='c3b04bf235113829206d5ff305430ff7de5a538d87f3229bd5f0c22adf2198d1'
HOST='runtime/r53-spacing-render-admission.mjs';BOOT='runtime/boot-verified-r56-four.mjs'
MAN='r56-four-manifest.json';CLOSURE='r56-render-source-closure.json';NEW_ROUTE='frontier-four-r58-spacing-three-pilot.html'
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
def ref(parent,x):
 u=urlsplit(x);ck(not u.scheme and not u.netloc and not u.query and not u.fragment and not u.path.startswith('/'),'literal relative resource '+x)
 key=posixpath.normpath(posixpath.join(posixpath.dirname(parent),u.path));ck(not key.startswith('../') and key!='..','resource stays local '+x);return key
def manifest_url(raw,rows):
 # Strict server allowlist, exact sha query only; no percent decoding/aliases.
 u=urlsplit(raw)
 if u.scheme or u.netloc or u.fragment or not u.path.startswith('/') or u.path.startswith('//') or '%' in u.path or '\\' in u.path:return None
 k=u.path[1:]
 if k not in rows or any(x in ('.','..','') for x in k.split('/')):return None
 if u.query and u.query!='vc_asset_sha256='+rows[k]['sha256']:return None
 if raw not in ('/'+k,'/'+k+'?vc_asset_sha256='+rows[k]['sha256']):return None
 return k
def audit(old_rows,base,smoke):
 staged_asset_rows={k:v for k,v in old_rows.items() if k.startswith(('assets/','licenses/'))}
 base_asset_rows={k:v for k,v in base.items() if k.startswith(('assets/','licenses/'))}
 ck(staged_asset_rows==base_asset_rows,'all original assets and licenses exact, no original missing')
 # Entire exact original materialization manifest, including its own source notices.
 v=json.loads((OLD/'assets/verified-assets.json').read_text())
 for k,p in v['files'].items():ck(old_rows['assets/'+k]==p,'verified asset row '+k)
 historical_notice_exclusions={}
 for k,p in v['notices'].items():
  if k not in base:
   ck(k.startswith('licenses/source/') and k not in old_rows,'historic source notice absent from original R48 '+k);historical_notice_exclusions[k]=p
  else:ck(old_rows[k]==p,'verified notice '+k)
 cat=json.loads((OLD/'assets/assembled-catalog.json').read_text());ck(old_rows['assets/assembled-catalog.json']['sha256']==v['catalog_sha256'],'assembled catalog identity')
 catalog=[]
 for p in cat['roles']+cat['statics']+list(cat['textures'].values()):
  key='assets/'+p['file'];ck(old_rows[key]=={'bytes':p['bytes'],'sha256':p['sha256']},'every role/static/terrain dynamic pin '+key)
  raw='/'+key+'?vc_asset_sha256='+p['sha256'];ck(manifest_url(raw,old_rows)==key,'exact digest query resolves '+key)
  catalog.append({'path':key,'key':p.get('key'),'bytes':p['bytes'],'sha256':p['sha256'],'exact_digest_query':raw})
 glbs=[]
 for k,p in base_asset_rows.items():
  if not k.endswith('.glb'):continue
  b=(OLD/k).read_bytes();ck(b[:4]==b'glTF','valid GLB '+k)
  n,kind=struct.unpack_from('<II',b,12);ck(kind==0x4e4f534a,'GLB json '+k);d=json.loads(b[20:20+n])
  ext=[q['uri'] for section in ('buffers','images') for q in d.get(section,[]) if 'uri' in q and not q['uri'].startswith('data:')]
  ck(not ext,'no unstaged external GLB payload '+k+' '+str(ext));glbs.append(k)
 # All URL literals imported by CSS and JS. Exact R48 bytes for any new files.
 files=dict(old_rows);adds={};edges=[];todo=[k for k in files if k.startswith('runtime/') and k.endswith(('.css','.mjs'))];seen=set()
 def add(parent,x):
  if x.startswith(('data:','#')):return
  k=ref(parent,x)
  if x.endswith('/'):
   ck(any(q.startswith(k+'/') for q in files),'literal directory closure '+k);edges.append({'from':parent,'url':x,'directory':k});return
  if k not in files:
   ck(k in base and frow(ORIG/k)==base[k],'missing original exact literal '+k);files[k]=base[k];adds[k]=base[k]
   if k.endswith(('.css','.mjs')):todo.append(k)
  edges.append({'from':parent,'url':x,'key':k,'pin':files[k]})
 while todo:
  k=todo.pop()
  if k in seen:continue
  seen.add(k);s=(ORIG/k if k in adds else OLD/k).read_text()
  if k.endswith('.mjs'):
   for x in re.findall(r"""new URL\s*\(\s*['"]([^'"]+)['"]\s*,\s*import\.meta\.url""",s):
    if x=='../':continue # boot root, not asset
    add(k,x)
  else:
   for match in re.finditer(r"""url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*))\s*\)|@import\s+["']([^"']+)["']""",s):
    x=next((a for a in match.groups() if a is not None),'').strip()
    if x:add(k,x)
 # Import map resolved against exact root, including package prefix.
 html=(OLD/json.loads((OLD/'stage-receipt.json').read_text())['route']).read_text()
 im=json.loads(re.search(r'<script type="importmap">(.*?)</script>',html,re.S)[1])
 for spec,p in im['imports'].items():add('root.html',p)
 # Every raw previous 404 mapped to exact source, CSS restored and digest queries permitted.
 failures=[]
 for res in smoke['responses']:
  if res['status']!=404:continue
  u=urlsplit(res['url']);raw=u.path+('?' + u.query if u.query else '')
  key=manifest_url(raw,files);ck(key is not None,'every actual 404 now exactly resolves '+raw)
  failures.append({'actual_old_404':raw,'path':key,'row':files[key],'root_cause':'digest query omitted from old allowlist key' if u.query else 'exact stylesheet omitted from old stage'})
 ck(len(failures)==7,'seven actual 404s')
 ck(set(adds)=={'runtime/contextual-command-r30.css','runtime/field-command-hud-r31.css'},'only two actual exact styles needed: '+str(adds))
 ck(all(manifest_url(p,files) is None for p in ['/assets/../assets/roles/worker-team0.glb','//assets/roles/worker-team0.glb','/assets%2froles/worker-team0.glb','/assets/roles/worker-team0.glb?foo=bar','/assets/roles/worker-team0.glb?vc_asset_sha256='+'0'*64,'/assets/roles/worker-team0.glb?vc_asset_sha256='+old_rows['assets/roles/worker-team0.glb']['sha256']+'&foo=bar','/assets/roles/worker-team0.glb#x']), 'strict rejection cases')
 return {'schema':'vc-r58-static-full-asset-url-closure/1','old_browser_failure_sha256':OLD_SMOKE,'old_stage_receipt_sha256':OLD_RECEIPT,'exact_original_r48_manifest_sha256':ORIG_MAN,'actual_404s':failures,'exact_new_styles':adds,'all_original_asset_license_rows':len(staged_asset_rows),'exact_verified_assets':len(v['files']),'exact_notices':len(v['notices'])-len(historical_notice_exclusions),'historical_source_notice_rows_absent_from_original_r48':historical_notice_exclusions,'catalog_rows':catalog,'glb_embedded_payloads':glbs,'literal_edges':edges,'css_modules_scanned':sorted(k for k in seen if k.endswith('.css')),'javascript_modules_scanned':len([k for k in seen if k.endswith('.mjs')]),'scope':'complete staged R48 original asset bytes, all assembled catalog dynamic role/static/texture pins, all literal CSS/importmap/module asset edges, embedded GLB resources; no browser/dynamic execution claimed','query_transport':'exact path plus optional sole digest query matching manifest; reject arbitrary or malformed query/path','fonts':'no external font network URL in staged CSS; system fonts; no R48 WOFF/TTF'} 
def main():
 ck(not OUT.exists(),'new immutable stage')
 ck(sha(OLD/'stage-receipt.json')==OLD_RECEIPT and sha(ORIG.parent/'manifest.json')==ORIG_MAN,'exact old/original')
 sm=P('/tmp/vc-r57-four-gameplay-smoke/receipt.json');ck(sha(sm)==OLD_SMOKE,'exact old actual browser result')
 smoke=json.loads(sm.read_text());ck(smoke['native_pass'] and not smoke['renderer_pass'],'actual old failure')
 r=json.loads((OLD/'stage-receipt.json').read_text());old_rows=r['verified_at_stage'];base=json.loads((ORIG.parent/'manifest.json').read_text())['files']
 ck(all(frow(OLD/k)==v for k,v in old_rows.items()),'exact old source readback')
 a=audit(old_rows,base,smoke);ab=canonical(a);audit_key='r58-asset-url-closure.json';audit_sha=hashb(ab);adds=a['exact_new_styles']
 m=json.loads((OLD/MAN).read_text());t=json.loads((OLD/CLOSURE).read_text())
 old_source=m['renderSourceSha256'];ck(old_source==sha(OLD/CLOSURE),'exact old closure')
 t['schema']='vc-r58-exact-render-source-closure/1';t['exact_template_rows'].update(adds);t['r58_asset_url_closure_sha256']=audit_sha
 tb=canonical(t);th=hashb(tb)
 host=once((OLD/HOST).read_bytes(),old_source.encode(),th.encode())
 m['schema']='vc-r58-private-spacing-three-stage-manifest/1';m['renderSourceSha256']=th;m['hostModuleSRI']=sri(hashb(host));m['finalRendererFiles'][HOST]=row(host);m['finalRendererFiles'].update(adds);m['r58AssetURLClosureSha256']=audit_sha;m['r58PriorStageReceiptSha256']=OLD_RECEIPT
 mb=canonical(m);mh=hashb(mb)
 boot=(OLD/BOOT).read_bytes();boot=once(boot,r['manifest_sha256'].encode(),mh.encode());boot=once(boot,('MANIFEST_BYTES='+str(old_rows[MAN]['bytes'])+';').encode(),('MANIFEST_BYTES='+str(len(mb))+';').encode());boot=once(boot,old_source.encode(),th.encode());boot=once(boot,b'vc-r57-private-spacing-three-stage-manifest/1',b'vc-r58-private-spacing-three-stage-manifest/1')
 route=(OLD/r['route']).read_bytes();route=once(route,sri(r['final_host_sha256']).encode(),m['hostModuleSRI'].encode());route=once(route,sri(r['actual_boot_sha256']).encode(),sri(hashb(boot)).encode())
 exports={HOST:host,MAN:mb,CLOSURE:tb,BOOT:boot,NEW_ROUTE:route,audit_key:ab}
 changed={HOST,MAN,CLOSURE,BOOT,r['route']}
 OUT.mkdir();rows={}
 for k,v in old_rows.items():
  if k in changed:continue
  d=OUT/k;d.parent.mkdir(exist_ok=True,parents=True);os.link(OLD/k,d);rows[k]=v
 for k,v in adds.items():
  d=OUT/k;d.parent.mkdir(exist_ok=True,parents=True);os.link(ORIG/k,d);rows[k]=v
 for k,b in exports.items():
  p=OUT/k;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(b);rows[k]=row(b)
 for k in [HOST,BOOT]:subprocess.run(['node','--check',str(OUT/k)],check=True)
 ck(all(frow(OUT/k)==v for k,v in rows.items()),'new exact stage')
 ck(all(frow(OLD/k)==v for k,v in old_rows.items()) and sha(OLD/'stage-receipt.json')==OLD_RECEIPT,'old stage preserved')
 r.update(schema='vc-r58-private-native-spacing-three-stage/1',route=NEW_ROUTE,stage_path=str(OUT),manifest_sha256=mh,render_source_sha256=th,final_host_sha256=hashb(host),actual_boot_sha256=hashb(boot),verified_at_stage=rows,r58_asset_url_closure_sha256=audit_sha,r58_old_stage_receipt_sha256=OLD_RECEIPT)
 (OUT/'stage-receipt.json').write_bytes(canonical(r))
 print(json.dumps({'stage':str(OUT),'route':NEW_ROUTE,'stage_receipt_sha256':sha(OUT/'stage-receipt.json'),'manifest_sha256':mh,'render_source_sha256':th,'asset_url_closure_sha256':audit_sha,'file_count':len(rows),'old_failures':len(a['actual_404s']),'catalog_rows':len(a['catalog_rows']),'original_asset_license_rows':a['all_original_asset_license_rows'],'literal_edges':len(a['literal_edges']),'glbs':len(a['glb_embedded_payloads']),'browser':False},indent=2))
if __name__=='__main__':main()
