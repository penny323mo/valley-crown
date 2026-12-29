/** The deck is presentation only. Native still owns every action, rectangle,
 * selection, queue, cost and exclusion. A closed deck is proved by the real
 * native reply, not by hiding DOM controls or bypassing blockedWorld().
 * One intent per confirmed new selection / training reply. User gesture wins.
 */
import {selectedCommandContext} from './contextual-command-r30.mjs';
import {captureTraining,classifyTrainingReply,exactDecodedReply} from './compatibility-command-desk-r20.mjs';
import {militarySelection} from './compatibility-direct-ground-r16.mjs';

const active=s=>s?.active===true&&s.paused!==true&&s.input_allowed===true&&s.hud?.lifecycle_state==='battle'&&!s.hud.pending&&s.hud.rally!==true&&Number.isSafeInteger(s.sequence)&&Number.isSafeInteger(s.tick);
const aliveContext=s=>active(s)?selectedCommandContext(s):null;
const requestedRow=(s,action)=>{
 if(!active(s)||!Array.isArray(s.hud.commands))return null;
 const matches=s.hud.commands.filter(c=>c.method==='presentation_control'&&['deck_open','deck_close'].includes(c.action));
 if(matches.length!==1)return null;
 const r=matches[0];
 if(r.action!==action||r.display_cost!=null||typeof r.token!=='string'||!r.token||typeof r.label!=='string'||!r.label.trim()||!Array.isArray(r.rect)||r.rect.length!==4||!r.rect.every(Number.isFinite)||r.rect[2]<=0||r.rect[3]<=0||s.hud.commands.filter(c=>c.token===r.token).length!==1)return null;
 return r;
};
const fingerprint=r=>JSON.stringify([r?.token,r?.method,r?.action,r?.label,r?.rect,r?.display_cost??null]);
const age=(s,q,wall)=>s.session===q.session&&s.sequence>=q.sequence&&s.tick>=q.tick&&s.tick-q.tick<=24&&Number.isFinite(wall)&&wall>=q.wall&&wall-q.wall<=6000;

export function createR31ContextDeck(){
 let session=null,seen=null,epoch=0,pending=null,confirmed=null;
 function cancel(){epoch++;pending=null;confirmed=null;}
 function reset(){cancel();session=null;seen=null;}
 function trackTraining(id,s,row,wall){
  // Call only after the existing trusted native control handler routed a
  // real command. No automatic training, cost inference or synthetic receipt.
  cancel();
  if(!active(s)||!Number.isSafeInteger(id)||id<=0||!Number.isFinite(wall))return;
  const training=captureTraining(s,row),context=aliveContext(s);
  if(!training||context?.kind!=='facility'||context.id!==training.site||!requestedRow(s,'deck_close'))return;
  pending={id,session:s.session,sequence:s.sequence,tick:s.tick,wall,label:row.label,previousStatus:s.hud.status,training,key:context.key};
 }
 function reply(p,live,wall){
  if(!pending||p?.request_id!==pending.id||p.session!==pending.session)return false;
  const q=pending;pending=null;
  if(!active(live)||!age(live,q,wall)||p.accepted!==true)return false;
  const decoded=exactDecodedReply(p,live),classification=decoded&&classifyTrainingReply(decoded,q),context=aliveContext(live);
  if(classification?.tone!=='success'||context?.key!==q.key||context.id!==q.training.site||!context.complete)return false;
  // A source-recognized, exact native queue report permits retracting the
  // deck. It does not prove unit creation or price when optional cost absent.
  confirmed={session:live.session,key:context.key,sequence:live.sequence,tick:live.tick,wall,requestId:q.id};
  return true;
 }
 function observe(s,ready,wall){
  if(!ready||!s?.active||!s.input_allowed||s.paused||s.hud?.lifecycle_state!=='battle'){
   if(pending||confirmed)cancel();return null;
  }
  if(session!==s.session){reset();session=s.session;}
  const context=selectedCommandContext(s),key=context?.key??null;
  const changed=key!==seen;seen=key; // One policy decision per confirmed selection.
  if(pending&&(!active(s)||!age(s,pending,wall)||key!==pending.key))pending=null;
  if(confirmed){
   const q=confirmed;confirmed=null;
   if(active(s)&&age(s,q,wall)&&key===q.key&&requestedRow(s,'deck_close')){
    return {session:s.session,key,action:'deck_close',origin:'r31-native-training-deck-collapse',requestId:q.requestId,epoch};
   }
  }
  if(!changed||!active(s)||!context)return null;
  // Combat-only units can move/attack directly, so keep battlefield open.
  // Workers, mixed groups, buildings retain normal contextual access.
  const combat=context.kind==='actor'&&!!militarySelection(s);
  const action=combat?'deck_close':'deck_open';
  if(!requestedRow(s,action))return null;
  return {session:s.session,key,action,origin:combat?'r31-native-combat-deck-collapse':'r30-native-contextual-deck',epoch};
 }
 function resolve(shown,live,intent){
  if(!intent||intent.epoch!==epoch||!active(shown)||!active(live)||shown.session!==intent.session||live.session!==intent.session||shown.sequence>live.sequence||shown.tick>live.tick)return null;
  const a=aliveContext(shown),b=aliveContext(live);
  if(!a||!b||a.key!==intent.key||b.key!==intent.key)return null;
  if(intent.origin==='r31-native-combat-deck-collapse'&&(!militarySelection(shown)||!militarySelection(live)))return null;
  const x=requestedRow(shown,intent.action),y=requestedRow(live,intent.action);
  return x&&y&&fingerprint(x)===fingerprint(y)?y:null;
 }
 return {trackTraining,reply,observe,resolve,cancel,reset};
}
