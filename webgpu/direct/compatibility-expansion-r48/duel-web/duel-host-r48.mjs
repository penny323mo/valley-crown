/** Native canvas remains itself; this host has no renderer, command surface,
 * draw lease state, DOM pointer listeners, saves or model mutation. */
import {PROFILE,GEOMETRY,MODEL,ART_PROFILE,PROTOCOL,createDuelAuthority} from './duel-authority-r48.mjs';
import {assertDuelBootAdmission} from './duel-pack-admission-r48.mjs';
export function installDuelHost(target,admission){
 assertDuelBootAdmission(admission);
 if(!target||target.ValleyCrownRenderBridge)throw Error('HOLD_R48_DUEL distinct host only');
 const auth=createDuelAuthority();let attached=false,accepted=0,rejected=0,latest=null,fault=null;
 // The engine offers a native callback. Deliberately never retain, invoke or
 // expose it. Native canvas handles ordinary touch and controls directly.
 const host=Object.freeze({
  enabled:true,protocol:PROTOCOL,two_authority_profile:PROFILE,two_authority_geometry:GEOMETRY,two_authority_model:MODEL,art_profile:ART_PROFILE,
  attach(_ignoredCallback){if(attached){fault='duplicate attach';return false;}attached=true;return true;},
  detach(){attached=false;latest=null;fault=null;auth.reset();},
  receive(raw){
   try{
    if(!attached||typeof raw!=='string'||raw.length>2*1024*1024)throw Error('HOLD_R48_DUEL wire scope');
    const m=JSON.parse(raw);
    if(m?.schema!==PROTOCOL||m.type!=='snapshot'||Object.keys(m).length!==3||!Object.prototype.hasOwnProperty.call(m,'snapshot'))throw Error('HOLD_R48_DUEL snapshot only');
    latest=auth.validate(m.snapshot);accepted++;fault=null;
   }catch(e){latest=null;rejected++;fault=String(e?.message??e).slice(0,200);}
  },
  read(){return {attached,accepted,rejected,fault,latest:latest?{...latest}:null,mode:'native_only',canvasOwner:'Godot',nativeDrawLease:false,rendererCreated:false,commandsForwarded:0,saveTransport:false,packSha256:admission.loadedPackSha256,manifestSha256:admission.manifestSha256};}
 });
 Object.defineProperty(target,'ValleyCrownRenderBridge',{value:host,writable:false,configurable:false,enumerable:true});
 return host;
}
