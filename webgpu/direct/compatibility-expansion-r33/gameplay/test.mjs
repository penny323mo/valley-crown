import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const root=process.argv[2]?pathToFileURL(resolve(process.argv[2],'runtime')+'/'):new URL('./test-package/runtime/',import.meta.url);
const {scoutFrontier,exactScoutFrontier,drawScoutFrontiers}=await import(new URL('scout-frontier-r33.mjs',root));
const {MAPS,domain,cellIndex}=await import(new URL('actual-topology.mjs',root));
let checks=0;
const eq=(a,b,label)=>{assert.deepEqual(a,b,label);checks++;};
const ok=(a,label)=>{assert.ok(a,label);checks++;};
function fixture(count=4){
 const {radius,width,hex}=MAPS[count],t={radius,width,hex,cell_m:.85,current:new Uint8Array(width*width),explored:new Uint8Array(width*width),known:new Uint8Array(width*width).fill(255)};
 for(let r=1-radius;r<radius;r++)for(let q=1-radius;q<radius;q++)if(domain(t,q,r))t.known[cellIndex(t,q,r)]=0;
 const authority={eligible:true,actual_map_count:count,actual_map_radius:radius,actual_map_width:width,hex,coordinate_space:hex?'axial_qr':'square_xz',cell_basis_world_xz:hex?[[.85,0],[.425,.85*Math.sqrt(3)*.5]]:[[.85,0],[0,.85]],hex_subcell_strict_interior:hex};
 return {session:1,active:true,input_allowed:true,lineage:3,seat:0,hud:{lifecycle_state:'battle',pending:null},view:{focus:[0,0,0]},terrain:t,terrain_art_current:authority,settlement_authority:{schema:'vc-r183-settlement-authority/1',eligible:true}};
}
function disclose(s,c,k=1,current=true){
 const t=s.terrain,i=cellIndex(t,...c);assert.ok(i>=0);t.current[i]=Number(current);t.explored[i]=1;t.known[i]=k;
}
for(const count of [2,4,6]){
 let s=fixture(count);
 // Two far-apart current grass cells, one water, one stone, one stale.
 for(const c of [[0,0],[1,0],[20,0],[-20,0]])disclose(s,c);
 disclose(s,[0,1],2);disclose(s,[0,-1],3);disclose(s,[20,1],1,false);
 const result=scoutFrontier(s);
 eq(result.count,4,count+' visible edge count');eq(result.known,7,count+' explore count');eq(result.contacts.length,3,count+' diverse targets');
 ok(result.contacts.some(r=>r.cell[0]===20)&&result.contacts.some(r=>r.cell[0]===-20),count+' no cluster overlap');
 const pick=result.contacts[0];
 ok(exactScoutFrontier(s,s,pick),count+' current revalidation');
 let stale=fixture(count);for(const c of [[0,0],[1,0],[20,0],[-20,0]])disclose(stale,c);
 stale.session=2;eq(exactScoutFrontier(s,stale,pick),null,count+' mismatched session denied');
 stale.session=1;stale.terrain.current[cellIndex(stale.terrain,...pick.cell)]=0;eq(exactScoutFrontier(s,stale,pick),null,count+' fog stale denied');
 eq(exactScoutFrontier(s,s,{...pick,id:666}),null,count+' wrong ID denied');
 eq(scoutFrontier({...s,input_allowed:false}),null,count+' input gated');
 eq(scoutFrontier({...s,hud:{...s.hud,pending:'barracks'}}),null,count+' placement gated');
 const mock={fillText(text,x,y){this.marks.push([text,x,y]);},marks:[],save(){},restore(){},beginPath(){},arc(){},fill(){},stroke(){}};
 drawScoutFrontiers(mock,s,result,256);eq(mock.marks.length,3,count+' only admitted marks');
 ok(mock.marks.every(a=>a.slice(1).every(Number.isFinite)),count+' physical projection');
}
let s=fixture(4);const c=[127,127];disclose(s,c);
 // Outside-map is NOT fog; corner has exactly two legal neighbor cells.
 eq(scoutFrontier(s).contacts[0].unknown,2,'map edge no off-domain leak');
s=fixture(6);disclose(s,[0,0]);eq(scoutFrontier(s).contacts[0].unknown,6,'actual axial six adjacent neighbors');
s=fixture(4);disclose(s,[0,0]);for(const c of [[1,0],[-1,0],[0,1],[0,-1]])disclose(s,c,2,false);eq(scoutFrontier(s).count,0,'no unknown adjacent current ground');
s=fixture(4);disclose(s,[0,0]);const row=scoutFrontier(s).contacts[0],next=fixture(4);disclose(next,[0,0]);for(const c of [[1,0],[-1,0],[0,1],[0,-1]])disclose(next,c,2,false);eq(exactScoutFrontier(s,next,row),null,'newly explored invalidates old target');
console.log(JSON.stringify({checks,passed:checks,scope:'synthetic topology fixtures, not actual browser gameplay'}));
