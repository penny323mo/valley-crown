"""R34 actual native model-derived menu facts. No new game routes or authority."""
from pathlib import Path
import json
HERE=Path(__file__).parent

def once(s,a,b):
    assert s.count(a)==1, (a[:80],s.count(a))
    return s.replace(a,b,1)

def data():
    r=json.loads((HERE/'native_matrix_strict_probe.json').read_text())
    # Preserve failed stress criterion visibly; only supported aggregates enter
    # the menu. Never embed actual hidden stock or player coordinates.
    assert r['native_model_only'] and r['failures']==['equal nearest rival distance 6']
    maps=r['maps']; assert [m['count'] for m in maps]==[2,4,6]
    out={}
    for m in maps:
        assert len(m['home_bank_per_seat'])==m['count']
        for k in ('home_bank_per_seat','home_stock_per_seat','roster_per_seat','home_connected_open_cells_per_seat','reserved_routes_per_seat'):
            assert all(v==m[k][0] for v in m[k]), (m['count'],k)
        d=m['nearest_rival_keep_m_per_seat']
        out[m['count']]={'domain':m['domain_cells'],'open':m['home_connected_open_cells_per_seat'][0],'range':[round(min(d),1),round(max(d),1)],'neutral':m['neutral_sites'],'routes':m['reserved_routes_per_seat'][0],
                         'bank':m['home_bank_per_seat'][0],'stock':m['home_stock_per_seat'][0],'roster':m['roster_per_seat'][0],'hex':m['hex']}
    return out

def transform_launch(s):
    literal=json.dumps(data(),ensure_ascii=False,separators=(',',':'))
    s=once(s,' function rosterDiagram(n){',' const r34OpeningFacts=Object.freeze('+literal+');\n'+r'''
 function openingFacts(n,available){
  const r=r34OpeningFacts[n];if(!r)throw Error("Unknown native model map size");
  const box=el("dl","vct-r34-open-metrics");box.dataset.mapOpeningCount=String(n);
  const add=(k,v)=>box.append(el("dt","",k),el("dd","",v));
  add("實際地圖格",r.domain.toLocaleString("zh-HK"));
  add("每方連通空地",r.open.toLocaleString("zh-HK")+" 格");
  add("預留通道／中立據點",r.routes+"／"+r.neutral);
  const range=r.range[0]===r.range[1]?r.range[0].toFixed(1):r.range[0].toFixed(1)+"–"+r.range[1].toFixed(1);
  add("最近敵城直線",range+"m");
  const note=el("div","vct-r34-plan-status",r.range[0]!==r.range[1]?"翼側與後援距離不同；公平性仍需評估":available?"木材前線開局資料":"原生模型已建立；此版本未開放");
  note.dataset.balancedDistance=String(r.range[0]===r.range[1]);return [box,note];
 }
 function openingSharedFacts(){
  const r=r34OpeningFacts[4],n=el("p","vct-r34-plan-summary");
  n.append(el("strong","","木材前線 · 開局規格"));
  n.append(document.createTextNode("  各席存糧／木／鐵 "+r.bank.join("／")+"；領地資源 "+r.stock.join("／")+"；"+r.roster[0]+" 村民 + "+r.roster[1]+" 士兵。連通空地不等同可建築格；非完整平衡性審核。"));
  return n;
 }
 function rosterDiagram(n){''')
    s=once(s,'for(const n of counts.filter(n=>!qualifiedTimber4Only||n===4)){','for(const n of counts){')
    s=once(s,'card.append(info,rosterDiagram(n),detail);','card.append(info,rosterDiagram(n),detail,...openingFacts(n,a.available));')
    s=once(s,'main.append(heading,list);const back=s.rows.find(r=>r.action==="back");','main.append(heading,openingSharedFacts(),list);const back=s.rows.find(r=>r.action==="back");')
    # Both routeQualified() and request() are untouched; however the source
    # bridge can present other row counts and those actual buttons stay disabled.
    return s

def transform_html(s):
    link='<link rel="stylesheet" href="runtime/royal-cinematic-entry-r33.css">'
    return once(s,link,link+'\n<link rel="stylesheet" href="runtime/opening-plan-r34.css">')

def overlay(src):
    return {'runtime/opening-plan-r34.css':(HERE/'opening-plan-r34.css').read_bytes()}
