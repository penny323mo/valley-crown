/* Passive actual WebGL2 render target witness. No allocation, render calls,
   context creation, model or input changes. Candidate target is exact
   requested 1200x675; no assertion when engine uses another resolution. */
function r127ObserveCurrentWebGL(gl){
 if(!gl||gl.canvas?.id!=='canvas'||window.__r127GLWitness)return;
 const target=[1200,675],tex=new WeakMap(),rb=new WeakMap(),frames=new WeakMap();
 const out={requestedDimensions:target,actualObservationsOnly:true,actualAllocations:[],actualFramebufferAttachments:[],actualDrawTargetObserved:false,actualDrawTarget:null,actualLastTargetDrawBrowserMs:null,probeErrors:[]};
 let currentDraw=null,seenDraw=false;window.__r127GLWitness=out;
 const isTarget=(w,h)=>w===target[0]&&h===target[1];
 const record=(list,value)=>{if(list.length<12)list.push(value)};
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
 const draw=method=>wrap(method,_=>{if(!currentDraw)return;const info=frames.get(currentDraw);if(info){const now=performance.now();out.actualLastTargetDrawBrowserMs=now;if(!seenDraw){seenDraw=true;out.actualDrawTargetObserved=true;out.actualDrawTarget={...info,actualDrawMethod:method,drawBrowserMs:now};}}});
 for(const method of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced','drawRangeElements'])draw(method);
}
