"use strict";
// Source-only strict current typed Save comparison. Input actual confirmed
// disposable browser save bytes, verified by existing strict inspector first.
// Never reads real user saves, mutates state, or claims a browser run.
const fs=require("node:fs"),zlib=require("node:zlib"),assert=require("node:assert/strict"),crypto=require("node:crypto");
const H=x=>crypto.createHash("sha256").update(x).digest("hex"),eq=assert.deepEqual;
function untag(v){if(typeof v==="boolean"||typeof v==="string")return v;assert(Array.isArray(v)&&typeof v[0]==="string");switch(v[0]){
 case "i":assert(v.length===2&&/^-?\d+$/.test(v[1]));assert(Number.isSafeInteger(+v[1]));return +v[1];
 case "f":assert(v.length===2&&/^[0-9a-f]{16}$/.test(v[1]));{const n=Buffer.from(v[1],"hex").readDoubleLE(0);assert(Number.isFinite(n));return n;}
 case "n":assert(v.length===2&&typeof v[1]==="string");return v[1];
 case "v":assert(v.length===3&&v.slice(1).every(x=>/^-?\d+$/.test(x)&&Number.isSafeInteger(+x)));return v.slice(1).map(Number);
 case "a":return v.slice(1).map(untag);
 case "d":{const d=Object.create(null);for(const e of v.slice(1)){assert(Array.isArray(e)&&e.length===2);const k=untag(e[0]);assert(typeof k==="string"||Number.isSafeInteger(k)||(Array.isArray(k)&&k.length===2&&k.every(Number.isSafeInteger)));const key=Array.isArray(k)?"@vec:"+k.join(","):String(k);assert(!Object.hasOwn(d,key));d[key]=untag(e[1]);}return d;}
 default:throw Error("Unknown exact typed codec tag "+v[0]);}}
function model(raw,n,v,inspectVersion){
 const row=inspectVersion(raw,n,v);for(const x of [1,2,3])if(x!==v)assert.throws(()=>inspectVersion(raw,n,x));
 // Nested canonical envelopes and all SHA are already independently checked by the frozen parser.
 const o=JSON.parse(raw),view=JSON.parse(zlib.inflateSync(Buffer.from(o.z,"base64"),{maxOutputLength:8*1024*1024}).toString("utf8")),body=JSON.parse(view.body),session=JSON.parse(body.session),sessionData=JSON.parse(session.body),wire=JSON.parse(sessionData.model),m=untag(JSON.parse(wire.payload));
 assert.equal(m.count,n);assert.equal(m.ticks,row.ticks);assert.equal(m.players[0].seat,0);eq(m.players[0].bank,row.player0Bank);eq(m.players[0].deposited,row.deposited);return {row,m};
}
const own=x=>x.m.players[0],sites=x=>x.m.sites.map((s,index)=>({index,...s})).filter(s=>s.owner===0);
const identities=x=>sites(x).map(s=>[s.index,s.kind,s.pos,s.owner,s.legacy_pad,s.paid_pad,s.ruined]);
function debit(a,b){return own(a).bank.map((v,i)=>{const d=own(b).deposited[i]-own(a).deposited[i];assert(Number.isSafeInteger(d)&&d>=0);return v+d-own(b).bank[i]});}
function unchangedAncillary(a,b){
 const x=own(a),y=own(b);for(const k of ["pledges","age","age_ready","guild_ready","guild_site","charter_choice","charter_pending","charter_site","charter_ready"])eq(x[k],y[k]);
 eq(a.row.ownFlags.map(f=>f.index),b.row.ownFlags.map(f=>f.index));eq(identities(a),identities(b));eq(x.worker_ids,y.worker_ids);assert(a.row.ticks<=b.row.ticks);
}
function paidTrain(beforeRaw,queueRaw,completeRaw,n,v,siteId,inspectVersion){
 const a=model(beforeRaw,n,v,inspectVersion),b=model(queueRaw,n,v,inspectVersion),c=model(completeRaw,n,v,inspectVersion);
 assert(a.row.ticks<b.row.ticks&&b.row.ticks<c.row.ticks);unchangedAncillary(a,b);unchangedAncillary(b,c);
 const get=(x)=>x.m.sites[siteId],old=get(a),queued=get(b),done=get(c);
 assert(old&&queued&&done&&[old,queued,done].every(x=>x.owner===0&&x.kind==="barracks"&&x.done&&x.hp>0&&!x.ruined&&x.paid_pad&&!x.legacy_pad));
 eq(old.queue,[]);assert.equal(queued.queue.length,1);assert.equal(queued.queue[0].kind,"spear");assert(queued.queue[0].left>=0);eq(done.queue,[]);
 eq(own(a).troop_ids,own(b).troop_ids);assert.equal(own(c).troop_ids.length,own(b).troop_ids.length+1);
 const [id]=own(c).troop_ids.filter(x=>!own(b).troop_ids.includes(x));assert(Number.isSafeInteger(id)&&!own(b).troop_ids.includes(id));assert.equal(c.m.people[id].kind,"spear");assert.equal(c.m.people[id].seat,0);assert(c.m.people[id].hp>0);
 const others=x=>sites(x).filter(s=>s.index!==siteId).map(s=>[s.index,s.queue]);eq(others(a),others(b));eq(others(b),others(c));
 eq(debit(a,b),[30,20,0]);eq(debit(b,c),[0,0,0]);
 return {scope:"actual typed raw Save proof of one paid spear queue and one created own spear, requires separate actual raw command screenshot/renderer evidence",siteId,newActorId:id,queueKind:"spear",fee:debit(a,b),completionExtraFee:debit(b,c),typed:[a.row.storageSha256,b.row.storageSha256,c.row.storageSha256],ticks:[a.row.ticks,b.row.ticks,c.row.ticks],actualRawBrowserInputStillRequired:true,publish:false};
}
function directContext(beforeRaw,afterRaw,n,v,kind,actorId,targetId,inspectVersion){
 const a=model(beforeRaw,n,v,inspectVersion),b=model(afterRaw,n,v,inspectVersion);assert(a.row.ticks<b.row.ticks);
 const x=a.m.people[actorId],y=b.m.people[actorId];assert(x&&y&&x.seat===0&&y.seat===0&&y.hp>0&&x.kind===y.kind);
 if(kind==="gather"){
  const t=a.m.stock[targetId],u=b.m.stock[targetId];assert(t&&u&&t.id===targetId&&t.left>0&&u.kind===t.kind&&u.left>=0&&u.left<=t.left&&eq(t.pos,u.pos));assert(x.kind==="worker"&&(x.job!==targetId||x.mode!=="gather")&&y.mode==="gather"&&y.job===targetId);
  return {scope:"actual typed context gather assignment (not full deposit or sole worker contribution)",actorId,targetId,targetKind:t.kind,beforeMode:x.mode,beforeJob:x.job,afterMode:y.mode,afterJob:y.job,actualRawBrowserInputStillRequired:true,publish:false};
 }
 if(kind==="attack"){
  const t=a.m.people[targetId];assert(t&&t.hp>0&&t.seat!==0&&a.m.players[t.seat].team!==own(a).team);
  assert(x.kind!=="worker"&&y.attack?.id===targetId&&x.attack?.id!==targetId&&typeof y.attack.kind==="string");
  return {scope:"actual typed context attack target assignment, not kill or damage claim",actorId,targetId,attackKind:y.attack.kind,actualRawBrowserInputStillRequired:true,publish:false};
 }
 throw Error("unknown exact contextual action");
}
module.exports={paidTrain,directContext,decodeExactModel:model};
