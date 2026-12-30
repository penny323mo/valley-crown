#!/usr/bin/env python3
"""R53 source-only upgrade for R46 isolated Pages staging helper.
Does not stage, publish, fetch, mutate previous helper or contact a host.
"""
import argparse,hashlib,json
from pathlib import Path
PIN='eca8beb6f14beddd78c4d35920d9a56d0dd16c4d9d5d44537e0a4dc237948dac'
TEST_PIN='2e22de566b7e5ba154af881b17d0b29d01e1c9cd383629d3a9b3090249e67e7c'
def sha(b):return hashlib.sha256(b).hexdigest()
def replace(s,a,b):
    if s.count(a)!=1:raise ValueError('source anchor mismatch: '+a[:100])
    return s.replace(a,b,1)
def patch(s):
    s=replace(s,'    if (!v || v.schema !== "valley-crown-latest/1" ||',
        '    if (!v || Object.keys(v).sort().join(",") !== "entry,entry_sha256,release,schema,source_manifest_sha256" ||\n        v.schema !== "valley-crown-latest/1" ||')
    s=replace(s,'    return { release: v.release, entry: entry.href };',
        '    entry.searchParams.set("entry_sha256", v.entry_sha256);\n    return { release: v.release, entry: entry.href, sha: v.entry_sha256 };')
    s=replace(s,'  async function check() {', '''  // Small trust gate only: never download the engine, PCK or assets here.
  // Validate decoded byte length even with compressed HTTP or missing headers.
  async function boundedBytes(response, limit) {
    if (!response.ok || response.redirected || !response.body) throw Error("release unavailable");
    const announced = response.headers.get("Content-Length");
    if (announced !== null && (!/^\\\\d+$/.test(announced) || Number(announced) > limit)) throw Error("oversized release metadata");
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
  async function check() {''')
    s=replace(s,'        const reply = await fetch(url, {cache:"no-store",credentials:"same-origin",redirect:"error",signal:controller.signal});\n        if(!reply.ok) throw Error("release unavailable");\n        latest = readPointer(await reply.json());', '''        const requestOptions = {cache:"no-store",credentials:"same-origin",redirect:"error",signal:controller.signal};
        const reply = await fetch(url, requestOptions);
        const raw = await boundedBytes(reply, 4096);
        const candidate = readPointer(JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(raw)));
        await verifyEntry(candidate, requestOptions);
        latest = candidate;''')
    s=replace(s,'    out=pointer(release_id,entry.relative_to(site).as_posix(),manifest_sha,sha(entry))',
        '    require(0<entry.stat().st_size<=131072,"current entry exceeds launcher byte gate")\n    out=pointer(release_id,entry.relative_to(site).as_posix(),manifest_sha,sha(entry))')
    s=replace(s,'    (site/"latest.json").write_text(json.dumps(out,sort_keys=True,separators=(",",":"))+"\\n",encoding="utf-8")',
        '    encoded=(json.dumps(out,sort_keys=True,separators=(",",":"))+"\\n").encode("utf-8")\n    require(len(encoded)<=4096,"release pointer exceeds launcher byte gate")\n    (site/"latest.json").write_bytes(encoded)')
    return s

def patch_old_fixture(s):
    # Update prior browser fixture for future use only; do not execute here.
    s=replace(s,'import json,threading,tempfile,time,base64','import json,threading,tempfile,time,base64,hashlib')
    s=replace(s,'def build(r): return (\'a\' if r==\'r21\' else \'b\')*64','def build(r): return (\'a\' if r==\'r21\' else \'b\')*64\ndef entry_bytes(r):return ("<p>"+root+"play/compatibility-expansion-"+r+".html</p>").encode()\ndef entry_sha(r):return hashlib.sha256(entry_bytes(r)).hexdigest()')
    s=replace(s,"d=pointer(r,f\"play/compatibility-expansion-{r}.html\",build(r),'f'*64)","d=pointer(r,f\"play/compatibility-expansion-{r}.html\",build(r),entry_sha(r))")
    for r,n in [('r21',1),('r22',3)]:
        old="'**/compatibility-expansion-"+r+".html?release='+build('"+r+"')"
        new=old+"+'&entry_sha256='+entry_sha('"+r+"')"
        if s.count(old)!=n:raise ValueError('browser fixture anchor changed')
        s=s.replace(old,new)
    return s

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('helper',type=Path);a.add_argument('output',type=Path);x=a.parse_args()
    if x.output.exists():raise ValueError('fresh output directory required')
    p=x.helper/'fresh_entry.py';f=x.helper/'test_fresh_entry.py';data=p.read_bytes();tests=f.read_bytes()
    if sha(data)!=PIN or sha(tests)!=TEST_PIN:raise ValueError('expected R46 exact source')
    transformed=patch(data.decode()).encode();fixture=patch_old_fixture(tests.decode()).encode()
    for name,b in [('fresh_entry.py',transformed),('test_fresh_entry.py',fixture)]:compile(b,name,'exec')
    x.output.mkdir(parents=True)
    for name,b in [('fresh_entry.py',transformed),('test_fresh_entry.py',fixture)]: (x.output/name).write_bytes(b)
    print(json.dumps({'scope':'source only; not stage or publish','source_sha256':{p.name:PIN,f.name:TEST_PIN},'overlay_sha256':{'fresh_entry.py':sha(transformed),'test_fresh_entry.py':sha(fixture)}},indent=2))
if __name__=='__main__':main()
