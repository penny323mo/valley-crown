"""Read-only, source-only R56 menu generator. Generates no gameplay image and enables no route."""
from pathlib import Path
import hashlib,json,re,base64,math
HERE=Path(__file__).resolve().parent
TMP=Path('/tmp')
P=TMP/'vc-r55-native-four-target/project'
S=TMP/'vc-r46-native-route-proof/project'
DUEL=TMP/'vc-r48-duel-private'
FOUR=TMP/'spacing-r52-dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00'
SIX=TMP/'vc-r55-parallel-private'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pinned(p,h):assert sha(p)==h,(p,sha(p));return Path(p).read_text()
def parsed(p,h):return json.loads(pinned(p,h))
def v2(s):return [list(map(int,x)) for x in re.findall(r'Vector2i\((-?\d+),(-?\d+)\)',s)]
base=pinned(P/'frontier_map_layout.gd','b2a2b76e180c5dd41fa81963b1eaef6937ef21ff12ce8bb7307bdc655e36be5b')
geo=pinned(P/'frontier_v15_civic_crossroads_geometry.gd','069e68047125c57ee9dd2617f089ef75e8df406d793031b72ad38e04b4204aa1')
axial=parsed(S/'candidate-layout.json','f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557')
sixgeo=pinned(S/'frontier_v45_civic_parallel_fronts_geometry_candidate.gd','6c2a275dc31bc134e3f5302d21468b56d285dbeb2a63adfb5175e5bfeb3fa80a')
def rot(p,t):
 x,y=p
 for _ in range(t):x,y=-y,x
 return [x,y]
