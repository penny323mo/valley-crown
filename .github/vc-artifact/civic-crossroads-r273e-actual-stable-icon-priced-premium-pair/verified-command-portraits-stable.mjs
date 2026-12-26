/** Explicit actual independent WebGPU stable studio icon. Existing seven
 * WebGL2 studio portrait catalog preserved byte-for-byte; native price
 * and action authority unchanged. No inferred actions. */
import {loadVerifiedCommandPortraits} from './verified-command-portraits.mjs';
const H=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const C=(v,m)=>{if(!v)throw Error('HOLD actual stable source portrait '+m)};
const exact=async(base,file,sha,bytes)=>{const u=new URL(file,base);C(u.origin===location.origin&&u.pathname.startsWith(base.pathname),'same origin exact source');const r=await fetch(u,{cache:'no-store',redirect:'error'});C(r.ok,'actual source HTTP');const b=await r.arrayBuffer();C((bytes==null||b.byteLength===bytes)&&await H(b)===sha,'actual source exact SHA');return b};
export async function loadVerifiedCommandPortraitsWithStable(opts){
 const old=await loadVerifiedCommandPortraits(opts),base=new URL(opts.assetBase,location.href);let url=null;
 try{
  const pb=await exact(base,'actual-stable-portrait-source-proof.json','e770a77c91ddbe1764b720d555b05b380e18ad1c78f3a2bf8dd467ab35448135',null),p=JSON.parse(new TextDecoder().decode(pb));
  C(p.schema==='vc-independent-actual-stable-transparent-portrait-pass/1'&&p.actual_backend==='webgpu'&&p.actual_source_render===true&&p.actual_offscreen_readback_gpu_pass===true&&p.actual_source_materials_preserved===true&&p.actual_gameplay_screenshot===false&&p.actual_qualified_source_glb_sha256==='5beea3d1d54f057e4713591ed72b6c7ed3c903604ee7ea6bbe14e0291778ecc0'&&p.actual_source_triangles===1411&&p.license_refs.includes('Vinish.dev CC BY 4.0')&&!p.public,'exact independent actual offscreen studio and rights');
  C(p.actual_png_sha256==='0beac8f9631a6cd39b398c496b002d3291b6bac66908f9bbdd3739cc81c62ba1'&&p.actual_png_bytes===42877,'exact source image');
  const b=await exact(base,'icons/stable-current-webgpu.png',p.actual_png_sha256,p.actual_png_bytes),blob=new Blob([b],{type:'image/png'}),bitmap=await createImageBitmap(blob);C(bitmap.width===256&&bitmap.height===256,'actual source image dimensions');bitmap.close();url=URL.createObjectURL(blob);
  return {...old,element(c,hud){
    // No replacement for cancel/pending, no fabricated command or price.
    if(c?.token?.startsWith('button:')&&c.method==='command'&&c.action==='stable'&&c.label==='馬廄'&&hud?.pending!=='stable'){
      const e=document.createElement('img');e.className='vc-real-command-portrait';e.src=url;e.alt='';e.decoding='async';e.dataset.actualPortrait='stable-current-webgpu';e.dataset.actualPortraitBackend='webgpu';e.setAttribute('aria-hidden','true');return e;
    }return old.element(c,hud);
  },dispose(){URL.revokeObjectURL(url);old.dispose()}};
 }catch(e){if(url)URL.revokeObjectURL(url);old.dispose();throw e}
}
