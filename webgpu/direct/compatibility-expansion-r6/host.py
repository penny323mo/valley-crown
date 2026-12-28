"""R6 exact-route host parity gate and additive dependency rewiring.

This is capability/qualification, not access control. The default allows the
existing loopback smoke and one explicitly named local HTTPS qualification
origin. Hosted rollout still needs a separately authorized host, exact path,
and a real browser receipt. Prior candidate modules are never overwritten.
"""
from pathlib import Path, PurePosixPath
import re
import posixpath

ENTRY='compatibility-expansion-r6.html'
LAUNCH='vc-compat-expansion-r6-launch.js'
INTEGRATE='runtime/compatibility-expansion-r6-integrate.mjs'
PROFILE='vc-compatibility-r6-host.js'
QUALIFICATION_URL='https://vc-host.test:18443/'+ENTRY
PIN='0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344'
GATE_RE=re.compile(r"""\[(['"])127\.0\.0\.1\1,\s*(['"])localhost\2\]\.includes\(location\.hostname\)""")
REFERENCE_RE=re.compile(r"""(?P<quote>['"])(?P<path>\./[^'"\n]+?\.mjs)(?P=quote)""")

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R6 host exact anchor '+a[:100])
    return s.replace(a,b,1)

def profile_js():
    return r'''/* R6 private host qualification. No public rollout or storage mutation.
   The exact export is GODOT_THREADS_ENABLED=false; secure fetch and hashing
   are required. Isolation/SAB are observed, not required by that export.
   Named host admission is a test capability, NOT an authentication boundary. */
(()=>{const cfg=window.ValleyCrownStaticConfig,src=document.currentScript?.src;
 const here=new URL(location.href),base=new URL("./",document.baseURI),entry="compatibility-expansion-r6.html";
 const loopback=["127.0.0.1","localhost"].includes(here.hostname);
 const hosted=here.origin==="https://vc-host.test:18443"&&here.pathname==="/"+entry;
 const scopedPath=here.pathname.endsWith("/"+entry)&&new URL(entry,base).pathname===here.pathname;
 const sourceOkay=!!src&&new URL(src).href===new URL("vc-compatibility-r6-host.js",base).href&&base.origin===here.origin;
 const exact=Object.isFrozen(cfg)&&cfg?.schema==="vc-static-current-timber-private-candidate/1"&&cfg.backend==="webgpu"&&cfg.namespace==="vc-three-v1"&&cfg.public===false&&cfg.pck_sha256==="0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344"&&cfg.private_actual_native_construction_stage_opt_in===false&&cfg.private_actual_native_construction_source_art_opt_in===true;
 const secure=globalThis.isSecureContext===true&&typeof globalThis.crypto?.subtle?.digest==="function"&&typeof globalThis.fetch==="function"&&typeof WebAssembly==="object";
 const controller=!!navigator.serviceWorker?.controller;
 const protocolOkay=loopback?["http:","https:"].includes(here.protocol):here.protocol==="https:";
 const reasons=[];if(!scopedPath||!sourceOkay)reasons.push("wrong exact route or script origin");if(!exact)reasons.push("wrong immutable private candidate");if(!loopback&&!hosted)reasons.push("unnamed host (separate release qualification required)");if(!protocolOkay||!secure)reasons.push("HTTPS/secure fetch and crypto unavailable");if(window.top!==window.self)reasons.push("top-level game required");if(controller)reasons.push("existing service worker controls candidate bytes");
 Object.defineProperty(window,"ValleyCrownR6HostStatus",{value:Object.freeze({schema:"vc-r6-host-qualification/1",admitted:reasons.length===0,reasons:Object.freeze(reasons),origin:here.origin,path:here.pathname,profile:loopback?"loopback":hosted?"local-https-host-equivalent":"unqualified-host",secure_context:globalThis.isSecureContext===true,crypto_subtle:typeof globalThis.crypto?.subtle?.digest==="function",cross_origin_isolated:globalThis.crossOriginIsolated===true,shared_array_buffer:typeof globalThis.SharedArrayBuffer==="function",actual_export_threads:false,service_worker_controlled:controller,expected_backend:"webgl2",actual_backend_verified:false,public_rollout:false}),writable:false,configurable:false});
})();
'''.encode()

