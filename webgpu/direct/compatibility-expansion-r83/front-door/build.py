from pathlib import Path
import hashlib,json,base64,shutil
out=Path(__file__).resolve().parent
base=Path('/workspace/scratch/539b1a9434de')
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def rec(p):return {'sha256':sha(p),'bytes':p.stat().st_size}
four=base/'vc-r81-four-combined-private-stage';two=base/'vc-r80-duel-web-stage';six=base/'vc-r82-exact-six-stage'
receipts=[base/'vc-r80-duel-web-actual/receipt.json',base/'vc-r81-four-combined-browser-proof/receipt.json',base/'vc-r78-six-environment-browser-actual/receipt.json']
for r in receipts:assert load(r)['pass'] is False
twoR=load(two/'stage-receipt.json');fourR=load(four/'stage-receipt.json');sixR=load(six/'stage-manifest-r82.json')
entries=[two/'frontier-two-r80-native-duel-private.html',four/'frontier-four-r79-native-product-private.html',six/'stage/frontier-six-r82-depth-native-first-pilot.html']
packs=[next(two.glob('*.pck')),next(four.glob('*.pck')),next((six/'stage').glob('*.pck'))]
data=[twoR['files'],fourR['stage_files'],sixR]
modes=[]
for i,(name,reason,stage) in enumerate([('雙雄對決','R80 actual browser paid house/touch HOLD',two/'stage-receipt.json'),('木材前線','R81 actual native opening/HD/HUD passed; renderer lease and input HOLD',four/'stage-receipt.json'),('三線戰場','R82 exact stage not browser qualified; prior R78 environment/input HOLD',six/'stage-manifest-r82.json')]):
 e,p=entries[i],packs[i]
 assert rec(e)==data[i][e.name];assert rec(p)==data[i][p.name]
 if i<2:assert load(receipts[i])['stage_sha256']==sha(stage)
 modes.append(dict(id=['duel','crossroads','parallel'][i],perTeam=i+1,name=name,holdReason=reason,stage_sha256=sha(stage),entry_sha256=sha(e),entry_bytes=e.stat().st_size,pack_sha256=sha(p),pack_bytes=p.stat().st_size,observed_receipt_sha256=sha(receipts[i]),admission='held',route=None,admissionProof=None,preview=None))
dist=out/'dist';dist.mkdir(exist_ok=True)
actual=base/'vc-r81-four-combined-browser-proof/actual-native-product-before.png'
fourActual=load(receipts[1]);assert fourActual['native_pass'] and fourActual['native_hd_pass'] and fourActual['native_hud_pass']
capture=next(x for x in fourActual['screenshots'] if x['path']==actual.name)
assert capture['actual_browser_pixels'] and capture['qualified'] and capture['sha256']==sha(actual) and capture['bytes']==actual.stat().st_size
preview={**rec(actual),'id':'crossroads','filename':'observed-'+sha(actual)+'.png','capture_receipt_sha256':sha(receipts[1]),'stage_sha256':modes[1]['stage_sha256'],'actual_native_battle':True}
shutil.copyfile(actual,dist/preview['filename'])
m={'schema':'vc-single-front-door/1','scope':'private-source-candidate','fresh_only':True,'release':'r83','modes':modes,'observedPreview':preview}
(dist/'front-door-manifest.json').write_text(json.dumps(m,ensure_ascii=False,separators=(',',':'))+'\n')
for n in ('contract.mjs','launcher.mjs','style.css'):shutil.copyfile(out/n,dist/n)
art=base/'vc-r81-four-combined-product-source/project/art/native-r76-title'
for source,target in [('valley-title-artwork.webp','title-art.webp'),('royal-emblem.png','royal-emblem.png')]:shutil.copyfile(art/source,dist/target)
def sri(p):return 'sha256-'+base64.b64encode(hashlib.sha256(p.read_bytes()).digest()).decode()
s=(out/'index.template.html').read_text().replace('__MANIFEST_SHA__',sha(dist/'front-door-manifest.json')).replace('__CSS_SRI__',sri(dist/'style.css')).replace('__JS_SRI__',sri(dist/'launcher.mjs'))
(dist/'index.html').write_text(s)
ev={'source_only':True,'modes':modes,'art':{str(art/'valley-title-artwork.webp'):rec(art/'valley-title-artwork.webp'),str(art/'royal-emblem.png'):rec(art/'royal-emblem.png')},'actual_native_title_source':rec(base/'vc-r81-four-combined-product-source/project/frontier_r67_native_immersive_title.gd'),'actual_r81_title':rec(base/'vc-r81-four-combined-browser-proof/actual-r76-native-title.png'),'actual_r80_duel_opening':rec(base/'vc-r80-duel-web-actual/actual-r80-native-duel-opening.png'),'actual_r78_environment':rec(base/'vc-r78-six-environment-browser-actual/actual-r78-current-environment.png'),'dist':{p.name:rec(p) for p in sorted(dist.iterdir())}}
(out/'source-receipt.json').write_text(json.dumps(ev,ensure_ascii=False,indent=2)+'\n')
