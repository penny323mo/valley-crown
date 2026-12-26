"""Read-only exact real materialized asset audit; no engine and no asset creation."""
from pathlib import Path
import hashlib,json,sys
A=Path(sys.argv[1]); H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((A/'verified-assets.json').read_bytes())
assert m['schema']=='vc-r185-actual-assets-materialized-v1' and not m['public']
pins={
 'nonwood/apple-tree-lod2.glb':('d842a75ff1923e8558f028f36ff1bd48fe9209df06e5932aa30ec946e61ae100',482968),
 'statics/stock-0.glb':('93084612a9c78e8d9431b148261c75fa9eb5af7c8504d8db1ff6c55cf5759767',None),
 'statics/stock-2.glb':('d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db',None),
 'tevy/castle-keep-lod1.glb':('8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f',1209296),
 'tevy/timber-frame-house-lod1.glb':('af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d',751972),
 'tevy/timber-frame-house-lod2.glb':('be0ed9e3f126adf698ac0a1eeecc067e55adc6bba2e4dedbd607c0bdd69c328f',135500),
 'tevy/bakers-awning-stall-lod1.glb':('3356ec1b33c2b2dc45aef050040de2610f4db5628009b7d46175a7ff324eeb82',92032),
 'tevy/bakers-awning-stall-lod2.glb':('dce7eeee518c16ecbe70eef40a49346df152d4c2a44f0653f1cbe234e61d303f',38640),
 'terrain-pbr/court_diff.png':('37f59cb579c4f9bc991a4be85c607cc261c8a541523ad073926fdd91edbfcede',516456),
 'terrain-pbr/court_normal.png':('4fb4c8b4df1e34fefe35865e12ffa4c8173238d5ce2196077466cddc56d833ae',534293),
 'terrain-pbr/court_arm.png':('775e83ff4dd188fa5ef6cbeeb3718ef09c954e9b9d6a4b18b55bb16b9f822e7b',373002),
 'barracks/barracks-source.json':('ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9',None),
}
for n,(h,b) in pins.items():
 p=A/n;row=m['files'][n];assert H(p)==row['sha256']==h and p.stat().st_size==row['bytes'] and (b is None or b==row['bytes']),n
assert m['nonwood_apple_actual_source_verified']['actual_source_triangles']==4398
print(json.dumps({'schema':'vc-r218c-exact-whole-art-inputs-v1','materialized_asset_manifest_sha256':H(A/'verified-assets.json'),'exact_assets':{n:m['files'][n] for n in pins},'source_only':True,'actual_browser_pending':True,'public':False}))
