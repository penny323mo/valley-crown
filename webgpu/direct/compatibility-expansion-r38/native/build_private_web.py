#!/usr/bin/env python3
"""Recreate separate R38 native 6P route from the already-installed exact R37 full source/import cache.
A disposable clone only; no source repo writes or modifications to a 4P package, no deployment.
"""
import argparse, hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path
from patch_view import patch

STEM="frontier-six-r38"
SOURCE_PIN=(1801,"d308909199a4b42888761c0771fd80d4e33be7cbb9a2f8fa82aff4f9c4cf0379")
IMPORT_PIN=(458,"87def4e2a3ed90ef48d2fadfd4b3df58627513842f8fecd497e7bab346b9ff4d")
GODOT_PIN="f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3"
TEMPLATE_PIN="1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9"
PROJECT_PIN="feb2a74bacda6ab11f4756748b213738714e64fed1781862ce90b64183f16690"

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def manifest(root,imported=False):
    rows={}
    for f in root.rglob("*"):
        if f.is_symlink():raise ValueError("Unexpected symlink: "+str(f))
        if not f.is_file():continue
        r=f.relative_to(root)
        if imported:
            if not str(r).startswith(".godot/imported/"):continue
        elif any(q.startswith(".") for q in r.parts):continue
        rows[str(r)]=sha(f)
    data="".join(f"{name}\0{digest}\n" for name,digest in sorted(rows.items())).encode()
    return len(rows),hashlib.sha256(data).hexdigest()

def build(project,out,godot,template):
    project=project.resolve();out=out.resolve();godot=godot.resolve();template=template.resolve()
    if not project.is_dir() or out.is_relative_to(project) or out.exists() and any(out.iterdir()):raise ValueError("Require exact full R37 project and separate fresh empty output")
    if sha(godot)!=GODOT_PIN or sha(template)!=TEMPLATE_PIN:raise ValueError("Wrong Godot 4.6.3 executable or no-threads Web template")
    if manifest(project)!=SOURCE_PIN or manifest(project,True)!=IMPORT_PIN:raise ValueError("Exact installed R37 source or import cache mismatch")
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="vc-r38-native-web-") as tmp:
        tmp=Path(tmp);clone=tmp/"project";shutil.copytree(project,clone)
        g=clone/"project.godot"
        if sha(g)!=PROJECT_PIN:raise ValueError("Project config drift")
        s=g.read_text();before='run/main_scene="res://frontier_realm_launch.tscn"'
        if s.count(before)!=1:raise ValueError("Unexpected main scene")
        g.write_text(s.replace(before,'run/main_scene="res://frontier_v37_food_access_view.tscn"'))
        v=clone/"frontier_v37_food_access_view.gd";v.write_text(patch(v.read_text()))
        native_source_pins={f.name:sha(f) for f in [g,v,clone/"frontier_v37_food_access_view.tscn"]}
        data=tmp/"data";templates=data/"godot/export_templates/4.6.3.stable";templates.mkdir(parents=True)
        shutil.copyfile(template,templates/"web_nothreads_release.zip")
        env=dict(os.environ,XDG_DATA_HOME=str(data),XDG_CONFIG_HOME=str(tmp/"config"),XDG_CACHE_HOME=str(tmp/"cache"))
        for path in ["config","cache"]:(tmp/path).mkdir()
        # Parse exact route, then export the isolated clone (not active R32/4P).
        subprocess.run([str(godot),"--headless","--path",str(clone),"--check-only","--script","res://frontier_v37_food_access_view.gd"],env=env,check=True)
        log=out/"export.log"
        with log.open("w") as f:
            subprocess.run([str(godot),"--headless","--path",str(clone),"--export-release","Web",str(out/(STEM+".html"))],env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
        pack=out/(STEM+".pck")
        if not pack.is_file() or pack.stat().st_size==0 or b"GDPC"!=pack.read_bytes()[:4]:raise ValueError("Export missing")
        if '"executable":"'+STEM+'"' not in (out/(STEM+".html")).read_text():raise ValueError("Wrong export loader")
        if manifest(project)!=SOURCE_PIN or manifest(project,True)!=IMPORT_PIN:raise ValueError("Input unexpectedly changed")
        receipt={"schema":"vc-r38-private-six-native-web-build/1","private":True,"route":STEM+".html","main_scene":"res://frontier_v37_food_access_view.tscn","backend":"Godot4.6.3 gl_compatibility (WebGL2); no Three.js","source_pin":SOURCE_PIN,"import_pin":IMPORT_PIN,"transformed_sources":native_source_pins,"tool_sha":GODOT_PIN,"template_sha":TEMPLATE_PIN,"outputs":{f.name:{"bytes":f.stat().st_size,"sha256":sha(f)} for f in sorted(out.glob(STEM+".*"))}}
        (out/"manifest.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
        return receipt
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("exact_r37_project",type=Path);p.add_argument("empty_output",type=Path)
    p.add_argument("godot_4_6_3",type=Path);p.add_argument("template_zip",type=Path)
    x=p.parse_args();print(json.dumps(build(x.exact_r37_project,x.empty_output,x.godot_4_6_3,x.template_zip),indent=2))
