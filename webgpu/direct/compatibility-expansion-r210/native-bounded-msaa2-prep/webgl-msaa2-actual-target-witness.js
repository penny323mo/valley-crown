/* Passive actual WebGL2 render target witness. No allocation, render calls,
   context creation, model or input changes. Observe positive real draw calls on the exact actual canvas plus optional known 1280x720 or 1344x756 targets. */
function r127ObserveCurrentWebGL(gl){
 if(!gl||gl.canvas?.id!=='canvas'||window.__r127GLWitness)return;
 const targets=[[960,540],[1008,567],[1104,621],[1200,675],[1248,702],[1344,756],[1280,720]],tex=new WeakMap(),rb=new WeakMap(),frames=new WeakMap(),frameAttachments=new WeakMap(),deletedRenderbuffers=new WeakSet();
 const out={requestedDimensions:targets,actualObservationsOnly:true,actualAllocations:[],actualFramebufferAttachments:[],actualDrawTargetObserved:false,actualDrawTarget:null,actualLastTargetDrawBrowserMs:null,actualLatestByDimensions:{},actualAnyDrawCount:0,actualAnyLastDrawBrowserMs:null,actualAnyLastDrawMethod:null,actualAnyLastDrawFramebufferDefault:null,actualAnyLastDrawKnownDimensions:null,actualCurrentMSAA2Draw:null,actualLastMSAA2Draw:null,actualMSAA2DrawCount:0,probeErrors:[]};
 let currentDraw=null;const defaultInfo={kind:'actual_default_framebuffer',dimensions:[gl.drawingBufferWidth,gl.drawingBufferHeight]};window.__r127GLWitness=out;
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
  const samples=gl.getRenderbufferParameter(gl.RENDERBUFFER,gl.RENDERBUFFER_SAMPLES);const actualW=gl.getRenderbufferParameter(gl.RENDERBUFFER,gl.RENDERBUFFER_WIDTH),actualH=gl.getRenderbufferParameter(gl.RENDERBUFFER,gl.RENDERBUFFER_HEIGHT);const format=gl.getRenderbufferParameter(gl.RENDERBUFFER,gl.RENDERBUFFER_INTERNAL_FORMAT);if(actualW!==w||actualH!==h)return;rb.set(obj,{dimensions:[w,h],method:'actual_renderbuffer_allocation_call',actualBoundObjectSamples:samples,actualBoundObjectFormat:format});record(out.actualAllocations,{kind:'renderbuffer',dimensions:[w,h],actualBoundObjectSamples:samples,actualBoundObjectFormat:format,browserMs:performance.now()});
 };
 wrap('renderbufferStorage',a=>markRb(a,a[2],a[3]));
 wrap('renderbufferStorageMultisample',a=>markRb(a,a[3],a[4]));
 wrap('bindFramebuffer',a=>{if(a[0]===gl.FRAMEBUFFER||a[0]===gl.DRAW_FRAMEBUFFER)currentDraw=a[1];});
 const attach=(a,obj,m,kind)=>{
  const alloc=obj&&m.get(obj);
  const targetFb=a[0]===gl.READ_FRAMEBUFFER?gl.READ_FRAMEBUFFER_BINDING:gl.DRAW_FRAMEBUFFER_BINDING;
  const f=gl.getParameter(targetFb);if(!f)return;
  if(!alloc){frameAttachments.get(f)?.delete(a[1]);return;}
  // The app's actual attach just returned. Do not submit extra GPU work or
  // clear error state. Evidence is observed call+object binding, not GPU read.
  const info={kind,attachment:a[1],dimensions:alloc.dimensions,actualBoundObjectSamples:alloc.actualBoundObjectSamples??null,actualBoundObjectFormat:alloc.actualBoundObjectFormat??null,browserMs:performance.now()};
  let attaches=frameAttachments.get(f);if(!attaches){attaches=new Map();frameAttachments.set(f,attaches);}attaches.set(a[1],{...info,handle:obj});frames.set(f,info);record(out.actualFramebufferAttachments,info);
 };
 wrap('framebufferTexture2D',a=>{if(a[4]===0)attach(a,a[3],tex,'texture');});
 wrap('framebufferRenderbuffer',a=>attach(a,a[3],rb,'renderbuffer'));
 wrap('deleteRenderbuffer',a=>{if(a[0])deletedRenderbuffers.add(a[0]);});
 const draw=method=>wrap(method,args=>{
  // Wrapper executes only after the original real app call returns. Count
  // positive actual draw calls separately from known target allocation.
  // No extra draw, allocation, fence or error-queue calls.
  const count=args[0]===undefined?0:(method==='drawArrays'||method==='drawArraysInstanced'?args[2]:method==='drawRangeElements'?args[3]:args[1]);
  const instances=method==='drawArraysInstanced'?args[3]:method==='drawElementsInstanced'?args[4]:1;
  if(!Number.isFinite(count)||count<=0||!Number.isFinite(instances)||instances<=0)return;
  const info=currentDraw?frames.get(currentDraw):(isTarget(gl.drawingBufferWidth,gl.drawingBufferHeight)?{...defaultInfo,dimensions:[gl.drawingBufferWidth,gl.drawingBufferHeight]}:null);
  out.actualAnyDrawCount+=1;out.actualAnyLastDrawBrowserMs=performance.now();out.actualAnyLastDrawMethod=method;out.actualAnyLastDrawFramebufferDefault=currentDraw===null;out.actualAnyLastDrawKnownDimensions=info?.dimensions??null;
  const aa=currentDraw&&frameAttachments.get(currentDraw);const c=aa?.get(gl.COLOR_ATTACHMENT0),d=aa?.get(gl.DEPTH_STENCIL_ATTACHMENT);const color=c?.kind==='renderbuffer'&&!deletedRenderbuffers.has(c.handle)?{...c,...rb.get(c.handle)}:null,depth=d?.kind==='renderbuffer'&&!deletedRenderbuffers.has(d.handle)?{...d,...rb.get(d.handle)}:null;if(color?.kind==='renderbuffer'&&depth?.kind==='renderbuffer'&&color.actualBoundObjectSamples===2&&depth.actualBoundObjectSamples===2&&color.dimensions[0]===depth.dimensions[0]&&color.dimensions[1]===depth.dimensions[1]){out.actualMSAA2DrawCount+=1;out.actualCurrentMSAA2Draw={dimensions:color.dimensions,colorSamples:color.actualBoundObjectSamples,depthStencilSamples:depth.actualBoundObjectSamples,colorFormat:color.actualBoundObjectFormat,depthStencilFormat:depth.actualBoundObjectFormat,actualDrawMethod:method,drawBrowserMs:performance.now(),actualGpuCompletionMeasured:false};out.actualLastMSAA2Draw=out.actualCurrentMSAA2Draw;}else{out.actualCurrentMSAA2Draw=null;}
  if(info){const now=performance.now(),key=info.dimensions.join('x');let entry=out.actualLatestByDimensions[key];
   if(!entry||entry.kind!==info.kind||entry.attachment!==info.attachment){entry={...info,actualDrawMethod:method,drawBrowserMs:now};out.actualLatestByDimensions[key]=entry;}else{entry.actualDrawMethod=method;entry.drawBrowserMs=now;}
   out.actualLastTargetDrawBrowserMs=now;out.actualDrawTargetObserved=true;out.actualDrawTarget=entry;
  }});
 for(const method of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced','drawRangeElements'])draw(method);
}
