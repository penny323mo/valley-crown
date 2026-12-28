"""R2 medieval campaign console. Call transform(source) on a new route copy."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1: raise ValueError('command console anchor '+a[:80])
 return s.replace(a,b,1)

def stylesheet():
 return Path(__file__).with_name('compatibility-command-r2.css').read_bytes()

def transform(s):
 s=once(s,'const host=make("section","vc-battle");','const host=make("section","vc-battle vc-command-r2");')
 s=once(s,' command:"M5 5h14v14H5zM9 9h6M9 12h6M9 15h4"', ''' economy:"M3 7h8v13H3zM13 4h8v16h-8zM5 4h4l2 3M15 1h4l2 3M6 12h2M16 8h2M14 16h6",
 spear:"M5 21 17 5l4-2-1 5L8 23M13 9l3 3",
 bow:"M5 3c15 1 15 17 0 18L17 12 5 3zm1 9h17m-3-3 3 3-3 3",
 horse:"M4 20v-5l4-4 2-6 5-3 1 5 5 5-1 3-6-1-2 6zM13 8h1",
 shield:"M12 3 20 6v7c0 4-8 8-8 8s-8-4-8-8V6zM12 6v11",
 ram:"M4 18h16M5 18v-7l7-6 7 6v7M2 13h18l3 2-3 2M5 21h2M17 21h2",
 worker:"M5 21 17 3M3 11c0-4 4-6 8-5l8 6-3 1-6-4-7 2",
 stop:"M6 6h12v12H6z",pagePrev:"m15 5-7 7 7 7",pageNext:"m9 5 7 7-7 7",
 market:"M3 9h18l-3-5H6zM4 9v11h16V9M9 14h6v6",
 warehouse:"M3 11 12 4l9 7v10H3zM8 14h8v7M8 17h8",
 repair:"m4 19 10-10m-1-5 4 4 4-4-1 6-5 3-4-4 2-5",
 command:"M5 5h14v14H5zM9 9h6M9 12h6M9 15h4"''')
 s=once(s,' if(/cancel|取消/.test(a+" "+s))return "cancel";',''' if(c.method==="set_deck_category"&&a==="economy")return "economy";
 if(c.method==="presentation_control"&&a==="deck_next")return "pageNext";
 if(c.method==="presentation_control"&&a==="deck_prev")return "pagePrev";
 if(/cancel|取消/.test(a+" "+s))return "cancel";
 if(/stop|停止/.test(a+" "+s))return "stop";
 if(/defend|guard|防守|護衛/.test(a+" "+s))return "shield";
 if(/repair|修復/.test(a+" "+s))return "repair";
 if(/market|市場/.test(a+" "+s))return "market";
 if(/warehouse|貨倉/.test(a+" "+s))return "warehouse";
 if(/spear|長矛/.test(a+" "+s))return "spear";
 if(/archer|bow|弓箭/.test(a+" "+s))return "bow";
 if(/cavalry|horse|騎兵/.test(a+" "+s))return "horse";
 if(/ram|攻城槌/.test(a+" "+s))return "ram";
 if(/worker|villager|村民/.test(a+" "+s))return "worker";''')
 s=once(s,'inspectorText.append(it,inm,detail);','''const squad=make("div","vc-squad-register");
 squad.hidden=true;inspectorText.append(it,inm,detail,squad);''')
 s=once(s,'let actualDeckToggle=null;','let actualDeckToggle=null,squadKey="";')
 s=once(s,'  inm.textContent=view.title;writeInspectorDetail(detail,view);','''  inm.textContent=view.title;writeInspectorDetail(detail,view);
  // Display counts from the same native selectedCurrent rows, no selection command.
  const group=new Map();
  if(view.rows.length>1)for(const a of view.rows)group.set(a.kind,(group.get(a.kind)??0)+1);
  const sk=JSON.stringify([...group]);if(sk!==squadKey){squadKey=sk;squad.replaceChildren();
   for(const [kind,n] of group){const label=actorNames[kind]??kind;
    const item=make("span","vc-squad-chip");item.title=label+" ×"+n;item.setAttribute("aria-label",item.title);
    item.append(svg(({worker:"worker",spear:"spear",bow:"bow",horse:"horse",armor:"shield",guardian:"shield",ram:"ram"})[kind]??"command"),make("b",null,String(n)));squad.append(item);
   }
  };
  squad.hidden=group.size===0;detail.classList.toggle("vc-squad-summary",group.size>0);''')
 s=once(s,'b.dataset.actualAction=cmd.action;b.dataset.actualToken=cmd.token;', '''b.dataset.actualAction=cmd.action;b.dataset.actualToken=cmd.token;
   // Resource shortage is an observed presentation, not a new disable rule.
   b.classList.toggle("vc-resource-short",!!price?.some(x=>x.short));
   b.classList.toggle("vc-resource-ready",!!price&&price.some(x=>x.amount>0)&&!price.some(x=>x.short));''')
 return s
