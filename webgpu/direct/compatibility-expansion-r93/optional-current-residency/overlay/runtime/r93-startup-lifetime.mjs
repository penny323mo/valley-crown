/** Optional Three-owned resources only. Native viewport and simulation never
 * altered here. Rollback at actual creator boundary, never fake GPU status. */
export function makeStartupRollback(emit=()=>{}){
 let done=false;const steps=[];
 return {own(label,disposer){if(done||typeof disposer!=='function')throw Error('R93 invalid startup ownership '+label);steps.push({label,disposer});},commit(){done=true;steps.length=0;},rollback(reason){if(done)return;done=true;const failures=[],disposed=[];for(const x of steps.reverse())try{x.disposer();disposed.push(x.label)}catch(e){failures.push({label:x.label,reason:String(e)})}steps.length=0;emit({kind:'r93-optional-startup-rollback',reason:String(reason),disposed,failures,actualGpuFreedUnmeasured:true});}};
}
export async function sequentialOwned(factories,dispose,check=()=>{}){
 const values=[];
 try{for(const factory of factories){check();values.push(await factory());check();}return values;}
 catch(e){for(const v of values.reverse())try{dispose(v)}catch{}throw e;}
}
export function disposeOptionalContext(renderer,canvas,nativeCanvas){
 if(!renderer||!canvas||!nativeCanvas||canvas===nativeCanvas||renderer.domElement!==canvas)throw Error('R93 renderer ownership not exact; native context untouched');
 const gl=renderer.backend?.gl??renderer.backend?.context;
 let error=null;try{renderer.dispose()}catch(e){error=e;}
 // Only the separately constructed optional canvas/context, never native.
 if(gl?.canvas===canvas&&!gl.isContextLost?.())try{gl.getExtension('WEBGL_lose_context')?.loseContext()}catch(e){error??=e;}
 if(error)throw error;
}
export function disposeBitmapTexture(t){if(!t)return;const b=t.image;try{t.dispose()}finally{b?.close?.();}}
