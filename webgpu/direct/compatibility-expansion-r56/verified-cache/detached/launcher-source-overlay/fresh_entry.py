#!/usr/bin/env python3
"""Stable Valley & Crown online play entrance, release packaging helper.
No production change; run only as part of a separately authorized Pages stage.
Shared immutable files are re-used only if byte-identical to the prior receipt.
"""
from pathlib import Path
import hashlib
import base64
import json
import re
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlparse

SCHEMA="valley-crown-latest/1"
ROOT="https://penny323mo.github.io/valley-crown/"
ART_FILE="vc-splash-keyart-5749d0bb507d.webp"
ART_SHA="5749d0bb507dba4dabae093115ba412deca5db65339a1c26618ed02c4d96a4f5"
CINEMATIC_SHEET="runtime/royal-cinematic-entry-r33.css"
CINEMATIC_SHA="08312ea4f27b0dda7f9306646aa3c987311e1f73443b305467d9ec4887d3154b"

class TitleSheets(HTMLParser):
    def __init__(self,source):
        super().__init__(convert_charrefs=True);self.sheets=[];self.in_head=False
        self.feed(source);self.close()
    def handle_starttag(self,tag,attrs):
        if tag=="head": self.in_head=True
        if tag=="link" and self.in_head:
            m=dict(attrs)
            if m.get("rel")=="stylesheet": self.sheets.append(m.get("href"))
    def handle_endtag(self,tag):
        if tag=="head": self.in_head=False
def require(q,m):
    if not q: raise ValueError(m)
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def pointer(release_id, entry, source_manifest_sha256, entry_sha256):
    require(re.fullmatch(r"r[1-9][0-9]*",release_id),"invalid release")
    require(entry==f"play/compatibility-expansion-{release_id}.html","wrong versioned entry")
    require(all(re.fullmatch(r"[0-9a-f]{64}",v) for v in (source_manifest_sha256,entry_sha256)),"invalid digest")
    return dict(schema=SCHEMA,release=release_id,entry=entry,source_manifest_sha256=source_manifest_sha256,entry_sha256=entry_sha256)
