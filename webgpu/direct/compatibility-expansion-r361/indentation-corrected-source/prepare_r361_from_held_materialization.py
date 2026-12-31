from pathlib import Path
import os,re,shutil,json,hashlib,sys,difflib,subprocess,tempfile,collections
W=Path.cwd();old=W/'vc-r359-integrated-product-prep';hold=W/'vc-r359-integrated-private-source';D=W/'vc-r361-indent-correction-prep';S=W/'vc-r361-integrated-private-source';E=W/'vc-r361-split-private-six-web-prep'
sys.path.insert(0,str(old));from materialize import scan,sha,dump,split
assert not any(p.exists() for p in (D,S,E))
assert sha(hold/'actual-preimport-check-receipt.json')=='513861bf3385ceddabe0dc8e679837281e9097a4c54f2cae40322f346ae2d140'
assert sha(old/'source-receipt.json')=='03e85d2b978819e50d6ea46e7d5c69b798c57c6cd2e12d6428107de428495d3d'
rec=json.loads((old/'source-receipt.json').read_text());B=Path(rec['base']);P=hold/'project';before=scan(P);assert before==json.loads((hold/'pre-import-full-files.json').read_text())
k='frontier_r351_six_keep_materials.gd';a=(P/k).read_bytes();assert sha(P/k)==rec['changed_source'][k]['after']; b=re.sub(rb'(?m)^ +',lambda m:b'\t'*len(m.group(0)),a)
assert a!=b and a.splitlines()!=b.splitlines() and [x.lstrip(b' \t') for x in a.splitlines()]==[x.lstrip(b' \t') for x in b.splitlines()]
audit={}
for f in rec['changed_source']:
 if not f.endswith('.gd'):continue
 def counts(raw):return dict(collections.Counter('space' if l.startswith(b' ') else 'tab' if l.startswith(b'\t') else 'none' for l in raw.splitlines() if l.strip()))
 prev=(B/f).read_bytes();raw=(P/f).read_bytes()
 audit[f]={'base':counts(prev),'r359':counts(raw),'r361':counts(b if f==k else raw)}
 assert not ('space' in audit[f]['r361'] and 'tab' in audit[f]['r361'])
D.mkdir();S.mkdir();E.mkdir()
(D/k).write_bytes(b);(D/'held-r359-original.gd.txt').write_bytes(a)
def patch(oldraw,newraw,path):
 path.write_bytes(b''.join(difflib.diff_bytes(difflib.unified_diff,oldraw.splitlines(keepends=True),newraw.splitlines(keepends=True),fromfile=('a/'+k).encode(),tofile=('b/'+k).encode())))
 with tempfile.TemporaryDirectory() as t:
  p=Path(t)/k;p.write_bytes(oldraw)
  for rev,target in [(False,newraw),(True,oldraw)]:
   r=subprocess.run(['patch','--batch','--fuzz=0','-p1','-R' if rev else '--forward','-i',str(path)],cwd=t,capture_output=True);assert r.returncode==0 and p.read_bytes()==target and b'offset' not in r.stdout and b'fuzz' not in r.stdout
patch(a,b,D/'indentation.patch');patch((B/k).read_bytes(),b,D/'r358-to-corrected-combined.patch')
fix={'schema':'vc-r361-actual-r359-indentation-correction/1','actual_parent_hold_receipt_sha256':sha(hold/'actual-preimport-check-receipt.json'),'actual_parent_materialization_sha256':sha(hold/'source-receipt.json'),'parent_overlay_sha256':sha(old/'source-receipt.json'),'exact_before':hashlib.sha256(a).hexdigest(),'exact_after':sha(D/k),'scope':'65 formerly space-indented nonempty lines of new R360 helper converted one space per existing nesting level to one tab; no tokens, nonindent characters, semantics, resource pins or gate relaxation','nonindent_bytes_exact':True,'changed_line_count':sum(x!=y for x,y in zip(a.splitlines(),b.splitlines())),'actual_all_changed_source_indentation_audit':audit,'exact_forward_inverse':True,'indentation_patch_sha256':sha(D/'indentation.patch'),'combined_patch_sha256':sha(D/'r358-to-corrected-combined.patch'),'actual_import':False,'actual_export':False}
dump(D/'correction-receipt.json',fix)
# Reuse exact already independent project via atomic relocation. HOLD's original source/ledgers/logs remain, corrected path reconstructible.
with (hold/'project-relocation-receipt.json').open('x') as f:json.dump({'moved_original_project_to':str(S/'project'),'archive_exact_failed_path':str(D/'held-r359-original.gd.txt'),'actual_failed_ledger_sha256':sha(hold/'pre-import-full-files.json'),'restore_original_by_relocating_project_and_replacing_only_corrected_path_before_future_import':True},f,indent=2)
os.rename(P,S/'project');P=S/'project';(P/k).write_bytes(b)
after=scan(P);assert set(after)==set(before) and {n for n in before if before[n]!=after[n]}=={k}
# Move only already existing independent project; all expected immutable links remain, no shared new mutable.
for n in ('immutable-link-receipt.json','pre-import-uid-cache.bin','pre-import-uid-path-map-files.json'): shutil.copy2(hold/n,S/n)
for n,m in [('full',after),('source',split(after)[0]),('import',split(after)[1])]:
 dump(S/f'pre-import-{n}-files.json',m);shutil.copy2(S/f'pre-import-{n}-files.json',D/('expected-pre-import-full-files.json' if n=='full' else f'expected-{n}-files.json'))
