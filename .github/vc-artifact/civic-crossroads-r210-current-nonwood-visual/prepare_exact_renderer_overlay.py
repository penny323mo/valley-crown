"""Narrow opt-in current art patch for exact earlier integrated source only.
No remote or runtime writes; root can rebase manually against newer source."""
from pathlib import Path
import hashlib,sys,json
B,O=map(Path,sys.argv[1:]);D=Path(__file__).resolve().parent;H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();src=H(B);kind={'13b5bd1a95248fbd0010584eb4f50cc8a9c814fc8048db03556f0132cf978673':'R206','610a4d3a973159d7286a126fd3b36a0c6fe26b9cab8f63e791d34a53c7ebeed7':'R203'}[src];s=B.read_text()
def R(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
R('import {createTevySettlementPilot}',"import {createCurrentNonwoodStockPilot} from './current-nonwood-stock-pilot.mjs';\nimport {createTevySettlementPilot}")
if kind=='R206':
 R('barracksIndependentAudit=null})','barracksIndependentAudit=null,candidateNonwood=false,nonwoodAssetBase=null})');R('const woodsGroup=new T.Group();entityGroup.add(woodsGroup);','''const woodsGroup=new T.Group();entityGroup.add(woodsGroup);
 const nonwoodGroup=new T.Group();if(candidateNonwood)entityGroup.add(nonwoodGroup);
 if(typeof candidateNonwood!=="boolean"||candidateNonwood&&(!canopy||expectedBackend!=="webgl2"||!nonwoodAssetBase))throw Error("HOLD explicit private R210 combined source profile");
 const nonwood=candidateNonwood?await createCurrentNonwoodStockPilot({renderer,entityGroup:nonwoodGroup,templates,assetBase:nonwoodAssetBase,decoderBase,mapCount:4}):null;''')
 R('woods?.sync(s);pilotGroup.visible=false;','woods?.sync(s);nonwood?.sync(s);nonwoodGroup.visible=false;pilotGroup.visible=false;')
 R('woodsArt=woods?.sync(s)??null;pilotGroup.visible=true;','woodsArt=woods?.sync(s)??null,nonwoodArt=nonwood?.sync(s)??null;nonwoodGroup.visible=!!nonwood;pilotGroup.visible=true;')
else:
 R('barracksIndependentAudit=null})','barracksIndependentAudit=null,candidateNonwood=false,nonwoodAssetBase=null})');R('const woodsGroup=new T.Group();entityGroup.add(woodsGroup);','''const woodsGroup=new T.Group();entityGroup.add(woodsGroup);
 const nonwoodGroup=new T.Group();if(candidateNonwood)entityGroup.add(nonwoodGroup);
 if(typeof candidateNonwood!=="boolean"||candidateNonwood&&(!countAware||expectedBackend!=="webgl2"||!nonwoodAssetBase))throw Error("HOLD explicit private R210 count source profile");
 const nonwood=candidateNonwood?await createCurrentNonwoodStockPilot({renderer,entityGroup:nonwoodGroup,templates,assetBase:nonwoodAssetBase,decoderBase,mapCount}):null;''')
 R('woods?.sync(s);pilotGroup.visible=false;','woods?.sync(s);nonwood?.sync(s);nonwoodGroup.visible=false;pilotGroup.visible=false;')
 R('terrainGroup.visible=false;entityGroup.visible=false;pilotGroup.visible=false;', 'terrainGroup.visible=false;entityGroup.visible=false;nonwood?.sync(null);nonwoodGroup.visible=false;pilotGroup.visible=false;')
 R('pilotGroup.visible=true;woodsGroup.visible=!!woods;', 'const nonwoodArt=nonwood?.sync(s)??null;nonwoodGroup.visible=!!nonwood;pilotGroup.visible=true;woodsGroup.visible=!!woods;')
R('const woodsReplaced=new Set(woodsArt?.rendered?.map(x=>x.id)??[]);','const woodsReplaced=new Set(woodsArt?.rendered?.map(x=>x.id)??[]),nonwoodReplaced=new Set(nonwoodArt?.rendered?.map(x=>x.id)??[]);')
R('const id=kind+":"+a.id;if(kind==="stock"&&a.kind===1&&woodsReplaced.has(id))','const id=kind+":"+a.id;if(kind==="stock"&&[0,2].includes(a.kind)&&nonwoodReplaced.has(id)){discard(id);staticRows.push({id,kind:"actual-r210-current-nonwood"});continue;}if(kind==="stock"&&a.kind===1&&woodsReplaced.has(id))')
R('lastEvidence={status:missing.length?', 'lastEvidence={status:candidateNonwood&&nonwoodArt?.status!=="PRIVATE_CURRENT_NONWOOD_ART"?"HOLD_R210_NONWOOD_CURRENT_ART":missing.length?')
R('currentWoodsArt:woodsArt,currentTerrainArt:terrainArt,', 'currentWoodsArt:woodsArt,currentTerrainArt:terrainArt,...(candidateNonwood?{currentNonwoodArt:nonwoodArt,actualNonwoodBaselineFallbackIds:staticRows.filter(x=>x.kind==="stock:0"||x.kind==="stock:2").map(x=>x.id)}:{}),')
R('woods?.dispose();pilot?.dispose();','woods?.dispose();nonwood?.dispose();pilot?.dispose();')
assert not O.exists();O.write_text(s);print(json.dumps({'base':kind,'source_sha256':src,'output_sha256':H(O),'explicit_candidate_nonwood_default_false':True,'other_state_unchanged':True,'module_sha256':H(D/'current-nonwood-stock-pilot.mjs'),'source_only':True,'public':False}))
