// Detached exact old/new source parity; NOT real browser/native simulation.
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {mkdtemp,copyFile,symlink,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=process.argv[2]||'/tmp/vc-r41-qualified/package';
const base=join(root,'runtime'),dir=await mkdtemp(join(tmpdir(),'vc42-ground-'));
try{
 const here=dirname(fileURLToPath(import.meta.url));
 for(const f of ['actual-topology.mjs','compatibility-native-ground-r16.mjs','compatibility-native-ground-buffers-r16.mjs'])await symlink(join(base,f),join(dir,f));
 await copyFile(join(here,'compatibility-r42-native-ground-cache.mjs'),join(dir,'compatibility-r42-native-ground-cache.mjs'));
 const T=await import(pathToFileURL(join(root,'vendor/three/build/three.module.js')));
 const {createR20GroundCache:old}=await import(pathToFileURL(join(base,'compatibility-r20-native-ground-cache.mjs')));
 const {createR20GroundCache:modern}=await import(pathToFileURL(join(dir,'compatibility-r42-native-ground-cache.mjs')));
 const W=257,R=128;const ix=(q,r)=>(r+R)*W+q+R;
 function snapshot(session, seq, currentMode, expanded=false){
  const current=new Uint8Array(W*W),explored=new Uint8Array(W*W),known=new Uint8Array(W*W);
  for(let q=-R;q<=R;q++){known[ix(q,-R)]=255;known[ix(q,R)]=255;}for(let r=-R;r<=R;r++){known[ix(-R,r)]=255;known[ix(R,r)]=255;}
  for(let r=-35;r<=35;r++)for(let q=-42;q<=42;q++){
   if(q*q/42**2+r*r/35**2>1)continue;
   let i=ix(q,r);known[i]=1+Math.abs((q*79+r*83)%3);explored[i]=1;current[i]=+(Math.abs(q-currentMode*5)<25&&Math.abs(r+currentMode*2)<31);
  }
  if(expanded){const i=ix(50,0);known[i]=2;explored[i]=1;current[i]=1;}
  return {session,sequence:seq,active:true,lineage:3,seat:0,settlement_authority:{schema:'vc-r183-settlement-authority/1',eligible:true},terrain:{hex:false,width:W,radius:R,cell_m:.85,current,explored,known}};
 }
 const a=old(T),b=modern(T);const rows=[];let ap=null,bp=null;
 function same(s,label){const aa=a.rebuild(s),bb=b.rebuild(s);let x=aa.geometry,y=bb.geometry;
  for(const k of ['knownCells','triangles','unknownRendered','flatLogicalGround','nativeMapGeometry','groupCells'])assert.deepEqual(bb[k],aa[k]);
  for(const k of ['position','normal','uv','vcCell'])assert.deepEqual(y.getAttribute(k).array,x.getAttribute(k).array);
  assert.deepEqual(y.index.array,x.index.array);assert.deepEqual(y.groups,x.groups);
  assert.equal(x===ap,y===bp);ap=x;bp=y;
  const proof=bb.actualR20GroundTopology.actualR42KnownCellRegroup;
  rows.push({label,known:bb.knownCells,triangles:bb.triangles,...proof,allTypedAttributesIndexGroupsCountsEqual:true});
 }
 same(snapshot(1,1,0),'initial');same(snapshot(1,2,1),'current moved');same(snapshot(1,3,-1),'current reversed');same(snapshot(1,4,2,true),'known growth');same(snapshot(1,5,0,true),'current after growth');same(snapshot(2,1,0,true),'session reset');same(snapshot(2,2,1,true),'current after session reset');
 const malformed=snapshot(2,3,1,true);malformed.terrain.current[ix(90,90)]=1;assert.throws(()=>a.rebuild(malformed),/hidden current data/);assert.throws(()=>b.rebuild(malformed),/hidden current data/);
 a.clear();b.clear();same(snapshot(2,4,1,true),'clear forces rebuild');
 console.log(JSON.stringify({detached:true,realNativeBrowser:false,exactCases:rows.length+1,checks:rows,malformedHiddenCurrentRejectedBoth:true,scope:'4P source parity only; no FPS or hold claim'},null,2));
}finally{await rm(dir,{recursive:true,force:true});}
