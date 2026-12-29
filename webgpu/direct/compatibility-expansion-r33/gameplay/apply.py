"""Additive R33 scout frontier overlay. Never mutates R32 files."""
from pathlib import Path
HERE=Path(__file__).resolve().parent

def transform_atlas(s):
 def edit(a,b):
  nonlocal s
  assert s.count(a)==1,repr(a)
  s=s.replace(a,b)
 edit("import {current,minimapRows,boundedMinimapPan} from './console-contract.mjs';", "import {current,minimapRows,boundedMinimapPan} from './console-contract.mjs';\nimport {scoutFrontier,exactScoutFrontier,drawScoutFrontiers} from './scout-frontier-r33.mjs';")
 edit("if(key==='field')return exactFieldContact(shown,now,row);", "if(key==='scout')return exactScoutFrontier(shown,now,row);\n if(key==='field')return exactFieldContact(shown,now,row);")
 edit("['objective','目標','#d3c18b'],['locate'", "['objective','目標','#d3c18b'],['scout','偵察','#8fe1dd'],['locate'")
 edit("repeat(7,minmax(0,1fr))","repeat(4,minmax(0,1fr))")
 edit("r28-current-hostile-objective-report'", "r33-current-scout-frontier-report'")
 edit("k==='sites'?q.surveySites.length+' 幢':k==='locate'", "k==='sites'?q.surveySites.length+' 幢':k==='scout'?(q.scout?q.scout.count+' 格':'未核實'):k==='locate'")
 edit("surveyKey==='sites'?q.surveySites.slice(0,3):group?.alternatives", "surveyKey==='sites'?q.surveySites.slice(0,3):surveyKey==='scout'?q.scout?.contacts??[]:group?.alternatives")
 edit("else if(surveyKey==='sites')surveySummary.textContent=", "else if(surveyKey==='scout')surveySummary.textContent=q.scout?'探索 '+q.scout.percent+'% · '+q.scout.count+' 格目前可見邊線（最多 3 處）':'目前探索資料未核實';\n  else if(surveyKey==='sites')surveySummary.textContent=")
 edit("surveyKey==='sites'?'未見己方設施':q.brief", "surveyKey==='sites'?'未見己方設施':surveyKey==='scout'?'目前可見草地未接觸未探索格；請先移動單位擴展視野':q.brief")
 edit("surveyKey==='objective'?'#d3c18b':'#bda77b'", "surveyKey==='objective'?'#d3c18b':surveyKey==='scout'?'#8fe1dd':'#bda77b'")
 edit("n.name.textContent=(surveyKey==='field'", "n.name.textContent=surveyKey==='scout'?'探索邊線 '+(i+1):(surveyKey==='field'")
 edit("n.facts.textContent=surveyKey==='field'", "n.facts.textContent=surveyKey==='scout'?'相鄰 '+r.unknown+' 格未探索 · 鏡頭 '+r.distance.toFixed(1)+'m':surveyKey==='field'")
 edit("function paint(s){const q=atlasSummary(s,origin);if(!q){dismiss();return;}", "function paint(s){const q=atlasSummary(s,origin);if(!q){dismiss();return;}q.scout=scoutFrontier(s);")
 edit("else if(surveyKey==='objective'){drawFieldContacts(ctx,s,q.objectives,large.width);}else if(q.brief)", "else if(surveyKey==='objective'){drawFieldContacts(ctx,s,q.objectives,large.width);}else if(surveyKey==='scout'){drawScoutFrontiers(ctx,s,q.scout,large.width);}else if(q.brief)")
 edit("[origin,surveyKey,q.field,q.objectives,", "[origin,surveyKey,q.field,q.objectives,q.scout,")
 edit("surveyKey==='objective'?'目標 · 編號為目前可見敵城及據點':q.brief", "surveyKey==='objective'?'目標 · 編號為目前可見敵城及據點':surveyKey==='scout'?'偵察 · 青色編號為草地的探索邊線':q.brief")
 edit("surveyKey==='objective'?'只移動鏡頭，不會發出佔領／攻擊指令；不提供未探索的全場敵城或旗幟總數。':q.brief", "surveyKey==='objective'?'只移動鏡頭，不會發出佔領／攻擊指令；不提供未探索的全場敵城或旗幟總數。':surveyKey==='scout'?'只定位目前可見草地；未知地形、路徑及敵情均不推測。請自行選取單位前往。':q.brief")
 edit("n.key==='objective'?'據點／敵城狀態已變動，請重新查看。':'資源", "n.key==='objective'?'據點／敵城狀態已變動，請重新查看。':n.key==='scout'?'探索邊線已變動，請重新查看。':'資源")
 return s

def transform_console(s):
 a='./compatibility-strategic-atlas-r28.mjs'
 assert s.count(a)==1
 return s.replace(a,'./compatibility-strategic-atlas-r33.mjs')

def overlay(src):
 src=Path(src)
 return {
   'runtime/compatibility-strategic-atlas-r33.mjs':transform_atlas((src/'runtime/compatibility-strategic-atlas-r28.mjs').read_text()).encode(),
   'runtime/scout-frontier-r33.mjs':(HERE/'scout-frontier-r33.mjs').read_bytes(),
 }

if __name__=='__main__':
 import sys
 root=Path(sys.argv[1])
 for k,v in overlay(root).items():
  (root/k).write_bytes(v)
