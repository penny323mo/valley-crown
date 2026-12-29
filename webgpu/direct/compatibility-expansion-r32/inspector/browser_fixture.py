"""Detached DOM fixture with exact R29 linked CSS + R30 + R31; not actual gameplay."""
import re,json,argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
a=argparse.ArgumentParser();a.add_argument('--browser',default='/tmp/chromium');a.add_argument('--base',default='/tmp/vc-r32-through-r29/package');a.add_argument('--r30',default='/tmp/vc-r32-repo/webgpu/direct/compatibility-expansion-r30/contextual-command-r30.css');a.add_argument('--r31',default='/tmp/vc-r32-repo/webgpu/direct/compatibility-expansion-r31/hud/field-command-hud-r31.css');args=a.parse_args()
b=Path(args.base);here=Path(__file__).resolve().parent
css='\n'.join((b/p).read_text() for p in re.findall(r'href="([^"]+\.css)"',(b/'compatibility-expansion-r29.html').read_text()))
for name,marker in [('compatibility-stable-command-r6.mjs','style.textContent=`'),('compatibility-command-desk-r20.mjs','const CSS=`')]:
 text=(b/'runtime'/name).read_text();css+='\n'+text.split(marker,1)[1].split('`',1)[0]
css+='\n'+Path(args.r30).read_text()+'\n'+(here/'field-action-ribbon-r32.css').read_text()+'\n'+Path(args.r31).read_text()
js=(here/'field-action-ribbon-r32.mjs').read_text().replace('export function','function')
icons='<svg viewBox="0 0 24 24"><path d="M3 21 20 4 18 3 2 19Z"/></svg>'
def button(k,n,a,paid=False):
    price='<span class="vc-command-price"><span class="vc-cost-chip">'+icons+'30<small class="vc-econ-deficit" data-funded="true">欠0</small></span><span class="vc-cost-chip">'+icons+'20<small class="vc-econ-deficit" data-funded="true">欠0</small></span></span><span class="vc-production-role-r12">長槍兵</span><span class="vc-native-budget-r8">資源足額</span>' if paid else ''
    return f'<button class="vc-cmd {"vc-native-action-card" if paid else "vc-native-category"}" data-actual-token="{k}" data-actual-action="{a}" aria-label="{n}">'+icons+f'<span class="vc-label">{n}</span>{price}</button>'
nav=button('cat-train','訓練','train')+button('cat-build','建造','build')+button('cat-econ','經濟','economy')+'<button class="vc-native-deck-toggle" data-actual-action="deck_close" data-actual-token="close" aria-label="關閉">關閉</button>'
acts=''.join(button('train'+str(i),name,'train',True) for i,name in enumerate(['長槍兵','弓箭手','重甲衛士']))
plate=''.join(f'<span class="vc-r24-stat" data-tone="{tone}">{icons}<small>{label}</small><b>{value}</b></span>' for tone,label,value in [('normal','設施','已完工'),('hp','生命','144'),('normal','可見佔地','21')])
host=f'''<section class="vc-battle vc-command-r2 vc-premium-current vc-citadel-r22 vc-r23-instrument vc-r24-selection-instrument vc-r26-command-dais vc-r28-regiment-hud vc-r30-contextual-command vc-r31-contextual-command vc-r31-field-hud vc-field-grouped"><canvas class="vc-world"></canvas><div class="vc-bottom" data-r23-instrument="facility"><section class="vc-map"><span class="vc-r23-map-inscription">探索 8.1%</span><canvas></canvas><div class="vc-minimap-caption">戰術圖</div></section><section class="vc-inspector vc-intel-openable" data-r24-plate="facility"><div class="vc-selection-portrait">{icons}</div><div class="vc-inspect-text"><span class="vc-r24-selection-seal">{icons}</span><h2>選取</h2><strong>兵營</strong><div class="vc-detail" hidden></div><div class="vc-r24-selection-plate">{plate}</div><div class="vc-squad-register" hidden></div></div></section><section class="vc-deck vc-field-grouped vc-structured-deck" data-r23-command-state="facility"><div class="vc-cmds"><div class="vc-field-nav-rail"><div class="vc-field-rail-caption">分類 · 頁面</div><div class="vc-field-nav-buttons">{nav}</div></div><div class="vc-field-action-rail"><div class="vc-field-rail-caption">兵營 · 7 指令</div><div class="vc-field-action-buttons">{acts}</div></div></div><div class="vc-pages" hidden></div><div class="vc-deck-caption"><span></span></div><div class="vc-r24-funding-readback"><span class="vc-r24-fund-label">本頁付費指令</span>3 資源足額</div></section></div></section>'''
measure="""() => {const q=x=>document.querySelector(x),r=x=>{let a=x.getBoundingClientRect();return {x:a.x,y:a.y,w:a.width,h:a.height,area:a.width*a.height}}; const deck=q('.vc-deck'),inspect=q('.vc-inspector');return {mode:q('.vc-battle').dataset.r32Ribbon??'r31',deck:r(deck),inspect:r(inspect),bottom:r(q('.vc-bottom')),buttons:[...deck.querySelectorAll('button')].map(x=>({id:x.dataset.actualToken,r:r(x),sw:x.scrollWidth,cw:x.clientWidth,sh:x.scrollHeight,ch:x.clientHeight,hit:(()=>{const b=x.getBoundingClientRect(),e=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);return x.contains(e)})()}))}}"""
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=args.browser,headless=True,args=['--no-sandbox'])
    result=[]
    for w,h in [(844,390),(932,430),(720,390),(390,844)]:
        page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
        page.set_content('<!doctype html><html><head><meta charset="utf-8"><style>'+css+'</style></head><body>'+host+'</body></html>')
        page.evaluate(js+"\nwindow.ribbon=mountR32Ribbon({host:document.querySelector('.vc-battle'),inspect:document.querySelector('.vc-inspector'),deck:document.querySelector('.vc-deck')});")
        bef=page.evaluate(measure);page.evaluate("window.ribbon.sync({active:true,input_allowed:true,session:1,hud:{lifecycle_state:'battle'}},true)");page.wait_for_timeout(100);aft=page.evaluate(measure)
        # These are geometry fixture results, not pictures or native commands.
        result.append({'viewport':[w,h],'before':bef,'after':aft})
        page.close()
    browser.close()
print(json.dumps({'detached':True,'cases':result},ensure_ascii=False,indent=2))
