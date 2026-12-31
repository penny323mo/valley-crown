#!/usr/bin/env python3
"""Conditional R382 future source config only, against exact expected corrected R379 source."""
from pathlib import Path
import json,hashlib,difflib
D=Path(__file__).resolve().parent;W=D.parent;C=W/'vc-r379-integrated-product-prep';E=W/'vc-r366-integrated-private-source/project'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def req(x,m):
 if not x:raise ValueError('HOLD '+m)
R='2f355772c2e00a0310319c45873e3e258888ce4b72a900188e5cee340f93f4e3';S='41db792ad83e731a2da3f89041340f4b1f79eed75460cc9e93959d604378cbe2';I='d98e491c274cb36d5252573116f5f383751832594845eb97d543038d19bbdffb';SEAL='7f85a66f9969329b4c4d49a164423710e3f8e237bbde96716644a483a1b3cf45'
req(h(C/'source-receipt.json')==R and h(C/'expected-source-files.json')==S and h(C/'expected-import-files.json')==I and h(W/'vc-r379-next-import-recipe-prep/seal.json')==SEAL,'exact corrected R379 source/ledgers/seal')
r=read(C/'source-receipt.json'); led=read(C/'expected-source-files.json');lanes=[];changes={}
def lane(name,receipt,digest,rows):
 req(h(W/receipt)==digest,'exact lane receipt '+name)
 for row in rows:
  k=row['path']; base=C/'candidate'/k if k in r['changed_source'] else E/k
  cand=W/row['candidate'];req(led[k]==row['before']==h(base) and row['after']==h(cand) and row['before']!=row['after'],'exact source-only candidate baseline/after '+k)
  a=base.read_text().splitlines(keepends=True);b=cand.read_text().splitlines(keepends=True)
  prefixes=[line[:len(line)-len(line.lstrip(' \t'))] for line in b if line.strip() and line.startswith((' ','\t'))];req(not any(' ' in x and '\t' in x for x in prefixes) and not (any(' ' in x for x in prefixes) and any('\t' in x for x in prefixes)),'mixed indentation '+k)
  new=[(i,j,tuple(b[l:m])) for op,i,j,l,m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if op!='equal']
  def ov(x,y):
   i,j,_=x;k,l,_=y
   if i==j and k==l:return i==k
   if i==j:return k<=i<l
   if k==l:return i<=k<j
   return max(i,k)<min(j,l)
  cur=changes.setdefault(k,[])
  for edit in new:
   req(not any(ov(edit,prev) and edit!=prev for prev in cur),'overlapping source lane edits '+k);cur.append(edit)
 lanes.append({'lane':name,'receipt':receipt,'receipt_sha256':digest,'files':rows})
# Granary dependent on exact R368 stable: R379 now includes same R368
# architecture candidate. Don't replay it against R366/R374 held source.
building='vc-r375-building-art-prep/source-receipt.json'; d=read(W/building);lane('current owned paid native warehouse/granary exact authentic timber/masonry 2K; roof genuine diffuse 2K, 1K auxiliaries disclosed',building,'4b3ab95a7eef919b9b9a3717bb0e00da7bf073edc1514917d986923b92e4c579',[{k:x[k] for k in ['path','candidate','before','after']} for x in d['files']])
for file,digest in [('vc-r375-unit-art-indent-correction-prep/lane.json','604dfddca1017fe73d0c315a42278c5eb3833e223bf0b38b98d9efdd1f225873'),('vc-r375-gameplay-prep/integration-lane.json','b0e2dbc7d5b76fa4df37012de98bf4b91ba8eecbd94475895c6b8018b2387e28')]:
 d=read(W/file);req(d['receipt_sha256']==digest,'exact intended lane receipt');lane(d['lane'],d['receipt'],digest,[{'path':k,'candidate':v['from'],'before':v['before'],'after':v['after']} for k,v in d['files'].items()])
watch='vc-r376-watchtower-packed-remap-correction-prep/source-receipt.json';d=read(W/watch);lane('current completed native own watchtower original 2K stone/timber/slate role trios, exact packed remap correction',watch,'66290b68e7d1643786d2efcdd21f81ad5ac7288d032e828d46144063bf756d88',[{'path':k,'candidate':v['path'],'before':v['before'],'after':v['after']} for k,v in d['changed_source'].items()])
extra=D/'extra-reviewed-lanes.json'
if extra.is_file():
 for row in read(extra)['lanes']:lane(row['lane'],row['receipt'],row['receipt_sha256'],row['files'])
res={'actual_base_not_yet_imported':True,'expected_r379_source_overlay_receipt_sha256':R,'expected_r379_next_import_seal_sha256':SEAL,'expected_r379_source_files_sha256':S,'expected_r379_import_files_sha256':I,'lanes':lanes,'distinct_existing_changed_code_paths':len(changes),'all_exact_candidate_bytes_and_disjoint_edit_ranges_source_only':True,'actual_import':False,'actual_runtime':False,'actual_raster':False,'public':False}
req(not (D/'lanes-draft.json').exists(),'fresh draft only');(D/'lanes-draft.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n');print('R382 conditional source draft',h(D/'lanes-draft.json'),'lanes',len(lanes),'unique paths',len(changes))
