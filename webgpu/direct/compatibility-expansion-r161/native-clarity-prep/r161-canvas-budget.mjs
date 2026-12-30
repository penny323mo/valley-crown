// Native Godot 4.6.3 canvasResizePolicy=0 is required. Own only physical
// backing size; official Godot maps real pointer/touch via canvas.width/rect.width.
export const R161_CANVAS_CAP=Object.freeze({pixels:1000000,width:1440,height:1440,maxDeviceRatio:2});
const positive=n=>Number.isFinite(n)&&n>0;
export function chooseNativeCanvasBacking(cssWidth,cssHeight,deviceRatio){
 if(!positive(cssWidth)||!positive(cssHeight)||!positive(deviceRatio))throw Error('invalid actual native window dimensions');
 const c=R161_CANVAS_CAP;
 const d=Math.min(deviceRatio,c.maxDeviceRatio,c.width/cssWidth,c.height/cssHeight,Math.sqrt(c.pixels/(cssWidth*cssHeight)));
 const w=Math.max(1,Math.floor(cssWidth*d)),h=Math.max(1,Math.floor(cssHeight*d));
 if(w*h>c.pixels||w>c.width||h>c.height)throw Error('native canvas budget refused');
 return {width:w,height:h,effectiveRatioX:w/cssWidth,effectiveRatioY:h/cssHeight};
}
export function mountNativeCanvasBudget(canvas){
 if(!(canvas instanceof HTMLCanvasElement)||!canvas.isConnected||canvas.id!=='canvas')throw Error('actual native canvas unavailable');
 if(Object.hasOwn(window,'ValleyCrownR161CanvasBudget'))throw Error('native canvas budget already mounted');
 let pending=false,scheduled=0,closed=false,requested=null,revision=0;
 const contacts=new Set();
 function current(){
  const rect=canvas.getBoundingClientRect();
  return {schema:'vc-r161-native-canvas-budget/1',engineCanvasResizePolicy:0,actualCanvas:[canvas.width,canvas.height],actualCssRect:[rect.width,rect.height],devicePixelRatio:window.devicePixelRatio,requested,revision,activePointerCount:contacts.size,pendingResize:pending,cap:R161_CANVAS_CAP,physicalPhoneVerified:false};
 }
 function sizeNow(){
  if(closed)return;
  if(contacts.size){pending=true;return;}
  const cw=window.innerWidth,ch=window.innerHeight,dpr=window.devicePixelRatio||1;
  const next=chooseNativeCanvasBacking(cw,ch,dpr);
  // Keep CSS full-window size independent of capped backing resolution.
  // Assign only changed dimensions: width writes reset WebGL canvas state.
  const sw=`${cw}px`,sh=`${ch}px`;
  if(canvas.style.width!==sw)canvas.style.width=sw;
  if(canvas.style.height!==sh)canvas.style.height=sh;
  if(canvas.width!==next.width)canvas.width=next.width;
  if(canvas.height!==next.height)canvas.height=next.height;
  if(!requested||requested.width!==next.width||requested.height!==next.height||requested.cssWidth!==cw||requested.cssHeight!==ch){revision++;}
  requested={...next,cssWidth:cw,cssHeight:ch};
  pending=false;
 }
 function schedule(){
  if(closed||scheduled)return;
  scheduled=requestAnimationFrame(()=>{scheduled=0;sizeNow();});
 }
 function start(e){contacts.add(e.pointerId);}
 function end(e){contacts.delete(e.pointerId);if(!contacts.size&&pending)schedule();}
 function clear(){contacts.clear();if(pending)schedule();}
 // Passive listeners only. Never inject/consume commands, pointer or touch.
 canvas.addEventListener('pointerdown',start,{passive:true});
 window.addEventListener('pointerup',end,{passive:true,capture:true});
 window.addEventListener('pointercancel',end,{passive:true,capture:true});
 window.addEventListener('blur',clear,{passive:true});
 window.addEventListener('resize',schedule,{passive:true});
 window.visualViewport?.addEventListener('resize',schedule,{passive:true});
 document.addEventListener('visibilitychange',clear,{passive:true});
 sizeNow();
 Object.defineProperty(window,'ValleyCrownR161CanvasBudget',{value:current,writable:false,configurable:false});
 return Object.freeze({readback:current,dispose(){closed=true;if(scheduled)cancelAnimationFrame(scheduled);canvas.removeEventListener('pointerdown',start);window.removeEventListener('pointerup',end,true);window.removeEventListener('pointercancel',end,true);window.removeEventListener('blur',clear);window.removeEventListener('resize',schedule);window.visualViewport?.removeEventListener('resize',schedule);document.removeEventListener('visibilitychange',clear);contacts.clear();}});
}
