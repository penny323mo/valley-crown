"""R26 cinematic native boot and truthful loading instrument.
Reuses the exact existing original title illustration; no simulation/lease/commands,
no prefetch or network requests beyond the single small, hashed decorative image.
The actual Godot callback is the only source of byte progress; battle phases
continue to follow the existing admitted native stages. No percentage estimate.
"""
from pathlib import Path
import hashlib,base64
ART_SHA='5749d0bb507dba4dabae093115ba412deca5db65339a1c26618ed02c4d96a4f5'
ART='runtime/vc-loading-keyart-5749d0bb507d.webp'
CSS=r'''
/* Original illustrated campaign mural, not a screenshot or map preview. */
body #vc-static-loading,body #vc-r26-boot{
 position:fixed;inset:0;z-index:2147483646;box-sizing:border-box;
 display:grid!important;align-items:stretch!important;justify-items:stretch!important;
 background:linear-gradient(90deg,#07110ee6 0%,#0a160f9c 29%,#12231813 74%),linear-gradient(0deg,#07100ef5 0%,#0b19167a 23%,transparent 65%),#253a2e url("vc-loading-keyart-5749d0bb507d.webp") 62% 47%/cover no-repeat!important;
 padding:max(23px,env(safe-area-inset-top)) max(30px,env(safe-area-inset-right)) max(22px,env(safe-area-inset-bottom)) max(30px,env(safe-area-inset-left))!important;
 color:#f0e3be!important;text-align:left;overflow:hidden!important;isolation:isolate;pointer-events:auto;
 font:500 16px/1.45 system-ui,-apple-system,"PingFang TC",sans-serif;
}
body #vc-static-loading[hidden],body #vc-r26-boot[hidden]{display:none!important}
body #vc-static-loading::before,body #vc-static-loading::after,body #vc-r26-boot::before{
 content:"";position:absolute;inset:max(8px,env(safe-area-inset-top)) max(8px,env(safe-area-inset-right)) max(8px,env(safe-area-inset-bottom)) max(8px,env(safe-area-inset-left));border:1px solid #94784c73;box-shadow:inset 0 0 0 3px #09120e44;pointer-events:none;z-index:-1;clip-path:none!important;
}
body #vc-static-loading::after{inset:15px;border:0;box-shadow:none;background:linear-gradient(135deg,#eac98d 0 1px,transparent 2px) left top/22px 22px no-repeat,linear-gradient(225deg,#eac98d 0 1px,transparent 2px) right top/22px 22px no-repeat}
body #vc-static-loading>div,body #vc-r26-boot>div{
 max-width:none!important;width:100%!important;min-height:0;display:grid!important;
 grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr) auto;
 justify-items:start!important;align-items:end;gap:12px!important;padding:0!important;
 background:none!important;border:0!important;border-radius:0!important;box-shadow:none!important;
}
body #vc-static-loading .vc-r26-brand,body #vc-r26-boot .vc-r26-brand{
 display:grid;align-content:end;justify-items:start;gap:8px;padding-bottom:clamp(9px,5vh,52px);width:min(100%,650px);
}
body #vc-static-loading img.vc-r23-loading-crest,body #vc-r26-boot img{
 width:clamp(49px,8vw,86px)!important;height:auto!important;aspect-ratio:1;border:0!important;border-radius:0!important;background:none!important;box-shadow:0 3px 12px #0009!important;
}
body #vc-static-loading .vc-r23-loading-mark,body #vc-r26-boot .vc-r23-loading-mark{
 display:block!important;width:auto!important;font:700 clamp(12px,1.9vw,20px)/1.2 Georgia,serif!important;color:#d5b875!important;letter-spacing:.18em;text-shadow:0 2px 6px #0009;
}
body #vc-static-loading .vc-r23-loading-mark::before,body #vc-static-loading .vc-r23-loading-mark::after{display:none!important}
body #vc-static-loading h2,body #vc-r26-boot h2{
 font:750 clamp(32px,5.8vw,72px)/1.13 "Songti TC","Noto Serif TC",serif!important;color:#f1dfae!important;text-shadow:0 3px 0 #392c19,0 5px 14px #000d!important;letter-spacing:.09em!important;margin:0!important;
}
body #vc-static-loading .vc-r26-instrument,body #vc-r26-boot .vc-r26-instrument{
 width:min(100%,565px);display:grid;gap:8px;min-width:0;
 border-top:1px solid #c3a5759e;padding-top:13px;background:linear-gradient(90deg,#09130fa9,transparent);
}
body #vc-static-loading p,body #vc-r26-boot p{color:#f3e7d2!important;font:650 clamp(14px,2.4vw,18px)/1.35 system-ui,sans-serif!important;margin:0!important;min-height:0!important;text-shadow:0 2px 6px #000}
body #vc-static-loading .vc-r23-load-line{width:100%!important;min-width:0;max-width:100%;margin:3px 0!important;padding:5px 0!important;gap:6px!important;display:flex!important;position:relative}
body #vc-static-loading .vc-r23-load-line[hidden]{display:none!important}
body #vc-static-loading .vc-r23-load-line::before{display:none!important}
body #vc-static-loading .vc-r23-load-line>li{
 justify-items:start!important;text-align:left;gap:5px!important;font:650 clamp(9px,1.7vw,12px)/1.25 system-ui,sans-serif;
 border-bottom:2px solid #806e499e;padding:0 0 5px;color:#d5cab0!important;white-space:nowrap;
}
body #vc-static-loading .vc-r23-load-line>li::before{
 content:"";width:8px!important;height:8px!important;transform:rotate(45deg);border-color:#a7915e!important;box-shadow:none!important;background:#152018!important
}
body #vc-static-loading .vc-r23-load-line>li[data-state="active"]{border-color:#f4cd7d;color:#ffe7a7!important}
body #vc-static-loading .vc-r23-load-line>li[data-state="active"]::before{box-shadow:0 0 9px #f7d78c!important;background:#e4c278!important}
body #vc-static-loading .vc-r23-load-line>li[data-state="done"]{border-color:#71987f;color:#d2e7ca!important}
body #vc-static-loading .vc-r23-load-line>li[data-state="done"]::before{background:#91b694!important;border-color:#c4e4bd!important}
body #vc-static-loading .vc-r26-download{display:grid;gap:5px;color:#ddca9c;font-size:12px;font-variant-numeric:tabular-nums}
body #vc-static-loading .vc-r26-download[hidden]{display:none!important}
body #vc-static-loading progress.vc-r26-meter{width:100%;height:8px;appearance:none;border:1px solid #8b764c;background:#1a231b;border-radius:1px;overflow:hidden}
body #vc-static-loading progress.vc-r26-meter::-webkit-progress-bar{background:#1a231b}
body #vc-static-loading progress.vc-r26-meter::-webkit-progress-value{background:linear-gradient(90deg,#806b3d,#e8cd85)}
body #vc-static-loading progress.vc-r26-meter::-moz-progress-bar{background:linear-gradient(90deg,#806b3d,#e8cd85)}
body #vc-static-loading .vc-r26-instrument button{width:max-content;color:#f4dfb7;border:1px solid #c5a269!important;background:linear-gradient(#635135,#2d2a1e)!important;box-shadow:0 3px 12px #0009!important;margin-top:4px;min-height:48px!important}
body #vc-static-loading .vc-r26-instrument button[hidden]{display:none!important}
body #vc-static-loading .vc-r26-instrument button:focus-visible{outline:2px solid #ffe6a4;outline-offset:3px}
body #vc-static-loading[data-r26-failed="true"] .vc-r26-instrument{border-top-color:#ce946e}
@media(orientation:portrait){
 body #vc-static-loading,body #vc-r26-boot{padding:max(22px,env(safe-area-inset-top)) max(23px,env(safe-area-inset-right)) max(25px,env(safe-area-inset-bottom)) max(23px,env(safe-area-inset-left))!important;background:linear-gradient(0deg,#07120ff7 0%,#101b16ba 43%,#15221b17 79%),#253a2e url("vc-loading-keyart-5749d0bb507d.webp") 60% 42%/cover no-repeat!important}
 body #vc-static-loading h2,body #vc-r26-boot h2{font-size:clamp(35px,10vw,58px)!important}
 body #vc-static-loading .vc-r26-brand,body #vc-r26-boot .vc-r26-brand{padding-bottom:15px}
}
@media(max-height:360px) and (orientation:landscape){
 body #vc-static-loading,body #vc-r26-boot{padding:max(13px,env(safe-area-inset-top)) max(19px,env(safe-area-inset-right)) max(12px,env(safe-area-inset-bottom)) max(19px,env(safe-area-inset-left))!important}
 body #vc-static-loading .vc-r26-brand,body #vc-r26-boot .vc-r26-brand{gap:3px;padding-bottom:5px}
 body #vc-static-loading img.vc-r23-loading-crest,body #vc-r26-boot img{width:42px!important}
 body #vc-static-loading h2,body #vc-r26-boot h2{font-size:clamp(30px,5vw,43px)!important}
 body #vc-static-loading .vc-r26-instrument,body #vc-r26-boot .vc-r26-instrument{gap:5px;padding-top:7px}
}
'''
def once(s,a,b):
 if s.count(a)!=1: raise ValueError('R26 startup exact anchor '+repr(a[:100])+' count '+str(s.count(a)))
 return s.replace(a,b,1)

