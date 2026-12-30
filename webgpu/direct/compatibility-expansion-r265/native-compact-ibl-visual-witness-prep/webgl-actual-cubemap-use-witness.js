/* Passive exact existing WebGL2 canvas observer. No GL mutation, no extra draw,
 * allocation, fence, getError, pixel read, or synthetic shader. Bounded query
 * once per >=250ms while an actual RGB10_A2 64-face cube exists. */
function r230ObserveNativeSky(gl) {
 if(!gl||gl.canvas?.id!=='canvas'||window.__r230SkyGL)return;
 const base=gl.TEXTURE_CUBE_MAP_POSITIVE_X,fmt=gl.RGB10_A2,tex=new WeakMap(),units=new Map(),prog=new WeakMap(),sources=new WeakMap(),attachments=new WeakMap();
 const out=window.__r230SkyGL={schema:'vc-r230-actual-native-cubemap-draw-witness/1',actualAllocationCalls:[],actualCubeFaceDraws:[],actualRadianceDraw:null,actualRadiancePositiveDrawCount:0,actualErrors:[],actualGpuCompletionMeasured:false,actualShaderPixelContributionMeasured:false};
 let unit=0,program=null,drawFB=null,next=0,allocated=0,lastQuery=-Infinity;
 const push=(a,v)=>{if(a.length<64)a.push(v);};
 const wrap=(n,f)=>{const p=gl[n];if(typeof p!=='function')return;gl[n]=function(...a){const r=Reflect.apply(p,this,a);try{f(a,r);}catch(e){push(out.actualErrors,{method:n,error:String(e).slice(0,200)});}return r;};};
 const row=(o)=>{if(!o)return null;let r=tex.get(o);if(!r){r={id:++next,faces:new Set(),mips:new Set(),positive:new Set(),allocMs:null,deleted:false};tex.set(o,r);}return r;};
 const bound=()=>units.get(unit)??null;
 wrap('activeTexture',a=>{unit=a[0]-gl.TEXTURE0;});
 wrap('bindTexture',a=>{if(a[0]===gl.TEXTURE_CUBE_MAP)units.set(unit,a[1]);});
 wrap('deleteTexture',a=>{const r=tex.get(a[0]);if(r&&!r.deleted&&r.allocMs!==null){r.deleted=true;allocated--;}});
 const mark=(o,faces,mips,method)=>{const r=row(o);if(!r||r.deleted)return;if(r.allocMs===null){r.allocMs=performance.now();allocated++;}for(const f of faces)r.faces.add(f);for(const m of mips)r.mips.add(m);push(out.actualAllocationCalls,{id:r.id,method,internalFormat:'RGB10_A2',actualBaseFaceDimensions:[64,64],observedBaseFaceCount:r.faces.size,observedMipLevels:[...r.mips].sort((a,b)=>a-b),browserMs:performance.now()});};
 wrap('texStorage2D',a=>{if(a[0]===gl.TEXTURE_CUBE_MAP&&a[2]===fmt&&a[3]===64&&a[4]===64&&a[1]>=1&&a[1]<=7)mark(bound(),[0,1,2,3,4,5],Array.from({length:a[1]},(_,i)=>i),'texStorage2D');});
 wrap('texImage2D',a=>{if(a.length<9||a[0]<base||a[0]>base+5||a[2]!==fmt||a[1]<0||a[1]>6||a[3]!==(64>>a[1])||a[4]!==(64>>a[1]))return;const o=bound();if(a[1]!==0&&!tex.get(o)?.allocMs)return;mark(o,a[1]===0?[a[0]-base]:[],[a[1]],'texImage2D');});
 wrap('bindFramebuffer',a=>{if(a[0]===gl.FRAMEBUFFER||a[0]===gl.DRAW_FRAMEBUFFER)drawFB=a[1];});
 wrap('framebufferTexture2D',a=>{if(a[0]!==gl.FRAMEBUFFER&&a[0]!==gl.DRAW_FRAMEBUFFER||!drawFB||a[1]!==gl.COLOR_ATTACHMENT0)return;const r=tex.get(a[3]);if(r&&a[2]>=base&&a[2]<=base+5)attachments.set(drawFB,{r,face:a[2]-base,level:a[4]});else attachments.delete(drawFB);});
 wrap('framebufferRenderbuffer',a=>{if(drawFB&&a[1]===gl.COLOR_ATTACHMENT0&&(a[0]===gl.FRAMEBUFFER||a[0]===gl.DRAW_FRAMEBUFFER))attachments.delete(drawFB);});
 wrap('shaderSource',a=>{const s=a[1];sources.set(a[0],typeof s==='string'&&/\bsamplerCube\s+radiance_map\b/.test(s)&&/\btextureLod\s*\(\s*radiance_map\b/.test(s));});
 wrap('attachShader',a=>{let p=prog.get(a[0]);if(!p){p={shaders:new Set(),loc:undefined};prog.set(a[0],p);}p.shaders.add(a[1]);});
 wrap('detachShader',a=>{prog.get(a[0])?.shaders.delete(a[1]);});
 wrap('linkProgram',a=>{const p=prog.get(a[0]);if(p){p.actualRadianceShader=[...p.shaders].some(s=>sources.get(s)===true);p.loc=undefined;}});
 wrap('useProgram',a=>{program=a[0];});
 for(const n of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced','drawRangeElements'])wrap(n,a=>{
  const count=n==='drawArrays'||n==='drawArraysInstanced'?a[2]:n==='drawRangeElements'?a[3]:a[1],instances=n==='drawArraysInstanced'?a[3]:n==='drawElementsInstanced'?a[4]:1;
  if(!(count>0&&instances>0))return;
  const dst=drawFB&&attachments.get(drawFB);if(dst&&!dst.r.deleted){const key=dst.face+':'+dst.level;if(!dst.r.positive.has(key)){dst.r.positive.add(key);push(out.actualCubeFaceDraws,{id:dst.r.id,face:dst.face,level:dst.level,browserMs:performance.now(),method:n});}}
  const p=program&&prog.get(program),now=performance.now();if(!allocated||!p?.actualRadianceShader||now-lastQuery<250)return;lastQuery=now;
  if(p.loc===undefined)p.loc=gl.getUniformLocation(program,'radiance_map');if(p.loc===null)return; // optimized out is not proof
  const samplerUnit=gl.getUniform(program,p.loc),r=tex.get(units.get(samplerUnit));if(!r||r.deleted||r.faces.size!==6||!r.mips.has(0)||r.mips.size<2||r.positive.size<6||dst?.r===r)return;
  const positiveBaseFaces=[0,1,2,3,4,5].filter(f=>r.positive.has(f+':0'));if(positiveBaseFaces.length!==6)return;
  out.actualRadiancePositiveDrawCount++;out.actualRadianceDraw={actualTextureIdentity:r.id,actualOriginalShaderRadianceSamplerActive:true,actualSamplerUnit:samplerUnit,actualAllocationCallBrowserMs:r.allocMs,actualBaseFaceDimensions:[64,64],actualObservedMips:[...r.mips].sort((a,b)=>a-b),actualPositiveBaseFaces:positiveBaseFaces,actualObservedFaceLevelDraws:r.positive.size,actualDrawBrowserMs:now,method:n,actualDrawFramebufferDefault:drawFB===null};
 });
}
