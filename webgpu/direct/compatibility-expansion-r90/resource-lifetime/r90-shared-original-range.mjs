/** Original bytes only. No global fetch override, no PCK retained/copied
 * here, no automatic remote range fetch. Provider must be already verified
 * local pack storage with random read; absence uses existing exact HTTP
 * source path, not a substituted image or a second full-PCK download. */
const need=(x,m)=>{if(!x)throw Error('R90 local original source HOLD: '+m)};
const hex=/^[a-f0-9]{64}$/;
const sha=async(b,subtle)=>Array.from(new Uint8Array(await subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
export function createOnDemandOriginalReader({index,provider,assetRoot,subtle=globalThis.crypto?.subtle}){
 if(!provider)return null; // no proven local storage provider available
 need(index?.schema==='vc-r90-on-demand-original-pck-source/1'&&hex.test(index.pack_sha256)&&provider.verifiedOriginalPackSHA256===index.pack_sha256&&provider.byteLength===index.pack_bytes&&provider.localAlreadyVerified===true&&typeof provider.readRange==='function'&&subtle,'exact current original local pack provider');
 const base=new URL(assetRoot);need(base.pathname.endsWith('/')&&!base.search&&!base.hash,'canonical original asset base');
 const rows=new Map();for(const r of index.rows){need(r.asset_path.startsWith('hd-material-r54/')&&!r.asset_path.includes('..')&&!rows.has(r.asset_path)&&hex.test(r.sha256)&&Number.isSafeInteger(r.offset)&&Number.isSafeInteger(r.bytes)&&r.offset>=112&&r.bytes>0&&r.bytes<=12000000&&r.offset+r.bytes<=index.directory_offset,'exact bounded source row');rows.set(r.asset_path,r);}
 let reading=false,closed=false,served=0;
 return Object.freeze({async read(assetBase,row,{signal}={}){
  need(!closed,'provider lease closed');need(new URL(assetBase).href===base.href,'exact same asset base');
  const r=rows.get(row.file);if(!r)return null;
  need(row.sha256===r.sha256&&row.bytes===r.bytes&&!reading&&!signal?.aborted,'exact one bounded original request');
  reading=true;try{
   const b=await provider.readRange(r.offset,r.bytes,signal);
   need(!closed&&!signal?.aborted&&b instanceof ArrayBuffer&&b.byteLength===r.bytes&&await sha(b,subtle)===r.sha256,'exact actual original payload hash');
   served+=r.bytes;return b;
  }finally{reading=false}
 },diagnostics(){return {actualExactPayloadBytesServed:served,readerRetainsPackArrayBuffer:false,reading,closed,scope:'provider storage residency not measured'};},dispose(){closed=true;}});
}
