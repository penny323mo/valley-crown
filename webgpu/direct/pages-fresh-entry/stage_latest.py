#!/usr/bin/env python3
"""Stage, never deploy, a current exact cloud candidate with immutable shared URLs.
Only use after separate owner-authorized Pages release, not automatic CI.
"""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,re,shutil,sys
from fresh_entry import stage_fresh_entry,ROOT
from native_identity import verify_native
PCK="0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344"
WASM="26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6"
ICON_180="ccaea38fad542c1330f35a06c9468ca44cc8c520731ab6b5bed498c3d0995964"
ICON_128="9ce1676861e3ff1a2f2d86c2239583f377e57890a0e6ce2c112ca55405ce8448"
def ck(q,m):
 if not q:raise ValueError(m)
def H(b):return hashlib.sha256(b).hexdigest()
def row(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':H(b)}
def exactly(s,a,b):
 ck(s.count(a)==1,'unexpected entry '+a);return s.replace(a,b,1)
def write(p,s):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def patch_host(s, release):
    s = exactly(s, "/* R6 private host qualification. No public rollout or storage mutation.",
        f"/* {release.upper()}: owner-authorized GitHub Pages development playtest. The source candidate remains private-provenance. No storage mutation.")
    s = exactly(s,
        ' const hosted=here.origin==="https://vc-host.test:18443"&&here.pathname==="/"+entry;',
        ' const hosted=here.origin==="https://vc-host.test:18443"&&here.pathname==="/"+entry;\n'
        ' const pagesHosted=here.origin==="https://penny323mo.github.io"&&here.pathname==="/valley-crown/play/"+entry;')
    s = exactly(s, 'if(!loopback&&!hosted)reasons.push("unnamed host (separate release qualification required)")',
        'if(!loopback&&!hosted&&!pagesHosted)reasons.push("unnamed host (separate release qualification required)")')
    s = exactly(s, 'hosted?"local-https-host-equivalent":"unqualified-host"',
        'hosted?"local-https-host-equivalent":pagesHosted?"github-pages-authorized-playtest":"unqualified-host"')
    # Actual public host exposure is not a hardware qualification. The original
    # static cfg and its private source/proof flags are intentionally unchanged.
    s = exactly(s, 'public_rollout:false',
        'public_rollout:pagesHosted&&reasons.length===0,source_candidate_public:false,commercial_release:false')
    return s

def patch_entry(s, release):
    s = exactly(s, '<html lang="en">', '<html lang="zh-Hant">')
    s = exactly(s, '<title>Valley & Crown | Local WebGL2 compatibility research</title>',
        f'<title>霧谷王旗 · Valley &amp; Crown | {release.upper()} 開發試玩</title>')
    s = exactly(s, '<link rel="apple-touch-icon" href="vc-r3-icon-180.png"/>',
        '<link rel="apple-touch-icon" sizes="180x180" href="vc-r3-icon-180.png"/>\n'
        '<link rel="manifest" href="../manifest.webmanifest"/>\n'
        '<meta name="theme-color" content="#182523"/>\n'
        '<meta name="apple-mobile-web-app-title" content="霧谷王旗"/>\n'
        '<meta name="apple-mobile-web-app-capable" content="yes"/>\n'
        '<meta name="robots" content="noindex"/>')
    return s

BASE_STYLE = """
:root{color-scheme:dark;--paper:#ede7d7;--ink:#131e1d;--gold:#d8b982;--muted:#b6bcaf}
*{box-sizing:border-box}html{min-height:100%;background:#101917}
body{min-height:100vh;min-height:100svh;margin:0;color:var(--paper);font-family:system-ui,-apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC",sans-serif;background:radial-gradient(ellipse at 50% 14%,#304537 0%,#162724 43%,#0d1716 82%);}
body::before{content:"";position:fixed;inset:0;pointer-events:none;background:repeating-linear-gradient(133deg,transparent 0 72px,#b29e6810 73px,#b29e6810 74px,transparent 75px);opacity:.36}
main{position:relative;max-width:720px;margin:auto;padding:calc(32px + env(safe-area-inset-top)) max(24px,env(safe-area-inset-right)) calc(28px + env(safe-area-inset-bottom)) max(24px,env(safe-area-inset-left))}
header{display:flex;align-items:center;justify-content:space-between;color:var(--gold);font-size:12px;letter-spacing:2px;font-weight:650}
header::after{content:"";height:1px;width:22%;background:linear-gradient(90deg,transparent,#ac9964)}
.hero{text-align:center;margin:clamp(27px,5vh,56px) auto 28px;}
.emblem{display:block;width:clamp(94px,25vw,146px);height:auto;aspect-ratio:1;margin:0 auto 20px;border-radius:24%;border:1px solid #a88b4d;box-shadow:0 16px 45px #0006,0 0 0 4px #d5bb7721}
.kicker{color:#e9c88e;font-size:12px;letter-spacing:3px;font-family:Georgia,serif}
h1{font:700 clamp(44px,10vw,76px)/1.12 system-ui,sans-serif;letter-spacing:.035em;margin:10px 0 5px;text-shadow:0 3px 0 #0004}
.sub{font:italic clamp(20px,5vw,29px)/1.3 Georgia,serif;letter-spacing:.07em;color:#d5c9aa;margin:0 0 18px}
.hero p{max-width:490px;margin:0 auto;color:var(--muted);font-size:clamp(14px,4vw,17px);line-height:1.7}
.rule{background:linear-gradient(90deg,transparent,#97805166,transparent);height:1px;margin:0 0 22px}
.panel{border:1px solid #a68a552b;background:#1a2725cc;padding:18px;border-radius:16px;box-shadow:0 10px 32px #0003}
.badges{display:flex;flex-wrap:wrap;gap:7px;margin:0 0 16px}
.badge{border:1px solid #65715f;color:#d1dbcf;background:#293b33;border-radius:7px;padding:5px 8px;font-size:12px;font-weight:650}
.badge:first-child{border-color:#ad8e51;color:#f4dcad;background:#473b25}
.play{display:flex;align-items:center;justify-content:center;gap:12px;min-height:60px;border-radius:11px;color:#1d261e;background:linear-gradient(180deg,#e7cf9c,#bc995b);box-shadow:inset 0 1px #fff6,0 5px 13px #0307057f;font-weight:800;font-size:20px;text-decoration:none;transition:filter .2s}
.play:active{filter:brightness(.88)}.play:focus-visible{outline:3px solid #f7e5ba;outline-offset:3px}
.notes{font-size:13px;line-height:1.7;color:var(--muted);margin:13px 2px 0}
footer{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;color:#b7bea9;font-size:12px;gap:10px;margin-top:20px}footer a,a{color:#dfc48f}
@media(max-height:500px) and (orientation:landscape){main{padding-top:18px}.hero{margin:18px auto}.emblem{width:72px;margin-bottom:9px}h1{font-size:38px}.sub{font-size:19px;margin-bottom:5px}.hero p{font-size:13px}.rule{margin-bottom:12px}}
"""

def credits():
    links = [
        ("遊戲及第三方完整素材出處 · Valley & Crown", "licenses/art/REALM-THIRD-PARTY-NOTICES.txt"),
        ("Godot Engine MIT", "licenses/art/GODOT-LICENSE.txt"),
        ("Godot 完整第三方版權", "licenses/art/GODOT-COPYRIGHT.txt"),
        ("Three.js", "vendor/three/LICENSE"),
        ("地形及照片材質完整來源", "assets/terrain-pbr/SOURCE-CREDITS.md"),
        ("自然岩礦材質", "assets/nonwood/r286b-ironstone/SOURCE-CREDITS.md"),
        ("騎兵素材", "assets/mounted-current/ASSET-CREDITS.md"),
        ("角色及動畫素材", "licenses/art/ASSET-CREDITS.md"),
        ("皇家字體及 Noto 字體", "licenses/ui/fonts/ROYAL-FONT-CREDITS.md"),
        ("SIL Open Font License", "licenses/ui/fonts/NOTO-LICENSE.txt"),
    ]
    return ('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" '
            'content="width=device-width,initial-scale=1,viewport-fit=cover"><title>素材及授權</title>'
            '<style>' + BASE_STYLE + '</style><main><header>霧谷王旗 / 素材及授權</header>'
            '<h2>原創設計與第三方素材</h2><p class="notes">包含原作者、連結、授權及改編紀錄；'
            '素材作者並不代表為本遊戲背書。</p><ul>' + ''.join(
             f'<li style="margin:12px 0"><a href="{path}">{name}</a></li>' for name, path in links)
            + '</ul><a href="../">返回遊戲入口</a></main></html>')

def verify_prior_receipt(prior,prior_live_receipt_sha256=None):
    # Legacy release receipts were read back from the actual Pages host and used public_access:true.
    # Schema 3 stage output deliberately does not claim live access: a future caller must
    # independently read it back from Pages, pin its exact canonical SHA and pass that evidence.
    legacy_prior=prior.get("public_access") is True and prior.get("schema") in ("valley-crown-r15-pages-playtest-stage/1","valley-crown-pages-playtest-stage/2")
    canonical=(json.dumps(prior,ensure_ascii=False,sort_keys=True,separators=(",", ":"))+"\n").encode()
    current_prior=(prior.get("schema")=="valley-crown-pages-playtest-stage/3"
                   and prior.get("target_public_access") is True
                   and prior.get("public_access") is None and prior.get("live_access_verified") is False
                   and prior_live_receipt_sha256==H(canonical))
    ck(prior.get("host")==ROOT and (legacy_prior or current_prior)
       and isinstance(prior.get("staged_files"),dict),"previous actual Pages receipt required; schema 3 also needs separate live receipt SHA")

def stage(source,site,release,source_sha,source_commit,prior,prior_live_receipt_sha256=None):
    ck(re.fullmatch(r"r[1-9][0-9]*",release) and re.fullmatch(r"[0-9a-f]{64}",source_sha) and re.fullmatch(r"[0-9a-f]{40}",source_commit),"exact stage selectors required")
    SOURCE=source_sha
    ENTRY=f"compatibility-expansion-{release}.html"
    HOST=f"vc-compatibility-{release}-host.js"
    LAUNCH=f"vc-compat-expansion-{release}-launch.js"
    verify_prior_receipt(prior,prior_live_receipt_sha256)
    source = Path(source)
    site = Path(site)
    p = source / "package"
    raw = (source / "manifest.json").read_bytes()
    ck(H(raw) == SOURCE, "exact candidate source manifest required")
    m = json.loads(raw)
    files = m["files"]
    ck(m["private"] is True and m["public"] is False and m["publish"] is False,
       "unexpected candidate scope")
    ck(not any(f.is_symlink() for f in p.rglob("*")), "candidate symlink prohibited")
    legal = lambda n: isinstance(n, str) and not n.startswith("/") and ".." not in PurePosixPath(n).parts
    ck(all(legal(n) for n in files), "unsafe source path")
    ck(set(files) == {x.relative_to(p).as_posix() for x in p.rglob("*") if x.is_file()}, "source closure mismatch")
    for n, rec in files.items():
        ck(row(p / n) == rec, "source byte mismatch: " + n)
    ck(files["index.pck"]["sha256"] == PCK and files["index.wasm"]["sha256"] == WASM,
       "wrong historical native binary")
    native=verify_native(p,files,(p/ENTRY).read_text(encoding="utf-8"),release)
    ck(files["vc-r3-icon-180.png"]["sha256"] == ICON_180 and files["vc-r3-icon-128.png"]["sha256"] == ICON_128,
       "wrong authorized emblem")
    ck(not site.exists(), "require new site directory; never erase existing deployments")

    # Current game package only. Old front doors are excluded; shared runtime
    # modules and all licenses are kept, since the active R15 route imports
    # earlier-named shared modules.
    game = site / "play"
    game.mkdir(parents=True)
    excluded = []
    allowed_launch = {HOST, LAUNCH}
    for n in sorted(files):
        top = "/" not in n
        if top and ((n.endswith(".html") and n != ENTRY) or
                ((re.match(r"^vc-compat(?:ibility)?[-].*\.js$", n) or n == "vc-launch.js") and n not in allowed_launch)):
            excluded.append(n)
            continue
        dst = game / n
        dst.parent.mkdir(parents=True, exist_ok=True)
        if n == HOST:
            write(dst, patch_host((p / n).read_text(encoding="utf-8"),release))
        elif n == ENTRY:
            write(dst, patch_entry((p / n).read_text(encoding="utf-8"),release))
        else:
            shutil.copyfile(p / n, dst)
        if n not in {HOST, ENTRY}:
            ck(row(dst) == files[n], "staged asset mismatch: " + n)
    ck((game / LAUNCH).is_file() and (game / HOST).is_file() and (game / ENTRY).is_file(),
       "missing current entry closure")

    # Stable root and play alias; prior released game URL now links to current
    # playtest instead of shipping its old large game archive. Historical
    # deployments/branches are not deleted.
    write(game / "credits.html", credits())
    (site / ".nojekyll").touch()
    shutil.copyfile(game / "vc-r3-icon-180.png", site / "apple-touch-icon.png")
    shutil.copyfile(game / "vc-r3-icon-128.png", site / "favicon.png")
    ck(H((site / "apple-touch-icon.png").read_bytes()) == ICON_180 and H((site / "favicon.png").read_bytes()) == ICON_128,
       "root emblem byte mismatch")
    write(site / "manifest.webmanifest", json.dumps({
        "id": "./", "name": "霧谷王旗 · Valley & Crown", "short_name": "霧谷王旗",
        "start_url": "./", "scope": "./", "display": "standalone",
        "background_color": "#15231e", "theme_color": "#182523", "lang": "zh-Hant",
        "icons": [
            {"src": "apple-touch-icon.png", "sizes": "180x180", "type": "image/png", "purpose": "any"},
            {"src": "favicon.png", "sizes": "128x128", "type": "image/png", "purpose": "any"},
        ]
    }, ensure_ascii=False, indent=2) + "\n")
    # An exact staged receipt, separately labeled from the historical source
    # evidence. Do not fabricate public WebGL/WebGPU/phone verification.
    aliases=[n for n in prior["staged_files"] if re.fullmatch(r"play/compatibility-expansion-r[1-9][0-9]*\.html",n) or re.fullmatch(r"builds/vc-[0-9a-f]+/index\.html",n)]
    ck("play/"+ENTRY not in aliases,"new release must use a fresh entry path")
    pointer=stage_fresh_entry(site,release,SOURCE,prior,aliases)
    # Re-parse the final entry after any skin addition, re-read exact named
    # active pack/config/WASM/proofs from staged bytes (not just the legacy file).
    native_staged=verify_native(game,files,(game/ENTRY).read_text(encoding="utf-8"),release)
    ck(native_staged==native,"staged native boot identity changed")
    staged = {f.relative_to(site).as_posix(): row(f) for f in sorted(site.rglob("*")) if f.is_file()}
    ck(pointer["entry_sha256"]==staged["play/"+ENTRY]["sha256"],"pointer does not identify final entry markup")
    receipt = {
        "schema": "valley-crown-pages-playtest-stage/3",
        "source_manifest_sha256": SOURCE,
        "source_commit": source_commit,
        "source_provenance": "private cloud candidate; historical evidence unchanged",
        "target_public_access": True, "public_access": None, "live_access_verified": False,
        "staging_only": True, "commercial_release": False, "host": ROOT,
        "latest_pointer":pointer, "historical_aliases":aliases,
        "entry": ROOT + "play/" + ENTRY, "scope": "4P Timber / WebGL2 compatibility only",
        "evidence": "Exact source evidence retained in repository; staging is not live host or iPhone qualification",
        "physical_iphone": "UNVERIFIED", "webgpu": "UNVERIFIED",
        "source_file_count": len(files), "source_payload_bytes": sum(r["bytes"] for r in files.values()),
        "native_pck_sha256": native["active"]["sha256"], "native_pck_path": native["active"]["path"],
        "legacy_compatibility_pck_sha256": native["legacy"]["sha256"],
        "native_wasm_sha256": native["wasm"]["sha256"], "save_namespace": "vc-three-v1",
        "native_boot_identity": native_staged,
        "changed_candidate_files": {n: {"source": files[n], "staged": staged["play/" + n]} for n in (HOST, ENTRY)},
        "omitted_old_entry_shells": excluded,
        "staged_file_count_excluding_receipt": len(staged),
        "staged_payload_bytes_excluding_receipt": sum(r["bytes"] for r in staged.values()),
        "staged_files": staged,
    }
    write(site / "release-receipt.json", json.dumps(receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
    ck(not any(f.is_symlink() for f in site.rglob("*")), "staged symlink prohibited")
    ck(receipt["staged_payload_bytes_excluding_receipt"]<1_000_000_000,"Pages stage exceeds conservative one GB bound")
    print("Verified exact source", SOURCE, "files", len(files), "staged", len(staged)+1,
          "bytes", receipt["staged_payload_bytes_excluding_receipt"], "entry", receipt["entry"])
    return receipt


if __name__=="__main__":
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("candidate_root",type=Path)
 ap.add_argument("site",type=Path)
 ap.add_argument("--release",required=True)
 ap.add_argument("--manifest-sha",required=True)
 ap.add_argument("--source-commit",required=True)
 ap.add_argument("--prior-receipt",type=Path,required=True)
 ap.add_argument("--prior-live-receipt-sha",help="Schema 3+ only: independently obtained live Pages receipt SHA; not a local staging assertion")
 a=ap.parse_args()
 raw_prior=a.prior_receipt.read_bytes()
 if a.prior_live_receipt_sha: ck(H(raw_prior)==a.prior_live_receipt_sha,"prior live receipt bytes do not match supplied SHA")
 stage(a.candidate_root,a.site,a.release,a.manifest_sha,a.source_commit,json.loads(raw_prior),a.prior_live_receipt_sha)
