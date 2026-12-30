"""Apply exact R76 product + R78 keep to a separate R77 native project. No execution."""
import argparse, hashlib, json, pathlib, shutil
D=pathlib.Path(__file__).resolve().parent
T=pathlib.Path('/tmp/vc-r76-prep/technology-progression')
A=pathlib.Path('/tmp/vc-r76-prep/team-competitive-ai')
K=pathlib.Path('/tmp/vc-r78-prep/native-detailed-keep')
P=argparse.ArgumentParser()
P.add_argument('project',type=pathlib.Path)
P.add_argument('--apply',action='store_true')
P.add_argument('--proof',choices=['technology','growth','keep'])
args=P.parse_args()
p=args.project.resolve()
allowed=pathlib.Path('/workspace/scratch/539b1a9434de')
if allowed not in p.parents or p.name!='project' or 'r77-four-native-live-intent' in str(p) or 'r74-four-native-product' in str(p):
    raise SystemExit('Never modify frozen R74/R77 base; private independent project required')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
old={
 'frontier_r50_timber_reserved_contacts_candidate.gd':'283786c20696e735df6ca15d0574ba99d0855b2d484f7294677b269e2f16b848',
 'frontier_r51_spacing_ai.gd':'9e8e15dc0b29b371f2f4fd8a8374b0c76f59fc12e5177706c7aed927b423059b',
 'frontier_r51_spacing_view.gd':'266db611fa71d852bf76d003a6da98e6e8ddd784213b63a30b67a4d92edf846d'}
new={
 'frontier_r50_timber_reserved_contacts_candidate.gd':(T,'7544981dbd067a9b39ee2c18a3f76d7a82ff0f2c074abc20c189e369d92c6754'),
 'frontier_r51_spacing_ai.gd':(T,'85d2ded37a4bc3b85e5020dde1234f34f342439d56aa1fe9792d9a8b64767996'),
 'frontier_r51_spacing_view.gd':(D,'f9eb2bdc3e10f68b3d9b336f2335cca207d11d09a739a0d2cedafdca59cf216e'),
 'frontier_r76_competitive_growth.gd':(A,'f694b61a24aabec4e84e35872698baf8857c42c56828079484612bc2a834d6c7'),
 'frontier_r76_research_ai_policy.gd':(T,'5f1ddde6aaf54e71d824ceeb46834fcf59f1a248ab7f21e06f03db9db2717cc6'),
 'frontier_r78_native_detailed_keep.gd':(K,'d3a73cf90ef62b5dcec0bebab7250151d51fa8d25658c3b289448e9e9deaf0d2')}
prfs={'technology':(T,'proof_r76_paid_military_research.gd','ceb672e2c5c11b357a3ae99bedc08648b7f0e0e2b5085d3540d4440254e65f3a'),
 'growth':(A,'qualify_competitive_growth.gd','45d95a4b3c9405bb49bb3bdd137b5d93f77402807df88042ced36ada6703d6a3'),
 'keep':(K,'proof_r78_native_detailed_keep.gd','e107ef4dbb70286962cf509b88f55c4f39eb5ea834b23ea3816c9bdf2b811637')}
for name,pin in old.items():
    if sha(p/name)!=pin: raise SystemExit('Unexpected R77 input '+name)
for name,(source,pin) in new.items():
    if sha(source/name)!=pin: raise SystemExit('Changed output '+name)
    if (p/name).exists() and name not in old: raise SystemExit('Additive target already present '+name)
    if (p/name).is_symlink() or ((p/name).exists() and (p/name).stat().st_nlink!=1): raise SystemExit('Shared/symlink source '+name)
if args.proof:
    source,name,pin=prfs[args.proof]
    if pin and sha(source/name)!=pin: raise SystemExit('Changed fixture')
    if (p/name).exists(): raise SystemExit('Fixture collision')
    new[name]=(source,sha(source/name))
if args.apply:
    for name,(source,pin) in new.items(): shutil.copyfile(source/name,p/name)
    for name,(_,pin) in new.items():
        if sha(p/name)!=pin: raise SystemExit('Post-copy digest mismatch '+name)
print(json.dumps({'source_only':True,'applied':args.apply,'inputs':old,'outputs':{name:pin for name,(_,pin) in new.items()},'proof':args.proof},indent=2))
