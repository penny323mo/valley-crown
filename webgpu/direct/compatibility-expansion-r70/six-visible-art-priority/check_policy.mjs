/** Detached scheduler fixture only. No native game, HTTP, asset rendering,
 * browser, or actual source admission evidence. */
import assert from 'node:assert/strict';
import {createVisibleArtPriority} from './runtime/visible-art-priority-r70.mjs';
let rows=[],active=0,starts=[];
const pool={read(){return{rows,active,queued:0}}};
const progressive={optional(key,loader){const known=rows.find(x=>x.key===key);if(known)return known;starts.push(key);const row={key,state:'loading'};rows.push(row);active=1;return row;}};
const c=createVisibleArtPriority(pool,progressive),noop=()=>{};
const q={session:1,sequence:1,tick:1,rendered:[{id:'keep:0',actualViewportCenter:[0,0,0],centerOnScreen:true},{id:'keep:1',actualViewportCenter:[.4,.5,0],centerOnScreen:true},{id:'stock:0',actualViewportCenter:[1.2,0,0],centerOnScreen:false}]};
const scope={complete:true,input:[{id:'keep:0'},{id:'keep:1'}]};
c.begin();c.consider('keep:1','settlement:keep-court-r48',noop);c.consider('stock:0','stock:woodland-hq-r55',noop);c.consider('keep:0','settlement:warden-hall-r53',noop);
assert.deepEqual(starts,[]);c.commit(scope,q);assert.deepEqual(starts,['settlement:warden-hall-r53']);
c.begin();c.consider('keep:0','art:warden-r66:timber',noop);c.commit(scope,{...q,sequence:2});assert.equal(starts.length,1);
rows[0].state='ready';active=0;c.begin();assert.equal(c.consider('keep:0','settlement:warden-hall-r53',noop).state,'ready');
c.consider('stock:0','stock:woodland-hq-r55',noop);c.commit(scope,{...q,sequence:3});assert.equal(starts.length,1);
c.begin();c.consider('keep:0','art:warden-r66:timber',noop);c.commit({...scope,complete:false},{...q,sequence:4});assert.equal(starts.length,1);
c.begin();c.consider('keep:0','art:warden-r66:timber',noop);c.commit(scope,{...q,sequence:5});assert.deepEqual(starts,['settlement:warden-hall-r53','art:warden-r66:timber']);
console.log('detached exact-visible-priority, hall-first, one pending, offscreen and incomplete suppression policy PASS');