def transform_html(s):
    if 'const GODOT_THREADS_ENABLED = false;' not in s:
        raise ValueError('R6 host requires exact non-threaded Godot export')
    s=once(s,'<script src="vc-static-config.js"></script>','<script src="vc-static-config.js"></script>\n<script src="'+PROFILE+'"></script>')
    return once(s,'\tconst missing = Engine.getMissingFeatures({','''\tif(window.ValleyCrownR6HostStatus?.admitted!==true||!window.ValleyCrownRenderStatus) {
        displayFailureNotice("本版本尚未通過主機相容認證： "+(window.ValleyCrownR6HostStatus?.reasons?.join(" / ")||"遊戲啟動器未完成"));
        return;
    }
\tconst missing = Engine.getMissingFeatures({''')

def transform_launch(s):
    s=once(s,"if(!['127.0.0.1','localhost'].includes(location.hostname))throw Error('Private compatibility research is loopback only');",
       'if(window.ValleyCrownR6HostStatus?.admitted!==true)throw Error("HOLD R6 host qualification required: "+(window.ValleyCrownR6HostStatus?.reasons?.join(" / ")??"missing host profile"));')
    return once(s,'schema:"vc-static-current-readonly/1",started,','schema:"vc-static-current-readonly/1",hostQualification:window.ValleyCrownR6HostStatus,started,')

def integrate_overlay(p:Path,out:dict[str,bytes]) -> None:
    """Last pass over accumulated R6 additions. Existing files remain immutable."""
    p=Path(p)
    def get(n): return out[n] if n in out else (p/n).read_bytes()
    def refs(n,s):
        for m in REFERENCE_RE.finditer(s):
            dst=posixpath.normpath(posixpath.join(posixpath.dirname(n),m.group('path')))
            if dst.startswith('runtime/') and (dst in out or (p/dst).is_file()):yield m,dst
    todo=[INTEGRATE];seen={}
    while todo:
        n=todo.pop()
        if n in seen:continue
        s=get(n).decode();seen[n]=s
        todo.extend(dst for _,dst in refs(n,s))
    gated={n for n,s in seen.items() if GATE_RE.search(s)}
    if len(gated)<12:raise ValueError(f'R6 expected full active host gating, got {sorted(gated)}')
    # All dependencies containing a host gate are cloned when inherited.
    # Parents whose import needs redirecting are also cloned if inherited.
    affected=set(gated)
    while True:
        before=len(affected)
        affected.update(n for n,s in seen.items() if any(dst in affected and dst not in out for _,dst in refs(n,s)))
        if len(affected)==before:break
    rename={n:(n if n in out else str(PurePosixPath(n).with_suffix(''))+'-host-r6.mjs') for n in affected}
    for n,s in seen.items():
        if n not in affected:continue
        # Preserve all backend/role/native current/asset proof predicates
        # independently. Swap only same-origin host admission.
        s=GATE_RE.sub('(window.ValleyCrownR6HostStatus?.admitted===true)',s)
        if 'location.hostname' in s:raise ValueError('R6 remaining hostname gate '+n)
        def swap(m):
            dst=posixpath.normpath(posixpath.join(posixpath.dirname(n),m.group('path')))
            r=rename.get(dst,dst)
            if r==dst:return m.group(0)
            rel=posixpath.relpath(r,posixpath.dirname(rename[n]))
            if not rel.startswith('.'):rel='./'+rel
            return m.group('quote')+rel+m.group('quote')
        s=REFERENCE_RE.sub(swap,s)
        dest=rename[n]
        if dest!=n and (dest in out or (p/dest).exists()):raise ValueError('R6 host name collision '+dest)
        out[dest]=s.encode()
    if PROFILE in out or (p/PROFILE).exists():raise ValueError('R6 existing host profile')
    out[PROFILE]=profile_js()
    out[ENTRY]=transform_html(get(ENTRY).decode()).encode()
    out[LAUNCH]=transform_launch(get(LAUNCH).decode()).encode()
