#!/usr/bin/env python3
"""Independent hosted public byte readback; not gameplay admission."""
import hashlib,json,pathlib,sys,urllib.request,urllib.parse,concurrent.futures
m=json.loads(pathlib.Path(sys.argv[1]).read_bytes())
base="https://penny323mo.github.io/valley-crown-webgpu/webgpu/"+m["route_map_sha256"]+"/"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): raise RuntimeError("redirect prohibited")
def check(r):
    u=base+urllib.parse.quote(r["path"],safe="/")
    opener=urllib.request.build_opener(NoRedirect)
    req=urllib.request.Request(u,headers={"Accept-Encoding":"identity","Cache-Control":"no-cache"})
    with opener.open(req,timeout=45) as h:
        assert h.status==200 and h.geturl()==u
        kind=h.headers.get_content_type()
        allowed={".html":{"text/html"},".js":{"text/javascript","application/javascript"},".mjs":{"text/javascript","application/javascript"},".wasm":{"application/wasm"},".css":{"text/css"},".png":{"image/png"},".jpg":{"image/jpeg"},".json":{"application/json","text/plain"}}
        ext=pathlib.PurePosixPath(r["path"]).suffix.lower()
        if ext in allowed: assert kind in allowed[ext],(u,kind)
        if ext==".pck": assert kind not in {"text/html","application/json"},(u,kind)
        assert h.headers.get("Content-Encoding","identity")=="identity"
        n=0; d=hashlib.sha256()
        for b in iter(lambda:h.read(1024*1024),b""): n+=len(b);d.update(b)
        assert n==r["bytes"] and d.hexdigest()==r["sha256"],u
        return {"path":r["path"],"bytes":n,"sha256":d.hexdigest(),"mime":kind}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    rows=list(pool.map(check,m["files"]))
print(json.dumps({"actual_http_full_exact":True,"actual_public_gameplay_pending":True,"base":base,"files":rows},separators=(",",":")))
