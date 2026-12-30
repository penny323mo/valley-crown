#!/usr/bin/env python3
from pathlib import Path
import hashlib,sys,shutil
src,out=map(Path,sys.argv[1:3]);raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='7552690c553132a320dbca46497633da449275b9ebe330392fb7e06b5508a303'
s=raw.decode()
def one(a,b):
 global s
 assert s.count(a)==1,(a[:70],s.count(a));s=s.replace(a,b)
one("import {loadArchitectureBand,disposeArchitectureBand,bindArchitectureBand,readArchitectureBands} from './architecture-pbr-r67.mjs';","import {loadArchitectureBand,disposeArchitectureBand,bindArchitectureBand,readArchitectureBands,bindCompletedHouseArchitecture,readCompletedHouseArchitecture} from './architecture-pbr-r67-paid-plaster.mjs';")
one("houseProof=t.proof;bindExistingHouseStoneHD(T,t,r55BorrowedHallStone);","houseProof=t.proof;bindExistingHouseStoneHD(T,t,r55BorrowedHallStone);for(const band of ['timber','daub']){const art=progressive.optional('art:warden-r66:'+band,()=>loadArchitectureBand({T,assetBase,pinned,band,preset:'balanced'}));if(art.state==='ready')bindCompletedHouseArchitecture({a,r,id,mask,fit:houseFit,template:t,value:art.value});}")
one("if(houseFit&&houseProof)houseProof={...houseProof,actualStoneBindings:readHouseMaterialBindings(t,q.node)};","if(houseFit&&houseProof){const hd=readCompletedHouseArchitecture({a,r,id,mask,fit:houseFit,template:t,node:q.node}),stone=readHouseMaterialBindings(t,q.node);houseProof={...houseProof,actualStoneBindings:{...stone,otherBandsRemainExactOriginalDonor:hd.actualBoundBands.length===0,actualAdditionalUpgradedBands:hd.actualBoundBands},actualR67HousingArchitecture:hd};}")
out.mkdir(parents=True,exist_ok=True);p=out/'compatibility-parallel-scene-r67-paid-plaster.mjs';p.write_text(s)
if out.resolve()!=Path(__file__).with_name('runtime').resolve():shutil.copy2(Path(__file__).with_name('runtime')/'architecture-pbr-r67-paid-plaster.mjs',out/'architecture-pbr-r67-paid-plaster.mjs')
print(hashlib.sha256(p.read_bytes()).hexdigest())
