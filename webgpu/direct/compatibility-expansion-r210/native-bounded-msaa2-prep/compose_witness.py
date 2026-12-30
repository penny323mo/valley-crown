import pathlib,hashlib
W=pathlib.Path('/workspace/scratch/539b1a9434de')
O=pathlib.Path(__file__).resolve().parent
P=W/'vc-r197-high-output-diagnostic-observation-prep/webgl-actual-target-witness.js'
s=P.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1)
rep('targets=[[1280,720],[1344,756]],tex=new WeakMap(),rb=new WeakMap(),frames=new WeakMap();','targets=[[960,540],[1008,567],[1104,621],[1200,675],[1248,702],[1344,756],[1280,720]],tex=new WeakMap(),rb=new WeakMap(),frames=new WeakMap(),frameAttachments=new WeakMap(),deletedRenderbuffers=new WeakSet();')
rep('actualAnyLastDrawKnownDimensions:null,probeErrors:[]','actualAnyLastDrawKnownDimensions:null,actualCurrentMSAA2Draw:null,actualMSAA2DrawCount:0,probeErrors:[]')
rep("dimensions:[1280,720]};window.__r127GLWitness=out","dimensions:[gl.drawingBufferWidth,gl.drawingBufferHeight]};window.__r127GLWitness=out")
rep("rb.set(obj,{dimensions:[w,h],method:'actual_renderbuffer_allocation_call'});record(out.actualAllocations,{kind:'renderbuffer',dimensions:[w,h],browserMs:performance.now()});","const samples=gl.getRenderbufferParameter(gl.RENDERBUFFER,gl.RENDERBUFFER_SAMPLES);const actualW=gl.getRenderbufferParameter(gl.RENDERBUFFER,gl.RENDERBUFFER_WIDTH),actualH=gl.getRenderbufferParameter(gl.RENDERBUFFER,gl.RENDERBUFFER_HEIGHT);const format=gl.getRenderbufferParameter(gl.RENDERBUFFER,gl.RENDERBUFFER_INTERNAL_FORMAT);if(actualW!==w||actualH!==h)return;rb.set(obj,{dimensions:[w,h],method:'actual_renderbuffer_allocation_call',actualBoundObjectSamples:samples,actualBoundObjectFormat:format});record(out.actualAllocations,{kind:'renderbuffer',dimensions:[w,h],actualBoundObjectSamples:samples,actualBoundObjectFormat:format,browserMs:performance.now()});")
rep("const info={kind,attachment:a[1],dimensions:alloc.dimensions,browserMs:performance.now()};\n  frames.set(f,info);record(out.actualFramebufferAttachments,info);","const info={kind,attachment:a[1],dimensions:alloc.dimensions,actualBoundObjectSamples:alloc.actualBoundObjectSamples??null,actualBoundObjectFormat:alloc.actualBoundObjectFormat??null,browserMs:performance.now()};\n  let attaches=frameAttachments.get(f);if(!attaches){attaches=new Map();frameAttachments.set(f,attaches);}attaches.set(a[1],{...info,handle:obj});frames.set(f,info);record(out.actualFramebufferAttachments,info);")
# Every observed attachment that replaces/detaches tracked object clears old row, not only positive tracked attachments.
rep("const alloc=obj&&m.get(obj);if(!alloc)return;\n  const targetFb","const alloc=obj&&m.get(obj);\n  const targetFb")
rep("const f=gl.getParameter(targetFb);if(!f)return;\n  // The app","const f=gl.getParameter(targetFb);if(!f)return;\n  if(!alloc){frameAttachments.get(f)?.delete(a[1]);return;}\n  // The app")
rep("gl.drawingBufferWidth===1280&&gl.drawingBufferHeight===720?defaultInfo:null","isTarget(gl.drawingBufferWidth,gl.drawingBufferHeight)?{...defaultInfo,dimensions:[gl.drawingBufferWidth,gl.drawingBufferHeight]}:null")
rep("if(info){const now=performance.now(),key=info.dimensions.join('x');","const aa=currentDraw&&frameAttachments.get(currentDraw);const c=aa?.get(gl.COLOR_ATTACHMENT0),d=aa?.get(gl.DEPTH_STENCIL_ATTACHMENT);const color=c?.kind==='renderbuffer'&&!deletedRenderbuffers.has(c.handle)?{...c,...rb.get(c.handle)}:null,depth=d?.kind==='renderbuffer'&&!deletedRenderbuffers.has(d.handle)?{...d,...rb.get(d.handle)}:null;if(color?.kind==='renderbuffer'&&depth?.kind==='renderbuffer'&&color.actualBoundObjectSamples===2&&depth.actualBoundObjectSamples===2&&color.dimensions[0]===depth.dimensions[0]&&color.dimensions[1]===depth.dimensions[1]){out.actualMSAA2DrawCount+=1;out.actualCurrentMSAA2Draw={dimensions:color.dimensions,colorSamples:color.actualBoundObjectSamples,depthStencilSamples:depth.actualBoundObjectSamples,colorFormat:color.actualBoundObjectFormat,depthStencilFormat:depth.actualBoundObjectFormat,actualDrawMethod:method,drawBrowserMs:performance.now(),actualGpuCompletionMeasured:false};}else{out.actualCurrentMSAA2Draw=null;}\n  if(info){const now=performance.now(),key=info.dimensions.join('x');")
rep("wrap('framebufferRenderbuffer',a=>attach(a,a[3],rb,'renderbuffer'));","wrap('framebufferRenderbuffer',a=>attach(a,a[3],rb,'renderbuffer'));\n wrap('deleteRenderbuffer',a=>{if(a[0])deletedRenderbuffers.add(a[0]);});")
# Keep last proven draw at same exact sample target separately, because compositor draw
# uses default framebuffer and should not erase the last real draw witness.
rep('actualCurrentMSAA2Draw:null,actualMSAA2DrawCount','actualCurrentMSAA2Draw:null,actualLastMSAA2Draw:null,actualMSAA2DrawCount')
rep('actualGpuCompletionMeasured:false};}else{out.actualCurrentMSAA2Draw=null;}','actualGpuCompletionMeasured:false};out.actualLastMSAA2Draw=out.actualCurrentMSAA2Draw;}else{out.actualCurrentMSAA2Draw=null;}')
(O/'webgl-msaa2-actual-target-witness.js').write_text(s)
