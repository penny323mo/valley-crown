import {realRiverwoodFrozen} from "./riverwood-authority.mjs";
/** R180 opt-in presentation adapter, independent of Three.js so validation can
 * run without graphics. No simulation, saves, AI, or production integration. */
export const PROTOCOL = "vc-crossroads-render/1";
const finite = n => typeof n === "number" && Number.isFinite(n);
const integer = Number.isSafeInteger;
const vector = (x,n)=>Array.isArray(x)&&x.length===n&&x.every(finite);
const assert=(ok,label)=>{if(!ok)throw new Error("bridge contract: "+label);};
const decode=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
export function validateSnapshot(s,{riverwoodFrozen=false}={}) {
  assert(s?.schema===PROTOCOL&&integer(s.session)&&integer(s.sequence)&&typeof s.active==="boolean","envelope");
  if (!s.active) return s;
  assert(s.session>0&&([2,3].includes(s.lineage)||(riverwoodFrozen&&realRiverwoodFrozen(s)))&&integer(s.tick)&&s.tick>=0&&s.seat===0,"scope");
  assert(typeof s.paused==="boolean"&&typeof s.input_allowed==="boolean"&&integer(s.winner),"match state");
  const v=s.view, t=s.terrain;
  assert(vector(v.logical_rect,4)&&v.logical_rect[2]>0&&v.logical_rect[3]>0&&vector(v.position,3)&&vector(v.focus,3)&&Array.isArray(v.basis)&&v.basis.length===3&&v.basis.every(x=>vector(x,3))&&finite(v.orthographic_size)&&v.orthographic_size>0&&[0,1].includes(v.keep_aspect)&&finite(v.near)&&finite(v.far)&&v.far>v.near,"camera");
  assert(integer(t.width)&&t.width>0&&t.width<=512&&integer(t.radius)&&finite(t.cell_m)&&t.cell_m>0,"terrain");
  const current=decode(t.current_b64), explored=decode(t.explored_b64), known=decode(t.known_terrain_b64);
  assert([current,explored,known].every(a=>a.length===t.width*t.width),"fog byte count");
  for(let i=0;i<known.length;i++) {
    assert([0,1,2,3,255].includes(known[i]),"terrain code");
    assert(!(current[i]>0&&explored[i]===0),"current/explored relation");
    assert(!(explored[i]===0&&[1,2,3].includes(known[i])),"unexplored terrain leak");
  }
  for (const list of [s.actors,s.sites,s.stocks,s.keeps,s.flags]) {
    assert(Array.isArray(list),"entity list");
    const ids=new Set;
    for(const row of list) {
      assert(integer(row.id)&&!ids.has(row.id)&&vector(row.cell,2)&&row.cell.every(integer)&&vector(row.world,3),"entity");
      ids.add(row.id);
      assert(!("goal" in row)&&!("path" in row)&&!("bank" in row),"unauthorized detail");
    }
  }
  assert(Array.isArray(s.hud.bank)&&s.hud.bank.length===3&&s.hud.bank.every(x=>integer(x)&&x>=0),"own bank");
  assert(Array.isArray(s.hud.selected)&&s.hud.selected.every(id=>s.actors.some(a=>a.id===id&&a.selected&&a.seat===0)),"selected ownership");
  assert(Array.isArray(s.hud.commands)&&s.hud.commands.every(c=>typeof c.token==="string"&&c.token.startsWith("button:")&&typeof c.action==="string"&&typeof c.label==="string"&&vector(c.rect,4)),"commands");
  if("lifecycle_state" in s.hud){
    assert(["battle","paused","confirm","saving","match_menu","map","debrief","orientation","inactive"].includes(s.hud.lifecycle_state),"actual lifecycle state");
    assert(typeof s.hud.lifecycle_label==="string"&&Array.isArray(s.hud.lifecycle_commands)&&s.hud.lifecycle_commands.every(c=>typeof c.token==="string"&&c.token.startsWith("lifecycle:")&&typeof c.action==="string"&&typeof c.label==="string"&&vector(c.rect,4)),"actual lifecycle buttons");
    assert(Array.isArray(s.hud.world_input_exclusions)&&s.hud.world_input_exclusions.every(r=>vector(r,4)&&r[2]>0&&r[3]>0),"native world exclusions");
  }
  return {...s, terrain:{...t,current,explored,known}};
}
export function worldToLogical(view, point) {
  const delta=point.map((v,i)=>v-view.position[i]);
  const dot=a=>a.reduce((sum,v,i)=>sum+v*delta[i],0);
  const [x,y,w,h]=view.logical_rect, ratio=w/h;
  const worldH=view.keep_aspect===1?view.orthographic_size:view.orthographic_size/ratio;
  const worldW=worldH*ratio;
  return [x+w*(.5+dot(view.basis[0])/worldW),y+h*(.5-dot(view.basis[1])/worldH)];
}
export function cssToLogical(view,rect,clientX,clientY) {
  const [x,y,w,h]=view.logical_rect;
  assert(rect.width>0&&rect.height>0,"CSS viewport");
  return [x+(clientX-rect.left)*w/rect.width,y+(clientY-rect.top)*h/rect.height];
}
/** Install only before opt-in development Godot load. Listener callbacks run
 * in a microtask, avoiding JS/Godot synchronous response reentrancy. */
