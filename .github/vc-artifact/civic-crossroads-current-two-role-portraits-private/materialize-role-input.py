from pathlib import Path
import sys,json,hashlib,zipfile,shutil
Q,S,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();pin=lambda b:{'bytes':len(b),'sha256':H(b)}
D=O/'role-input';assert not D.exists();D.mkdir()
def exact(p,n,h):
 b=p.read_bytes();assert len(b)==n and H(b)==h,(p,len(b),H(b));return b
def put(k,b): (D/k).write_bytes(b)
# Existing source workflow authenticated prior paid native/core archives and
# materialized exact licensed role derivatives. Do not mount entire old game.
for name,p,n,h in [
 ('horse.glb',S/'candidate-assets/horse.glb',3813704,'50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70'),
 ('rider0.glb',O/'exact-role-sources/armour-team0.glb',1492360,'2af196b0bd7775c2480ba8a768876b9707c07766a9638fa2649224ae64078c7a'),
 ('rider1.glb',O/'exact-role-sources/armour-team1.glb',1255272,'26d9cf1dd0ae3024d9fcf727d8a97cc1df4560c9560ca6ea8b515a2b9577e758'),
 ('current-public-safe-mounted-role.mjs',S/'runtime/current-public-safe-mounted-role.mjs',13910,'cf551a88fe69a0036aa78985c33e45cbe2a8a897e2417a599ec22f07d8ff2321'),
 ('ASSET-CREDITS.md',S/'candidate-assets/ASSET-CREDITS.md',12752,'270242e07a57e983c1ad24ec01bd2589bf240b2b14811afd45de7285645e615e'),
 ('ORIGINAL-NATIVE-RIDER-CREDITS.txt',S/'candidate-assets/ORIGINAL-NATIVE-RIDER-CREDITS.txt',7377,'398149b273785e110cbc38ea8afd1e0d83d01c6d4832056fd0b1005c3a7eddd3'),
 ('LICENSE-MESH2MOTION-CC0.MD',S/'candidate-assets/LICENSE-MESH2MOTION-CC0.MD',294,'52fec1c484df708c16b4c27b2bf0d7f0d3994105c57adc4b9e6f95bcfd9de65f'),
 ('MOUNTED-SOURCE-LICENSE-CLOSURE.json',S/'candidate-assets/MOUNTED-SOURCE-LICENSE-CLOSURE.json',5288,'afbc5969d40a3c6da1a78c46342961919b5e3f6ace8b218d92af625f751dea47')]:
 put(name,exact(p,n,h))
assert H((O/'paid.zip').read_bytes())=='a6df9def990461e72de3fb3a51cb1648de985ef875f81165a38769189e3e4d5d'
with zipfile.ZipFile(O/'paid.zip') as z:
 assert z.testzip() is None
 b=z.read('results/actual-4/horse-close-arrived.json');assert pin(b)=={'bytes':543416,'sha256':'5e18d6a548a40de19fb023a7f828f13fd120653c1cc5c5058ab86ed321f5d7d6'}
 horse=json.loads(b);a=next(x for x in horse['actors'] if x['id']==37);assert a['kind']=='horse' and a['seat']==a['team']==0 and a['mode']=='idle' and horse['tick']==730 and horse['sequence']==2 and horse['lineage']==3
 put('horse-native.json',b)
 prior=z.read('results/actual-4/receipt.json');assert pin(prior)=={'bytes':46769,'sha256':'a244dbebc199e9b63c4fd9a4710647010e248c26cf2e48e64c4d078d4294b914'}
 pr=json.loads(prior);assert not pr['failures'] and pr['native_only'] and not pr['webgpu_rendered'] and pr['horse_paid']['horse_ids']==[37,38,39,40]
 train=next(x for x in pr['horse_paid']['stable_and_training_orders'] if x['kind']=='train_horse' and x['seat']==0);assert train['accepted'] and [x-y for x,y in zip(train['pre_bank'],train['post_bank'])]==[43,12,15]
 spawned=next(x for x in pr['horse_paid']['stable_and_training_orders'] if x['kind']=='complete_horse' and x['seat']==0);assert spawned['actor']==37 and spawned['tick']==704
 assert z.read('results/actual-4/actual.exit').strip()==b'0'
 assert json.loads(z.read('results/actual-4/actual-strict-cleanup-log.json'))['strict_no_cleanup_or_script_errors']
