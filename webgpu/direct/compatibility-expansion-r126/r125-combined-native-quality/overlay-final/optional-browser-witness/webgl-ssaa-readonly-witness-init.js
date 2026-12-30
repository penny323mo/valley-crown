// Private future witness only. Attach before navigation. Does not create,
// resize, bind or clear any GL resource, consume errors or submit a draw.
(() => {
 'use strict';
 let gl=null, installError='', observeError='', drawFbo=null, viewport=[0,0,0,0];
 let witnessed=null, actualCandidateAllocations=0, actualCandidateAttachments=0;
 const textureDims=new WeakMap(), rbDims=new WeakMap(), colorAttachments=new WeakMap();
 const target=[1200,675]; // exact R126 960x540 × 1.25; different target HOLD
 const match=d=>Array.isArray(d)&&d[0]===target[0]&&d[1]===target[1];
 function wrap(object,name,after){
  let proto=object;
  while(proto&&!Object.prototype.hasOwnProperty.call(proto,name))proto=Object.getPrototypeOf(proto);
  const desc=proto&&Object.getOwnPropertyDescriptor(proto,name);
  if(!desc||typeof desc.value!=='function')throw Error('missing '+name);
  Object.defineProperty(proto,name,{...desc,value:function(...args){
   const result=Reflect.apply(desc.value,this,args);
   if(this===gl){try{after(this,args);}catch(e){observeError=String(e);}}
   return result;
  }});
 }
 try {
  const cp=HTMLCanvasElement.prototype,d=Object.getOwnPropertyDescriptor(cp,'getContext');
  Object.defineProperty(cp,'getContext',{...d,value:function(...args){
   const ctx=Reflect.apply(d.value,this,args);
   if(this.id==='canvas'&&args[0]==='webgl2'&&ctx instanceof WebGL2RenderingContext)gl=ctx;
   return ctx;
  }});
  const p=WebGL2RenderingContext.prototype;
  const recordTex=(g,a,d)=>{
   if(a[0]!==g.TEXTURE_2D)return;
   const t=g.getParameter(g.TEXTURE_BINDING_2D);if(!t)return;
   if(!d||!d.every(Number.isInteger)){textureDims.delete(t);return;}
   textureDims.set(t,d);if(match(d))actualCandidateAllocations++;
  };
  wrap(p,'texStorage2D',(g,a)=>recordTex(g,a,[a[3],a[4]]));
  wrap(p,'texImage2D',(g,a)=>{if(a[1]===0)recordTex(g,a,a.length>=9?[a[3],a[4]]:null);});
  wrap(p,'renderbufferStorage',(g,a)=>{
   const r=g.getParameter(g.RENDERBUFFER_BINDING);if(!r)return;
   const d=[g.getRenderbufferParameter(g.RENDERBUFFER,g.RENDERBUFFER_WIDTH),g.getRenderbufferParameter(g.RENDERBUFFER,g.RENDERBUFFER_HEIGHT)];
   rbDims.set(r,d);if(match(d))actualCandidateAllocations++;
  });
  wrap(p,'bindFramebuffer',(g,a)=>{if(a[0]===g.FRAMEBUFFER||a[0]===g.DRAW_FRAMEBUFFER)drawFbo=a[1];});
  wrap(p,'viewport',(_g,a)=>{viewport=a.slice(0,4);});
  function attach(g,a,object,kind,level=0){
   if(a[0]!==g.FRAMEBUFFER&&a[0]!==g.DRAW_FRAMEBUFFER)return;
   if(a[1]!==g.COLOR_ATTACHMENT0||!drawFbo)return;
   if(!object||level!==0){colorAttachments.delete(drawFbo);return;}
   colorAttachments.set(drawFbo,{object,kind});
   const dims=(kind==='texture'?textureDims:rbDims).get(object);
   if(match(dims))actualCandidateAttachments++;
  }
  wrap(p,'framebufferTexture2D',(g,a)=>attach(g,a,a[3],'texture',a[4]));
  wrap(p,'framebufferRenderbuffer',(g,a)=>attach(g,a,a[3],'renderbuffer'));
  const draw=(g,a)=>{
   if(witnessed||!drawFbo||viewport[0]!==0||viewport[1]!==0||!match(viewport.slice(2)))return;
   const binding=colorAttachments.get(drawFbo);if(!binding)return;
   const dims=(binding.kind==='texture'?textureDims:rbDims).get(binding.object);
   if(!match(dims))return;
   // Read actual existing binding+attachment/status once; don't mutate GL.
   const realFbo=g.getParameter(g.DRAW_FRAMEBUFFER_BINDING);
   if(realFbo!==drawFbo)return;
   const actual=g.getFramebufferAttachmentParameter(g.DRAW_FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.FRAMEBUFFER_ATTACHMENT_OBJECT_NAME);
   if(actual!==binding.object||g.checkFramebufferStatus(g.DRAW_FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE||g.isContextLost())return;
   witnessed={actualDrawCallReturned:true,actualCompleteDrawFramebuffer:true,actualAttachedColorObjectIdentity:true,actualColorStorageRequestDimensions:[...dims],actualDrawViewport:[...viewport],actualColorAttachmentKind:binding.kind,browserMs:performance.now(),nativeCanvasBacking:[g.canvas.width,g.canvas.height]};
  };
  for(const name of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])wrap(p,name,draw);
 }catch(e){installError=String(e);}
 Object.defineProperty(window,'ValleyCrownR126NativeSsaaWitness',{value:()=>{
  const c=document.getElementById('canvas');
  return {schema:'vc-r126-actual-native-ssaa-render-target-witness/1',actualExistingNativeContext:!!gl&&gl.canvas===c,actualDrawingBuffer:gl?[gl.drawingBufferWidth,gl.drawingBufferHeight]:null,actualContextLost:gl?gl.isContextLost():null,actualTargetDimensions:[...target],actualCandidateAllocationCalls:actualCandidateAllocations,actualCandidateAttachmentCalls:actualCandidateAttachments,actualDrawWitness:witnessed?structuredClone(witnessed):null,installError,observeError,actualFboResolvedPixelsVerified:false,actualGpuFenceVerified:false,physicalPhoneVerified:false};
 },writable:false,configurable:false});
})();