def add(a,b):return [a[0]+b[0],a[1]+b[1]]
def axial_world(p):return [round(p[0]+.5*p[1],4),round(math.sqrt(3)/2*p[1],4)]
def square_world(p):return p
def square(n):
 spec=re.search(r'const OPENLANDS_SPEC:=\{([^\n]+)\}',geo).group(1)
 m=re.search(rf'{n}:\[false,(\d+),(\d+),(\d+),(\d+)\]',spec)
 r,b,inner,_=map(int,m.groups())
 piles=v2(re.search(r'const PILES = \[(.*?)\n\]',base,re.S).group(1));assert len(piles)==6
 if n==4:piles=v2(re.search(r'const VALLEY_STOCKS_4=\[([^\n]+)\]',base).group(1))[:6]
 belts=v2(re.search(rf'{n}:\[([^\]]+)\]',re.search(r'const REAR_WOOD_BELTS:=\{([^\n]+)\}',geo).group(1)).group(1));assert len(belts)==4
 seats=[]; stocks=[]
 for i in range(n):
  t=2*i if n==2 else i
  keep=rot([b,0],t);entry=rot([b-6,0],t)
  seats.append({'keep':keep,'entry':entry,'team':0 if i<n/2 else 1})
  for p,k in zip(piles+belts,[0,1,2,2,1,0,1,1,1,1]):
   local=[p[0],-p[1]] if n==4 and i in [0,2] else p
   stocks.append({'at':add(keep,rot(local,t)),'kind':k})
 flags=[[0,0]]
 if n==2:flags += [[0,inner+7],[0,-inner-7]]
 else:
  for i in range(n):flags.append([(seats[i]['keep'][j]+seats[(i+1)%n]['keep'][j])//2 for j in [0,1]])
 return {'coordinate':'square','boundary':[[-r,-r],[r,-r],[r,r],[-r,r]],'seats':seats,'stocks':stocks,'flags':flags,'roads':[],'ridge_points':[],'known_ring':{'radius':inner,'gate_half_width':6},'map_side':2*r+1,'source_note':'原始城鎮、資源、中央關口；未繪製後續道路及山脊','map_source_sha256':sha(P/'frontier_v15_civic_crossroads_geometry.gd')}
def six():
 r=axial['radius'];seats=[];stocks=[];roads=[]
 assert axial['team_reflection']=='(-q,q+r)' and axial['teams']==[0,0,0,1,1,1]
 for s in axial['seats']:
  seats.append({'keep':axial_world(s['keep']),'entry':axial_world(s['entry']),'team':s['team']})
  for row in axial['local_stocks']:
   x,y=row['cell'];local=[x,y] if s['team']==0 else [-x,x+y]
   stocks.append({'at':axial_world(add(s['keep'],local)),'kind':row['kind']})
  roads.extend([[axial_world(p) for p in route] for route in s['routes']])
 for q in axial['neutral_stocks']:stocks.append({'at':axial_world(q['cell']),'kind':q['kind']})
 return {'coordinate':'axial-projected','boundary':[axial_world(p) for p in [[r,0],[0,r],[-r,r],[-r,0],[0,-r],[r,-r]]],'seats':seats,'stocks':stocks,'flags':[axial_world(p) for p in axial['flags']],'roads':roads,'ridge_points':[axial_world(p) for p in axial['terrain_ridge_cells']],'known_ring':None,'map_side':axial['map_size'],'source_note':'原始六邊形佈局、實際道路及山脊座標','map_source_sha256':sha(S/'candidate-layout.json')}
duel=parsed(DUEL/'duel-stage-receipt-r48.json','33c88b2106995e39a706d53ccd73fcd7b8060155e3ecadb5013f6c08ac254f05')
duelproof=parsed(TMP/'vc-r48-native-duel-export/target-native-qualification.json','37eec4bab552564f43f44510fbbde716607c5fc03a07c752e96b7fb00c0382fa')
four=parsed(FOUR/'stage-receipt.json','89cc33f466cc3c12e129d01df257ad74b996de374980cd36777084c21a6bb0e7')
fourproof=parsed(TMP/'vc-r52-spacing-native-smoke/receipt.json','b26d123636dd1abbab18bfb4210d385e886268bc160405dcbf1da0fb9b10d222')
sixstage=parsed(SIX/'parallel-visual-stage-receipt-r55.json','37b7e5171f283ee1f4c57187070e1c2fb79d6728e6d6cb4d911eeee3c9125fc4')
sixproof=parsed(TMP/'vc-r54-parallel-hq-smoke/receipt.json','04229b774b1d001a2671c7454d10659d491e60c4a74eab2100c9a7b67db76abf')
held=parsed(TMP/'vc-r55-native-four-export/export-held-evidence.json','6a1516d8be717b30ca06e842fb229a53f80dc3dfc089d2256b2cdbf855e35015')
assert duel['private'] and not duel['browser'] and duelproof['actual_native'] is True and duelproof['process_exit']==0 and duelproof['result']['pass']
assert fourproof['native_pass'] and not fourproof['visual_pass'] and not fourproof['pass']
assert sixproof['native_pass'] and not sixproof['visual_pass'] and sixstage['browser'] is False
def route(stage,base,stage_file,evidence,caption,mapdata,mode,title,sub,scope,reason):
 native=stage.get('native_pack') or stage['pack']
 entry=stage['route']; p=base/entry
 assert p.is_file() and len(entry)<100
 known=stage.get('files') or stage.get('verified_at_stage') or stage['added']
 assert known[entry]=={'bytes':p.stat().st_size,'sha256':sha(p)}
 pack_path=base/native['path']; assert pack_path.stat().st_size==native['bytes'] and sha(pack_path)==native['sha256']
 return {'id':mode,'title':title,'description':sub,'scope':scope,'label':caption,'reason':reason,'admission':'held','entry':entry,'entry_sha256':sha(p),'entry_bytes':p.stat().st_size,'pack_sha256':native['sha256'],'pack_bytes':native['bytes'],'stage_sha256':sha(stage_file),'proof_refs':evidence,'launch_proof':None,'map':mapdata}
r2=route(duel,DUEL,DUEL/'duel-stage-receipt-r48.json',{'native_qualification':duel['target_native_proof_sha256']},'原生驗證通過',square(2),'duel','雙王對決','兩方交鋒 · 1 對 1','R48 原生 Web 候選','待真正瀏覽器開局、操作及畫質驗證')
r4=route(four,FOUR,FOUR/'stage-receipt.json',{'browser_diagnostic':sha(TMP/'vc-r52-spacing-native-smoke/receipt.json'),'new_native_qualification':sha(TMP/'vc-r55-native-four-target/native-qualification/actual-native-route-proof.json'),'new_export_hold':sha(TMP/'vc-r55-native-four-export/export-held-evidence.json')},'新版整合中',square(4),'crossroads','十字要塞','四方爭奪 · 2 對 2','R52 原生開局已驗證','完整新版渲染及操作仍待准入')
r6=route(sixstage,SIX,SIX/'parallel-visual-stage-receipt-r55.json',{'prior_browser_diagnostic':sha(TMP/'vc-r54-parallel-hq-smoke/receipt.json')},'高清候選待驗',six(),'parallel','平行戰線','三路戰場 · 3 對 3','R55 高清候選尚未實際瀏覽器驗證','預覽並不等於完整可玩')
manifest={'schema':'vc-unified-private-menu/1','release':'r56','scope':'private-source-candidate','public':False,'fresh_only':True,'latest_entry_reference_sha256':sha(TMP/'vc-r53-prep/latest-entry/overlay-final/fresh_entry.py'),'routes':[r2,r4,r6]}
out=HERE/'dist';out.mkdir(exist_ok=True)
m=out/'manifest-r56-unified.json';m.write_text(json.dumps(manifest,ensure_ascii=False,separators=(',',':'))+'\n')
(out/'game-menu.css').write_bytes((HERE/'game-menu.css').read_bytes())
# Bundle contract into the actual SRI-protected launcher: no unpinned transitive module fetch.
contract=(HERE/'contract.mjs').read_text().replace('export function ','function ').replace('export async function ','async function ')
launch=(HERE/'launcher.mjs').read_text(); assert launch.startswith('import {validateManifest,')
(out/'launcher.mjs').write_text(contract+'\n'+launch.split('\n',1)[1])
(out/'contract.mjs').unlink(missing_ok=True)
html=(HERE/'index.template.html').read_text()
html=html.replace('@MANIFEST_SHA@',sha(m))
for filename,token in [('launcher.mjs','@LAUNCHER_SRI@'),('game-menu.css','@CSS_SRI@')]:
 html=html.replace(token,'sha256-'+base64.b64encode(bytes.fromhex(sha(out/filename))).decode())
# The content-addressed release shell pins bundled JS, CSS and manifest bytes by SHA-256.
(out/'compatibility-expansion-r56.html').write_text(html)
print(json.dumps({'schema':'vc-r56-source-menu-build/1','routes':[(x['id'],x['admission'],x['entry_sha256'],len(x['map']['seats']),len(x['map']['stocks'])) for x in manifest['routes']],'files':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in out.iterdir()},'browser':False,'deployed':False,'gameplay':False},indent=2))