def launcher_html(root_relative="./"):
    require(root_relative in ("./","../","../../"),"bad launcher depth")
    base=escape(root_relative,quote=True)
    # No imported scripts or cached manifest dependencies before the check.
    return '''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#182523"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="霧谷王旗">
<meta name="robots" content="noindex"><title>霧谷王旗 · Valley &amp; Crown</title>
<link rel="apple-touch-icon" sizes="180x180" href="BASEapple-touch-icon.png"><link rel="icon" href="BASEfavicon.png"><link rel="manifest" href="BASEmanifest.webmanifest">
<style>
/* Native-style fullscreen launch, no webpage wrapper or extra entry button. */
:root{color-scheme:dark;color:#f6ead1;background:#0b1512;font-family:system-ui,-apple-system,"PingFang TC",sans-serif}
*{box-sizing:border-box}html,body{margin:0;width:100%;height:100%;overflow:hidden;overscroll-behavior:none}
body{min-height:100dvh;position:relative;background:#0b1512;isolation:isolate}
body:before{content:"";position:absolute;inset:0;background:#25382d url("BASEvc-splash-keyart-5749d0bb507d.webp") 60% 50%/cover no-repeat;z-index:-3}
body:after{content:"";position:absolute;inset:0;z-index:-2;pointer-events:none;background:linear-gradient(90deg,#081310ef 0%,#0d1917c4 27%,#14211b22 72%),linear-gradient(0deg,#07120ff2 0%,#0c171321 40%,#0c171331 70%),radial-gradient(ellipse at center,transparent 30%,#07120f66 100%)}
main{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:space-between;padding:max(24px,env(safe-area-inset-top)) max(clamp(28px,6vw,86px),env(safe-area-inset-right)) max(clamp(24px,7vh,60px),env(safe-area-inset-bottom)) max(clamp(28px,6vw,86px),env(safe-area-inset-left));overflow:hidden}
.brand{margin:auto 0 0;max-width:590px;padding:0 0 clamp(28px,8vh,100px)}
.crest{display:flex;align-items:center;gap:13px;margin-bottom:18px;color:#d8b975;font:600 10px/1 system-ui;letter-spacing:.28em;text-transform:uppercase}
.crest svg{width:54px;height:42px;filter:drop-shadow(0 5px 6px #0008)}
h1{margin:0;font:750 clamp(39px,7.8vw,94px)/1.10 "Songti TC","Noto Serif TC",serif;letter-spacing:.105em;color:#f1dfae;text-shadow:0 3px 0 #392c19,0 5px 16px #000c}
h2{margin:8px 0 0;font:400 clamp(18px,3.2vw,35px)/1.25 Georgia,serif;letter-spacing:.20em;color:#ceb778;text-transform:uppercase;text-shadow:0 2px 8px #000b}
.loading{max-width:450px;margin-top:0}
.rule{width:min(100%,420px);height:1px;position:relative;background:#ad935a55;margin:0 0 18px}
.rule:before{content:"";position:absolute;left:0;top:-1px;background:#dbbd79;width:48px;height:3px;animation:glide 1.7s ease-in-out infinite;box-shadow:0 0 12px #ffe4a7aa}
@keyframes glide{0%{left:0;opacity:.55}50%{left:calc(100% - 48px);opacity:1}100%{left:0;opacity:.55}}
.status{color:#e9dec0;line-height:1.4;font:650 14px/1.5 system-ui;margin:0 0 4px;letter-spacing:.02em}.badge{color:#c6b181;font-size:11px;letter-spacing:.10em}
button{display:block;margin-top:16px;min-height:48px;min-width:126px;padding:0 24px;border:1px solid #bc9c61;background:linear-gradient(#5e5034,#302c21);border-radius:2px;color:#f5e9cd;font:700 15px system-ui;cursor:pointer}
button[hidden]{display:none!important}button:focus-visible{outline:2px solid #ffe4a2;outline-offset:3px}
body[data-failure=true] .rule:before{animation:none;left:0;background:#e19566;width:48px}
@media(orientation:portrait){body:before{background-position:58% 42%}body:after{background:linear-gradient(0deg,#07120ff8 0%,#101b16b0 45%,#15221b15 80%),radial-gradient(ellipse,#09141011 15%,#07120f55 100%)}main{padding:max(24px,env(safe-area-inset-top)) max(24px,env(safe-area-inset-right)) max(38px,env(safe-area-inset-bottom)) max(24px,env(safe-area-inset-left))}.brand{padding-bottom:34px}.crest{margin-bottom:12px}h1{font-size:clamp(37px,10vw,61px);letter-spacing:.055em}h2{font-size:18px;letter-spacing:.11em}.loading{width:100%}}
@media(max-height:430px) and (orientation:landscape){.brand{padding-bottom:14px}.crest{margin-bottom:7px}.crest svg{width:32px;height:27px}h1{font-size:clamp(32px,6.6vw,49px)}h2{font-size:17px;margin-top:2px}.rule{margin-bottom:8px}}
@media(prefers-reduced-motion:reduce){.rule:before{animation:none;left:18%}}
</style></head><body><main><div class="brand"><div class="crest"><svg viewBox="0 0 100 76" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round"><path d="M12 54L5 19 31 39 50 8 69 39 95 19 88 54Z" fill="#6d542c"/><path d="M12 54L88 54 83 65 17 65Z" fill="#a78545"/><path d="M50 8V53M31 39L39 54M69 39L61 54M23 65L50 73 77 65"/><path d="M8 14L12 5 16 14 12 19ZM46 7L50 0 54 7 50 14ZM84 14L88 5 92 14 88 19Z" fill="#e9c87e"/></svg><span>VALLEY &amp; CROWN</span></div>
<h1>霧谷王旗</h1><h2>Valley &amp; Crown</h2></div>
<div class="loading"><div class="rule" aria-hidden="true"></div><p id="status" class="status" role="status">正在準備王國……</p><div id="version" class="badge" aria-live="polite">核對最新發布</div><button id="launch" hidden type="button" disabled>重新連線</button><noscript>請啟用 JavaScript 開啟遊戲。</noscript></div></main>
<script>
(() => {
  "use strict";
  const root = new URL("BASE", location.href);
  const button = document.getElementById("launch");
  const status = document.getElementById("status");
  const version = document.getElementById("version");
  let inFlight = null;
  let latest = null;
  let entering = false;
  let requestNo = 0;
  function readPointer(v) {
    if (!v || Object.keys(v).sort().join(",") !== "entry,entry_sha256,release,schema,source_manifest_sha256" ||
        v.schema !== "valley-crown-latest/1" ||
        !/^r[1-9][0-9]*$/.test(v.release) ||
        !/^[0-9a-f]{64}$/.test(v.source_manifest_sha256) ||
        !/^[0-9a-f]{64}$/.test(v.entry_sha256) ||
        v.entry !== "play/compatibility-expansion-"+v.release+".html") throw Error("invalid release pointer");
    const entry = new URL(v.entry, root);
    if (entry.origin !== root.origin || !entry.pathname.startsWith(root.pathname+"play/")) throw Error("invalid route");
    entry.searchParams.set("release", v.source_manifest_sha256);
    entry.searchParams.set("entry_sha256", v.entry_sha256);
    return { release: v.release, entry: entry.href, sha: v.entry_sha256 };
  }
  function nonce(){
    const n = new Uint32Array(2);
    crypto.getRandomValues(n);
    return Date.now()+"-"+n[0]+"-"+n[1]+"-"+(++requestNo);
  }
  // Small trust gate only: never download the engine, PCK or assets here.
  // Validate decoded byte length even with compressed HTTP or missing headers.
  async function boundedBytes(response, limit) {
    if (!response.ok || response.redirected || !response.body) throw Error("release unavailable");
    const announced = response.headers.get("Content-Length");
    if (announced !== null && (!/^\\d+$/.test(announced) || Number(announced) > limit)) throw Error("oversized release metadata");
    const reader = response.body.getReader();
    const chunks = [];
    let n = 0;
    try {
      for (;;) {
        const item = await reader.read();
        if (item.done) break;
        n += item.value.byteLength;
        if (n > limit) { void reader.cancel().catch(() => {}); throw Error("oversized release metadata"); }
        chunks.push(item.value);
      }
    } finally { reader.releaseLock(); }
    const bytes = new Uint8Array(n);
    let at = 0;
    for (const chunk of chunks) { bytes.set(chunk, at); at += chunk.byteLength; }
    return bytes;
  }
  async function verifyEntry(candidate, options) {
    const entry = new URL(candidate.entry);
    // Nonce is only for the bounded HTML check; navigation remains version-addressed.
    entry.searchParams.set("_", nonce());
    const bytes = await boundedBytes(await fetch(entry, options), 131072);
    if (!crypto.subtle) throw Error("secure SHA-256 required");
    const digest = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)), x => x.toString(16).padStart(2,"0")).join("");
    if (digest !== candidate.sha) throw Error("published entry bytes do not match pointer");
  }
  async function check() {
    if(inFlight) return inFlight;
    latest = null;
    button.disabled = true; button.hidden = true; document.body.dataset.failure = "false";
    status.textContent = "正在準備王國……";
    version.textContent = "核對最新發布";
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 9000);
    const request = (async () => {
      try {
        if(navigator.serviceWorker?.controller)throw Error("HOLD controlled route");
        const url = new URL("latest.json", root);
        url.searchParams.set("_", nonce());
        const requestOptions = {cache:"no-store",credentials:"same-origin",redirect:"error",signal:controller.signal};
        const reply = await fetch(url, requestOptions);
        const raw = await boundedBytes(reply, 4096);
        const candidate = readPointer(JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(raw)));
        await verifyEntry(candidate, requestOptions);
        if(navigator.serviceWorker?.controller)throw Error("HOLD controlled route");
        latest = candidate;
        version.textContent = "目前最新發布版 "+latest.release.toUpperCase();
        status.textContent = "正在載入戰略主選單……";
        return latest;
      } catch (_) {
        latest = null;
        version.textContent = "未能核對版本";
        status.textContent = "網絡或發布伺服器暫時未能確認最新版本，請重試。";
        document.body.dataset.failure = "true";
        button.hidden = false; button.textContent = "重新連線";
        return null;
      } finally {
        clearTimeout(timer);
        button.disabled = false;
      }
    })();
    inFlight = request;
    try { return await request; } finally { if(inFlight === request) inFlight = null; }
  }
  async function openLatest() {
    if(entering || document.visibilityState !== "visible") return;
    entering = true;
    try {
      const confirmed = await check();
      if(confirmed && document.visibilityState === "visible") location.replace(confirmed.entry);
    } finally { entering = false; }
  }
  button.addEventListener("click", () => { void openLatest(); });
  addEventListener("pageshow", () => { void openLatest(); });
  document.addEventListener("visibilitychange", () => { if(document.visibilityState==="visible") void openLatest(); });
  void openLatest();
})();
</script></body></html>'''.replace("BASE",base)
def stage_fresh_entry(site, release_id, manifest_sha, prior_receipt, previous_entry_aliases=()):
    """After stage has assembled exact native package, before hashing receipt.

    Strictly reject any changed bytes at a previously used shared asset URL.
    If that happens the future release needs genuinely versioned asset URLs,
    rather than pretending a query on entry also evicts shared dependencies.
    """
    site=Path(site)
    entry=site/"play"/f"compatibility-expansion-{release_id}.html"
    require(entry.is_file(),"missing current entry")
    art=base64.b64decode((Path(__file__).parent/"vc-splash-keyart-v1.b64").read_text().strip(),validate=True)
    require(hashlib.sha256(art).hexdigest()==ART_SHA,"incorrect splash key art")
    prior_art=site/ART_FILE
    require(not prior_art.exists() or sha(prior_art)==ART_SHA,"splash filename collision")
    prior_art.write_bytes(art)
    # Skin actual entry host's existing native title controls (CSS only).
    # Never change action tokens, access gating, native state or save settings.
    original=entry.read_text(encoding="utf-8")
    require(original.count("</head>")==1 and "vc-launch-menu-skin" not in original,"unexpected entry markup")
    sheets=TitleSheets(original).sheets
    cinematic=CINEMATIC_SHEET in sheets
    if int(release_id[1:])>=33:
        # >= R33 cannot silently revert to legacy/title website styling.
        require(sheets.count(CINEMATIC_SHEET)==1,"missing/duplicate exact R33 cinematic title sheet")
    if cinematic:
        actual=entry.parent/CINEMATIC_SHEET
        require(sheets.count(CINEMATIC_SHEET)==1 and actual.is_file() and sha(actual)==CINEMATIC_SHA,
                "cinematic title sheet bytes mismatch")
        # Preserve the qualified candidate title layout exactly; the legacy
        # inline !important styles would otherwise change the tested look.
    else:
        css=(Path(__file__).parent/"menu_skin.css").read_text(encoding="utf-8")
        require("</style>" not in css,"invalid menu skin")
        entry.write_text(original.replace("</head>",'<style id="vc-launch-menu-skin">'+css+'</style>\n</head>',1),encoding="utf-8")
    old=prior_receipt["staged_files"]
    mutable={"index.html","play/index.html","play/credits.html","manifest.webmanifest","latest.json","release-receipt.json"}
    aliases=list(previous_entry_aliases)
    for path in aliases:
        require(re.fullmatch(r"play/compatibility-expansion-r[1-9][0-9]*\.html",path) or re.fullmatch(r"builds/vc-[0-9a-f]+/index\.html",path),"unsafe historical alias")
        require(path!=entry.relative_to(site).as_posix(),"cannot replace active entry")
    mutable.update(aliases)
    for name,rec in old.items():
        p=site/name
        if name not in mutable and p.is_file():
            require(sha(p)==rec["sha256"],"shared resource URL changed bytes: "+name)
    require(0<entry.stat().st_size<=131072,"current entry exceeds launcher byte gate")
    out=pointer(release_id,entry.relative_to(site).as_posix(),manifest_sha,sha(entry))
    encoded=(json.dumps(out,sort_keys=True,separators=(",",":"))+"\n").encode("utf-8")
    require(len(encoded)<=4096,"release pointer exceeds launcher byte gate")
    (site/"latest.json").write_bytes(encoded)
    for name,depth in [("index.html","./"),("play/index.html","../")]+[(name,"../" if name.startswith("play/") else "../../") for name in aliases]:
        dst=site/name
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_text(launcher_html(depth),encoding="utf-8")
    # Pointer must be generated only after the current entry bytes are final.
    require(sha(entry)==out["entry_sha256"],"current entry changed after pointing to it")
    return out
