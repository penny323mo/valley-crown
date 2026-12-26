import fs from "node:fs/promises";
import path from "node:path";
import {createRequire} from "node:module";
import {createHash} from "node:crypto";
const require=createRequire(import.meta.url),[url,out,playwrightRoot]=process.argv.slice(2);
if(!url||!out||!playwrightRoot||!url.startsWith("http://127.0.0.1:"))throw Error("exact local CI preview, output, pinned playwright root required");
const pkg=require(require.resolve("playwright",{paths:[playwrightRoot]}));
const {chromium}=pkg;
if(typeof chromium?.launch!=="function")throw Error("Pinned actual Playwright CJS chromium.launch API unavailable");
await fs.mkdir(out,{recursive:false});
const planned=[["three-webgpu","home","common","show"],["three-webgpu","home","enhanced","show"],["three-webgpu","home","common","hide"]];
const results=[];
for(const [renderer,scene,quality,water] of planned){
 const label=[renderer,scene,quality,water].join("-"),d=path.join(out,label);await fs.mkdir(d);
 let browser;
 const consoleRows=[];const errors=[];
 try{
  // CI is explicitly software-capable only. Actual backend and adapter
  // identity are measured, never inferred from Chromium command-line flags.
  browser=await chromium.launch({headless:true,args:["--enable-unsafe-webgpu","--enable-unsafe-swiftshader","--use-angle=swiftshader","--disable-vulkan-surface","--no-sandbox"]});
  const context=await browser.newContext({viewport:{width:844,height:390},deviceScaleFactor:1,isMobile:false,hasTouch:true});
  const page=await context.newPage();page.on("console",m=>consoleRows.push({type:m.type(),text:m.text()}));page.on("pageerror",e=>errors.push(String(e)));
  const u=new URL(url);u.searchParams.set("renderer",renderer);u.searchParams.set("scene",scene);u.searchParams.set("quality",quality);u.searchParams.set("qa","1");u.searchParams.set("allow_unported","1");u.searchParams.set("manifest","/assets/original/scene.json");u.searchParams.set("asset_base","/assets/original/");u.searchParams.set("terrain_atlas","/assets/terrain/terrain-pbr.json");u.searchParams.set("water",water);
  await page.goto(u.href,{waitUntil:"domcontentloaded",timeout:60000});
  await page.waitForFunction(()=>window.__VC_READY||window.__VC_ERROR,null,{timeout:120000});
  const meta=await page.evaluate(()=>({ready:window.__VC_READY,error:window.__VC_ERROR,meta:window.__VC_META}));
  if(!meta.ready||meta.error)throw Error(meta.error??"actual scene did not become ready");
  const first=path.join(d,"actual-browser-first.png");await page.screenshot({path:first,fullPage:false});
  const firstBytes=await fs.readFile(first);await fs.writeFile(path.join(d,"first-receipt.json"),JSON.stringify({scope:"actual real browser first ready frame, before benchmark; no product claim",requested:renderer,backend:meta.meta.actual_backend,source_sha:meta.meta.source_sha,source_triangles:meta.meta.source_triangles,material_port:meta.meta.material_port,actual_png_sha256:createHash("sha256").update(firstBytes).digest("hex"),actual_png_bytes:firstBytes.length,consoleRows:[...consoleRows],pageErrors:[...errors]},null,2)+"\n");
  const probe=await page.evaluate(async()=>{try{const a=await navigator.gpu?.requestAdapter();if(!a)return {available:false};const i=a.info??{};return {available:true,isFallbackAdapter:a.isFallbackAdapter??null,vendor:i.vendor??null,architecture:i.architecture??null,device:i.device??null,description:i.description??null,timestamp_query:a.features?.has("timestamp-query")??false}}catch(e){return {available:false,error:String(e)}}});
  const bench=await page.evaluate(()=>window.__VC_RUN_BENCHMARK({warmup:90,frames:240,gpuFrames:20}));
  const png=path.join(d,"actual-browser.png");await page.screenshot({path:png,fullPage:false});
  const pngBytes=await fs.readFile(png),pngSha=createHash("sha256").update(pngBytes).digest("hex");
  const expected=renderer.endsWith("webgpu")?"webgpu":"webgl2";
  const mp=bench.material_port;
  const actualOK=mp?.actualBackend==="webgpu"&&mp?.actual_source_glb===bench.source_sha&&mp?.unported_material_count===0&&mp?.visual_admission===false&&mp?.water_hidden_research_test===(water==="hide")&&mp?.live_fog_qualified===false&&bench.source_tick===10&&bench.comparison_eligible===false&&bench.actual_backend===expected&&bench.loaded.triangles===bench.source_triangles&&bench.cpu_submit_ms.sample_count===240&&bench.wall_frame_interval_ms.sample_count>=239&&bench.actual_draw_calls.sample_count>0&&bench.actual_submitted_primitives.sample_count>0&&bench.errors.length===0&&errors.length===0&&consoleRows.filter(r=>r.type==="error").length===0;
  const receipt={scope:"actual Chromium private software-capable cloud render; no iPhone/hardware/public claim",requested:renderer,expected_backend:expected,browser_version:browser.version(),actual_backend:bench.actual_backend,adapter_probe:probe,actual_png_sha256:pngSha,actual_png_bytes:pngBytes.length,bench,actual_ok:actualOK,consoleRows,pageErrors:errors};
  await fs.writeFile(path.join(d,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
  results.push({label,status:actualOK?"PASS":"HOLD",actual_backend:bench.actual_backend,triangles:bench.loaded.triangles,png_sha256:pngSha,wall_p95_ms:bench.wall_frame_interval_ms.p95,gpu_timestamp_p95_ms:bench.gpu_render_timestamp_ms?.p95??null});
 }catch(e){results.push({label,status:"HOLD",error:String(e)});await fs.writeFile(path.join(d,"HOLD.json"),JSON.stringify({scope:"actual attempt failure; no fabricated PNG",error:String(e),consoleRows,pageErrors:errors},null,2)+"\n")}
 finally{await browser?.close()}
}
await fs.writeFile(path.join(out,"matrix.json"),JSON.stringify({scope:"actual full-world same frozen GLB real PBR port common/enhanced and water-hide diagnostic; strict WebGPU; no product, live fog or mobile GPU claim",results},null,2)+"\n");
console.log(JSON.stringify(results,null,2));if(results.some(x=>x.status!=="PASS"))process.exitCode=1;
