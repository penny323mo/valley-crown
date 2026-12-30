/* Passive actual WebGL2 render target witness. No allocation, render calls,
   context creation, model or input changes. Observe positive real draw calls on the exact actual canvas plus optional known 1280x720 or 1344x756 targets. */
function r127ObserveCurrentWebGL(gl){
 if(!gl||gl.canvas?.id!=='canvas'||window.__r127GLWitness)return;
 const targets=[[1280,720],[1344,756]],tex=new WeakMap(),rb=new WeakMap(),frames=new WeakMap();
 const out={requestedDimensions:targets,actualObservationsOnly:true,actualAllocations:[],actualFramebufferAttachments:[],actualDrawTargetObserved:false,actualDrawTarget:null,actualLastTargetDrawBrowserMs:null,actualLatestByDimensions:{},actualAnyDrawCount:0,actualAnyLastDrawBrowserMs:null,actualAnyLastDrawMethod:null,actualAnyLastDrawFramebufferDefault:null,actualAnyLastDrawKnownDimensions:null,probeErrors:[]};
 let currentDraw=null;const defaultInfo={kind:'actual_default_framebuffer',dimensions:[1280,720]};window.__r127GLWitness=out;
 const isTarget=(w,h)=>targets.some(x=>w===x[0]&&h===x[1]);
 const record=(list,value)=>{if(list.length<48)list.push(value);else if(!list.some(x=>JSON.stringify(x.dimensions)===JSON.stringify(value.dimensions)))list[list.length-1]=value};
 const wrap=(method,after)=>{
  const prior=gl[method];if(typeof prior!=='function')return;
  gl[method]=function(...args){const result=Reflect.apply(prior,this,args);try{after(args);}catch(e){record(out.probeErrors,String(e).slice(0,200));}return result;};
 };
 const markTexture=(args,w,h)=>{
  if(args[0]!==gl.TEXTURE_2D||!isTarget(w,h))return;
  const obj=gl.getParameter(gl.TEXTURE_BINDING_2D);if(!obj)return;
  tex.set(obj,{dimensions:[w,h],method:'actual_texture_allocation_call'});record(out.actualAllocations,{kind:'texture',dimensions:[w,h],browserMs:performance.now()});
 };
 wrap('texStorage2D',a=>markTexture(a,a[3],a[4]));
 wrap('texImage2D',a=>{if(a.length>=9)markTexture(a,a[3],a[4]);});
 const markRb=(a,w,h)=>{
  if(a[0]!==gl.RENDERBUFFER||!isTarget(w,h))return;
  const obj=gl.getParameter(gl.RENDERBUFFER_BINDING);if(!obj)return;
  rb.set(obj,{dimensions:[w,h],method:'actual_renderbuffer_allocation_call'});record(out.actualAllocations,{kind:'renderbuffer',dimensions:[w,h],browserMs:performance.now()});
 };
 wrap('renderbufferStorage',a=>markRb(a,a[2],a[3]));
 wrap('renderbufferStorageMultisample',a=>markRb(a,a[3],a[4]));
 wrap('bindFramebuffer',a=>{if(a[0]===gl.FRAMEBUFFER||a[0]===gl.DRAW_FRAMEBUFFER)currentDraw=a[1];});
 const attach=(a,obj,m,kind)=>{
  const alloc=obj&&m.get(obj);if(!alloc)return;
  const targetFb=a[0]===gl.READ_FRAMEBUFFER?gl.READ_FRAMEBUFFER_BINDING:gl.DRAW_FRAMEBUFFER_BINDING;
  const f=gl.getParameter(targetFb);if(!f)return;
  // The app's actual attach just returned. Do not submit extra GPU work or
  // clear error state. Evidence is observed call+object binding, not GPU read.
  const info={kind,attachment:a[1],dimensions:alloc.dimensions,browserMs:performance.now()};
  frames.set(f,info);record(out.actualFramebufferAttachments,info);
 };
 wrap('framebufferTexture2D',a=>{if(a[4]===0)attach(a,a[3],tex,'texture');});
 wrap('framebufferRenderbuffer',a=>attach(a,a[3],rb,'renderbuffer'));
 const draw=method=>wrap(method,args=>{
  // Wrapper executes only after the original real app call returns. Count
  // positive actual draw calls separately from known target allocation.
  // No extra draw, allocation, fence or error-queue calls.
  const count=args[0]===undefined?0:(method==='drawArrays'||method==='drawArraysInstanced'?args[2]:method==='drawRangeElements'?args[3]:args[1]);
  const instances=method==='drawArraysInstanced'?args[3]:method==='drawElementsInstanced'?args[4]:1;
  if(!Number.isFinite(count)||count<=0||!Number.isFinite(instances)||instances<=0)return;
  const info=currentDraw?frames.get(currentDraw):(gl.drawingBufferWidth===1280&&gl.drawingBufferHeight===720?defaultInfo:null);
  out.actualAnyDrawCount+=1;out.actualAnyLastDrawBrowserMs=performance.now();out.actualAnyLastDrawMethod=method;out.actualAnyLastDrawFramebufferDefault=currentDraw===null;out.actualAnyLastDrawKnownDimensions=info?.dimensions??null;
  if(info){const now=performance.now(),key=info.dimensions.join('x');let entry=out.actualLatestByDimensions[key];
   if(!entry||entry.kind!==info.kind||entry.attachment!==info.attachment){entry={...info,actualDrawMethod:method,drawBrowserMs:now};out.actualLatestByDimensions[key]=entry;}else{entry.actualDrawMethod=method;entry.drawBrowserMs=now;}
   out.actualLastTargetDrawBrowserMs=now;out.actualDrawTargetObserved=true;out.actualDrawTarget=entry;
  }});
 for(const method of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced','drawRangeElements'])draw(method);
}
{
const orig=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(kind,...rest){const gl=Reflect.apply(orig,this,[kind,...rest]);if(kind==='webgl2'&&gl&&this.id==='canvas'){window.__r116ActualWebGL=gl;r127ObserveCurrentWebGL(gl);}return gl;};
window.__nativeOnlyTouches=[];window.__r116PassiveInput=[];
for(const type of ['pointerdown','pointerup','pointercancel','touchstart','touchend','touchcancel'])addEventListener(type,e=>{
 const t=performance.now(),c=document.getElementById('canvas'),isPointer=type.startsWith('pointer'),p=window.ValleyCrownR90FourNativeAim??null;
 const points=isPointer?[{x:e.clientX,y:e.clientY,id:e.pointerId}]:Array.from(e.changedTouches??[],z=>({x:z.clientX,y:z.clientY,id:z.identifier}));
 // Record the DOM event first. Native snapshot callbacks are not needed to
 // observe transport delivery and cannot prevent that observation.
 const row={type,trusted:e.isTrusted,pointerType:isPointer?e.pointerType:'touch',x:points[0]?.x??null,y:points[0]?.y??null,target:e.target?.id||'',browserMs:t,points,actualDomHit:points.length>0&&points.every(z=>document.elementFromPoint(z.x,z.y)===c),actualCurrentCompact:p?{sequence:p.sequence,tick:p.tick,model_instance:p.model_instance,ageMs:t-p.published_browser_ms,ready:p.ready}:null,actualCurrentNativeScope:null};
 window.__r116PassiveInput.push(row);
 if(isPointer&&(type==='pointerdown'||type==='pointerup'))window.__nativeOnlyTouches.push(row);
 try{row.actualCurrentNativeScope=window.ValleyCrownR197NativeScope?.()??null;}catch(_){row.scopeError=true;}
},{capture:true,passive:true});
}