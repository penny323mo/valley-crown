/** SOURCE ONLY. R48 exact 2P telemetry, independent of all four-player gates.
 * This isn't a boot/renderer admission or a public route. */
import {createDuelAuthority,PROFILE,GEOMETRY,MODEL,SAVE_MODE} from './duel-authority-r48.mjs';
const valid=new WeakSet();
const W=197,R=98,M=.85,N=W*W;
const require=(v,m)=>{if(!v)throw Error('R61 duel HD HOLD: '+m)};
const bytes=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
const exact=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
const index=([x,z])=>(z+R)*W+x+R;
const inside=([x,z])=>Number.isInteger(x)&&Number.isInteger(z)&&Math.max(Math.abs(x),Math.abs(z))<R;
const freeze=x=>{if(x&&typeof x==='object'&&!Object.isFrozen(x)){Object.values(x).forEach(freeze);Object.freeze(x)}return x};
export const DUEL_HD_SOURCE=freeze({profile:PROFILE,geometry:GEOMETRY,model:MODEL,width:W,radius:R,cellM:M,seats:[0,1],saveMode:SAVE_MODE,nativeCanvasRequired:true,rendererQualified:false,terrainPbrAdmitted:false});
export const isDuelHDSourceFrame=f=>valid.has(f);
export function createDuelHDSourceAdapter(){
 const observer=createDuelAuthority();let latest=null;
 function receive(s){
  latest=null;
  const receipt=observer.validate(s);if(!receipt.active)return null;
  const current=bytes(s.terrain.current_b64),known=bytes(s.terrain.known_terrain_b64),explored=bytes(s.terrain.explored_b64),road=bytes(s.settlement_authority.road_current_b64);
  require([current,known,explored,road].every(a=>a.length===N),'exact native square width');
  // No inferred world transform, road continuation, fog or hidden resources.
  // Current terrain materials are merely appearance, not a native PBR atlas.
  const currentCell=c=>inside(c)&&current[index(c)]!==0&&explored[index(c)]!==0;
  const cells=[];
  for(let i=0;i<N;i++)if(current[i]){const c=[i%W-R,Math.floor(i/W)-R];require(currentCell(c),'current cell');cells.push({cell:c,world:[c[0]*M,0,c[1]*M],terrain:known[i],reservedRoad:road[i]===1});}
  const clone=o=>JSON.parse(JSON.stringify(o));
  const ownRows=s.actors.filter(a=>a.seat===0),selected=s.hud.selected;
  require(ownRows.filter(a=>a.selected).every(a=>selected.includes(a.id)),'local selected rows');
  // Native HUD remains on its own canvas. No command token forwarding.
  const packet=freeze({identity:DUEL_HD_SOURCE,session:s.session,sequence:s.sequence,tick:s.tick,view:clone(s.view),cells,
    rows:clone({actors:s.actors,keeps:s.keeps,sites:s.sites,stocks:s.stocks,flags:s.flags,settlement:s.settlement_authority.rows,wood:s.stock_art_current.rows,nonwood:s.nonwood_stock_art_current.rows}),
    hud:{bank:clone(s.hud.bank),selected:clone(selected),facility:s.hud.facility,paused:s.paused,inputAllowed:s.input_allowed,winner:s.winner},
    actualNativeReceipt:receipt,sourceOnly:true,noSceneLease:true,renderCapability:'not_admitted'});
  valid.add(packet);latest=packet;return packet;
 }
 return {receive,reset(){observer.reset();latest=null},get latest(){return latest}};
}
// Opening art is available for exact native root objects only. Unknown or
// unsupported live rows HOLD; never drop an obstruction or create a stand-in.
export function currentOpeningArtPlan(f){
 require(isDuelHDSourceFrame(f),'unverified snapshot');
 const visibleSites=f.rows.sites;const issues=[];
 if(visibleSites.some(x=>!x.done))issues.push('native unpaid/paid construction source-stage proof required');
 if(visibleSites.some(x=>!f.rows.settlement.some(r=>r.key==='site:'+x.id)))issues.push('visible site lacks exact settlement mask');
 if(f.rows.keeps.some(x=>x.alive&&!f.rows.settlement.some(s=>s.key==='keep:'+x.id)))issues.push('visible keep lacks exact settlement mask');
 if(f.rows.actors.some(a=>!['worker','spear','bow'].includes(a.kind)))issues.push('unqualified actor role');
 if(f.rows.stocks.some(x=>![...f.rows.wood,...f.rows.nonwood].some(r=>r.id===x.id)))issues.push('native stock mask missing');
 // Native coordinates are used directly; no 257-grid renderer alias.
 return freeze({sourceOnly:true,canReplaceNative:false,openingInputsReady:issues.length===0,issues,
 currentLandCells:f.cells.filter(c=>c.terrain===1||c.terrain===3),nativeWater:f.cells.filter(c=>c.terrain===2),
 settlement:f.rows.settlement,actors:f.rows.actors,stocks:f.rows.stocks,flags:f.rows.flags});
}
