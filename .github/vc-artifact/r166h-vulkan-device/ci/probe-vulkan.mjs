import fs from "node:fs/promises";
import path from "node:path";
import http from "node:http";
import {createRequire} from "node:module";
import {createHash} from "node:crypto";
const require=createRequire(import.meta.url),[out,playwrightRoot,icd]=process.argv.slice(2);
if(!out||!playwrightRoot||!/^\/usr\/share\/vulkan\/icd\.d\/lvp_icd(?:\.x86_64)?\.json$/.test(icd??''))throw Error("actual Mesa lavapipe ICD path required");
const {chromium}=require(require.resolve("playwright",{paths:[playwrightRoot]}));
const server=http.createServer((req,res)=>{res.setHeader("Content-Type","text/html");res.end('<!doctype html><html><head><link rel="icon" href="data:,"></head><body style="margin:0;background:#111"><canvas id="probe" width="64" height="64"></canvas></body></html>')});
await new Promise(r=>server.listen(4380,"127.0.0.1",r));
const sha=b=>createHash("sha256").update(b).digest("hex"),save=(f,x)=>fs.writeFile(f,JSON.stringify(x,null,2)+"\n");
let browser;
const args=["--enable-unsafe-webgpu","--use-angle=vulkan","--enable-features=Vulkan","--disable-vulkan-surface","--no-sandbox"];
const errors=[],consoleRows=[];
try{
 browser=await chromium.launch({channel:"chromium",headless:true,args,env:{...process.env,VK_DRIVER_FILES:icd,VK_ICD_FILENAMES:icd}});
 const page=await browser.newPage({viewport:{width:844,height:390}});page.on("console",x=>consoleRows.push({type:x.type(),text:x.text()}));page.on("pageerror",x=>errors.push(String(x)));
 await page.goto("http://127.0.0.1:4380/",{waitUntil:"domcontentloaded",timeout:20000});
 const actual=await page.evaluate(async()=>{
  let stage="navigator";let lost=null;const uncaptured=[],stages=[];const set=s=>{stage=s;stages.push(s)};
  const rec={stages,timestamps_requested:false,device_lost:null,uncaptured};
  try{
   if(!navigator.gpu)throw Error("navigator.gpu absent");
   set("requestAdapter");const adapter=await navigator.gpu.requestAdapter({powerPreference:"low-power"});if(!adapter)throw Error("actual adapter null");const i=adapter.info??{};rec.adapter={vendor:i.vendor??null,architecture:i.architecture??null,device:i.device??null,description:i.description??null};
   set("requestDevice");const device=await adapter.requestDevice();device.lost.then(x=>{lost={reason:x.reason,message:x.message}});device.addEventListener("uncapturederror",x=>uncaptured.push(x.error.message));
   const ctx=document.querySelector("#probe").getContext("webgpu"),format=navigator.gpu.getPreferredCanvasFormat();
   const shader=device.createShaderModule({code:"@vertex fn vs(@builtin(vertex_index) i:u32)->@builtin(position) vec4f {var p=array<vec2f,3>(vec2f(-0.8,-0.8),vec2f(0.8,-0.8),vec2f(0.0,0.8));return vec4f(p[i],0.,1.);}@fragment fn fs()->@location(0) vec4f {return vec4f(.2,.9,.35,1.);}"});
   device.pushErrorScope("validation");
   set("createRenderPipelineAsync");const pipeline=await device.createRenderPipelineAsync({layout:"auto",vertex:{module:shader,entryPoint:"vs"},fragment:{module:shader,entryPoint:"fs",targets:[{format}]}});
   async function drawRead(texture,label){
    set(label+"_encoder");const buffer=device.createBuffer({size:64*256,usage:GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ}),enc=device.createCommandEncoder(),pass=enc.beginRenderPass({colorAttachments:[{view:texture.createView(),clearValue:{r:.07,g:.20,b:.30,a:1},loadOp:"clear",storeOp:"store"}]});
    pass.setPipeline(pipeline);pass.draw(3);pass.end();enc.copyTextureToBuffer({texture},{buffer,bytesPerRow:256,rowsPerImage:64},{width:64,height:64,depthOrArrayLayers:1});set(label+"_submit");device.queue.submit([enc.finish()]);
    set(label+"_queue_done");await device.queue.onSubmittedWorkDone();set(label+"_map");await buffer.mapAsync(GPUMapMode.READ);
    const a=new Uint8Array(buffer.getMappedRange()),pixel=(x,y)=>{const k=y*256+x*4;return format.startsWith("bgra")?[a[k+2],a[k+1],a[k],a[k+3]]:[...a.slice(k,k+4)]};
    const center=pixel(32,32),corner=pixel(1,1);buffer.unmap();buffer.destroy();const approx=(a,b)=>a.every((v,i)=>Math.abs(v-b[i])<4);return {center,corner,ok:approx(center,[51,230,89,255])&&approx(corner,[18,51,77,255])};
   }
   set("offscreen_texture");const off=device.createTexture({size:[64,64],format,usage:GPUTextureUsage.RENDER_ATTACHMENT|GPUTextureUsage.COPY_SRC});rec.offscreen=await drawRead(off,"offscreen");off.destroy();
   set("canvas_configure");ctx.configure({device,format,usage:GPUTextureUsage.RENDER_ATTACHMENT|GPUTextureUsage.COPY_SRC,alphaMode:"opaque"});
   set("canvas_current_texture");rec.canvas=await drawRead(ctx.getCurrentTexture(),"canvas");
   set("pop_validation");const e=await device.popErrorScope();rec.validation_error=e?.message??null;await new Promise(r=>setTimeout(r,150));rec.device_lost=lost;rec.ok=rec.offscreen.ok&&rec.canvas.ok&&!rec.validation_error&&!lost&&!uncaptured.length;return rec;
  }catch(e){return {...rec,ok:false,error:String(e),failed_stage:stage,device_lost:lost}}
 });
 const png=await page.screenshot({path:path.join(out,"actual-canary.png")});
 const gpu=await browser.newPage();try{await gpu.goto("chrome://gpu",{waitUntil:"domcontentloaded",timeout:20000});await gpu.waitForTimeout(1000);const info=await gpu.locator("body").innerText();await fs.writeFile(path.join(out,"actual-chrome-gpu.txt"),info)}catch(e){await fs.writeFile(path.join(out,"chrome-gpu-hold.txt"),String(e))}
 const receipt={scope:"Actual isolated Chrome WebGPU Mesa Vulkan software candidate; no game, physical GPU, iPhone or public claim",browser_version:browser.version(),icd,args,actual,actual_png_sha:sha(png),pageErrors:errors,consoleRows,actual_ok:actual.ok===true&&errors.length===0&&consoleRows.every(r=>r.type!=="error")};
 await save(path.join(out,"receipt.json"),receipt);console.log(JSON.stringify(receipt,null,2));if(!receipt.actual_ok)process.exitCode=1;
}catch(e){await save(path.join(out,"HOLD.json"),{error:String(e),pageErrors:errors,consoleRows,args,icd});process.exitCode=1}
finally{await browser?.close();server.close()}