def transform_html(s):
 # Markup exists before any heavy scripts; removed only by live loading UI or
 # host/engine error. No script dependency or network restart.
 s=once(s,'<script type="importmap">','<link rel="stylesheet" href="runtime/compatibility-loading-r26.css">\n<script type="importmap">')
 s=once(s,'<script src="vc-static-config.js"></script>', '''<section id="vc-r26-boot" role="status" aria-live="polite">
 <div><div class="vc-r26-brand"><img src="vc-r3-icon-180.png" alt=""><div class="vc-r23-loading-mark">VALLEY &amp; CROWN</div><h2>霧谷王旗</h2></div><div class="vc-r26-instrument"><p>準備遊戲核心…</p></div></div>
 </section>
 <script src="vc-static-config.js"></script>''')
 s=once(s,"function displayFailureNotice(err) {","function displayFailureNotice(err) {\n\t\tdocument.getElementById('vc-r26-boot')?.remove();\n\t\twindow.dispatchEvent(new CustomEvent('vc-r26-engine-failed'));")
 s=once(s,"'onProgress': function (current, total) {","'onProgress': function (current, total) {\n\t\t\t\twindow.dispatchEvent(new CustomEvent('vc-r26-engine-progress',{detail:{current,total}}));")
 s=once(s,"}).then(() => {\n\t\t\tsetStatusMode('hidden');","}).then(() => {\n\t\t\twindow.dispatchEvent(new CustomEvent('vc-r26-engine-ready'));\n\t\t\tsetStatusMode('hidden');")
 return s

