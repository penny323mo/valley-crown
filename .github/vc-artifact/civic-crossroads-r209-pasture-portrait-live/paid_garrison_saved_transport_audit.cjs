'use strict';
// Independent read-only admission for four actual confirmed raw UI save payloads;
// not a fixture writer, gameplay driver, or claim of actual evidence.
const fs=require('node:fs'),assert=require('node:assert/strict'),{inspectVersion}=require('./crossroads-slot-inspect.cjs');
const args=process.argv.slice(2);assert.equal(args.length,5);const n=+args[0];assert([2,4,6].includes(n));
const names=['before','cancelled','paid','completed'];
const rows=Object.fromEntries(args.slice(1).map((k,i)=>{const raw=fs.readFileSync(k,'utf8');for(const v of [1,2])assert.throws(()=>inspectVersion(raw,n,v));return[names[i],inspectVersion(raw,n,3)];}));
const {before:b,cancelled:c,paid:p,completed:f}=rows,eq=assert.deepEqual;
assert([b,c,p,f].every(x=>x.layoutVariant==='crossroads_timber_frontier'&&x.count===n&&x.controllerKind===b.controllerKind&&x.civicGeometry===b.civicGeometry));
assert(b.ticks<c.ticks&&c.ticks<p.ticks&&p.ticks<=f.ticks);
assert(new Set([b,c,p,f].map(x=>x.storageSha256)).size===4,'actual distinct confirmed saves required');
function actors(a,z){eq(z.workerIds,a.workerIds);eq(z.ownTroops.map(x=>[x.id,x.kind]),a.ownTroops.map(x=>[x.id,x.kind]));eq(z.ownFlags.map(x=>x.index),a.ownFlags.map(x=>x.index));eq(z.pledges,a.pledges);eq([z.age,z.ageReady],[a.age,a.ageReady]);}
function bankDebit(a,z){return a.player0Bank.map((x,i)=>{const earned=z.deposited[i]-a.deposited[i];assert(Number.isSafeInteger(earned)&&earned>=0);return x+earned-z.player0Bank[i]});}
function identities(row){return row.ownSites.map(x=>[x.index,x.kind,x.pos,x.owner,x.legacy_pad,x.paid_pad,x.ruined]);}
actors(b,c);eq(identities(c),identities(b));eq(bankDebit(b,c),[0,0,0]);
actors(c,p);assert(!c.ownSites.some(x=>x.kind==='barracks'),'fresh no prior paid barracks');
assert(p.ownSites.length===c.ownSites.length+1);const newSites=p.ownSites.filter(x=>!c.ownSites.some(y=>y.index===x.index));assert.equal(newSites.length,1);const site=newSites[0];assert(site.kind==='barracks'&&site.owner===0&&site.hp>0&&!site.ruined&&!site.legacy_pad&&site.paid_pad);
eq(identities(p).filter(x=>x[0]!==site.index),identities(c));eq(bankDebit(c,p),[0,70,0]);
actors(p,f);eq(identities(f),identities(p));const done=f.ownSites.find(x=>x.index===site.index);assert(done&&done.kind==='barracks'&&done.done&&done.hp>0&&!done.ruined&&done.remaining===0);eq(done.pos,site.pos);
eq(bankDebit(p,f),[0,0,0]);
assert(p.currentSightCount>0&&f.currentSightCount>0);
const result={status:'STRICT_TYPED_PAID_BARRACKS_SAVE_EQUATION_PASS_NEEDS_ACTUAL_UI_AND_VISUAL_RECEIPT',count:n,typedVersion:3,actualSaveRows:Object.fromEntries(names.map(k=>[k,{sha256:rows[k].storageSha256,ticks:rows[k].ticks,bank:rows[k].player0Bank,deposited:rows[k].deposited,modelSha256:rows[k].modelSha256}])),cancelNetDebit:bankDebit(b,c),paidNetDebit:bankDebit(c,p),completionNetDebit:bankDebit(p,f),site:{index:done.index,coordinate:done.pos,kind:done.kind,done:done.done,hp:done.hp,legacyPad:done.legacy_pad,paidPad:done.paid_pad},actualBrowserProof:false,artQualified:false,publish:false};
console.log(JSON.stringify(result,null,2));
