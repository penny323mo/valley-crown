#!/usr/bin/env python3
"""Verify frozen source and produce exact pre-import ledgers, no project copy by default."""
from pathlib import Path
import argparse, hashlib, json, shutil
B=Path('/workspace/scratch/539b1a9434de/vc-r96-four-visual-product-source')
F=Path('/tmp/vc-r97-prep/four-mature-woodland-integration')
H=Path('/workspace/scratch/539b1a9434de/vc-r97-native-hud-art')
OUT=Path(__file__).resolve().parent
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def assert_sha(p,expected):
    assert sha(p)==expected,(str(p),sha(p),expected)
def dump(v):return (json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def ledger(root):
    return {p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}
def exact(root,expected):
    got=ledger(root)
    assert got==expected,{'missing':sorted(expected.keys()-got.keys()),'extra':sorted(got.keys()-expected.keys()),'changed':sorted(k for k in got.keys()&expected.keys() if got[k]!=expected[k])}
def main():
    arg=argparse.ArgumentParser();arg.add_argument('--materialize',type=Path,help='Independent destination, must not exist. No imports/runtime. Omit for manifest only.');a=arg.parse_args()
    assert_sha(B/'source-receipt.json','cef5c3807839a4e8a39121a8e34f5a3f67d604bde2dd9b44248b2442c6b620e9')
    assert_sha(F/'source-receipt.json','3a0972a88f93958daafae3b9800145262e0e0bbf302015a0fdc39ecbd27a349a')
    assert_sha(F/'SHA256SUMS','05c5fb5dd770765681e84d34e15ac8bf95ca9d71714341ed68c03f3b2a7d2a06')
    assert_sha(H/'receipt.json','c67a5b6cadf47c41936ca2cfb90623ee6156d31a2ca60a551c4641d95c3b6f9e')
    r=json.loads((B/'source-receipt.json').read_text());fr=json.loads((F/'source-receipt.json').read_text());hr=json.loads((H/'receipt.json').read_text())
    base={}
    for k in ['full','source','import']:
        path=B/(k+'-files.json');assert_sha(path,r[k][1]);base[k]=json.loads(path.read_text());assert len(base[k])==r[k][0]
    exact(B/'project',base['full'])
    assert base['source']=={k:v for k,v in base['full'].items() if not k.startswith('.godot/')}
    assert base['import']=={k:v for k,v in base['full'].items() if k.startswith('.godot/imported/')}
    fl={line[66:].removeprefix('./'):line[:64] for line in (F/'SHA256SUMS').read_text().splitlines()}
    for k,v in fl.items():assert_sha(F/k,v)
    changes={}
    def add(name,path,before,after):
        assert name not in changes,('overlap',name)
        assert base['full'].get(name)==before,('wrong base',name)
        assert_sha(path,after)
        changes[name]={'before':before,'after':after,'source':str(path),'bytes':path.stat().st_size}
    for f,pin in fr['output'].items():add(f,F/f,fr['base'][f],pin)
    for f,pin in fl.items():
        if f.startswith('art/native-r96-forest/'):add(f,F/f,None,pin)
    for row in hr['files']:add(row['path'],H/'overlay'/row['path'],row['before'],row['after'])
    assert len(changes)==17,len(changes)
    forest=(F/'frontier_r82_native_environment.gd').read_text()
    assert 'const NATIVE_AUTHORED_FOREST_ADMITTED=false' in forest and 'const NATIVE_AUTHORED_FOREST_PILOT_ENABLED=true' in forest
    assert 'ground_material_profile":"vc-r95-original-photo-relief-2k/1' in forest and 'normal_source_pixels":[2048,2048]' in forest
    assert hr['native_signals_or_model_changes']==False and hr['base_receipt']==sha(B/'source-receipt.json')
    assert fr['public_quality_admitted']==False
    candidate={**base['full'],**{k:v['after'] for k,v in changes.items()}}
    pred={'full': candidate,'source':{k:v for k,v in candidate.items() if not k.startswith('.godot/')},'import':{k:v for k,v in candidate.items() if k.startswith('.godot/imported/')}}
    assert pred['import']==base['import']
    result={}
    for k,v in pred.items():
        p=OUT/('predicted-pre-import-'+k+'-files.json')
        if p.exists():assert p.read_bytes()==dump(v)
        else:p.write_bytes(dump(v))
        result[k]=[len(v),sha(p)]
    receipt={'schema':'vc-r97-four-mature-forest-native-hud-combined-source/1','base_receipt_sha256':sha(B/'source-receipt.json'),'forest_receipt_sha256':sha(F/'source-receipt.json'),'forest_ledger_sha256':sha(F/'SHA256SUMS'),'hud_receipt_sha256':sha(H/'receipt.json'),'base':{k:r[k] for k in pred},'predicted_pre_import':result,'exact_changes':changes,'actual_base_files_verified':True,'no_overlap':True,'actual_import':False,'actual_runtime':False,'actual_browser':False,'actual_export':False,'private':True,'public':False,'forest_quality_admitted':False,'import_ledger_scope':'before first import; new GLB import closure must be measured separately; not a runtime or export admission'}
    p=OUT/'source-receipt.json'
    if p.exists():assert p.read_bytes()==dump(receipt)
    else:p.write_bytes(dump(receipt))
    if a.materialize:
        out=a.materialize.resolve();assert not out.exists() and out!=B and B not in out.parents and F not in out.parents and H not in out.parents
        out.mkdir(parents=True);dest=out/'project'
        # Independent copy: engine may rewrite imported/cache and source files; no hardlinks.
        shutil.copytree(B/'project',dest)
        for k,v in changes.items():
            target=dest/k;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(v['source'],target)
        exact(dest,pred['full'])
        shutil.copy2(p,out/'source-receipt.json')
        for k in pred:shutil.copy2(OUT/('predicted-pre-import-'+k+'-files.json'),out/('pre-import-'+k+'-files.json'))
    print(json.dumps({'source_receipt':sha(p),'predicted':result,'changes':len(changes),'actual_materialized':bool(a.materialize)},indent=2))
if __name__=='__main__':main()
