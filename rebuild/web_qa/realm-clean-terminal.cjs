'use strict';
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const {spawn,execFileSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const {join}=require('node:path');
const {writeFileSync}=require('node:fs');
const [zip,out]=process.argv.slice(2);
const SOURCE='e4ed75e8ada48df3ea857d5143f76cb11951d5a4';
const ZIP_SHA='1af36879e543ab4411b55c6a65e6307308cd5955082864cee7bb6ff3862b1e74';
const SITE='http://127.0.0.1:8157/clean/';
const critical=['index.html','index.js','index.wasm','index.pck'];
const digest=b=>createHash('sha256').update(b).digest('hex');
const pythonServer=`import hashlib,http.server,io,json,sys,zipfile
p,expected,commit=sys.argv[1:]
with open(p,"rb") as f:data=f.read()
assert hashlib.sha256(data).hexdigest()==expected
z=zipfile.ZipFile(io.BytesIO(data))
names=z.namelist()
assert len(set(names))==len(names)
proof=json.loads(z.read("production-smoke-receipt.json"))
assert proof["sourceCommit"]==commit and proof["observer"] is False
keys=proof["productionFiles"]
assert len(keys)==20
assert {n for n in names if n.startswith("production/")}=={"production/"+n for n in keys}
package={}
for k,v in keys.items():
 b=z.read("production/"+k)
 assert len(b)==v["bytes"] and hashlib.sha256(b).hexdigest()==v["sha256"]
 package[k]=b
assert b'"persistentPaths":[]' in package["index.html"]
class Serve(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path=="/health":
   key="index.html"
  elif self.path.startswith("/clean/"):
   key=self.path[len("/clean/"):] or "index.html"
  else:key=None
  if key not in package:
   self.send_error(404)
   return
  b=package[key]
  content={"html":"text/html","js":"application/javascript","wasm":"application/wasm","png":"image/png","pck":"application/octet-stream"}.get(key.rsplit(".",1)[-1],"text/plain")
  self.send_response(200)
  self.send_header("Content-Type",content)
  self.send_header("Content-Length",str(len(b)))
  self.send_header("Cache-Control","no-store")
  self.end_headers();self.wfile.write(b)
http.server.ThreadingHTTPServer(("127.0.0.1",8157),Serve).serve_forever()`;
const pixelCheck=`from PIL import Image
import json,sys
im=Image.open(sys.argv[1]).convert("RGB")
assert im.size==(844,390)
def isgold(rgb):
 return max(abs(a-b) for a,b in zip(rgb,(200,166,109)))<=24
def band(a,b):
 return max(sum(isgold(im.getpixel((x,y))) for x in range(245,600)) for y in range(a,b))
def dim(rgb):
 return max(abs(a-b) for a,b in zip(rgb,(23,32,31)))<=11
quiet=sum(dim(im.getpixel((x,y))) for x in range(525,568) for y in range(153,195))/1806
d={"upperGold":band(100,113),"lowerGold":band(276,305),"flatCard":quiet}
if len(sys.argv)==3:
 base=Image.open(sys.argv[2]).convert("RGB")
 assert base.size==im.size
 def diff(box):
  a,b=im.crop(box),base.crop(box)
  return sum(max(abs(x-y) for x,y in zip(p,q))>18 for p,q in zip(a.getdata(),b.getdata()))/(a.width*a.height)
 d["openingSceneDiff"]=diff((168,112,448,268))
 d["openingDockDiff"]=diff((24,336,200,379))
print(json.dumps(d))`;
const watermark=(file,opening)=>JSON.parse(execFileSync('python3',['-c',pixelCheck,file,...(opening?[opening]:[])],{encoding:'utf8',timeout:10000}));
const showsCard=p=>p.upperGold>190 && p.lowerGold>190 && p.flatCard>0.8;
const delay=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 assert(zip&&out,'usage: node realm-clean-terminal.cjs VERIFIED_SOURCE_ARTIFACT.zip OUTPUT-directory');
 const server=spawn('python3',['-c',pythonServer,zip,ZIP_SHA,SOURCE],{stdio:['ignore','ignore','inherit']});
 let browser,page;
 try{
  let up=false;
  for(let i=0;i<40;i++){
   if(server.exitCode!==null)throw Error('artifact verification or server failed');
   try{up=(await fetch('http://127.0.0.1:8157/health')).ok;}catch{}
   if(up)break;
   await delay(250);
  }
  assert(up,'exact production archive server unavailable');
  browser=await chromium.launch({executablePath:process.env.VC_REALM_TERMINAL_CHROMIUM||undefined,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const context=await browser.newContext({viewport:{width:844,height:390},isMobile:true,hasTouch:true,deviceScaleFactor:1});
  await context.addInitScript(()=>{
   window.__terminalIdbOpens=[];
   const old=IDBFactory.prototype.open;
   IDBFactory.prototype.open=function(name,...rest){window.__terminalIdbOpens.push(String(name));return old.call(this,name,...rest);};
  });
  page=await context.newPage();
  const errors=[], responses=new Map();
  let mainNavigations=0;
  page.on('framenavigated',f=>{if(f===page.mainFrame())mainNavigations++;});
  page.on('pageerror',e=>errors.push(String(e)));
  page.on('crash',()=>errors.push('page crashed'));
  page.on('dialog',d=>{errors.push('unexpected dialog: '+d.type());void d.dismiss().catch(()=>{});});
  page.on('console',m=>{if(/CONTEXT_LOST_WEBGL|WebGL.{0,35}context.{0,24}lost|SCRIPT ERROR|Parse Error|shader compilation/i.test(m.text()))errors.push(m.text());});
  page.on('response',r=>{
   if(r.url()===SITE)responses.set('index.html',r);
   else if(r.url().startsWith(SITE)&&critical.includes(r.url().slice(SITE.length)))responses.set(r.url().slice(SITE.length),r);
  });
  await page.goto(SITE,{waitUntil:'domcontentloaded',timeout:60000});
  await page.waitForFunction(()=>!document.querySelector('#status')||document.querySelector('#status-notice')?.textContent.trim(),null,{timeout:90000});
  assert.equal(await page.locator('#status').count(),0,'Godot loading did not complete');
  assert.deepEqual(await page.locator('#canvas').boundingBox(),{x:0,y:0,width:844,height:390});
  const exact=JSON.parse(execFileSync('unzip',['-p',zip,'production-smoke-receipt.json'],{encoding:'utf8'})).servedSha256;
  for(const f of critical){
   assert(responses.get(f)?.ok(),'missing initial '+f);
   const reread=await page.request.get(responses.get(f).url());
   assert(reread.ok()&&digest(await reread.body())===exact[f],f+' differs from exact artifact bytes');
   await reread.dispose();
  }
  assert.deepEqual(await page.evaluate(()=>[typeof window.__frontierQA,typeof window.__realmFootprintQA]),['undefined','undefined']);
  const snap=async(label,reference)=>{
   const file=join(out,'realm-clean-terminal-'+label+'.png');
   await page.screenshot({path:file,timeout:10000});
   return {file,visual:watermark(file,reference)};
  };
  const briefing=await snap('briefing');
  const launch=[323,260]; // actual Stoneward button from the same clean production smoke.
  await page.touchscreen.tap(...launch);
  let opening;
  for(let i=0;i<20;i++){
   await delay(500);
   opening=await snap('opening',briefing.file);
   if(opening.visual.openingSceneDiff>0.18&&opening.visual.openingDockDiff>0.15&&!showsCard(opening.visual))break;
  }
  assert(opening.visual.openingSceneDiff>0.18&&opening.visual.openingDockDiff>0.15&&!showsCard(opening.visual),'not a rendered playable opening');
  const start=Date.now();
  const cap=Number(process.env.VC_REALM_TERMINAL_WALL_MS||1800000);
  assert(cap>=120000&&cap<=2400000,'bounded terminal wait required');
  let found;
  while(Date.now()-start<cap){
   assert.deepEqual(errors,[]);
   await delay(5000);
   const pending=await snap('terminal-sample');
   if(showsCard(pending.visual)){
    await delay(1200);
    const second=await snap('result-repeat');
    if(showsCard(second.visual)){found=await snap('result');break;}
   }
  }
  assert(found&&showsCard(found.visual),'No natural Realm terminal card within the bound; not a win/draw claim');
  const endedAfter=Date.now()-start;
  // Source layout: centered 522 x 259 panel at logical y145; within
  // first 220 x 48 button (x8,y168) + panel content margins and stretch.
  const rematchAt=[329,249];
  await page.touchscreen.tap(...rematchAt);
  let rematch;
  for(let i=0;i<24;i++){
   await delay(500);
   rematch=await snap('rematch',opening.file);
   if(!showsCard(rematch.visual)&&rematch.visual.openingSceneDiff<0.24&&rematch.visual.openingDockDiff<0.26)break;
  }
  assert(!showsCard(rematch.visual)&&rematch.visual.openingSceneDiff<0.24&&rematch.visual.openingDockDiff<0.26,'result click did not return to same rendered match opening');
  assert.equal(mainNavigations,1,'unwanted navigation or reload');
  assert.equal(page.url(),SITE);
  assert.deepEqual(await page.evaluate(()=>window.__terminalIdbOpens),[],'clean Realm opened IndexedDB');
  assert.deepEqual(errors,[]);
  const proof={sourceCommit:SOURCE,archiveSHA256:ZIP_SHA,servedSha256:exact,viewport:[844,390],
   scope:'unchanged clean 2-player Realm ZIP bytes, SwiftShader, no test observer, no iPhone/public claim',
   terminal:'natural canvas result; read winner and reason from result PNG, not from this script',
   restart:'real tap on first result button, same opening visible without reload',
   wallMs:endedAfter,launch,rematchAt,canvas:{opening:opening.visual,result:found.visual,rematch:rematch.visual},
   idbOpens:0};
  writeFileSync(join(out,'realm-clean-terminal-receipt.json'),JSON.stringify(proof,null,2)+'\n');
  console.log(JSON.stringify(proof));
 } catch(e){
  if(page)await page.screenshot({path:join(out,'realm-clean-terminal-failed.png'),timeout:5000}).catch(()=>{});
  throw e;
 } finally {await browser?.close().catch(()=>{});server.kill();}
})().catch(error=>{console.error(error);process.exit(1);});
