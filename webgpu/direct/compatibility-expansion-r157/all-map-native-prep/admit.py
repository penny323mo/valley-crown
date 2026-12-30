from pathlib import Path
import hashlib,json,sys,re
S=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).resolve().parent;O=Path(sys.argv[1]);role=sys.argv[2];assert role in ['art','ai']
P=O/'project';B=S/'vc-r144-six-hd-paid-growth-native-actual/project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def status(p):return int(p.read_text()) if p.exists() else None
R=json.loads((D/'source-receipt.json').read_text());mat=json.loads((O/'materialization.json').read_text());assert mat['source_recipe_sha256']==sha(D/'source-receipt.json')
base=json.loads((D/'base-full-files.json').read_text());expected=json.loads((D/'expected-source-files.json').read_text());imports=json.loads((D/'expected-import-files.json').read_text())
assert sha(D/'expected-source-files.json')==R['expected_source_sha256'] and sha(D/'expected-import-files.json')==R['expected_import_sha256'] and sha(D/'base-full-files.json')==R['base_full_sha256']
def changed(p,rows):return [n for n,h in rows.items() if not (p/n).is_file() or sha(p/n)!=h]
base_diff=changed(B,base);source_diff=changed(P,expected);import_diff=changed(P,imports)
unexpected=sorted({str(p.relative_to(P)) for p in P.rglob('*') if p.is_file() and not str(p.relative_to(P)).startswith('.godot/')}-set(expected))
ck=O/f'{role}-check.log';log=O/f'{role}-native.log';text=log.read_text() if log.is_file() else ''
prefix='R146_ACTUAL ' if role=='art' else 'R152_ACTUAL '
rows=[json.loads(l.split(prefix,1)[1]) for l in text.splitlines() if l.startswith(prefix)];actual=rows[0] if len(rows)==1 else None
check_exit=status(O/f'{role}-check.exit');native_exit=status(O/f'{role}-native.exit')
errors=bool(re.search(r'SCRIPT ERROR|Parse Error|Shader compilation failed|Invalid call\. Nonexistent',text+(ck.read_text() if ck.is_file() else ''),re.I))
good=check_exit==0 and native_exit==0 and not errors and actual is not None and actual.get('pass') is True and not base_diff and not source_diff and not import_diff and not unexpected
r={'schema':f'vc-r157-actual-{role}-native-receipt/1','verdict':'PASS' if good else 'HOLD','role':role,'source_sha256':R['expected_source_sha256'],'import_sha256':R['expected_import_sha256'],'materialization_sha256':sha(O/'materialization.json'),'actual_native_runs':int(native_exit is not None),'check_exit':check_exit,'native_exit':native_exit,'native_log_sha256':sha(log) if log.is_file() else None,'check_log_sha256':sha(ck) if ck.is_file() else None,'actual':actual,'source_errors':errors,'base_changed':base_diff,'source_changed':source_diff,'imports_changed':import_diff,'unexpected_source':unexpected,'actual_browser':False,'actual_raster':False,'public':False,'web_admitted':[4],'combined_ai_art_pass_claim':False}
p=O/f'actual-{role}-native-receipt.json';assert not p.exists();p.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(r['verdict'],role,'SHA',sha(p));sys.exit(0 if good else 1)