export function installBridge(target,{onSnapshot=()=>{},onReply=()=>{},onError=()=>{},artDelta=false}={}) {
  assert(!target.ValleyCrownRenderBridge,"single host");
  let callback=null,snapshot=null,nextId=1,art=null,artDigest="",artSession=0;
  function clearArt(){art=null;artDigest="";artSession=0;host.art_cache_digest="";host.art_cache_session=0;}
  const host={
    enabled:true,protocol:PROTOCOL,art_delta:artDelta?"r188-sha256-v1":"",art_cache_digest:"",art_cache_session:0,
    attach(cb){assert(typeof cb==="function","Godot callback");callback=cb;},
    detach(){callback=null;snapshot=null;nextId=1;clearArt();queueMicrotask(()=>onSnapshot(null));},
    receive(encoded){
      try{
        const p=JSON.parse(encoded);assert(p.schema===PROTOCOL,"packet");
        let raw=p.snapshot;
        // Scope/sequence check before consuming any cached art reference.
        if(snapshot?.active&&raw?.active&&snapshot.session===raw.session&&raw.sequence<=snapshot.sequence)return;
        if(!raw?.active||raw.session!==artSession)clearArt();
        if(artDelta&&raw?.active){
          const digest=raw.terrain_art_digest,ref=raw.terrain_art_ref,full=raw.terrain_art_current;
          if(ref!==undefined){
            assert(typeof ref==="string"&&/^[a-f0-9]{64}$/.test(ref)&&digest===ref&&!full,"art reference");
            if(art&&artSession===raw.session&&artDigest===ref){
              raw={...raw,terrain_art_current:art};
            }else{
              // Fail closed on missing reference; never retain old visible
              // art. Native will observe cleared ACK and send a full packet.
              clearArt();
              raw={...raw,terrain_art_current:{schema:"vc-current-terrain-art/1",eligible:false,reason:"art cache miss awaiting authoritative full packet"}};
            }
          }else if(full?.eligible&&typeof digest==="string"&&/^[a-f0-9]{64}$/.test(digest)){
            // ACK only native-defined digest identity; renderer still
            // independently validates exact current crop and masks.
            art=structuredClone(full);Object.freeze(art);
            raw={...raw,terrain_art_current:art};
            artDigest=digest;artSession=raw.session;
            host.art_cache_digest=digest;host.art_cache_session=raw.session;
          }else clearArt();
        }
        const next=validateSnapshot(raw);
        if(snapshot&&next.active&&(!snapshot.active||next.session!==snapshot.session))nextId=1;
        snapshot=next;queueMicrotask(()=>onSnapshot(next));
        if("accepted" in p)queueMicrotask(()=>onReply(p));
      }catch(e){clearArt();queueMicrotask(()=>onError(e));}
    },
  };
  target.ValleyCrownRenderBridge=host;
  function send(type,data={}){
    assert(callback,"bridge not attached");
    if(type==="lifecycle")assert(snapshot?.active&&snapshot.hud.lifecycle_commands?.some(c=>c.token===data.token),"actual lifecycle button unavailable");
    else if(type!=="snapshot")assert(snapshot?.active&&snapshot.input_allowed,"input unavailable");
    const request_id=type==="snapshot"?0:nextId++;
    callback(JSON.stringify({...data,schema:PROTOCOL,type,session:snapshot?.session??0,request_id}));
    return request_id;
  }
  return {get snapshot(){return snapshot;},snapshotRequest:()=>send("snapshot"),tap:at=>send("tap_px",{at}),box:(a,b)=>send("box_px",{a,b}),worldTap:at=>send("world_tap_px",{at}),worldBox:(a,b)=>send("world_box_px",{a,b}),lifecycle:token=>send("lifecycle",{token}),camera:(pan,zoom)=>send("camera",{pan,zoom}),command:token=>{assert(snapshot?.hud.commands.some(c=>c.token===token),"current actual button");return send("command",{token});},dispose(){host.detach();if(target.ValleyCrownRenderBridge===host)delete target.ValleyCrownRenderBridge;}};
}
