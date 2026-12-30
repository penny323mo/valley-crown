// Explicit native-canvas-only bridge, never installs the old /1 renderer.
// These exact future export/route evidence pins must be filled by real
// qualified publication work; empty pins intentionally prohibit activation.
export const PROTOCOL='vc-r51-native-spacing-render/1';
export const PROFILE='vc-r51-spacing-four/1';
export const MODEL='vc-r50-timber-reserved-contacts/1';
export const GEOMETRY='v15_civic_crossroads_4p_geometry_v1';
export const NATIVE_MODEL='v17_civic_crossroads_timber_model_4p_v1';
export const HOST='ValleyCrownSpacingRenderBridge';
export const QUALIFIED_PACK_SHA256='';
export const QUALIFIED_ROUTE_PROOF_SHA256='';
const SHA=/^[0-9a-f]{64}$/;
const obj=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
const integer=x=>Number.isSafeInteger(x);
const point=x=>Array.isArray(x)&&x.length===2&&x.every(Number.isFinite);
const cell=x=>point(x)&&x.every(integer)&&Math.max(Math.abs(x[0]),Math.abs(x[1]))<128;
const index=([x,y])=>(y+128)*257+x+128;
const decode=x=>{
  if(typeof x!=='string'||x.length>100000)throw Error('fog size');
  const raw=atob(x);
  if(raw.length!==257*257)throw Error('fog size');
  return raw;
};
export function validateSpacingPacket(p) {
  if(!obj(p)||p.schema!==PROTOCOL||!integer(p.session)||!integer(p.sequence)||p.sequence<0||typeof p.active!=='boolean')return false;
  if(!p.active)return p.session===0&&Object.keys(p).every(k=>['schema','session','sequence','active'].includes(k));
  if(p.session<=0||p.lineage!==51||!integer(p.tick)||p.tick<0||p.seat!==0||!obj(p.spacing_authority)||!obj(p.terrain)||!obj(p.hud))return false;
  const a=p.spacing_authority,t=p.terrain;
  if(a.profile!==PROFILE||a.model!==MODEL||a.native_model_identity!==NATIVE_MODEL||a.geometry!==GEOMETRY||a.count!==4||a.coordinate_space!=='square_xy'||a.native_direct_scene!==true||a.native_canvas_required!==true||a.host_native_draw_lease!==false||a.save_mode!=='fresh_only_codec_unqualified')return false;
  if(t.width!==257||t.radius!==128||t.hex!==false||Math.abs(t.cell_m-.85)>1e-6)return false;
  try {
    const current=decode(t.current_b64),seen=decode(t.explored_b64),known=decode(t.known_terrain_b64);
    const visible=c=>cell(c)&&current.charCodeAt(index(c))>0;
    for(let i=0;i<known.length;i++){
      const x=i%257-128,y=Math.floor(i/257)-128;
      const k=known.charCodeAt(i);
      if(Math.max(Math.abs(x),Math.abs(y))>=128){if(k!==255)return false;}
      else if(!seen.charCodeAt(i)){if(k!==0||current.charCodeAt(i)>0)return false;}
      else if(![1,2,3].includes(k))return false;
    }
    for(const key of ['actors','sites','keeps','stocks','flags']){
      if(!Array.isArray(p[key]))return false;
      for(const row of p[key]){
        if(!obj(row)||!visible(row.cell)||!integer(row.id)||row.id<0||'path' in row||'goal' in row||'traffic_states' in row)return false;
        if(key==='sites'&&(!Array.isArray(row.footprint)||!row.footprint.length||!row.footprint.every(visible)))return false;
        if(key==='actors'){
          const w=row.cell_world;
          if(!Array.isArray(w)||w.length!==3||!w.every(Number.isFinite)||Math.abs(w[0]-row.cell[0]*.85)>1e-4||Math.abs(w[1])>1e-5||Math.abs(w[2]-row.cell[1]*.85)>1e-4)return false;
        }
      }
    }
    if(!Array.isArray(p.hud.selected)||!p.hud.selected.every(id=>p.actors.some(x=>x.id===id&&x.seat===0))||!integer(p.hud.facility)||p.hud.facility!==-1&&!p.sites.some(x=>x.id===p.hud.facility&&x.owner===0))return false;
    if(!Array.isArray(p.hud.lifecycle_commands)||p.hud.lifecycle_commands.some(x=>['request_save','confirm_save','cancel_save','resume_external_renderer'].includes(x.action)))return false;
    if(['native_draw_budget','native_viewport_recovery','traffic_states','six_authority'].some(k=>k in p))return false;
  } catch {return false;}
  return true;
}
// Pure source fixture/independent validator; no DOM or old decoder integration.
export function createSpacingReadback() {
  let latest=null,request=null,serial=0,lastSession=0,lastSeq=-1,inactive=true;
  return {
    attach(cb){if(typeof cb!=='function')throw Error('missing actual native callback');request=cb;latest=null;serial=0;lastSession=0;lastSeq=-1;inactive=true;},
    detach(){request=null;latest=null;serial=0;lastSession=0;lastSeq=-1;inactive=true;},
    receive(raw){
      if(typeof raw!=='string'||raw.length>2*1024*1024)return false;
      let message;try{message=JSON.parse(raw);}catch{return false;}
      if(!obj(message)||message.schema!==PROTOCOL||!validateSpacingPacket(message.snapshot))return false;
      const p=message.snapshot;
      if(!p.active){latest=p;inactive=true;return true;}
      if(p.session<lastSession||(p.session===lastSession&&(inactive||p.sequence<=lastSeq)))return false;
      if(p.session!==lastSession){lastSession=p.session;serial=0;}
      lastSeq=p.sequence;inactive=false;latest=p;return true;
    },
    read(){return latest&&structuredClone(latest);},
    // No automatic retries. UI/gesture origin must supply actual current
    // native logical coordinates or a current native button token.
    sendCurrent(type,fields={}){
      if(!request||!latest?.active||!obj(fields))return false;
      const keys={world_tap_px:['at'],world_box_px:['a','b'],camera:['pan','zoom'],command:['token'],lifecycle:['token']}[type];
      if(!keys||Object.keys(fields).length!==keys.length||!keys.every(k=>Object.hasOwn(fields,k)))return false;
      if(type==='command'&&!latest.hud.commands?.some(x=>x.token===fields.token))return false;
      if(type==='lifecycle'&&!latest.hud.lifecycle_commands?.some(x=>x.token===fields.token))return false;
      if(type!=='lifecycle'&&!latest.input_allowed)return false;
      const q={schema:PROTOCOL,type,session:latest.session,sequence:latest.sequence,request_id:++serial,...fields};
      request(JSON.stringify(q));return true;
    }
  };
}
export function installSpacingHost(target,verifiedPackReceipt) {
  // Loader must calculate actual fetched pack SHA-256 before invoking this
  // after a future exact manifest+native scene qualification. No override.
  if(!SHA.test(QUALIFIED_PACK_SHA256)||!SHA.test(QUALIFIED_ROUTE_PROOF_SHA256))return {ok:false,reason:'native_pack_and_route_unqualified'};
  if(!obj(verifiedPackReceipt)||verifiedPackReceipt.actualSha256!==QUALIFIED_PACK_SHA256||verifiedPackReceipt.routeProofSha256!==QUALIFIED_ROUTE_PROOF_SHA256)return {ok:false,reason:'actual_pack_or_route_mismatch'};
  if(!target||target[HOST])return {ok:false,reason:'host_already_present_or_missing'};
  const adapter=createSpacingReadback();
  target[HOST]={enabled:true,protocol:PROTOCOL,profile:PROFILE,model:MODEL,geometry:GEOMETRY,nativeCanvasRequired:true,attach:adapter.attach,detach:adapter.detach,receive:adapter.receive,read:adapter.read,sendCurrent:adapter.sendCurrent};
  // No native canvas style, cull, viewport or draw control is ever touched.
  return {ok:true,host:target[HOST]};
}
