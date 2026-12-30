// FUTURE PRIVATE BROWSER WITNESS ONLY. Never embed in public game.
// Install before navigation via the one actual Playwright context add_init_script.
// Forwards all actual browser API calls, no allocation/bind/clear/draw/error reset.
(() => {
  'use strict';
  let nativeContext=null, installError='', allocationCaptureError='', actualMultiCalls=0;
  const allocations=new Map();
  try {
    const canvasProto=HTMLCanvasElement.prototype;
    const canvasDesc=Object.getOwnPropertyDescriptor(canvasProto,'getContext');
    const original=canvasDesc.value;
    Object.defineProperty(canvasProto,'getContext',{...canvasDesc,value:function(...args){
      const ctx=Reflect.apply(original,this,args);
      if(this.id==='canvas'&&args[0]==='webgl2'&&ctx instanceof WebGL2RenderingContext){nativeContext=ctx;}
      return ctx;
    }});
    const proto=WebGL2RenderingContext.prototype;
    const desc=Object.getOwnPropertyDescriptor(proto,'renderbufferStorageMultisample');
    if(!desc||typeof desc.value!=='function')throw Error('WebGL2 multisample method unavailable');
    const storage=desc.value;
    Object.defineProperty(proto,'renderbufferStorageMultisample',{...desc,value:function(...args){
      const value=Reflect.apply(storage,this,args);
      // The actual allocation happened (or driver rejected it); inspect the
      // existing currently bound renderbuffer without changing state. Never
      // consume any GL errors (Godot still receives its own error state).
      if(this===nativeContext&&args[0]===this.RENDERBUFFER){
        actualMultiCalls++;
        try {
          const bind=this.getParameter(this.RENDERBUFFER_BINDING);
          if(bind){
            const row={requestedSamples:args[1],requestedFormat:args[2],requestedWidth:args[3],requestedHeight:args[4],
              actualSamples:this.getRenderbufferParameter(this.RENDERBUFFER,this.RENDERBUFFER_SAMPLES),
              actualWidth:this.getRenderbufferParameter(this.RENDERBUFFER,this.RENDERBUFFER_WIDTH),
              actualHeight:this.getRenderbufferParameter(this.RENDERBUFFER,this.RENDERBUFFER_HEIGHT),
              actualFormat:this.getRenderbufferParameter(this.RENDERBUFFER,this.RENDERBUFFER_INTERNAL_FORMAT)};
            const key=JSON.stringify(row);
            if(allocations.has(key))allocations.get(key).count++;
            else if(allocations.size<32)allocations.set(key,{...row,count:1});
          }
        }catch(e){allocationCaptureError=String(e);}
      }
      return value;
    }});
  }catch(e){installError=String(e);}
  Object.defineProperty(window,'ValleyCrownActualNativeWebGLWitness',{value:()=>{
    const gl=nativeContext,c=document.getElementById('canvas');
    if(!gl||gl.canvas!==c)return {actualExistingNativeContext:false,installError,allocationCaptureError};
    const rect=c.getBoundingClientRect();
    const attr=gl.getContextAttributes();
    return {actualExistingNativeContext:true,installError,allocationCaptureError,actualContextLost:gl.isContextLost(),actualDrawingBuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],actualCanvasBacking:[c.width,c.height],actualCssRect:[rect.x,rect.y,rect.width,rect.height],actualDpr:devicePixelRatio,actualWebGLVersion:gl.getParameter(gl.VERSION),actualMaxSamples:gl.getParameter(gl.MAX_SAMPLES),actualContextAntialias:attr?.antialias??null,actualMultisampleStorageCalls:actualMultiCalls,actualMultisampleAllocationRows:[...allocations.values()].map(a=>({...a})),scope:'driver-reported allocation including actual samples, not proof of every resolved draw or physical iPhone performance'};
  },writable:false,configurable:false});
})();
