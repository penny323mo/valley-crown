#!/usr/bin/env python3
from pathlib import Path
import hashlib,sys,shutil
src,out=map(Path,sys.argv[1:3]);out.mkdir(parents=True,exist_ok=True)
i=src/'compatibility-parallel-interaction-r68-native-first.mjs';h=src/'compatibility-parallel-host-r68-native-first.mjs'
assert hashlib.sha256(i.read_bytes()).hexdigest()=='7935ddaab0959df4f39058b23a53b8d2e4d4212ad9d5139516012395dc296cb9'
assert hashlib.sha256(h.read_bytes()).hexdigest()=='045d027d0347a8fe8a28d446a378cbcf864ff3b817abb2e98313bd8985148a05'
s=i.read_text()
def one(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a));s=s.replace(a,b)
one("import {classifyNativeContextTap,sameTapIntent} from './compatibility-parallel-context-r53.mjs';","import {classifyNativeContextTap,sameTapIntent} from './compatibility-parallel-context-r53.mjs';\nimport {SEMANTIC,exactSemanticProfile,isSemanticIntent,wireSemantic,exactSemanticAck} from './parallel-semantic-request-r71.mjs';")
one("if(!h||typeof h.pending!=='string'","if(!exactSemanticProfile(raw)||!h||typeof h.pending!=='string'")
one("return {session:raw.session,sequence:raw.sequence,tick:raw.tick,exclusions:","return {session:raw.session,sequence:raw.sequence,tick:raw.tick,semanticInputProfile:SEMANTIC,exclusions:")
one("pending=null,seq=0,gesture=null,lastRequest=null,lastReply=null,reason=","pending=null,seq=0,gesture=null,lastRequest=null,lastReply=null,lastSemanticViolation=null,reason=")
one("const {expected,...rest}=command,request={schema:P,session:c.a.session,request_id:++seq,...rest};\n  pending={session:c.a.session,id:seq,epoch:c.epoch,sentAt:now(),sequence:c.a.sequence,tick:c.a.tick,expected};","""const {expected,...rest}=command;
  const semantic=isSemanticIntent(expected),request=semantic?wireSemantic(live,rest,expected,seq+1,ground):{schema:P,session:c.a.session,request_id:seq+1,...rest};
  if(!request)return deny('R71 semantic current intent held; no raw fallback');
  seq++;pending={session:c.a.session,id:seq,epoch:c.epoch,sentAt:now(),sequence:c.a.sequence,tick:c.a.tick,expected,semanticRequest:semantic?copy(request):null};""")
one("type:rest.type,token:rest.token??null,at:rest.at??null,","type:request.type,requestSchema:request.schema,semanticRequest:semantic?copy(request):null,token:rest.token??null,at:rest.at??null,")
one("const p=pending;pending=null;packet.accepted?counts.accepted++:counts.rejected++;","""const p=pending;
  if(p.semanticRequest&&packet.accepted===true&&!exactSemanticAck(packet,validated,p)){
   lastSemanticViolation={request_id:packet.request_id,reason:String(packet.reason??''),wire:copy(p.semanticRequest),actualAck:copy(packet.semantic_input),actualNativeSelected:copy(validated.native.selected),acceptedFlag:true};
   close('R71 accepted flag lacks exact native semantic mutation witness');return;
  }
  pending=null;packet.accepted?counts.accepted++:counts.rejected++;""")
one("reason:String(packet.reason??''),selected:validated.native.selected.slice(),camera:copy(validated.view),expected:copy(p.expected)};","reason:String(packet.reason??''),selected:validated.native.selected.slice(),camera:copy(validated.view),expected:copy(p.expected),semanticInput:p.semanticRequest?copy(packet.semantic_input):null,semanticVerified:!!(p.semanticRequest&&packet.accepted&&exactSemanticAck(packet,validated,p))};")
one("reason,...counts,lastRequest:copy(lastRequest),lastReply:copy(lastReply),","reason,...counts,lastRequest:copy(lastRequest),lastReply:copy(lastReply),lastSemanticViolation:copy(lastSemanticViolation),")
(out/'compatibility-parallel-interaction-r71-semantic.mjs').write_text(s)
s=h.read_text()
one("./compatibility-parallel-interaction-r68-native-first.mjs","./compatibility-parallel-interaction-r71-semantic.mjs")
one("./parallel-pack-admission-r46.mjs","./parallel-pack-admission-r71.mjs")
one("./compatibility-parallel-scene-r67-paid-plaster.mjs","./compatibility-parallel-scene-r70-visible-priority.mjs")
one("six_authority_geometry:SIX_GEOMETRY,attach","six_authority_geometry:SIX_GEOMETRY,six_semantic_input_profile:'vc-r71-six-semantic-input/1',attach")
one("trustedPreviewOpenDirectInput:true,actualThreeInteractiveScope:","trustedPreviewOpenDirectInput:true,semanticInputProfile:inputSurface?.semanticInputProfile??null,actualThreeInteractiveScope:")
(out/'compatibility-parallel-host-r71-semantic.mjs').write_text(s)
if out.resolve()!=Path(__file__).with_name('runtime').resolve():shutil.copy2(Path(__file__).with_name('runtime')/'parallel-semantic-request-r71.mjs',out/'parallel-semantic-request-r71.mjs')
print('R71 browser-side source composed, pack admission not yet bound')
