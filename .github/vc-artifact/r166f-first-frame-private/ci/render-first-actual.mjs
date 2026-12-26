import fs from "node:fs/promises";
import path from "node:path";
import {createRequire} from "node:module";
import {createHash} from "node:crypto";
import {inflateSync} from "node:zlib";
const require=createRequire(import.meta.url),[url,out,playwrightRoot]=process.argv.slice(2);
if(!url||!out||!playwrightRoot||!url.startsWith("http://127.0.0.1:"))throw Error("exact loopback actual preview required");
const {chromium}=require(require.resolve("playwright",{paths:[playwrightRoot]}));
if(typeof chromium?.launch!=="function")throw Error("actual pinned CJS Chromium driver unavailable");
await fs.mkdir(out,{recursive:false});
const sha=b=>createHash("sha256").update(b).digest("hex"),save=async(p,x)=>fs.writeFile(p,JSON.stringify(x,null,2)+"\n");
const flags=["--enable-unsafe-webgpu","--enable-unsafe-swiftshader","--use-angle=swiftshader","--no-sandbox"];
// Decode real Playwright screenshot PNG, no fabricated image. Bounded actual
// 844x390 browser first-frame pixels, excluding the research-only footer.
function pngGate(b){
 if(b.subarray(0,8).toString("hex")!=="89504e470d0a1a0a")throw Error("not real png");
 let off=8,w,h,channels,parts=[];
 while(off<b.length){const len=b.readUInt32BE(off),typ=b.toString("ascii",off+4,off+8),v=b.subarray(off+8,off+8+len);off+=12+len;
  if(typ==="IHDR"){w=v.readUInt32BE(0);h=v.readUInt32BE(4);channels=v[9]===6?4:v[9]===2?3:0;if(v[8]!==8||!channels||v[12])throw Error("unsupported screenshot actual PNG format");}
  if(typ==="IDAT")parts.push(v);if(typ==="IEND")break;
 }
 if(w!==844||h!==390)throw Error("wrong actual viewport "+w+"x"+h);
 const raw=inflateSync(Buffer.concat(parts)),stride=w*channels,pixels=Buffer.alloc(stride*h);if(raw.length!==(stride+1)*h)throw Error("unexpected actual PNG byte layout");
 const paeth=(a,b,c)=>{const p=a+b-c,pa=Math.abs(p-a),pb=Math.abs(p-b),pc=Math.abs(p-c);return pa<=pb&&pa<=pc?a:pb<=pc?b:c};
 for(let y=0;y<h;y++){const f=raw[y*(stride+1)];for(let x=0;x<stride;x++){const i=y*stride+x,a=x>=channels?pixels[i-channels]:0,c=y?pixels[i-stride]:0,d=y&&x>=channels?pixels[i-stride-channels]:0,v=raw[y*(stride+1)+1+x];pixels[i]=(v+(f===0?0:f===1?a:f===2?c:f===3?((a+c)>>1):f===4?paeth(a,c,d):(()=>{throw Error("unknown PNG filter")})()))&255}}
 const colors=new Set(),roi=new Set();let dark=0,light=0,n=0;
 for(let y=8;y<350;y++)for(let x=6;x<w-6;x++){const i=y*stride+x*channels,r=pixels[i],g=pixels[i+1],bl=pixels[i+2],q=((r>>4)<<8)|((g>>4)<<4)|(bl>>4),lum=.2126*r+.7152*g+.0722*bl;n++;colors.add(q);if(lum<8)dark++;if(lum>247)light++;if(x>=405&&x<518&&y>=90&&y<207)roi.add(q)}
 return {viewport:[w,h],quantized_color_bins:colors.size,castle_roi_color_bins:roi.size,near_black_fraction:dark/n,near_white_fraction:light/n,nonblank:colors.size>=64&&roi.size>=16&&dark/n<.95&&light/n<.95};
}
async function canary(label,args){
 const d=path.join(out,label);await fs.mkdir(d);let browser;const errors=[],consoleRows=[];
 try{
  browser=await chromium.launch({channel:"chromium",headless:true,args});
  const page=await browser.newPage({viewport:{width:844,height:390}});page.on("pageerror",e=>errors.push(String(e)));page.on("console",x=>consoleRows.push({type:x.type(),text:x.text()}));
  await page.goto(new URL("/canary.html",url).href,{waitUntil:"domcontentloaded",timeout:60000});
  const result=await page.evaluate(async()=>{
   if(!navigator.gpu)return {ok:false,error:"navigator.gpu absent"};
   const adapter=await navigator.gpu.requestAdapter({powerPreference:"low-power"});if(!adapter)return {ok:false,error:"no actual adapter"};
   const info=adapter.info??{},actualAdapter={vendor:info.vendor??null,architecture:info.architecture??null,device:info.device??null,description:info.description??null};
   const device=await adapter.requestDevice();let lost=null;device.lost.then(x=>{lost={reason:x.reason,message:x.message}});
   const errors=[];device.addEventListener("uncapturederror",x=>errors.push(x.error.message));
   device.pushErrorScope("validation");
   const canvas=document.querySelector("#probe"),ctx=canvas.getContext("webgpu"),format=navigator.gpu.getPreferredCanvasFormat();
   ctx.configure({device,format,usage:GPUTextureUsage.RENDER_ATTACHMENT|GPUTextureUsage.COPY_SRC,alphaMode:"opaque"});
   const shader=device.createShaderModule({code:"@vertex fn vs(@builtin(vertex_index) i:u32)->@builtin(position) vec4f { var p=array<vec2f,3>(vec2f(-0.8,-0.8),vec2f(0.8,-0.8),vec2f(0.0,0.8)); return vec4f(p[i],0.0,1.0); } @fragment fn fs()->@location(0) vec4f { return vec4f(0.2,0.9,0.35,1.0); }"});
   const pipeline=await device.createRenderPipelineAsync({layout:"auto",vertex:{module:shader,entryPoint:"vs"},fragment:{module:shader,entryPoint:"fs",targets:[{format}]}});
   const texture=ctx.getCurrentTexture(),buffer=device.createBuffer({size:64*256,usage:GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ}),encoder=device.createCommandEncoder(),pass=encoder.beginRenderPass({colorAttachments:[{view:texture.createView(),clearValue:{r:.07,g:.20,b:.30,a:1},loadOp:"clear",storeOp:"store"}]});
   pass.setPipeline(pipeline);pass.draw(3);pass.end();encoder.copyTextureToBuffer({texture},{buffer,bytesPerRow:256,rowsPerImage:64},{width:64,height:64,depthOrArrayLayers:1});device.queue.submit([encoder.finish()]);
   await device.queue.onSubmittedWorkDone();await buffer.mapAsync(GPUMapMode.READ);const data=new Uint8Array(buffer.getMappedRange()),pixel=(x,y)=>{const i=y*256+x*4;return format.startsWith("bgra")?[data[i+2],data[i+1],data[i],data[i+3]]:[...data.slice(i,i+4)]};
   const center=pixel(32,32),corner=pixel(1,1);buffer.unmap();buffer.destroy();
   const error=await device.popErrorScope();await new Promise(r=>setTimeout(r,120));
   const approx=(a,b)=>a.every((v,i)=>Math.abs(v-b[i])<4);
   return {ok:!lost&&!error&&!errors.length&&approx(center,[51,230,89,255])&&approx(corner,[18,51,77,255]),actualAdapter,format,center,corner,device_lost:lost,validation_error:error?.message??null,uncaptured:errors,timestamps_requested:false,actual_render_and_readback:true};
  });
  const png=await page.screenshot({path:path.join(d,"actual-canary.png")});
  const receipt={scope:"actual WebGPU direct triangle/canvas device canary; not game art",browser_version:browser.version(),args,result,pageErrors:errors,consoleRows,actual_png_sha:sha(png),actual_ok:result.ok===true&&errors.length===0&&consoleRows.every(x=>x.type!=="error")};
  await save(path.join(d,"receipt.json"),receipt);return receipt.actual_ok;
 }catch(e){await save(path.join(d,"HOLD.json"),{error:String(e),pageErrors:errors,consoleRows,args});return false}finally{await browser?.close()}
}
const canaryA=await canary("canary-chromium-new-headless-swiftshader",flags);
const secondary=flags.filter(x=>!x.startsWith("--use-angle="));
const canaryB=canaryA?null:await canary("canary-chromium-new-headless-default-angle",secondary),canaryOK=canaryA||canaryB,chosen=canaryA?flags:secondary;
const planned=canaryOK?[["three-webgpu","common",chosen],["three-webgpu","enhanced",chosen],["three-webgl2","common",flags]]:[["three-webgl2","common",flags]];
const results=[];
for(const [renderer,quality,args] of planned){
 const label=renderer+"-home-"+quality,d=path.join(out,label);await fs.mkdir(d);
 let browser;const errors=[],consoleRows=[];
 try{
  browser=await chromium.launch({channel:"chromium",headless:true,args});
  const page=await browser.newPage({viewport:{width:844,height:390},deviceScaleFactor:1,hasTouch:true});page.on("pageerror",e=>errors.push(String(e)));page.on("console",x=>consoleRows.push({type:x.type(),text:x.text()}));
  const u=new URL(url);for(const [k,v] of Object.entries({renderer,scene:"home",quality,qa:"1",allow_unported:"1",manifest:"/assets/original/scene.json",asset_base:"/assets/original/",terrain_atlas:"/assets/terrain/terrain-pbr.json",water:"show"}))u.searchParams.set(k,v);
  await page.goto(u.href,{waitUntil:"domcontentloaded",timeout:60000});
  await page.waitForFunction(()=>window.__VC_READY||window.__VC_ERROR,null,{timeout:120000});
  const state=await page.evaluate(()=>({ready:window.__VC_READY,error:window.__VC_ERROR,meta:window.__VC_META}));
  if(!state.ready||state.error)throw Error(state.error??"actual render never ready");
  const png=await page.screenshot({path:path.join(d,"actual-browser-first.png")});
  const gate=pngGate(png),m=state.meta,expected=renderer.endsWith("webgpu")?"webgpu":"webgl2";
  const actualOK=m.actual_backend===expected&&m.source_triangles===99265&&m.loaded.triangles===99265&&m.material_port?.unported_material_count===0&&m.uv_port?.rows?.length===7&&m.first_frame?.timestamps_disabled===true&&m.first_frame?.device_lost===null&&(expected!=="webgpu"||m.first_frame.actual_gpu_queue_completed===true)&&gate.nonblank&&errors.length===0&&consoleRows.every(x=>x.type!=="error")&&!consoleRows.some(x=>/Vertex attribute "uv" not found|Instance dropped|WebGPUTimestampQueryPool/.test(x.text));
  const receipt={scope:expected==="webgpu"?"actual WebGPU first nonblank freeze frame, no benchmark":"actual Three WebGL2 fallback diagnostic ONLY, never WebGPU/public",actual_ok:actualOK,requested:renderer,actual_backend:m.actual_backend,browser_version:browser.version(),meta:m,pixel_gate:gate,actual_png_sha:sha(png),pageErrors:errors,consoleRows,args};
  await save(path.join(d,"receipt.json"),receipt);results.push({label,status:actualOK?"PASS":"HOLD",actual_backend:m.actual_backend,pixel_gate:gate,png_sha:sha(png)});
 }catch(e){await save(path.join(d,"HOLD.json"),{error:String(e),pageErrors:errors,consoleRows,args});results.push({label,status:"HOLD",error:String(e)})}
 finally{await browser?.close()}
}
await save(path.join(out,"matrix.json"),{scope:"actual first-frame only, no benchmark, no phone/hardware/public claim",actual_webgpu_canary:canaryOK,canary_chromium_swiftshader:canaryA,canary_default_angle:canaryB,results});
console.log(JSON.stringify({canaryOK,results},null,2));if(!results.some(x=>x.status==="PASS"&&x.actual_backend==="webgpu"))process.exitCode=1;
