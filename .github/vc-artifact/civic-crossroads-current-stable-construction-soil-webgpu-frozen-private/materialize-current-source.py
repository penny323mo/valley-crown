from pathlib import Path
import sys,json,hashlib,zipfile
D=Path(__file__).resolve().parent;zpath,out=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest();c=json.loads((D/'source-config.json').read_bytes());assert zpath.stat().st_size==c['actual_native_source_outer_bytes'] and h(zpath.read_bytes())==c['actual_native_source_outer_sha256'];z=zipfile.ZipFile(zpath);assert z.testzip() is None;out.mkdir(exist_ok=False)
for n,p in c['sourceFiles'].items():
 k='results/actual-4/'+n;assert z.namelist().count(k)==1;b=z.read(k);assert len(b)==p['bytes'] and h(b)==p['sha256'];(out/n).write_bytes(b)
r=json.loads(z.read('results/actual-4/receipt.json'));strict=json.loads(z.read('results/actual-4/actual-strict-cleanup-log.json'));assert r['checks']==135 and not r['failures'] and strict['engine_exit']==0 and strict['strict_no_cleanup_or_script_errors'];assert r['actual_enemy_stable_scout']['status']=='ACTUAL_CURRENT_OPPOSITE_TEAM_SOURCE';assert h((D/'ACTUAL-STABLE-SOURCE-MATRIX-PASS.json').read_bytes())==c['actual_source_matrix_audit_sha256'];print('exact actual guarded native source closure',len(c['sourceFiles']))