# Progress state is pure and source-tested; no interpolation or estimates.
BYTE_STATE=r'''function createR26DownloadState(){
 let current=0,total=0,finished=false;
 function read(){return {current,total,finished,known:!finished&&Number.isFinite(total)&&total>0};}
 function sample(c,t){
  if(finished)return read();
  if(Number.isFinite(c)&&Number.isFinite(t)&&t>0&&c>=0&&c<=t){current=c;total=t;}
  else {current=0;total=0;}
  return read();
 }
 function done(){finished=true;return read();}
 return {sample,done,read};
}
'''

def transform_launch(s):
 anchor='box.append(r23Crest,r23Mark,head,sub,r23Line,returnButton);cover.append(box);document.body.append(cover);'
 repl=BYTE_STATE+'''const r26Brand=document.createElement("div");r26Brand.className="vc-r26-brand";r26Brand.append(r23Crest,r23Mark,head);
const r26Instrument=document.createElement("div");r26Instrument.className="vc-r26-instrument";sub.setAttribute("aria-live","polite");
const r26Download=document.createElement("div");r26Download.className="vc-r26-download";r26Download.hidden=true;
const r26Meter=document.createElement("progress");r26Meter.className="vc-r26-meter";r26Meter.setAttribute("aria-label","已下載遊戲核心資料");
const r26ByteLabel=document.createElement("span");r26Download.append(r26Meter,r26ByteLabel);
r26Instrument.append(sub,r26Download,r23Line,returnButton);box.append(r26Brand,r26Instrument);cover.append(box);document.body.append(cover);
document.getElementById("vc-r26-boot")?.remove();cover.removeAttribute("aria-live");cover.removeAttribute("role");
const r26Downloads=createR26DownloadState();const r26MiB=n=>(n/1048576).toFixed(1);
let r26LastByteText="";
function r26PaintDownload(state){
 r26Download.hidden=!state.known||cover.hidden||loading||fatal;
 if(r26Download.hidden)return;
 const label=r26MiB(state.current)+" / "+r26MiB(state.total)+" MiB · 遊戲核心資料";
 if(label===r26LastByteText)return;r26LastByteText=label;
 r26Meter.max=state.total;r26Meter.value=state.current;r26ByteLabel.textContent=label;
}
window.addEventListener("vc-r26-engine-progress",e=>{r26PaintDownload(r26Downloads.sample(e.detail?.current,e.detail?.total));});
window.addEventListener("vc-r26-engine-ready",()=>{r26Downloads.done();r26Download.hidden=true;if(!cover.hidden&&!loading&&!fatal){sub.textContent="準備王國主選單…";}});
window.addEventListener("vc-r26-engine-failed",()=>{r26Downloads.done();cover.hidden=true;});'''
 s=once(s,anchor,repl)
 s=once(s,'const overlay=(text,visible=true,canReturn=false)=>{message=text;sub.textContent=text;cover.hidden=!visible;returnButton.hidden=!canReturn;};',
 '''const overlay=(text,visible=true,canReturn=false)=>{message=text;if(sub.textContent!==text)sub.textContent=text;cover.hidden=!visible;returnButton.hidden=!canReturn;cover.dataset.r26Failed=String(fatal);r26PaintDownload(r26Downloads.read());};''')
 # Actual gate rows are still the existing authoritative sequence. Clarify
 # what is confirmed vs ongoing, with no progress estimate based on elapsed time.
 s=once(s,'"actual_first_frame_completion":[5,"戰場準備就緒"]','"actual_first_frame_completion":[5,"首幀已確認 · 等候戰局接管"]')
 return s

def overlay(p):
 candidates=(Path(__file__).resolve().parent.parent/'pages-fresh-entry'/'vc-splash-keyart-v1.b64',Path('/tmp/vc-r26-next/webgpu/direct/pages-fresh-entry/vc-splash-keyart-v1.b64'))
 art=None
 for src in candidates:
  if src.is_file():
   art=base64.b64decode(src.read_text().strip(),validate=True)
   break
 if art is None or hashlib.sha256(art).hexdigest()!=ART_SHA:raise ValueError('exact existing original key art required')
 return {ART:art,'runtime/compatibility-loading-r26.css':CSS.encode()}
