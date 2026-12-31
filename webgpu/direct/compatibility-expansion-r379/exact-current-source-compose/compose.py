#!/usr/bin/env python3
"""Source-only exact composition of separately audited existing-code candidates atop actual R366.
No engine, import, Git ref, or release. Explicit input configurations only."""
from pathlib import Path
from collections import defaultdict
import hashlib,json,difflib,sys,subprocess,tempfile
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r366-integrated-private-source';P=B/'project';O=D/'candidate'
def req(x,msg): 
 if not x: raise RuntimeError('HOLD '+msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):return sha(p.read_bytes())
def read(p):return json.loads(p.read_text())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def lines(b):return b.decode('utf8').splitlines(keepends=True)
def edit(a,b):
 return [(i,j,tuple(b[k:l])) for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if op!='equal']
def overlaps(a,b):
 i,j,_=a;k,l,_=b
 if i==j and k==l:return i==k
 if i==j:return k<=i<l
 if k==l:return i<=k<j
 return max(i,k)<min(j,l)
def replay(base,candidate,patch,name):
 with tempfile.TemporaryDirectory(dir=D) as td:
  p=Path(td)/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(base)
  for reverse,desired in [(False,candidate),(True,base)]:
   q=subprocess.run(['patch','--batch','--fuzz=0','-p1','-R' if reverse else '--forward','-i',str(patch)],cwd=td,capture_output=True,text=True)
   req(q.returncode==0 and 'offset' not in q.stdout and 'fuzz' not in q.stdout and p.read_bytes()==desired,name+' exact reversible patch '+q.stdout+q.stderr)
def main():
 req(not O.exists(),'fresh output only');cfg=read(D/'lanes.json')
 ar=B/'actual-import-receipt.json';sr=B/'source-receipt.json'
 req(fsha(ar)==cfg['base_actual_import_sha256'] and fsha(sr)==cfg['base_source_receipt_sha256'],'actual import/source pins')
 r=read(ar);req(r['actual_import_exit']==0 and r['actual_uid_binary_exact'] and r['actual_uid_records']==1201 and r['actual_uid_path_to_id_map_exact'] and not r['changed_imports'] and not r['new_source_sidecars'] and r['no_import_rerun'],'actual official import/UID')
 led=B/'actual-source-files.json';full=B/'actual-full-files.json';imp=B/'actual-import-files.json'
 req(fsha(led)==r['source_files_sha256'] and fsha(full)==r['full_files_sha256'] and fsha(imp)==r['import_files_sha256'],'actual exact ledgers')
 base=read(led);fl=read(full);im=read(imp)
 req(base=={k:v for k,v in fl.items() if not k.startswith('.godot/')} and im=={k:v for k,v in fl.items() if k.startswith('.godot/imported/')},'ledger partitions')
 req(all(fsha(P/k)==h for k,h in fl.items()),'actual source/import/full bytes')
 groups=defaultdict(list);lanes=[]
 for ln in cfg['lanes']:
  receipt=W/ln['receipt'];req(receipt.is_file() and fsha(receipt)==ln['receipt_sha256'],'lane exact source receipt '+ln['lane'])
  for row in ln['files']:
   k=row['path'];cand=W/row['candidate']
   req(Path(k).suffix in ('.gd','.gdshader') and k in base and base[k]==row['before']==fsha(P/k),'existing matching code path '+k)
   req(cand.is_file() and fsha(cand)==row['after'] and row['before']!=row['after'],'exact changed source '+k)
   groups[k].append((ln['lane'],cand,row))
  lanes.append({'lane':ln['lane'],'receipt':ln['receipt'],'sha256':ln['receipt_sha256']})
 req(groups,'at least one reviewed change');O.mkdir()
 changes={}
 for k,rs in sorted(groups.items()):
  b=(P/k).read_bytes();al=lines(b); edits=[]
  for lane,cand,row in rs:
   for ed in edit(al,lines(cand.read_bytes())):
    if ed in [e for e,_ in edits]:continue
    req(not any(overlaps(ed,e) for e,_ in edits),'overlapping independent edits '+k+' '+lane)
    edits.append((ed,lane))
  res=list(al)
  for (i,j,replacement),lane in sorted(edits,key=lambda a:(a[0][0],a[0][1]),reverse=True):res[i:j]=replacement
  after=''.join(res).encode('utf8')
  req(len(rs)!=1 or after==rs[0][1].read_bytes(),'single lane exact bytes '+k)
  candidate=O/k;candidate.parent.mkdir(parents=True,exist_ok=True);candidate.write_bytes(after)
  patch=O/(k+'.patch');patch.write_text(''.join(difflib.unified_diff(al,lines(after),fromfile='a/'+k,tofile='b/'+k)))
  replay(b,after,patch,k)
  changes[k]={'before':base[k],'after':sha(after),'bytes':len(after),'from':str(candidate.relative_to(W)),'patch':str(patch.relative_to(W)),'patch_sha256':fsha(patch),'exact_forward_inverse':True,'lanes':[x[0] for x in rs]}
 src=base|{k:x['after'] for k,x in changes.items()};destfull=fl|{k:x['after'] for k,x in changes.items()}
 for name,v in [('expected-source-files',src),('expected-pre-import-full-files',destfull),('expected-import-files',im)]:dump(D/(name+'.json'),v)
 rec={'schema':'vc-r379-reviewed-source-only-compose/1','base_actual_import_receipt_sha256':fsha(ar),'base_source_receipt_sha256':fsha(sr),'base_source_files_sha256':fsha(led),'base_full_files_sha256':fsha(full),'base_import_files_sha256':fsha(imp),'base_source_count':len(base),'expected_source_count':len(src),'expected_full_count':len(destfull),'expected_import_count':len(im),'expected_source_files_sha256':fsha(D/'expected-source-files.json'),'expected_pre_import_full_files_sha256':fsha(D/'expected-pre-import-full-files.json'),'expected_import_files_sha256':fsha(D/'expected-import-files.json'),'changed_source':changes,'lanes':lanes,'config_sha256':fsha(D/'lanes.json'),'compose_sha256':fsha(D/'compose.py'),'source_only':True,'actual_import':False,'actual_export':False,'actual_runtime':False,'actual_raster':False,'public':False,'new_source_paths':[],'new_uid_paths':[],'new_imports':[],'new_raw_paths':[],'all_lanes_existing_exact_base':True,'exact_reverse_patch_per_path':True}
 dump(D/'source-receipt.json',rec);print('R379 source-only composed',len(changes),fsha(D/'source-receipt.json'))
if __name__=='__main__':main()
