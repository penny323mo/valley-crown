#!/usr/bin/env python3
from pathlib import Path
import hashlib,sys,shutil
src,out=map(Path,sys.argv[1:3]);raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='322bc66b9dad8ff4b7657a91b5c51e40a0ab2d432be64d0e42fb7abe931459a0'
s=raw.decode()
def one(a,b):
 global s
 assert s.count(a)==1,(a[:70],s.count(a));s=s.replace(a,b)
one("import {loadArchitectureBand,disposeArchitectureBand,bindArchitectureBand,readArchitectureBands} from './architecture-pbr-r66.mjs';","import {loadArchitectureBand,disposeArchitectureBand,bindArchitectureBand,readArchitectureBands,bindCompletedHouseArchitecture,readCompletedHouseArchitecture} from './architecture-pbr-r67-paid.mjs';")
# Same key, owner and loader as existing hall; if already decoded, reused;
# otherwise legitimate completed house can request it first. No duplicate load.
one("houseProof=t.proof;bindExistingHouseStoneHD(T,t,r55BorrowedHallStone);","houseProof=t.proof;bindExistingHouseStoneHD(T,t,r55BorrowedHallStone);const art=progressive.optional('art:warden-r66:timber',()=>loadArchitectureBand({T,assetBase,pinned,band:'timber',preset:'balanced'}));if(art.state==='ready')bindCompletedHouseArchitecture({a,r,id,mask,fit:houseFit,template:t,value:art.value});")
one("if(houseFit&&houseProof)houseProof={...houseProof,actualStoneBindings:readHouseMaterialBindings(t,q.node)};","if(houseFit&&houseProof){const hd=readCompletedHouseArchitecture({a,r,id,mask,fit:houseFit,template:t,node:q.node}),stone=readHouseMaterialBindings(t,q.node);houseProof={...houseProof,actualStoneBindings:{...stone,otherBandsRemainExactOriginalDonor:hd.actualBoundBands.length===0,actualAdditionalUpgradedWoodBands:hd.actualBoundBands},actualR67HousingArchitecture:hd};}")
out.mkdir(parents=True,exist_ok=True);p=out/'compatibility-parallel-scene-r67-paid-building.mjs';p.write_text(s)
shutil.copy2(Path(__file__).with_name('runtime')/'architecture-pbr-r67-paid.mjs',out/'architecture-pbr-r67-paid.mjs') if out.resolve()!=Path(__file__).with_name('runtime').resolve() else None
print(hashlib.sha256(p.read_bytes()).hexdigest())
