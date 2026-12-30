"""R162 exact private candidate from independently verified actual R160 import; no engine invocation."""
from pathlib import Path
import hashlib,json,sys,os,shutil,re,tempfile
D=Path(__file__).resolve().parent;W=D.parent;S=W/'vc-r162-all-mode-integrated-source-prep';C=W/'vc-r164-duel-shader-helper-fix-prep';J=W/'vc-r163-all-mode-archer-clarity-prep';B=W/'vc-r160-four-integrated-slate-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,z=None):
 if z:assert sha(p)==z,p
 return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def scan(p):
 x={}
 for f in p.rglob('*'):
  assert not f.is_symlink(),f
  if f.is_file():x[str(f.relative_to(p))]=sha(f)
 return x
def raw(n):
 p=Path(n)
 return p.parts[0] in {'art','ui','audio','fonts'} and p.suffix.lower() in {'.glb','.bin','.png','.jpg','.jpeg','.webp','.ogg','.wav','.ttf','.otf','.woff','.woff2'}
R=read(S/'receipt.json','3909ef0308430aac079d38f1be935f16802e5fa3bc1f164f89e69be6d712240d')
C0=read(C/'receipt.json','120ab67cea7fdfd5458712670c32a2776b8a2014edc659d045d89fb902f71581')
J0=read(J/'receipt.json','b0163324f08e068148fc4405dad68222aabbaeaa2c169906c8fb2edb7d761685')
variant=sys.argv[3];assert variant in ('r162','r163')
overlay={n:{**x,'folder':S} for n,x in R['new_overlay'].items()}
if variant=='r163':
 for n,x in J0['overlay'].items():
  previous=overlay.get(n)
  if previous:assert previous['after']==x['before']
  else:assert x['before'] is None
  overlay[n]={'before':previous['before'] if previous else None,'after':x['after'],'folder':J}
for n,x in C0['new_overlay'].items():
 assert overlay[n]['after']==x['before']
 overlay[n]={'before':overlay[n]['before'],'after':x['after'],'folder':C}

