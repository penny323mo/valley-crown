/** Dormant exact actual-source cavalry/armour portraits. Enable only after
 * current signed source manifest/pins and actual current product smoke.
 * Existing verified stable/worker/spear/bow/house/market/keep remains intact.
 */
import {loadVerifiedCommandPortraitsWithStable} from './verified-command-portraits-stable.mjs';
import {rolePortraitKey} from './role-portrait-map.mjs';
const C=(v,m)=>{if(!v)throw Error('HOLD actual role portrait '+m)},H=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
async function exact(base,p){C(p&&typeof p.file==='string'&&/^(?:icons\/)?[a-z0-9-]+\.(?:json|png)$/.test(p.file)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=2*1024*1024&&/^[0-9a-f]{64}$/.test(p.sha256),'exact source pin');const u=new URL(p.file,base);C(u.origin===location.origin&&u.pathname.startsWith(base.pathname),'same origin');const r=await fetch(u,{cache:'no-store',redirect:'error'});C(r.ok,'actual source HTTP');const b=await r.arrayBuffer();C(b.byteLength===p.bytes&&await H(b)===p.sha256,'exact source bytes');return b}
export async function loadVerifiedCommandPortraitsWithRoles(opts){
 const old=await loadVerifiedCommandPortraitsWithStable(opts),base=new URL(opts.assetBase,location.href),urls=new Map();
 try{
  const m=JSON.parse(new TextDecoder().decode(await exact(base,opts.rolePortraitManifestPin)));
  C(m.schema==='vc-current-two-role-portrait-source/1'&&m.private===true&&m.public===false&&m.actual_source_render===true&&m.actual_backend==='webgpu'&&m.gameplay_screenshot===false&&m.actual_browser_live_hud===false&&JSON.stringify(m.size)==='[256,256]'&&Object.keys(m.entries).sort().join('|')==='armour-team0|cavalry-team0','exact signed source manifest');
  for(const key of ['cavalry-team0','armour-team0']){
   const row=m.entries[key],p=row.proof,horse=key==='cavalry-team0';C(p.key===key&&p.actual_source_render&&p.actual_source_materials_preserved&&p.actual_backend==='webgpu'&&p.actual_gpu_queue_completed&&p.actual_source_triangles===(horse?16717:6199)&&p.actual_source_skins===(horse?6:1)&&p.actual_capture_method==='webgpu-rgba8-offscreen-readback-top-origin'&&p.actual_source_inventory_mapper&&p.actual_native_commands_unchanged&&!p.actual_browser_live_hud&&!p.gameplay_screenshot&&!p.public,'actual source role proof');
   if(horse){C(p.source.horse[1]==='50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70'&&p.source.rider[1]==='2af196b0bd7775c2480ba8a768876b9707c07766a9638fa2649224ae64078c7a'&&p.source.lance_source[1]==='735936a7d7ce50a045ed75326330ab0f1a32228ee50c3a3f1d31e5b97409b084'&&p.presentation.native_actor_id===37,'exact mounted source');}
   else C(p.source.armour[1]==='2af196b0bd7775c2480ba8a768876b9707c07766a9638fa2649224ae64078c7a'&&p.presentation.native_actor_id===49&&p.presentation.joints===17,'exact original armour source');
   const b=await exact(base,row),blob=new Blob([b],{type:'image/png'}),bitmap=await createImageBitmap(blob);C(bitmap.width===256&&bitmap.height===256,'actual source icon dimensions');bitmap.close();urls.set(key,URL.createObjectURL(blob));
  }
  return {...old,element(c,hud){const key=rolePortraitKey(c,hud);if(!key)return old.element(c,hud);const e=document.createElement('img');e.className='vc-real-command-portrait';e.src=urls.get(key);e.alt='';e.decoding='async';e.dataset.actualPortrait=key+'-current-webgpu';e.dataset.actualPortraitBackend='webgpu';e.setAttribute('aria-hidden','true');return e;},dispose(){for(const u of urls.values())URL.revokeObjectURL(u);urls.clear();old.dispose();}};
 }catch(e){for(const u of urls.values())URL.revokeObjectURL(u);urls.clear();old.dispose();throw e;}
}
