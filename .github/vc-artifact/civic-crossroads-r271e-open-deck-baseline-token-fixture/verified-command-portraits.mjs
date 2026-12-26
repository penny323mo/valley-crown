/** Explicit candidate only. Actual studio model thumbnails, never game screenshots.
 * Source/cost/token authority is entirely native, no invented command.
 */
const KEYS=['worker-team0','spear-team0','bow-team0','tevy-housing','tevy-market','tevy-keep','complete-barracks'];
const SOURCE={
 'worker-team0':'0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7',
 'spear-team0':'10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293',
 'bow-team0':'4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075',
 'tevy-housing':'af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d',
 'tevy-market':'3356ec1b33c2b2dc45aef050040de2610f4db5628009b7d46175a7ff324eeb82',
 'tevy-keep':'8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f',
 'complete-barracks':'ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9'
};
const TRI={'worker-team0':5750,'spear-team0':8545,'bow-team0':5686,'tevy-housing':10946,'tevy-market':2182,'tevy-keep':15600,'complete-barracks':4856};
const MAP=Object.freeze({
 'command:barracks':'complete-barracks','command:spear':'spear-team0','command:bow':'bow-team0',
 'grand_slot:grand_hire':'worker-team0','grand_slot:grand_house':'tevy-housing','command:grand_market_build':'tevy-market','grand_slot:grand_keep':'tevy-keep'
});
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const ck=(v,m)=>{if(!v)throw Error('HOLD_ACTUAL_PORTRAITS '+m)};
const HEX=/^[0-9a-f]{64}$/;
async function exact(base,row){
 ck(row&&typeof row.file==='string'&&/^(?:icons\/)?[a-z0-9-]+\.(png|json)$/.test(row.file)&&Number.isSafeInteger(row.bytes)&&row.bytes>0&&row.bytes<=2*1024*1024&&HEX.test(row.sha256),'asset pin');
 const url=new URL(row.file,base);ck(url.origin===location.origin&&url.pathname.startsWith(base.pathname),'external portrait path');
 const r=await fetch(url,{cache:'no-store',redirect:'error'});ck(r.ok,'asset unavailable');const b=await r.arrayBuffer();ck(b.byteLength===row.bytes&&await sha(b)===row.sha256,'actual asset SHA');return b;
}
export function commandPortraitKey(c,actualHud){
 if(!c?.token?.startsWith('button:')||typeof c.action!=='string'||typeof c.method!=='string'||typeof c.label!=='string')return null;
 if(c.label.trimStart().startsWith('取消')||c.action==='grand_house'&&actualHud?.pending==='housing'||c.action==='barracks'&&actualHud?.pending==='barracks'||c.action==='grand_market_build'&&actualHud?.pending==='market')return null;
 return MAP[c.method+':'+c.action]??null;
}
export function actualPrice(c){
 // Optional field admitted only after native actual price bridge proof; never infer
 // from label regex or model data on browser. Original native label stays verbatim.
 if(!Array.isArray(c?.display_cost)||c.display_cost.length!==3||c.display_cost.some(n=>!Number.isSafeInteger(n)||n<0)||!c.display_cost.some(Boolean)||c.label.trimStart().startsWith('取消'))return null;
 return c.display_cost.slice();
}
export async function loadVerifiedCommandPortraits({assetBase,manifestPin}){
 const base=new URL(assetBase,location.href);ck(base.origin===location.origin&&base.pathname.endsWith('/'),'local portrait directory');
 const q=JSON.parse(new TextDecoder().decode(await exact(base,manifestPin)));ck(q.schema==='vc-actual-command-portraits-v1'&&q.entries&&Object.keys(q.entries).sort().join('|')===KEYS.slice().sort().join('|'),'exact complete studio catalog');
 const urls=new Map();try{
  for(const key of KEYS){
   const r=q.entries[key];ck(r.actual_source_render===true&&r.backend==='webgl2'&&r.source_asset_sha256===SOURCE[key]&&r.source_triangles===TRI[key]&&Array.isArray(r.license_refs)&&r.license_refs.length>0,'source provenance '+key);
   const b=await exact(base,r),blob=new Blob([b],{type:'image/png'}),bitmap=await createImageBitmap(blob);ck(bitmap.width===256&&bitmap.height===256,'actual portrait pixel dimensions');bitmap.close();urls.set(key,URL.createObjectURL(blob));
  }
 }catch(e){for(const u of urls.values())URL.revokeObjectURL(u);throw e;}
 function elementFor(key){if(!key||!urls.has(key))return null;const e=document.createElement('img');e.className='vc-real-command-portrait';e.src=urls.get(key);e.alt='';e.decoding='async';e.dataset.actualPortrait=key;e.setAttribute('aria-hidden','true');return e;}
 return {element(c,hud){return elementFor(commandPortraitKey(c,hud));},selectionElement(key){const e=elementFor(key); if(!e)return null;const crop={"worker-team0":[78,26],"spear-team0":[130,46],"bow-team0":[74,30]}[key];if(crop){e.classList.add("vc-actual-selection-bust");e.style.setProperty("--vc-bust-x",(-100*crop[0]/96)+"%");e.style.setProperty("--vc-bust-y",(-100*crop[1]/96)+"%");e.dataset.actualCrop=[...crop,96,96].join(',');}return e;},dispose(){for(const u of urls.values())URL.revokeObjectURL(u);urls.clear();},manifestSha256:manifestPin.sha256};
}
