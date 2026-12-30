/** Independently scheduled actual CC0 source material admission using the
 * verified R54 loaders, not the four-player scene or its native model gate.
 * Future staging places this adjacent to exactly pinned R54 modules. */
import {loadHDGroundSet,loadHDWallSet,disposeHDTextures} from './hd-material-sources-r54.mjs';
import {isDuelHDSourceFrame,currentOpeningArtPlan} from './duel-hd-frame-r61.mjs';
const need=(v,m)=>{if(!v)throw Error('R61 duel materials HOLD: '+m)};
export async function prepareDuelHDOpening({T,adapter,assetBase,mode,onStage=()=>{}}){
 need(mode==='full-2k'||mode==='mobile-balanced-2k-diffuse','explicit resolution mode');
 const start=adapter.latest;need(isDuelHDSourceFrame(start),'exact live duel source required');
 const base=new URL(assetBase,location.href);
 need(base.origin===location.origin&&base.pathname.endsWith('/')&&!base.search&&!base.hash,'same-origin pinned source directory');
 const preset=mode==='full-2k'?'full':'balanced';
 let closed=false,ground=null,wall=null;
 const same=()=>{const f=adapter.latest;need(!closed&&isDuelHDSourceFrame(f)&&f.session===start.session&&f.sequence>=start.sequence&&!document.hidden,'native live duel source absent');return f};
 const pinned=async(_,row)=>{same();const u=new URL(row.file,base);need(u.origin===base.origin&&u.href.startsWith(base.href)&&!u.search&&!u.hash,'source path');const r=await fetch(u,{cache:'no-store',redirect:'error'});need(r.ok&&r.url===u.href,'source get');return r.arrayBuffer()};
 const cleanup=()=>{closed=true;disposeHDTextures(ground?.textures);disposeHDTextures(wall?.textures);ground=wall=null};
 try{
  // Ground and castle finish are opening assets, independent of paid
  // production art. Native remains fully visible while staged work runs.
  onStage({stage:'ground',phase:'started'});
  ground=await loadHDGroundSet({T,assetBase:base.href,preset,pinned});same();
  onStage({stage:'ground',phase:'settled',proof:ground.proof});
  onStage({stage:'castle_wall',phase:'started'});
  wall=await loadHDWallSet({T,assetBase:base.href,preset,pinned});same();
  onStage({stage:'castle_wall',phase:'settled',proof:wall.proof});
  return {sourceOnly:true,canReplaceNative:false,ground,wall,latestPlan:()=>currentOpeningArtPlan(same()),dispose:cleanup};
 }catch(e){cleanup();throw e;}
}
