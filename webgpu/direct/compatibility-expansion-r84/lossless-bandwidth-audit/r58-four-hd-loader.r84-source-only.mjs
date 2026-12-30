import {loadHDGroundSet,loadHDWallSet,disposeHDTextures} from './hd-material-sources-r54.mjs';
import {readSharedPckAsset} from './shared-pck-runtime-registry-r84.mjs';
export {disposeHDTextures};
const need=(ok,msg)=>{if(!ok)throw Error('R58 four HD HOLD: '+msg)};
export function presetForMode(mode){
 need(mode==='full-2k'||mode==='mobile-balanced-2k-diffuse','explicit full or mobile-balanced mode required; no implicit fallback');
 return mode==='full-2k'?'full':'balanced';
}
async function pinned(assetBase,row){
 const u=new URL(row.file,assetBase);
 need(u.origin===location.origin&&!u.search&&!u.hash,'same-origin pinned source URL');
 const shared=await readSharedPckAsset(assetBase,row);if(shared!==null)return shared;
 const r=await fetch(u,{cache:'no-store',redirect:'error'});
 need(r.ok&&r.url===u.href,'source fetch exact path '+row.role);
 return await r.arrayBuffer(); // exact size/SHA checked again in R54 loadSet.
}
async function load(T,assetBase,mode,kind){
 const preset=presetForMode(mode);
 need(assetBase,'explicit source asset base');
 const result=await (kind==='ground'?loadHDGroundSet:loadHDWallSet)({T,assetBase,pinned,preset});
 try{
  need(result.pins.every(r=>r.width===(r.role.endsWith('_diff')||preset==='full'?2048:1024)),'explicit requested tier dimensions');
  return result;
 }catch(e){disposeHDTextures(result.textures);throw e;}
}
export const loadFourGround=(T,assetBase,mode)=>load(T,assetBase,mode,'ground');
export const loadFourWall=(T,assetBase,mode)=>load(T,assetBase,mode,'wall');
