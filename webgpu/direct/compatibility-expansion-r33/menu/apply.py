"""Additive R33 title presentation; apply to generated R33 launch/html after other transforms."""
from pathlib import Path
import argparse

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f"R33 cinematic entry exact anchor found {s.count(a)} times: {a[:110]}")
    return s.replace(a,b,1)
def transform_launch(s):
    a='const shell=el("div","vct-shell"),brand=el("section","vct-brand");\n  const mark=el("div","vct-entry-medallion","VC");'
    s=once(s,a,'root.dataset.vcR33State=s.state;\n  '+a)
    a='const shell=el("div","vct-shell"),brand=el("section","vct-brand");brand.append(glyph("crest")'
    s=once(s,a,'root.dataset.vcR33State=s.state;\n  '+a)
    s=once(s,'el("button","vct-button vct-primary","開始新戰局　2 對 2")','el("button","vct-button vct-primary","開始新戰局")')
    s=once(s,'木材前線 · 四人對戰 · 採集、發展城鎮及攻陷敵方主城','2 對 2 · 木材前線　｜　建造城鎮、集結大軍')
    a="const message=document.createElement('p');cover.append(titleText,message);document.body.append(cover);"
    b="""const message=document.createElement('p');
 const progress=document.createElement('progress');progress.className='vc-r33-native-progress';progress.max=r28QuickSteps.length;progress.value=0;progress.setAttribute('aria-label','原生戰局確認進度');
 const count=document.createElement('span');count.className='vc-r33-native-count';count.textContent='0 / '+r28QuickSteps.length+' 項確認';
 cover.append(titleText,message,progress,count);document.body.append(cover);"""
    s=once(s,a,b)
    a="if(!ack.accepted)throw Error('原生戰局拒絕：'+ack.reason);\n   log('actual-r28-quick-title-step'"
    b="if(!ack.accepted)throw Error('原生戰局拒絕：'+ack.reason);\n   progress.value++;count.textContent=progress.value+' / '+progress.max+' 項確認';\n   log('actual-r28-quick-title-step'"
    return once(s,a,b)
def transform_html(s):
    a='<link rel="stylesheet" href="runtime/compatibility-quick-opening-r28.css">'
    return once(s,a,a+'\n<link rel="stylesheet" href="runtime/royal-cinematic-entry-r33.css">')
def overlay(src=None):
    return {"runtime/royal-cinematic-entry-r33.css":(Path(__file__).parent/"royal-cinematic-entry-r33.css").read_bytes()}
def apply(package,launch,html):
    package=Path(package)
    lp=package/launch; hp=package/html
    launch_text=transform_launch(lp.read_text()); html_text=transform_html(hp.read_text())
    (package/"runtime/royal-cinematic-entry-r33.css").write_bytes((Path(__file__).parent/"royal-cinematic-entry-r33.css").read_bytes())
    lp.write_text(launch_text); hp.write_text(html_text)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("package");p.add_argument("--launch",default="vc-compat-expansion-r33-launch.js");p.add_argument("--html",default="compatibility-expansion-r33.html")
    a=p.parse_args();apply(a.package,a.launch,a.html)
