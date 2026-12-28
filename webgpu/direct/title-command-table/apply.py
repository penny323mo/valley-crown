#!/usr/bin/env python3
"""Apply only the command-table candidate to a verified 862 package copy."""
from pathlib import Path
import argparse,hashlib,json
BASE_MANIFEST="2bc77687f26f678eef14dbf8657cc977610c0e93b0a8741dd95bcc9c2beaa844"
PINNED={
 "vc-launch.js":"3a06d821e71151d27a84b294100284a8644590cbbc4743f0aef912197fb24738",
 "runtime/crossroads-title-host.mjs":"025aa573a6b40a9f0826389ad45c5da7ad44d94572ce26131e3e26999f28ec4b",
 "runtime/crossroads-title.css":"b3f6a2e27a9ae6acc3da6d58e7deb90d92806732caa5f8393428adfbdddc6972",
}
HERE=Path(__file__).resolve().parent
hashbytes=lambda b:hashlib.sha256(b).hexdigest()
def exact_change(src,old,new):
 if src.count(old)!=1:raise ValueError("unexpected source anchor")
 return src.replace(old,new,1)
def patch_js(src):
 # Same actual native title host exists both inline and as a standalone module.
 frag=(HERE/"command-cards.fragment.js").read_text()
 marker=' function render(){\n  const s=snapshot;if(!s?.active||!supported(s.state))'
 src=exact_change(src,marker,frag+'\n'+marker)
 src=exact_change(src,'const list=el("div","vct-list");\n   const counts=', 'const list=el("div","vct-list vct-command-list");\n   const counts=')
 old='const card=el("article","vct-card"),info=el("div","vct-card-info");info.append(glyph("count"));const text=el("div","");text.append(el("strong","",data.mode_label||String(n)+" 人"));if(data.count_label)text.append(el("small","",data.count_label));info.append(text);card.append(info);'
 new='const card=el("article","vct-card vct-command-card"),info=el("div","vct-card-info"),a=accessBadge(newRow||cont);card.dataset.available=String(a.available);const text=el("div","");text.append(el("strong","",data.mode_label||String(n)+" 人"));if(data.count_label)text.append(el("small","",data.count_label));info.append(text,a.node);const meta=commandBoard[n],detail=el("div","vct-command-meta");detail.append(el("span","",meta.size+"×"+meta.size+(meta.hex?" 六角網":" 方格網")),el("span","","編制示意"));card.append(info,rosterDiagram(n),detail);'
 src=exact_change(src,old,new)
 src=exact_change(src,'const list=el("div","vct-list vct-picker-list");','const list=el("div","vct-list vct-picker-list vct-command-list vct-variant-list");')
 old='const card=el("article","vct-card vct-picker-card"),info=el("div","vct-card-info");info.append(glyph(isNew?(row.lineage===3?"timber":"standard"):"slot"));const text=el("div","");text.append(el("strong","",row.label));'
 new='const card=el("article","vct-card vct-picker-card vct-command-card vct-variant-card"),info=el("div","vct-card-info"),a=accessBadge(row);card.dataset.available=String(a.available);const banner=el("div","vct-variant-banner");banner.dataset.lineage=String(row.lineage);banner.setAttribute("aria-hidden","true");banner.append(glyph(isNew?(row.lineage===3?"timber":"standard"):"slot"));const text=el("div","");text.append(el("strong","",row.label));'
 src=exact_change(src,old,new)
 src=exact_change(src,'info.append(text);card.append(info,actionButton(row,row.enabled?"vct-primary":"vct-secondary",isNew?"new":"continue"));list.append(card);','info.append(text,a.node);card.append(info,banner,actionButton(row,row.enabled?"vct-primary":"vct-secondary",isNew?"new":"continue"));list.append(card);')
 return src
def apply(root):
 manifest=root/"manifest.json"
 if hashbytes(manifest.read_bytes())!=BASE_MANIFEST:raise ValueError("not pinned 862 manifest")
 current=json.loads(manifest.read_bytes());package=root/"package"
 if len(current["files"])!=862:raise ValueError("not 862")
 if {x.relative_to(package).as_posix() for x in package.rglob("*") if x.is_file()}!=set(current["files"]):raise ValueError("package file list mismatch")
 for f,r in current["files"].items():
  b=(package/f).read_bytes()
  if r!={"bytes":len(b),"sha256":hashbytes(b)}:raise ValueError("package bytes mismatch: "+f)
 pending={}
 for f,h in PINNED.items():
  path=package/f;b=path.read_bytes()
  if hashbytes(b)!=h:raise ValueError("wrong input: "+f)
  s=b.decode()
  pending[f]=(s+"\n"+(HERE/"title-command-table.css").read_text() if f.endswith(".css") else patch_js(s)).encode()
 for f,b in pending.items():
  path=package/f
  # Replace rather than writing through an input hard link.
  temp=path.with_suffix(path.suffix+".candidate")
  temp.write_bytes(b);temp.replace(path)
  current["files"][f]={"bytes":len(b),"sha256":hashbytes(b)}
 current["payload_bytes"]=sum(x["bytes"] for x in current["files"].values())
 current["private"]=True;current["public"]=False;current["publish"]=False
 current["source_candidate"]="VC-cloud-direct-command-table-v1"
 current["candidate_provenance"]={"base_manifest_sha256":BASE_MANIFEST,"changed_files":sorted(pending),"no_native_change":True,"no_battlefield_render_claim":True}
 raw=(json.dumps(current,sort_keys=True,separators=(",",":"))+"\n").encode()
 manifest.write_bytes(raw)
 return {"base":BASE_MANIFEST,"candidate":hashbytes(raw),"changed":{f:current["files"][f] for f in pending}}
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path)
 print(json.dumps(apply(p.parse_args().root),indent=2))