assert H((O/'core.zip').read_bytes())=='825d1cb14c9f81c606c19e5d9a8d90532d89608c7798acbfdce10f2024a5770f'
with zipfile.ZipFile(O/'core.zip') as z:
 assert z.testzip() is None; names=[n for n in z.namelist() if Path(n).name=='original-horse-team0.glb'];assert len(names)==1
 b=z.read(names[0]);assert pin(b)=={'bytes':218608,'sha256':'735936a7d7ce50a045ed75326330ab0f1a32228ee50c3a3f1d31e5b97409b084'};put('core.glb',b)
assert pin((O/'armour.zip').read_bytes())=={'bytes':4419784,'sha256':'29646b25c5594809ba1f883ed821548d8be2deae91fe6c32c6e3a23fd73caf52'}
with zipfile.ZipFile(O/'armour.zip') as z:
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
 b=z.read('integrated-727-source-art-single-windows/actual/receipt.json');assert pin(b)=={'bytes':48180547,'sha256':'7aadac4daaa6f75d6fe545260fbf18a34f84236b63fe51005264c559cbaba289'}
 q=json.loads(b);assert q['complete'] and not q['errors'] and q['actual_no_product_injection'] and not q['public'] and q['manifest_sha256']=='a600883e7f710fb9d7e4576edd850fc4be34ba25e0c006c24d49f78d2fe51ea2' and q['pck_sha256']=='2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8'
 a=q['actualArmour'];assert a['complete'] and a['actualOwnNativeCurrentRoleRendered'] and a['actualAccruedArmourDebit']==[55,18,32] and a['actualNeverRepeatPayment'] and a['actualPaidArmourRequest']['actual']['replies'][0]['accepted']
 n=a['actualOwnCurrentRole'];assert n['session']==1 and n['tick']==903 and n['sequence']==2166 and n['shownSequence']==n['evidenceSequence']==n['sequence'] and n['status']=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and not n['missing'] and not n['fatal'] and not n['hold'] and not n['fallback'];role=n['roles'][0];assert role['native']==role['shown'] and role['native']['id']==49
 inventory=next(x for x in a['actualCommandInventory'] if x['sequence']==1953 and x['tick']==762 and x['age']==2)
 rows=[x for x in inventory['native'] if x['action'] in ['horse','grand_armour']];shown=[x for x in inventory['shown'] if x['action'] in ['horse','grand_armour']];assert rows==shown and len(rows)==2 and rows[0]['method']=='command' and rows[0]['label']=='騎兵' and rows[1]['method']=='grand_slot' and rows[1]['label']=='重甲兵 55糧\n18木32鐵' and rows[1]['token']==a['actualArmourCommand']['token']
 w={'schema':'vc-current-two-role-portrait-source-witness/1','public':False,'actual_native_paid_horse':True,'actual_native_paid_armour':True,'horse_native_artifact':17912633006,'horse_native_receipt_sha256':H(prior),'horse_native_training_debit':[43,12,15],'armour_live_artifact':17945408292,'armour_live_receipt_sha256':H(b),'armour':{'tick':n['tick'],'sequence':n['sequence'],'native':role['native'],'evidence':role['evidence']},'actual_live_inventory':{'session':inventory['session'],'tick':inventory['tick'],'sequence':inventory['sequence'],'pending':inventory['pending'],'native':rows,'shown':shown,'same_native_and_displayed':True},'actual_paid_armour_debit':a['actualAccruedArmourDebit'],'license_sources':{p.name:pin(p.read_bytes()) for p in D.iterdir() if p.suffix in ['.txt','.md','.MD','.json'] and p.name!='horse-native.json'}}
 witness=(json.dumps(w,sort_keys=True,indent=2)+'\n').encode();assert pin(witness)=={'bytes':5847,'sha256':'69bad40bb7650822d602df3b956b2a49eaaeb244e7fa05d1a00ea189a5116df1'};put('actual-role-witness.json',witness)
pins={p.name:pin(p.read_bytes()) for p in D.iterdir() if p.is_file()};(O/'role-input-pins.json').write_text(json.dumps(pins,sort_keys=True,indent=2)+'\n')
print('exact genuine role asset and actual native source closure',len(pins),H((O/'role-input-pins.json').read_bytes()))
