#!/usr/bin/env python3
"""Pinned metadata-only transport sizing. No payload staging, host access, or upload."""
import argparse,base64,hashlib,json,re,sys
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
def row(b):return {'bytes':len(b),'sha256':H(b)}
def need(q,m):
 if not q:raise ValueError(m)
PINS={
 '4p':'94c535156fe0825b732370ea900d9f108541984268fb4c5dda8ef8c18a724e54',
 'prior':'d584975103066d4f25461af00eebbefded7784caee9bbab046dba80d4d0b020c',
 'base':'93bf3b58d5bb594ec6b3f5a7f44014028d86b7d586adcab6f93087154f24cb5e',
 'r39-six-stage-vc-r39-six-preview.json':'0dc818d9b07c282091f5ed196835ec0be823cc55bbcb842fc3a15ece36018b90',
 'r40-six-stage-vc-r40-six-preview.json':'1156d5e83bfb3c04b22c7e3394844855e7a848c4ad2a1f5a1e17418ecec0d679',
 'r41-six-stage-vc-r41-six-preview.json':'d790865fbb542a6f5ef6f5f0b2ae74e008843d6fd3927f18891c40c104aba19a',
 'r42-six-stage-vc-r42-six-preview.json':'821d4ed9e7669712e878cdcaf66aa6cc9cb7770708e14df9b4679d47ca9fe06f',
 'r43-six-stage-vc-r43-six-preview.json':'33a17be73a4b3f3b2d4065d6d97fb7de2321b96d8db287d296d6172899e97986',
 'r44-six-stage-vc-r44-six-preview.json':'955d8dd3d0edd2f5b9fbff2bbf2c3b208cd6f1d74a6fd955381060c5d7813e09',
 'r45-six-stage-vc-r45-six-preview.json':'7ee66264fe19b25ea15a6810d97ea58d1d68dedfb1f68677e0a2d9f2a7a5c935',
 'parallel-pilot-stage-receipt.json':'5773bce59d712ebb1105cd4335f251a2f32f300c266d86ed90e9ed585256a30b'
}
def pinned(path,key):
 b=path.read_bytes();need(H(b)==PINS[key],f'pin mismatch {key}');return json.loads(b)
def closure_metadata(root,rows):
 paths={f.relative_to(root).as_posix() for f in root.rglob('*') if f.is_file()}
 need(paths==set(rows),'path closure mismatch')
 for n,r in rows.items():
  p=root/n;need(not p.is_symlink() and p.stat().st_size==r['bytes'],f'metadata mismatch {n}')
def total(rows): return {'files':len(rows),'bytes':sum(r['bytes'] for r in rows.values())}
def unique(rows):
 bysha={}
 for r in rows.values():
  s=r['sha256'];need(s not in bysha or bysha[s]==r['bytes'],'same digest size mismatch');bysha[s]=r['bytes']
 return bysha
def stored_zip_size(rows):
 # ZipInfo ZIP_STORED, no directory entries, extra/comment/data descriptor,
 # <4GiB, ASCII/UTF8 path length, ordinary non-ZIP64 central directory.
 return sum(r['bytes']+76+2*len(n.encode('utf-8')) for n,r in rows.items())+22
