#!/usr/bin/env python3
from pathlib import Path
import hashlib,sys,shutil
src,out=map(Path,sys.argv[1:3]);out.mkdir(parents=True,exist_ok=True)
i=src/'compatibility-parallel-interaction-r71-semantic.mjs';h=src/'compatibility-parallel-host-r71-semantic.mjs'
assert hashlib.sha256(i.read_bytes()).hexdigest()=='b9014851a2197bfec07f592575e920d3db4f2db0d8d52002062b9ed1aa1e5116'
assert hashlib.sha256(h.read_bytes()).hexdigest()=='160dc611530ade4d062c0ac5dbde01146ee9f648d88a8ae8b8b69b620ae49dc4'
s=i.read_text()
def one(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a));s=s.replace(a,b)
one("import {SEMANTIC,exactSemanticProfile,isSemanticIntent,wireSemantic,exactSemanticAck} from './parallel-semantic-request-r71.mjs';","import {SEMANTIC,exactSemanticProfile,isSemanticIntent,wireSemantic,exactSemanticAck} from './parallel-semantic-request-r73.mjs';\nimport {diagnoseCurrentAim} from './parallel-current-classifier-aim-r73.mjs';")
one("type:request.type,requestSchema:request.schema,semanticRequest:semantic?copy(request):null,token:rest.token??null,at:rest.at??null,","type:request.type,requestSchema:request.schema,semanticRequest:semantic?copy(request):null,token:rest.token??null,at:request.at??rest.at??null,")
one(" function ready(){return enabled&&!pending&&available()&&fresh(ctx(),now());}"," function ready(){return enabled&&!pending&&available()&&fresh(ctx(),now());}\n function previewAim(request){if(!ready())return {candidate:null,reason:'actual current interaction not ready'};return diagnoseCurrentAim({c:ctx(),request,now,fresh,project,ground,classifyTap,wireSemantic});}")
one("return {bind,unbind,close,requestOpen,canPresent,observe,acknowledge,pressHUD,","return {bind,unbind,close,requestOpen,canPresent,observe,acknowledge,pressHUD,previewAim,")
(out/'compatibility-parallel-interaction-r73-semantic-context.mjs').write_text(s)
s=h.read_text()
one("./compatibility-parallel-interaction-r71-semantic.mjs","./compatibility-parallel-interaction-r73-semantic-context.mjs")
one("./parallel-pack-admission-r71.mjs","./parallel-pack-admission-r73.mjs")
one("six_semantic_input_profile:'vc-r71-six-semantic-input/1'","six_semantic_input_profile:'vc-r73-six-semantic-context/1'")
one("target.ValleyCrownParallelPresentation=Object.freeze({read:()=>{","target.ValleyCrownParallelPresentation=Object.freeze({previewAim:request=>interaction.previewAim(request),read:()=>{")
(out/'compatibility-parallel-host-r73-semantic-context.mjs').write_text(s)
for n in ('parallel-semantic-request-r73.mjs','parallel-current-classifier-aim-r73.mjs'):
 if out.resolve()!=Path(__file__).with_name('runtime').resolve():shutil.copy2(Path(__file__).with_name('runtime')/n,out/n)
print('R73 exact current classifier diagnostic + semantic browser adapter source')