A=read(B/'actual-import-receipt.json','b39d6cb41ea86568fab4181e5464b6b4ebb512cb3ac8b396792b1b20ba40695b')
assert A['actual_import_exit']==0 and A['candidate_overlay_receipt_sha256']==R['base_R160_receipt_sha256'] and A['changed_imports']=={}
base=read(B/'actual-full-files.json',A['full_files_sha256']);bs=read(B/'actual-source-files.json',A['source_files_sha256']);imports=read(B/'actual-import-files.json',A['import_files_sha256'])
assert len(base)==3321 and len(bs)==2446 and len(imports)==788
old_pre=read(W/'vc-r160-integrated-product-slate-source-prep/expected-source-files.json','df0868b5dbbb395c3f6f17fb50e49ad0c0225a378c7a72f3c7abf5c2b49fa5d3')
expected=read(C/(variant+'-corrected-source-files.json'),C0['variants'][variant]['source_sha256'])
assert bs==old_pre|A['new_source_sidecars'] and len(expected)==(2488 if variant=='r162' else 2491)
target=bs|{n:x['after'] for n,x in overlay.items()};assert target==expected|A['new_source_sidecars'] and len(target)==(2492 if variant=='r162' else 2495)
full=base|{n:x['after'] for n,x in overlay.items()};assert len(full)==(3367 if variant=='r162' else 3370)
allowed={n+'.uid' for n,x in overlay.items() if x['before'] is None and n.endswith(('.gd','.gdshader'))}
assert len(allowed)==(40 if variant=='r162' else 43) and not allowed&set(target)
mode=sys.argv[1];O=Path(sys.argv[2]).resolve();Q=O/'project';assert O.is_relative_to(W) and O.name.startswith('vc-r164-')
assert scan(P)==base,'actual R160 frozen source/cache drift, not a silent rebase'
for n,x in overlay.items():assert bs.get(n)==x['before'] and sha(x['folder']/'overlay'/n)==x['after']
if mode=='prepare':
 assert not O.exists()
 copy_bytes=sum((P/n).stat().st_size for n in base if not raw(n) and n not in overlay)+sum((x['folder']/'overlay'/n).stat().st_size for n,x in overlay.items())
 assert shutil.disk_usage(W).free>copy_bytes+64*1024*1024,'insufficient independent copy space'
 O.mkdir();Q.mkdir();links=[]
 for n,z in base.items():
  if n in overlay:continue
  src=P/n;dst=Q/n;dst.parent.mkdir(parents=True,exist_ok=True)
  if raw(n):os.link(src,dst);links.append(n)
  else:shutil.copy2(src,dst);assert not os.path.samefile(src,dst)
 for n,x in overlay.items():
  src=x['folder']/'overlay'/n;dst=Q/n;dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists()
  shutil.copy2(src,dst)
 assert scan(Q)==full and scan(P)==base
 for n in ['cache','config','data','home','tmp']:(O/n).mkdir()
 for n,j in [('pre-import-full-files.json',full),('pre-import-source-files.json',target),('pre-import-import-files.json',imports)]:save(O/n,j)
 shutil.copy2(D/'proof_r162_inline_native_routes.gd',O/'proof_r162_inline_native_routes.gd')
 save(O/'materialization.json',{'schema':'vc-r164-corrected-actual-R160-import-based-materialization/1','source_recipe_sha256':sha(C/'receipt.json'),'corrected_variant':variant,'corrected_pre_import_base_source_sha256':C0['variants'][variant]['source_sha256'],'actual_R160_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'pre_import_source_sha256':sha(O/'pre-import-source-files.json'),'pre_import_full_sha256':sha(O/'pre-import-full-files.json'),'import_sha256':A['import_files_sha256'],'allowed_new_paired_uid_sidecars':sorted(allowed),'original_immutable_raw_links':links,'all_imports_independently_copied':True,'independent_copy_bytes':copy_bytes,'actual_new_import':False,'actual_runtime':False,'public':False})
 print('R164 independent candidate ready',len(target),len(full),copy_bytes)
elif mode=='post-import':
 m=read(O/'materialization.json');assert m['source_recipe_sha256']==sha(C/'receipt.json') and m['corrected_variant']==variant and m['actual_R160_import_receipt_sha256']==sha(B/'actual-import-receipt.json')
 assert read(O/'pre-import-full-files.json',m['pre_import_full_sha256'])==full and read(O/'pre-import-source-files.json',m['pre_import_source_sha256'])==target
 log=O/'actual-import.log';exitp=O/'actual-import.exit';txt=log.read_text()
 assert exitp.read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in txt and not re.search(r'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):',txt),'actual import HOLD'
 f=scan(Q);ss={n:z for n,z in f.items() if not n.startswith('.godot/')};ii={n:z for n,z in f.items() if n.startswith('.godot/imported/')}
 assert all(ss.get(n)==z for n,z in target.items()) and ii==imports
 side={n:z for n,z in ss.items() if n not in target};assert set(side)==allowed,(sorted(set(side)-allowed),sorted(allowed-set(side)))
 uid_values=[]
 for n in side:
  assert ss.get(n[:-4])==target[n[:-4]] and re.fullmatch(r'uid://[a-z0-9]+\s*',(Q/n).read_text()),n
  uid_values.append((Q/n).read_text().strip())
 assert len(set(uid_values))==len(uid_values)
 known={ (Q/n).read_text().strip() for n in target if n.endswith('.uid') and (Q/n).is_file() }
 assert not known&set(uid_values),'duplicate newly generated source uid'
 for n in base:
  if n not in f:continue
  if raw(n):assert os.path.samefile(P/n,Q/n) and f[n]==base[n]
  else:assert not os.path.samefile(P/n,Q/n)
 assert scan(P)==base
 for n,j in [('actual-full-files.json',f),('actual-source-files.json',ss),('actual-import-files.json',ii)]:save(O/n,j)
 save(O/'actual-import-receipt.json',{'schema':'vc-r164-corrected-unified-native-actual-import/1','source_recipe_sha256':sha(C/'receipt.json'),'corrected_variant':variant,'corrected_pre_import_base_source_sha256':C0['variants'][variant]['source_sha256'],'materialization_sha256':sha(O/'materialization.json'),'actual_R160_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'source_count':len(ss),'import_count':len(ii),'full_count':len(f),'source_sha256':sha(O/'actual-source-files.json'),'import_sha256':sha(O/'actual-import-files.json'),'full_sha256':sha(O/'actual-full-files.json'),'actual_import_exit':0,'actual_import_log_sha256':sha(log),'paired_new_sidecars':side,'original_imports_unchanged':True,'shared_mutable_inode_count':0,'actual_runtime':False,'public':False})
 print('R164 actual imported source frozen',len(ss),len(ii),sha(O/'actual-import-receipt.json'))
else:raise AssertionError(mode)