def main(a):
 sys.path.insert(0,str(a.helper))
 from stage_latest import patch_host,patch_entry,credits
 from fresh_entry import ART_FILE,ART_SHA,CINEMATIC_SHEET,CINEMATIC_SHA,pointer,launcher_html
 from prior_release import verify_prior_receipt,require_prior_closure
 from native_identity import parse_entry,strict_config
 prior=pinned(a.prior,'prior');prior_rows=verify_prior_receipt(prior,PINS['prior'])
 m=pinned(a.four/'manifest.json','4p'); f=m['files'];p=a.four/'package';closure_metadata(p,f)
 need(m['private'] and not m['public'] and not m['publish'],'4P scope')
 release='r46';entry=f'compatibility-expansion-{release}.html';host=f'vc-compatibility-{release}-host.js';launch=f'vc-compat-expansion-{release}-launch.js'
 def exact_small(n):
  b=(p/n).read_bytes();need(row(b)==f[n],f'small bytes mismatch {n}');return b
 selected={};allowed={host,launch}
 for n,r in f.items():
  top='/' not in n
  if top and ((n.endswith('.html') and n!=entry) or ((re.match(r'^vc-compat(?:ibility)?[-].*\.js$',n) or n=='vc-launch.js') and n not in allowed)):
   continue
  if n==entry:r=row(patch_entry(exact_small(n).decode(),release).encode())
  elif n==host:r=row(patch_host(exact_small(n).decode(),release).encode())
  selected['play/'+n]=r
 for full,r in prior_rows.items():
  if re.fullmatch(r'play/vc-compatibility-(r\d+)-host\.js',full) or re.fullmatch(r'play/vc-compat-expansion-(r\d+)-launch\.js',full):
   n=full.removeprefix('play/');b=exact_small(n)
   if row(b)!=r:
    match=re.fullmatch(r'play/vc-compatibility-(r\d+)-host\.js',full);need(match,'old launch changed')
    b=patch_host(b.decode(),match.group(1)).encode()
   need(row(b)==r,'old dependency cannot reconstruct')
   selected[full]=r
 art=base64.b64decode((a.helper/'vc-splash-keyart-v1.b64').read_text().strip(),validate=True);need(H(art)==ART_SHA,'art')
 selected[ART_FILE]=row(art);selected['play/credits.html']=row(credits().encode())
 selected['.nojekyll']=row(b'');selected['apple-touch-icon.png']=f['vc-r3-icon-180.png'];selected['favicon.png']=f['vc-r3-icon-128.png']
 manifest={'id':'./','name':'霧谷王旗 · Valley & Crown','short_name':'霧谷王旗','start_url':'./','scope':'./','display':'standalone','background_color':'#15231e','theme_color':'#182523','lang':'zh-Hant','icons':[{'src':'apple-touch-icon.png','sizes':'180x180','type':'image/png','purpose':'any'},{'src':'favicon.png','sizes':'128x128','type':'image/png','purpose':'any'}]}
 selected['manifest.webmanifest']=row((json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode())
 alias=[n for n in prior_rows if re.fullmatch(r'play/compatibility-expansion-r[1-9][0-9]*\.html',n) or re.fullmatch(r'builds/vc-[0-9a-f]+/index\.html',n)]
 need(f[CINEMATIC_SHEET]['sha256']==CINEMATIC_SHA and row(exact_small(CINEMATIC_SHEET))==f[CINEMATIC_SHEET],'cinematic style')
 ptr=pointer(release,'play/'+entry,PINS['4p'],selected['play/'+entry]['sha256']);selected['latest.json']=row((json.dumps(ptr,sort_keys=True,separators=(',',':'))+'\n').encode())
 for n,depth in [('index.html','./'),('play/index.html','../')]+[(n,'../' if n.startswith('play/') else '../../') for n in alias]:selected[n]=row(launcher_html(depth).encode())
 close=require_prior_closure(prior_rows,selected,alias)
 cfg,active,sizes=parse_entry(exact_small(entry).decode(),release);config=strict_config(p/cfg)
 need(all(f.get('assets/'+n)==r for n,r in config['assets'].items()) and config['pck_sha256']==f[active]['sha256'],'named pack/asset pins')
 need(sizes=={active:f[active]['bytes'],'index.wasm':f['index.wasm']['bytes']},'engine sizes')
 need(not any('frontier-six-' in x or 'frontier-parallel-' in x or 'parallel-pilot-' in x for x in selected),'unexpected six private path in 4P')
 base=pinned(a.base,'base')['files'];six=dict(base)
 for n in list(PINS)[3:-1]:
  add=pinned(a.receipts/n,n)['added'];need(not(set(six)&set(add)),'overlapping prior six rows');six.update(add)
 prior6p=a.six/'parallel-pilot-stage-receipt.json';r6=pinned(prior6p,prior6p.name);need(r6['private'] and not r6['public'] and not r6['browser'],'6P scope')
 add=r6['added'];need(not(set(six)&set(add)),'duplicate six rows');six.update(add);six[prior6p.name]=row(prior6p.read_bytes());closure_metadata(a.six,six)
 shared=set(f)&set(six);overlap_exact=[n for n in shared if f[n]==six[n]];collisions=[n for n in shared if f[n]!=six[n]]
 result={'scope':'metadata and small source checks only, no game payload byte rehash, stage, zip, network, local device, CI or deployment',
 'prior_live_R15':{'receipt_sha256':PINS['prior'],'checked_before_at_utc':'2026-12-30T04:00:36Z',**total(prior_rows)},
 '4p_private_source':{'manifest_sha256':PINS['4p'],**total(f),'native_boot':sizes,'selected_asset_rows':len(config['assets'])},
 '4p_site_proposed_not_staged':{**total(selected),'prior_closure':close,'latest_pointer':ptr,'added_payload_vs_r15':total(selected)['bytes']-total(prior_rows)['bytes'],'stored_zip_bytes_excluding_future_receipt_member':stored_zip_size(selected)},
 '6p_PRIVATE_DO_NOT_PUBLISH':{'stage_receipt_sha256':PINS[prior6p.name],'package':total(six),'new_rows':total(add),'actual_native_pack':r6['pack'],'native_wasm':six['frontier-parallel-r46.wasm'],'native_wasm_plus_pack_bytes':r6['pack']['bytes']+six['frontier-parallel-r46.wasm']['bytes'],'stage_native_manifest_sha256':r6['manifest_sha256'],'private_pack_marker_not_access_control':True},
 'two_private_source_layouts_content_dedup_metadata':{'combined_logical_bytes':total(f)['bytes']+total(six)['bytes'],'unique_content_bytes':sum({**unique(f),**unique(six)}.values()),'same_path_exact':len(overlap_exact),'same_path_conflicts':len(collisions),'conflict_names':sorted(collisions),'not_public_package':True}}
 a.out.write_text(json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['helper','prior','four','base','receipts','six','out']:p.add_argument('--'+n,type=Path,required=True)
 main(p.parse_args())
