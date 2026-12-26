/** Exact opt-in new-only private route. Legacy host remains untouched.
 * State is a rendering capability signal, never a native input command. */
export const DRAW_PROFILE='r222-external-battle-authority-only-v1';
export function createNativeDrawLease(host){
 if(!host||host.protocol!=='vc-crossroads-render/1'||host.enabled!==true||Object.hasOwn(host,'native_draw_profile'))throw Error('HOLD explicit new-only draw host');
 host.native_draw_profile=DRAW_PROFILE;
 host.native_draw_state='preload';host.native_draw_session=0;host.native_draw_heartbeat=0;
 let lastSession=0,closed=false;
 const native=(state='native')=>{if(closed)return;host.native_draw_state=state;host.native_draw_session=0;};
 const preload=(session=0)=>{if(closed||!Number.isSafeInteger(session)||session<0)throw Error('bad native draw preload session');lastSession=session;host.native_draw_session=session;host.native_draw_state='preload';};
 // Call only AFTER actual visible and admitted Three scene renders a current
 // authoritative packet, no background marker or hidden stale renderer.
 const present=(s,e,visible)=>{
  if(closed||!visible||!s?.active||!Number.isSafeInteger(s.session)||s.session<=0||e?.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||e?.missing?.length!==0||!['webgl2','webgpu'].includes(e.actual_backend)){native('failed');return false}
  // A normal asynchronous refresh may briefly lag one authoritative packet.
  // Do not renew that lease or allow stale input; native restores on expiry.
  if(e.session!==s.session||e.sequence!==s.sequence)return false;
  if(lastSession&&lastSession!==s.session){native();return false}
  lastSession=s.session;
  host.native_draw_session=s.session;host.native_draw_heartbeat++;host.native_draw_state='presented';return true;
 };
 return {preload,present,native,dispose(){native();closed=true;delete host.native_draw_profile;delete host.native_draw_state;delete host.native_draw_session;delete host.native_draw_heartbeat;}};
}
