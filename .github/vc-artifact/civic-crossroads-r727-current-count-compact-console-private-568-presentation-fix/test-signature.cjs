const A=require('assert/strict'),fs=require('fs'),H=b=>require('crypto').createHash('sha256').update(b).digest('hex');
const [oldPath,newPath,actualPath,out]=process.argv.slice(2),old=fs.readFileSync(oldPath,'utf8'),candidate=fs.readFileSync(newPath,'utf8'),raw=fs.readFileSync(actualPath),r=JSON.parse(raw);
const events=r.actual568ContextDiagnostic.terminal.events.filter(e=>['pointerdown','pointerup'].includes(e.type));
A.equal(events.length,2);const [down,up]=events;A(down.trusted&&up.trusted&&down.primary&&up.primary&&down.pointerId===up.pointerId&&down.sameNode&&up.sameNode);A.deepEqual(down.point,up.point);A.deepEqual(down.target,up.target);
A.equal(down.snapshot.requests.length,2);A.equal(up.snapshot.requests.length,2);A.equal(r.actual568ContextDiagnostic.terminal.sample.requests.length,2);A.deepEqual(down.snapshot.native,down.snapshot.displayed);A.deepEqual(up.snapshot.native,up.snapshot.displayed);
const fields=Object.keys(down.snapshot.native).filter(k=>JSON.stringify(down.snapshot.native[k])!==JSON.stringify(up.snapshot.native[k]));A.deepEqual(fields,r.count===2?['sequence','tick','bank']:['sequence','tick','bank','current']);A.notDeepEqual(down.snapshot.native.bank,up.snapshot.native.bank);
function extract(text,button,life=false){
 const a=text.indexOf('  function signature(s){'),b=text.indexOf('\n  const a=signature(now)',a);A(a>=0&&b>a);let expr=text.slice(a,b).trim();
 return (s,now=s,shown=s)=>new Function('harness','now','shown',`const {action,token,rect,label,life}=harness,b={getAttribute:k=>k==="aria-label"?label:null};${expr};return signature;`)({...button,life},now,shown)(s);
}
function toSnapshot(d){
 return {active:true,session:d.session,tick:d.tick,sequence:d.sequence,input_allowed:d.input,view:d.view,terrain:{current_b64:d.current,explored_b64:d.explored},hud:{commands:d.commandRows,lifecycle_state:d.life,selected:d.selected,pending:d.pending,facility:d.facility,bank:d.bank,deck_category:d.deck_category}};
}
const x=toSnapshot(down.snapshot.native),y=toSnapshot(up.snapshot.native),btn=down.target,o=extract(old,btn),n=extract(candidate,btn),checks=[];
function check(name,v){A(v,name);checks.push({name,ok:true});}
check('actual original signature rejects resource-only delivery during trusted tap',o(x)!==o(y));
check('actual fixed exact presentation-only bank/current-fog drift stays equal with actual coherent authority at each event',n(x)!==null&&n(x)===n(y));
const simulatedBankOnly=structuredClone(y);simulatedBankOnly.terrain.current_b64=x.terrain.current_b64;check('bank-only source test with current fog held exact allows presentation',n(x)===n(simulatedBankOnly));
const cp=structuredClone;
for(const prop of ['selected','pending','facility','deck_category','lifecycle_state']){
 const z=cp(x);z.hud[prop]='DIFFERENT';check('presentation changed '+prop+' rejects',n(x)!==n(z));
}
for(const prop of ['view','session','input_allowed']){
 const z=cp(x);z[prop]=prop==='input_allowed'?false:'DIFFERENT';check('presentation changed '+prop+' rejects',n(x)!==n(z));
}
const drift=cp(x);drift.terrain.current_b64=(drift.terrain.current_b64??'')+'X';check('presentation cross-event current fog change accepted only with coherent snapshot',n(x)===n(drift));check('presentation current fog native/displayed mismatch at same event rejects',n(x,x,drift)===null);
const bankDrift=cp(x);bankDrift.hud.bank=[999,999,999];check('presentation bank native/displayed mismatch at same event rejects',n(x,x,bankDrift)===null);
const explored=cp(x);explored.terrain.explored_b64=(explored.terrain.explored_b64??'')+'X';check('presentation changed explored fog rejects',n(x)!==n(explored));
for(const prop of ['token','rect','label','method','display_cost']){
 const z=cp(x);z.hud.commands[0][prop]='DIFFERENT';check('presentation changed native '+prop+' rejects',n(x)!==n(z));
}
for(const action of ['deck_close','deck_next','deck_prev','train_spear','build_barracks','attack','other_presentation']){
 const m=cp(x),q=cp(simulatedBankOnly),b={...btn,action};
 for(const a of [m,q]){a.hud.commands[0].action=action;a.hud.commands[0].method=action.startsWith('deck_')||action==='other_presentation'?'presentation_control':'grand_slot';}
 const fn=extract(candidate,b);
 check('synthetic negative/positive exact action '+action,(fn(m)===fn(q))===action.startsWith('deck_'));
}
const m=cp(x),q=cp(simulatedBankOnly),bb={...btn,action:'deck_open'};m.hud.commands[0].display_cost=q.hud.commands[0].display_cost=[0,10,0];
const fn=extract(candidate,bb);check('synthetic paid display_cost even with exact deck_open method remains bank strict',fn(m)!==fn(q));
const p=cp(m);p.hud.commands[0].display_cost=[0,12,0];check('synthetic changed paid cost remains strict',fn(m)!==fn(p));
const paidFog=cp(m);paidFog.terrain.current_b64=(paidFog.terrain.current_b64??'')+'X';check('synthetic paid exact current fog remains strict',fn(m)!==fn(paidFog));const paidExplored=cp(m);paidExplored.terrain.explored_b64=(paidExplored.terrain.explored_b64??'')+'X';check('synthetic paid explored fog remains strict',fn(m)!==fn(paidExplored));
const result={actual_source_cpu_only:true,actual_observed_receipt_sha256:H(raw),actual_old_module_sha256:H(Buffer.from(old)),actual_candidate_module_sha256:H(Buffer.from(candidate)),actual_down_tick:down.snapshot.native.tick,actual_up_tick:up.snapshot.native.tick,actual_down_bank:down.snapshot.native.bank,actual_up_bank:up.snapshot.native.bank,actual_trusted_delta_ms:up.snapshot.at-down.snapshot.at,actual_signature_changed_fields:fields,actual_no_bridge_command_sent:true,synthetic_negative_tests_only:true,public:false,checks};
fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
