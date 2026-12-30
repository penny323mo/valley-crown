/** Offline-tested source experiment. Integrate only in future exact stage.
 * Input pack is the exact boot-verified ArrayBuffer, never a network fallback.
 * No gameplay data, arbitrary file access, global fetch interception or mutation.
 * Asset rows remain exact SHA/path/length authenticated by original HD loader.
 */
const need=(ok,msg)=>{if(!ok)throw Error('R84 shared PCK asset HOLD: '+msg)};
const HEX=/^[a-f0-9]{64}$/;
const safe=p=>typeof p==='string'&&p.startsWith('hd-material-r54/')&&p.split('/').every(x=>x&&x!=='.'&&x!=='..'&&!x.includes(':')&&!x.includes(String.fromCharCode(92)));
const sha=async(b,subtle)=>Array.from(new Uint8Array(await subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
/** create small independent Blobs to avoid retaining entire 101MB ArrayBuffer.
 * common-only caps retained bytes to three shared diffuse maps; balanced
 * can opt in to all seven exact sources. Existing HTTP loader remains exact
 * for unavailable/unretained assets, not a quality fallback.
 */
export function createSharedPckReader({pack,index,verifiedPackSha256,assetRoot,retainModes=['full','balanced'],subtle=globalThis.crypto?.subtle}){
 need(pack instanceof ArrayBuffer&&index?.schema==='vc-r84-shared-pck-image-index/1'&&HEX.test(index.pack_sha256)&&index.pack_sha256===verifiedPackSha256&&index.pack_bytes===pack.byteLength&&Number.isSafeInteger(index.directory_offset)&&index.directory_offset>112&&index.directory_offset<pack.byteLength&&subtle,'exact verified pack/index identity');
 const base=new URL(assetRoot);need(base.origin!=='null'&&base.pathname.endsWith('/')&&!base.search&&!base.hash,'canonical asset root');
 need(Array.isArray(retainModes)&&retainModes.length>0&&retainModes.every(x=>x==='full'||x==='balanced'),'explicit retention mode');
 const view=new DataView(pack),magic=view.getUint32(0,true);
 need(magic===0x43504447&&view.getUint32(4,true)===3&&view.getUint32(8,true)===4&&view.getUint32(12,true)===6&&view.getUint32(16,true)===3&&view.getUint32(20,true)===2&&Number(view.getBigUint64(32,true))===index.directory_offset,'exact supported PCK header'); 
 const dataBase=Number(view.getBigUint64(24,true));need(dataBase>=40&&dataBase<index.directory_offset,'exact native data extent');
 const entries=new Map(),keys=new Set();let retained=0,readBytes=0,released=false;
 need(Array.isArray(index.rows)&&index.rows.length>0&&index.rows.length<=32,'bounded exact source entries');
 for(const r of index.rows){
  need(safe(r.asset_path)&&!keys.has(r.asset_path)&&HEX.test(r.sha256)&&Number.isSafeInteger(r.offset)&&Number.isSafeInteger(r.bytes)&&r.offset>=dataBase&&r.bytes>0&&r.bytes<=12000000&&r.offset+r.bytes<=index.directory_offset&&r.pck_path?.startsWith('art/native-')&&Array.isArray(r.modes)&&r.modes.length>0&&r.modes.every(x=>x==='full'||x==='balanced'),'exact manifest row');
  keys.add(r.asset_path);
  if(!r.modes.some(x=>retainModes.includes(x)))continue;
  // Blob source copies only this byte range. No full pack closure retained.
  const b=new Blob([new Uint8Array(pack,r.offset,r.bytes)]);
  entries.set(r.asset_path,{sha256:r.sha256,bytes:r.bytes,blob:b});
  retained+=r.bytes;
 }
 need(retained<=24*1024*1024,'bounded retained exact image bytes');
 return Object.freeze({
  async read(assetBase,row){
   if(released)return null;
   const b=new URL(assetBase);need(b.href===base.href,'exact same verified asset root');
   need(safe(row?.file)&&HEX.test(row.sha256)&&Number.isSafeInteger(row.bytes),'exact requested image row');
   const r=entries.get(row.file);if(!r)return null;
   need(row.sha256===r.sha256&&row.bytes===r.bytes,'no mismatched shared row fallback');
   const actual=await r.blob.arrayBuffer();
   need(actual.byteLength===row.bytes&&await sha(actual,subtle)===row.sha256,'exact actual shared payload byte identity');
   readBytes+=actual.byteLength;return actual;
  },
  diagnostics(){return Object.freeze({retainedBytes:released?0:retained,actualExactSharedBytesServed:readBytes,retainedCount:entries.size,released});},
  dispose(){entries.clear();released=true;}
 });
}
