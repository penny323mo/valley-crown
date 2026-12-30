#!/usr/bin/env python3
"""Exact R99 source-only composition, without project copy unless explicitly requested."""
from pathlib import Path
import argparse, hashlib, json, shutil
B=Path('/workspace/scratch/539b1a9434de/vc-r96-four-visual-product-source')
C=Path('/tmp/vc-r97-prep/four-forest-hud-combined')
L=Path('/workspace/scratch/539b1a9434de/vc-r98-native-composed-landscape-prep')
T=Path('/tmp/vc-r98-prep/four-first-touch-strict-actor')
P=Path('/tmp/vc-r97-prep/native-portrait-readback')
OUT=Path(__file__).resolve().parent
E='frontier_r82_native_environment.gd'
V='frontier_r51_spacing_view.gd'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def assert_sha(p,x):assert sha(p)==x,(str(p),sha(p),x)
def dump(v):return (json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def stable_file(p,b):
    if p.exists():assert p.read_bytes()==b,('existing differs',str(p))
    else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def ledger(root):return {p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}
def exact(root,x):
    got=ledger(root)
    assert got==x,{'missing':sorted(x.keys()-got.keys()),'extra':sorted(got.keys()-x.keys()),'changed':sorted(k for k in x.keys()&got.keys() if x[k]!=got[k])}
def replace(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b,1)
def line(s,prefix):
    rows=[r for r in s.splitlines() if r.startswith(prefix)]
    assert len(rows)==1,prefix
    return rows[0]
def portrait(s,helper):
    hook='\t\tresult["native_hud"]=r70_native_hud_receipt()\n'
    s=replace(s,'func _publish_web_readback():\n',helper+'\nfunc _publish_web_readback():\n')
    return replace(s,hook,hook+'\t\tresult["native_current_portrait_art"]=r97_visible_native_portrait_receipt()\n')
def main():
    a=argparse.ArgumentParser();a.add_argument('--materialize',type=Path,help='New independent directory only. No import/runtime.');args=a.parse_args()
    pins={B/'source-receipt.json':'cef5c3807839a4e8a39121a8e34f5a3f67d604bde2dd9b44248b2442c6b620e9',C/'source-receipt.json':'24328e5c7e2640a01ba8c059abc456a6eccfea1abaa105772b32f8ac9a4c927a',C/'SHA256SUMS':'85e6a208c256e0ed82526bbc2d361bc6a2067d7f5152976281f68aff4b6b0307',L/'source-receipt.json':'d26853060054c4c854fc4bd3fc9602838d12dfb0e17693ba68055d1ac185c133',T/'source-receipt.json':'ecafd9eb4315063ca3a4ebd1cb206b5c7fe072f34f89579c276958129d895950',T/'SHA256SUMS':'9963796531a0a238f1d7b1be5b365a0dac9c649ce0529f0010b29bf14cded7ae',P/'source-receipt.json':'2dce0d1eec61713d6928c2e953b487647a56795ed9f38557fd6d21633b1d86e9'}
    for p,h in pins.items():assert_sha(p,h)
    b,c,l,t,p=[json.loads((x/'source-receipt.json').read_text()) for x in (B,C,L,T,P)]
    base={}
    for k in ['full','source','import']:
        f=B/(k+'-files.json');assert_sha(f,b[k][1]);base[k]=json.loads(f.read_text());assert len(base[k])==b[k][0]
        f=C/('predicted-pre-import-'+k+'-files.json');assert_sha(f,c['predicted_pre_import'][k][1])
    exact(B/'project',base['full'])
    # R97 exact initial combined change ledger.
    changes={}
    def install(k,path,expected_before,expected_after,lane):
        assert changes.get(k,{'after':base['full'].get(k)})['after']==expected_before,(k,'unexpected overlap')
        assert_sha(path,expected_after)
        changes[k]={'before':base['full'].get(k),'after':expected_after,'source':str(path),'bytes':path.stat().st_size,'lane':lane}
    for k,v in c['exact_changes'].items():install(k,Path(v['source']),v['before'],v['after'],'R97 private mature woodland/HUD')
    assert len(changes)==17
    assert {**base['full'],**{k:v['after'] for k,v in changes.items()}}==json.loads((C/'predicted-pre-import-full-files.json').read_text())
    # Verify every landscape input and output, including retained existing 2K original photos.
    for k,v in l['input_pins'].items():assert base['full'][k]==v;assert_sha(B/'project'/k,v)
    for k,v in l['output_pins'].items():assert_sha(L/k,v)
    for k,v in l['source_photo_pins'].items():assert_sha(B/'project'/k,v)
    for k,v in l['output_pins'].items():
        if k!=E:install(k,L/k,l['input_pins'][k],v,'R98 coherent landscape')
    forestpath=Path(changes[E]['source'])
    forest=forestpath.read_text();orig=(B/'project'/E).read_text();land=(L/E).read_text()
    # Precisely the three unique R98 ground-only edits. Prove inverse gives original R96.
    old_pin=line(orig,'const GROUND_SHAS=');new_pin=line(land,'const GROUND_SHAS=')
    old_bind='m.set_shader_parameter("r82_native_detail",true);material=m;model_id=v.sim.get_instance_id()'
    new_bind='m.set_shader_parameter("r82_native_detail",true);m.set_shader_parameter("r98_natural_landscape",true);material=m;model_id=v.sim.get_instance_id()'
    profile='"ground_composition_profile":"vc-r98-coherent-native-landscape/1" if current_ground and material.get_shader_parameter("r98_natural_landscape")==true else "",'
    assert replace(replace(replace(land,new_pin,old_pin),new_bind,old_bind),profile,'')==orig
    merged=replace(replace(replace(forest,old_pin,new_pin),old_bind,new_bind),'"normal_source_pixels":[2048,2048]',profile+'"normal_source_pixels":[2048,2048]')
    assert replace(replace(replace(merged,new_pin,old_pin),new_bind,old_bind),profile,'')==forest
    ep=OUT/'merged'/E;stable_file(ep,merged.encode())
    install(E,ep,changes[E]['after'],sha(ep),'R97 private mature forest + exact R98 ground-only')
    assert 'const NATIVE_AUTHORED_FOREST_ADMITTED=false' in merged and 'const NATIVE_AUTHORED_FOREST_PILOT_ENABLED=true' in merged
    assert 'vc-r95-original-photo-relief-2k/1' in merged and 'normal_source_pixels":[2048,2048]' in merged
    # R98 strict touch exact files. Team base is already the R97 HUD overlay.
    for k,v in t['changes'].items():
        assert_sha(Path(v['base']),v['before']);assert_sha(T/k,v['after'])
        if k!=V:install(k,T/k,v['before'],v['after'],'R97 HUD + R98 strict initial physical touch')
    assert_sha(P/V,p['view_sha256']);assert_sha(P/'readback.gd.txt',p['helper_text_sha256'])
    helper=(P/'readback.gd.txt').read_text()
    orig_view=(B/'project'/V).read_text();assert p['base_view_sha256']==base['full'][V]
    assert portrait(orig_view,helper)==(P/V).read_text()
    touch=(T/V).read_text()
    view=portrait(touch,helper)
    assert replace(replace(view,helper+'\n',''),'\t\tresult["native_current_portrait_art"]=r97_visible_native_portrait_receipt()\n','')==touch
    vp=OUT/'merged'/V;stable_file(vp,view.encode());install(V,vp,base['full'][V],sha(vp),'R98 strict touch + independent R97 passive portrait readback')
    assert len(changes)==23,len(changes)
    assert sum(r['before'] is None for r in changes.values())==12
    candidate={**base['full'],**{k:v['after'] for k,v in changes.items()}}
    prediction={'full':candidate,'source':{k:v for k,v in candidate.items() if not k.startswith('.godot/')},'import':{k:v for k,v in candidate.items() if k.startswith('.godot/imported/')}}
    assert prediction['import']==base['import']
    predicted={}
    for k,v in prediction.items():
        f=OUT/('predicted-pre-import-'+k+'-files.json');stable_file(f,dump(v));predicted[k]=[len(v),sha(f)]
    receipt={'schema':'vc-r99-four-private-integrated-landscape-forest-hud-touch-source/1','input_receipts_and_ledgers':{str(k):v for k,v in pins.items()},'base':{k:b[k] for k in base},'predicted_pre_import':predicted,'exact_changes':changes,'actual_base_bytes_verified':True,'two_intended_overlaps_merged_by_exact_inverse_assertions':[E,V],'additional_asset_files':12,'additional_lod0_or_character_assets':0,'private':True,'public':False,'forest_quality_admitted':False,'actual_import':False,'actual_runtime':False,'actual_browser':False,'actual_export':False,'actual_raster':False}
    rp=OUT/'source-receipt.json';stable_file(rp,dump(receipt))
    if args.materialize:
        dest=args.materialize.resolve();assert not dest.exists() and all(x not in dest.parents for x in (B,C,L,T,P,OUT))
        dest.mkdir(parents=True);project=dest/'project'
        shutil.copytree(B/'project',project)
        for k,v in changes.items():
            new=project/k;new.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(v['source'],new)
        exact(project,prediction['full'])
        shutil.copy2(rp,dest/'source-receipt.json')
        for k in prediction:shutil.copy2(OUT/('predicted-pre-import-'+k+'-files.json'),dest/('pre-import-'+k+'-files.json'))
    print(json.dumps({'receipt_sha256':sha(rp),'changes':len(changes),'predicted':predicted,'environment':sha(ep),'view':sha(vp),'materialized':bool(args.materialize)},indent=2))
if __name__=='__main__':main()