for field,fn in [('expected_pre_import_full_files_sha256','expected-pre-import-full-files.json'),('expected_source_files_sha256','expected-source-files.json'),('expected_import_files_sha256','expected-import-files.json')]:rec[field]=sha(D/fn)
rec['changed_source'][k].update(after=sha(D/k),bytes=len(b),from_=str((D/k).relative_to(W)),patch=str((D/'r358-to-corrected-combined.patch').relative_to(W)),patch_sha256=sha(D/'r358-to-corrected-combined.patch'))
rec['changed_source'][k]['from']=rec['changed_source'][k].pop('from_')
rec['source_component_receipt_pins'][str((D/'correction-receipt.json').relative_to(W))]=sha(D/'correction-receipt.json')
rec['r361_actual_r359_parser_hold_sha256']=sha(hold/'actual-preimport-check-receipt.json');rec['r361_correction_receipt_sha256']=sha(D/'correction-receipt.json')
# Update exact source pin in any intended source inventory, but never prior receipts.
oldh=fix['exact_before'];newh=fix['exact_after']
for top in ('shader_export_exact_source_pins',):
 if rec[top].get(k)==oldh:rec[top][k]=newh
shutil.copy2(old/'materialize.py',D/'materialize.py');dump(D/'source-receipt.json',rec);R=sha(D/'source-receipt.json')
sr=json.loads((hold/'source-receipt.json').read_text());sr.update(candidate_overlay_receipt_sha256=R,source_files_sha256=rec['expected_source_files_sha256'],full_files_sha256=rec['expected_pre_import_full_files_sha256']);dump(S/'source-receipt.json',sr)
runner=(old/'run_exact_parser_import.py').read_text().replace('vc-r359-integrated-private-source','vc-r361-integrated-private-source').replace('03e85d2b978819e50d6ea46e7d5c69b798c57c6cd2e12d6428107de428495d3d',R)
(D/'run_exact_parser_import.py').write_text(runner.replace("'vc-r361-integrated-private-source/1'","'vc-r359-integrated-private-source/1'"))
for p in (W/'vc-r359-split-private-six-web-prep').iterdir():
 if p.is_file():
  if p.name in ('freeze_after_actual_import.py','recipe.py'):
   t=p.read_text().replace('vc-r359-integrated-private-source','vc-r361-integrated-private-source').replace('vc-r359-integrated-product-prep','vc-r361-indent-correction-prep').replace('03e85d2b978819e50d6ea46e7d5c69b798c57c6cd2e12d6428107de428495d3d',R)
   # Keep schemas compatible with adoption; use revision 361 output/paths and current HTML id as needed.
   t=t.replace("out.name.startswith('vc-r359-')","out.name.startswith('vc-r361-')")
   # existing boot template expects r359 config id and stem, no change until adoption.
   (E/p.name).write_text(t.replace("'vc-r361-integrated-private-source/1'","'vc-r359-integrated-private-source/1'"))
  else: shutil.copy2(p,E/p.name)
print('R361 correction',sha(D/'correction-receipt.json'),'overlay',R,'source',sha(S/'source-receipt.json'),'fixed keep SHA',newh,'lines',fix['changed_line_count'])
