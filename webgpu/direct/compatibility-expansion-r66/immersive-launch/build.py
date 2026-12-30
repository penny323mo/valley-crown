from pathlib import Path
import hashlib, json, base64, shutil
here=Path(__file__).resolve().parent
tmp=Path('/tmp')
dist=here/'dist';dist.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(p,pin):
 assert p.is_file() and sha(p)==pin,(p,'pin mismatch')
 return p
def descriptor(p):return {'sha256':sha(p),'bytes':p.stat().st_size}
# Exact baseline geometry + proof. Only route receipts advance; no release assertion.
old=verify(tmp/'vc-r56-prep/unified-entry/dist/manifest-r56-unified.json','6790992e799757db839478469b173ba390e5bb99f30233f38c93cabdbdc7e796')
m=json.loads(old.read_text());m.update(release='r66',scope='private-source-candidate',public=False)
r=m['routes'][0];duel=tmp/'vc-r48-duel-private'
verify(duel/r['entry'],r['entry_sha256']);verify(duel/'duel-stage-receipt-r48.json',r['stage_sha256'])
verify(next(duel.glob('*'+r['pack_sha256']+'.pck')),r['pack_sha256'])
def update(route,base,receipt_name,receipt_pin,entry_pin,scope,reason):
 receipt=verify(base/receipt_name,receipt_pin);q=json.loads(receipt.read_text())
 assert q['public'] is False and q['private'] is True
 e=verify(base/q['route'],entry_pin)
 p=q.get('pack') or q['native_pack'];verify(base/p['path'],p['sha256'])
 assert (base/p['path']).stat().st_size==p['bytes']
 route.update(scope=scope,label='未開放',reason=reason,admission='held',entry=e.name,entry_sha256=sha(e),entry_bytes=e.stat().st_size,pack_sha256=p['sha256'],pack_bytes=p['bytes'],stage_sha256=sha(receipt),proof_refs={'exact_private_source_stage':sha(receipt)},launch_proof=None)
update(m['routes'][1],tmp/'vc-r64-prep/four-hd-fence-stage/candidate','stage-receipt.json','80f7810033f3c0e3df34fa0b2a5511fa6bc528311fdfd9b9fa90f1b33782dada','3d274efd58ceea89f682514fb58f9b583d15441e27e780b71ec6a76dac528f75','R64 四人高清候選','高清戰場仍待完整實際准入')
update(m['routes'][2],tmp/'vc-r63-prep/six-stage-gameplay/stage','parallel-progressive-stage-receipt-r63.json','726a7dc87afa287efd4fe3fcf35f16dff427f125699982a765aff845210b5641','bcb90ba1c50e241bd3d43eb9e7676ba6290e46a3e70bcb6208c97b2498fa095b','R63 六人候選','六人漸進渲染仍待完整實際准入')
assert all(r['admission']=='held' and r['launch_proof'] is None for r in m['routes'])
art={}
for id,p,digest,credit in [
 ('crossroads',tmp/'vc-r39-smoke/actual-r39-keep-closeup.png','0918a31cded9b267028be2817e0f096645bf2e8aed23ae5a99c290371ed3eea0','R39 實際四人城堡畫面（歷史畫面）'),
 ('parallel',tmp/'vc-r58-six-activation-smoke/actual-r57-localized-diagnostic.png','5daa2a19b2ae2c3c53cd4f1e6056c54e11a0a6b67e43dca3be006906d2d66f37','R57 實際六人預覽（歷史紀錄）')]:
 verify(p,digest);name='art-'+digest+'.png';shutil.copyfile(p,dist/name)
 art[id]={'file':name,'bytes':p.stat().st_size,'sha256':digest,'credit':credit}
# No synthetic 2P screenshot. CSS neutral remains, selection chart actual authored geometry.
mp=dist/'manifest-r66-unified.json';mp.write_text(json.dumps(m,ensure_ascii=False,separators=(',',':'))+'\n')
contract=(here/'contract.mjs').read_text().replace('export function ','function ').replace('export async function ','async function ')
launch=(here/'launcher.mjs').read_text();assert launch.startswith('import {validateManifest,')
(dist/'launcher.mjs').write_text(contract+'\n'+launch.split('\n',1)[1].replace('@ART@',json.dumps(art,ensure_ascii=False,separators=(',',':'))))
shutil.copyfile(here/'game-menu.css',dist/'game-menu.css')
html=(here/'index.template.html').read_text().replace('@MANIFEST_SHA@',sha(mp))
for filename,token in [('launcher.mjs','@LAUNCHER_SRI@'),('game-menu.css','@CSS_SRI@')]:
 html=html.replace(token,'sha256-'+base64.b64encode(bytes.fromhex(sha(dist/filename))).decode())
(dist/'compatibility-expansion-r66.html').write_text(html)
print(json.dumps({'schema':'vc-r66-immersive-launch-source/1','route_pins':[{'id':r['id'],'entry':r['entry'],'sha256':r['entry_sha256'],'admission':r['admission']} for r in m['routes']],'source_art':art,'files':{p.name:descriptor(p) for p in dist.iterdir()},'browser':False,'export':False,'deployed':False,'gameplay':False},indent=2))
