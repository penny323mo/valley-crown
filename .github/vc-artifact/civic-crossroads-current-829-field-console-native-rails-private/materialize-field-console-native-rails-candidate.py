#!/usr/bin/env python3
"""Source-only 829 mobile field console candidate, no native/gameplay changes."""
from pathlib import Path
import sys,hashlib,json,subprocess,shutil
P,M,Append,Helper,GroupHelper,GroupButtons,GroupCSS,Overlay,Out=map(Path,sys.argv[1:]);assert not Out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};C=lambda v:(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
mb=M.read_bytes();m=json.loads(mb);assert H(mb)=='3b42c49e29dc7ec43f038dbbc5fa453d7b7c39233d80f3b314e7e5fb17f9bb25' and m['file_count']==829 and not m['public'] and not m['publish']
module='runtime/battle-console-portraits.mjs';style='runtime/premium-current-console.css'
raw=Overlay.read_bytes();css=(P/style).read_bytes();assert R(raw)==m['files'][module] and R(css)==m['files'][style]
assert H(raw)=='8b1494357a6acb3040da1864078e30f48d5445ec15241959d4c80934ccd48756' and H(css)=='859fe9bc20a78d47e74ebab473d3d6cd867aa3c1676482055642f45ea22a9bb3'
append=Append.read_bytes();helper=Helper.read_bytes();assert H(append)=='6bd887f470c9fcef4b416c2d35c9f78902547ef7f1a19937fa2f63af139c01ba' and H(helper)=='54c6348613af498c06e805d6231170db894e6ed8a98980c4df9d6706320da00b'
actual={f.relative_to(P).as_posix():R(f.read_bytes()) for f in P.rglob('*')if f.is_file()};actual[module]=R(raw)
assert actual==m['files'] and actual['index.pck']['sha256']=='391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0'
needle=b'function cmdIcon(c)';old=b'inm.textContent=view.title;detail.textContent=view.detail;';new=b'inm.textContent=view.title;writeInspectorDetail(detail,view);';assert raw.count(needle)==raw.count(old)==1
gh=GroupHelper.read_bytes();gb=GroupButtons.read_bytes();gc=GroupCSS.read_bytes()
assert H(gh)=='4cbb98eb218381a90f33e394d72fed098db3cc23f0afb554cfda80d953483841' and H(gb)=='95a8bb4ebcbc277798ce640e1044dd5f4a62ccbc096cb03dda66203b95d146e8' and H(gc)=='5c3593f6c1841bc549aac89bad4dc516b5a24ca51522d3c8fd6a30168db84754'
js=raw.replace(needle,helper+gh+needle,1).replace(old,new,1)
x=js.index(b' function buttons(force=false){');y=js.index(b' listen(prev,"click"',x);orig=js[x:y];assert H(orig)=='8d3019e8ea87e52adf45d6dcccebbf744560636e20acb51638667d73cc599af6'
# The exact real command callback and complete observed-cost construction are copied byte-for-byte.
for k in (b'bindNativeButton(b,()=>run(',b'const price=observedCostStatus(cmd,snapshot.hud.bank,actualPrice)'):
 a=orig.index(k);z=orig.index(b'\n',a);line=orig[a:z].strip()
 assert (line.split(b';frag.append(b);')[0] if k.startswith(b'bindNativeButton') else line) in gb
js=js[:x]+gb+js[y:];assert js.replace(gb,orig,1).replace(helper+gh,b'',1).replace(new,old,1)==raw
css2=css+b'\n'+append+b'\n'+gc;assert css2[:len(css)]==css
assert R(js)=={'bytes':29467,'sha256':'4261fe0c9f0e63249aad169077dfd045663575f80e580103a99e90af6835657c'} and R(css2)=={'bytes':23409,'sha256':'4f66d4b9ebdaeda0bf833aad3adde238edc76f2c687d48c999d58ae35afaf5fe'}
subprocess.run(['node','--input-type=module','--check'],input=js,check=True)
Out.mkdir();(Out/'package').mkdir();delta={module:js,style:css2}
for k,v in m['files'].items():
 p=Out/'package'/k;p.parent.mkdir(parents=True,exist_ok=True)
 if k in delta:p.write_bytes(delta[k])
 else:shutil.copyfile(P/k,p)
assert {f.relative_to(Out/'package').as_posix():R(f.read_bytes())for f in (Out/'package').rglob('*')if f.is_file()}=={**m['files'],**{k:R(v)for k,v in delta.items()}}
manifest=dict(m);manifest['schema']='vc-private-exact-829-field-console-visual-native-rails-candidate/1';manifest['actual_prior_visual_source_manifest_sha256']=H(mb);manifest['actual_field_console_visual_pending']=True;manifest['actual_native_deck_rail_layout_pending']=True;manifest['actual_native_inventory_2p_sha256']='f15a9362b9f2dc176a17fad288c956311de7dc2dbcdec1db0e956e554f386300';manifest['actual_native_inventory_6p_sha256']='16105c7798c7696fcea983282ab8b7c89c4833ef3549234e1e946c9a5139e9e8';manifest['actual_physical_touch_regression_pending']=True;manifest['actual_only_visual_source_changes']=sorted(delta);manifest['files']={**m['files'],**{k:R(v)for k,v in delta.items()}};manifest['payload_bytes']=sum(x['bytes']for x in manifest['files'].values())
(Out/'manifest.json').write_bytes(C(manifest));print(json.dumps({'source_only':True,'public':False,'files':829,'changed':{k:R(v)for k,v in delta.items()},'candidate_manifest_sha256':H(C(manifest)),'native_input_source_unchanged_by_inverse':True,'actual_render_pending':True}))
