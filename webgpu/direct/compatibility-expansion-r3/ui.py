"""R3 Royal Campaign UX overlay (actual native title/command surface only).
Public methods: transform_html(str), overlay(package_path)->dict[str, bytes].
No native command/state JS changes; each clickable native row retains its token.
"""
from pathlib import Path

CSS=r'''
/* Royal Campaign R3: coherent bespoke embossed royal seals and tactical console.
   Reference all state/action labels from the existing actual bridge. No mock controls. */
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]){
 --gold:#e8c787;--dark:#122121;--ivory:#f8ead1;--paper:#d9c9a1;
 background:radial-gradient(ellipse at 12% 40%,#70623e4d,transparent 47%),
   radial-gradient(ellipse at 77% 17%,#3954494d,transparent 52%),
   linear-gradient(125deg,#243534,#101b1d 62%,#27332e);
 color:var(--ivory);
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"])::before{
 opacity:.45;background-image:url("../assets/campaign-r3/engraved-charts.svg");background-size:cover;background-position:center;background-repeat:no-repeat
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"])::after{
 content:"";position:fixed;inset:max(7px,env(safe-area-inset-top)) max(7px,env(safe-area-inset-right)) max(7px,env(safe-area-inset-bottom)) max(7px,env(safe-area-inset-left));
 z-index:-1;pointer-events:none;border:1px solid #bba06a50;box-shadow:inset 0 0 0 4px #211f1760,inset 0 0 0 5px #bba06a29
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-shell{
 max-width:1240px;grid-template-columns:minmax(155px,29%) minmax(0,1fr);gap:clamp(12px,3vw,32px);
 padding:max(20px,env(safe-area-inset-top)) max(24px,env(safe-area-inset-right)) max(20px,env(safe-area-inset-bottom)) max(24px,env(safe-area-inset-left));
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-brand{
 position:relative;border-left:none;padding:16px 3px;text-align:center;
 background:radial-gradient(ellipse at 50% 30%,#aa925525,transparent 75%);
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-brand>:is(.vct-glyph,.vct-entry-medallion){
 width:clamp(88px,14vw,156px);height:auto;aspect-ratio:1;display:block;margin:0 auto 10px;
 background:#172b28 url("../assets/campaign-r3/royal-icon.png") center/cover no-repeat;border:1px solid #d6b57e;border-radius:16%;box-shadow:0 0 0 2px #101818,0 0 0 4px #aa8b5244,0 8px 24px #0008;filter:none;
 color:transparent;object-fit:cover;overflow:hidden
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-brand>.vct-glyph>*{visibility:hidden}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-brand h1{
 font-size:clamp(24px,4.35vw,49px);letter-spacing:.045em;color:#f5db9e;line-height:1.18;text-shadow:0 2px #171b15,0 6px 18px #0009
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-brand .vct-eyebrow{color:#d2b982;letter-spacing:.23em;font-size:10px}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) :is(.vct-native-note,.vct-mode){color:#c9cfbe}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-main{
 min-width:0;border:1px solid #baa068;border-radius:3px;padding:clamp(10px,1.6vw,20px);gap:11px;
 background:repeating-linear-gradient(100deg,#8f795a07 0 2px,transparent 2px 10px),linear-gradient(142deg,#31443b,#182523 47%,#1d2926);
 box-shadow:inset 0 0 0 3px #111a19,inset 0 0 0 4px #d2ad634d,0 12px 40px #050b0b88;
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-heading{align-items:center;border-bottom:1px solid #b89d655f;padding:0 0 10px}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-kicker{
 padding:3px 5px;border:1px solid #aa925577;letter-spacing:.11em;font-size:10px;color:#efd49a
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-command-list{gap:8px}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-command-card{
 border-radius:3px;gap:8px;padding:9px 8px;background:linear-gradient(144deg,#455145,#293a34 55%,#1b2c2a);box-shadow:0 3px 8px #0003,inset 0 0 0 1px #ba9f6329
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-command-card[data-available="true"]{
 border-color:#f0ce89;background:linear-gradient(144deg,#5b6250,#344b3e 50%,#233b31);box-shadow:inset 0 0 0 1px #e8c47b49,0 4px 10px #0006
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-command-card[data-available="false"]{background:linear-gradient(140deg,#343e3a,#252d2a);border-color:#728376}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) :is(.vct-roster-diagram,.vct-variant-banner){
 border-radius:2px;background-image:url("../assets/campaign-r3/engraved-charts.svg"),radial-gradient(ellipse,#beae7e,#8e8861 73%,#777758);
 background-size:cover;background-position:center;box-shadow:inset 0 0 0 2px #52472d40
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-roster-mark{height:25px;width:20px;filter:drop-shadow(0 2px 1px #30271e)}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-route-badge{font-size:10px;padding:2px 4px}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-primary:not(:disabled){
 min-height:46px;color:#271e13;background:linear-gradient(165deg,#f7e3a8,#d9b36d 58%,#ad8347);
 border:1px solid #ffdea0;border-radius:3px;box-shadow:inset 0 0 0 1px #8f6c4355,0 3px 5px #0007
}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) :is(.vct-back,.vct-secondary){border-radius:3px;background:#192d2b;border-color:#a18c5c}
.vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-button:focus-visible{outline:2px solid #fbe4a2;outline-offset:2px}

/* In battle, horizontally tiled command bar with real native portrait + price readouts. */
.vc-command-r2.vc-premium-current{--campaign-gold:#e5c17c;--campaign-ivory:#f6e5bd;--campaign-dark:#182523}
.vc-command-r2.vc-premium-current :is(.vc-map,.vc-inspector,.vc-deck,.vc-resources,.vc-phase){
 border:1px solid #c0a46a!important;border-radius:3px!important;
 background:repeating-linear-gradient(99deg,#aa986b0b 0 2px,#161a1900 2px 8px),linear-gradient(163deg,#34443a,#142525 22%,#152626 76%,#2b332c)!important;
 box-shadow:0 2px 6px #0009,inset 0 0 0 2px #0a1718,inset 0 0 0 3px #a18a5949!important
}
.vc-command-r2.vc-premium-current .vc-resource svg{width:25px;height:25px;grid-row:1/3;stroke:#ffdfa3}
.vc-command-r2.vc-premium-current .vc-resource:nth-child(2) svg{stroke:#b7dc9f}
.vc-command-r2.vc-premium-current .vc-resource:nth-child(3) svg{stroke:#bcdbea}
.vc-command-r2.vc-premium-current .vc-resource strong{font:800 19px/1.03 system-ui,sans-serif;font-variant-numeric:tabular-nums;color:#fff3cf}
.vc-command-r2.vc-premium-current .vc-resource small{font-size:10px;line-height:1;color:#d0c9ae}
.vc-command-r2.vc-premium-current .vc-resource{grid-template-columns:25px 1fr;min-width:81px;padding:1px 6px;gap:2px 4px}
.vc-command-r2.vc-premium-current .vc-command-price{background:none;border:none;padding:0;color:#fff0c5;line-height:1.14}
.vc-command-r2.vc-premium-current .vc-cost-chip{border:1px solid #6e71564f;border-radius:2px;min-width:22px;padding:2px 3px;background:#102121a8;gap:2px;color:#f3dcaa;font-size:11px}
.vc-command-r2.vc-premium-current .vc-cost-chip svg{width:13px!important;height:13px!important;stroke-width:1.8}
.vc-command-r2.vc-premium-current .vc-cost-chip.vc-observed-short{border-color:#b16d50!important;color:#ffdfcd!important}
.vc-command-r2.vc-premium-current .vc-deck .vc-native-action-card{background:linear-gradient(120deg,#5c6e60,#344741 47%,#1d302d 48%,#152722)!important}
.vc-command-r2.vc-premium-current .vc-native-action-card>.vc-real-command-portrait{filter:drop-shadow(0 2px 2px #0008)}
.vc-command-r2.vc-premium-current .vc-inspector{border-left:3px solid #a3c5a8!important}
.vc-command-r2.vc-premium-current .vc-inspector.vc-empty-inspector{border:0!important;background:#132522c9!important;box-shadow:none!important}
.vc-command-r2.vc-premium-current .vc-map canvas{image-rendering:auto}
.vc-command-r2.vc-premium-current .vc-field-rail-caption{font-family:system-ui,sans-serif;letter-spacing:.075em;color:#d4c69d;text-transform:uppercase}
.vc-command-r2.vc-premium-current .vc-field-action-rail{background:none}
.vc-command-r2.vc-premium-current .vc-life-card{border-radius:3px;border-color:#c0a46a;box-shadow:inset 0 0 0 3px #142421,inset 0 0 0 4px #d1af6544,0 14px 36px #0008}
.vc-command-r2.vc-premium-current .vc-life-card .vc-life-action{min-height:46px}
.vc-command-r2.vc-premium-current .vc-message:empty{display:none}
@media (orientation:landscape) {
 .vc-command-r2.vc-premium-current.vc-field-grouped .vc-bottom{grid-template-columns:clamp(77px,12vw,105px) clamp(100px,16vw,150px) minmax(0,1fr);align-items:end}
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped:not(:has(.vc-field-action-buttons>.vc-cmd:nth-child(3))){width:100%;justify-self:end;max-width:570px}
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-cmds{grid-template-columns:minmax(0,1fr);gap:3px}
 .vc-command-r2.vc-premium-current .vc-field-nav-rail{padding:0 0 3px;border-right:0;border-bottom:1px solid #b7a06566}
 .vc-command-r2.vc-premium-current .vc-field-nav-buttons{display:grid;grid-template-columns:repeat(auto-fit,minmax(44px,1fr));gap:3px}
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons{grid-template-columns:repeat(auto-fit,minmax(96px,1fr));gap:4px}
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd{
  min-width:44px;min-height:54px;height:auto;display:grid;grid-template-columns:38px minmax(0,1fr);grid-template-rows:auto auto;padding:3px 4px;gap:2px 4px;align-content:center;align-items:center;justify-items:center
 }
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>:is(.vc-real-command-portrait,svg){grid-column:1;grid-row:1/3;width:36px;height:36px;object-fit:contain}
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>.vc-label{grid-column:2;grid-row:1;font-size:11px;line-height:1.16;overflow-wrap:anywhere}
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>.vc-command-price{grid-column:2;grid-row:2;justify-content:center;gap:2px;max-width:100%;flex-wrap:wrap}
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd:not(:has(>.vc-command-price))>.vc-label{grid-row:1/3}
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-deck-caption{display:none}
}
@media (orientation:landscape) and (max-width:760px) {
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-shell{
  grid-template-columns:minmax(110px,26%) minmax(0,1fr);gap:9px;padding:max(9px,env(safe-area-inset-top)) max(12px,env(safe-area-inset-right)) max(9px,env(safe-area-inset-bottom)) max(12px,env(safe-area-inset-left))
 }
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-brand>:is(.vct-glyph,.vct-entry-medallion){width:clamp(62px,13vw,94px);margin-bottom:6px}
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-brand h1{font-size:22px}
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-brand{padding:5px 0}
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-main{gap:5px;padding:7px}
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-heading{padding-bottom:5px}
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-command-list{gap:5px}
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-command-card{gap:4px;padding:5px}
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-roster-mark{height:17px;width:13px}
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-primary:not(:disabled){min-height:44px}
 .vc-command-r2.vc-premium-current .vc-resource{min-width:55px;grid-template-columns:18px 1fr;padding:1px 3px;gap:1px 3px}
 .vc-command-r2.vc-premium-current .vc-resource svg{width:18px;height:18px}
 .vc-command-r2.vc-premium-current .vc-resource strong{font-size:16px}
 .vc-command-r2.vc-premium-current .vc-resource small{font-size:9px}
 .vc-command-r2.vc-premium-current .vc-cost-chip{font-size:10px;padding:1px 2px;min-width:18px}
 .vc-command-r2.vc-premium-current .vc-cost-chip svg{width:11px!important;height:11px!important}
 .vc-command-r2.vc-premium-current.vc-field-grouped .vc-bottom{grid-template-columns:74px minmax(94px,17vw) minmax(0,1fr);gap:4px}
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons{grid-template-columns:repeat(auto-fit,minmax(90px,1fr))}
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd{grid-template-columns:29px minmax(0,1fr);min-height:50px;padding:3px 2px}
 .vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>:is(.vc-real-command-portrait,svg){width:28px;height:28px}
}
@media (orientation:portrait) {
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-shell{grid-template-columns:1fr;padding:max(16px,env(safe-area-inset-top)) max(16px,env(safe-area-inset-right)) max(16px,env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left));gap:10px;align-content:start}
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-brand{grid-template-columns:76px minmax(0,1fr);text-align:left;padding:4px 0;gap:0 10px}
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-brand>:is(.vct-glyph,.vct-entry-medallion){grid-row:1/5;align-self:start;width:72px;margin:0}
 .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]) .vct-brand h1{font-size:27px}
}
'''

CHART=r'''<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="768" viewBox="0 0 1024 768">
<defs><pattern id="grid" width="38" height="38" patternUnits="userSpaceOnUse"><path d="M0 0H38V38" fill="none" stroke="#d2be91" stroke-opacity=".14" stroke-width=".7"/></pattern><pattern id="lines" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M-2 2L2 -2M0 8L8 0M6 10L10 6" stroke="#b7a572" stroke-opacity=".15" stroke-width=".7"/></pattern></defs>
<path d="M0 0H1024V768H0Z" fill="url(#grid)"/>
<g fill="url(#lines)" stroke="#d2bb84" stroke-width="1.35" stroke-opacity=".45">
<path d="M-18 256Q48 198 113 224T249 153Q316 84 397 114T528 34L551-10H-20Z"/>
<path d="M-20 291Q51 233 112 257T247 189Q315 124 402 148T564 22L581-10H-20"/>
<path d="M-25 324Q59 269 115 282T264 215Q339 159 403 176T586 47L610-10H-25"/>
<path d="M1026 376Q930 426 860 394T706 497Q633 561 528 530T435 632Q415 689 340 780H1030Z"/>
<path d="M1028 415Q946 463 865 432T727 525Q625 595 542 565T466 664Q452 709 383 780H1028"/>
<path d="M1030 455Q944 505 876 467T747 562Q632 629 556 604T495 687Q481 731 423 790H1030"/>
</g>
<g fill="none" stroke="#cdb57e" opacity=".6" transform="translate(180 526)">
<circle r="84"/><circle r="72" stroke-dasharray="2 6"/><circle r="52"/>
<path d="M0 -99L15 -17L99 0L17 15L0 99L-15 17L-99 0L-17 -15ZM0 -99L0 99M-99 0H99M-48 -48L48 48M-48 48L48 -48" stroke-width="1.5"/>
<path fill="#cdb57e" d="M0 -99L13 -15L0 0ZM99 0L16 13L0 0ZM0 99L-13 15L0 0ZM-99 0L-16 -13L0 0Z"/>
</g>
<g fill="none" stroke="#d2b780" opacity=".67"><rect x="16" y="16" width="992" height="736"/><rect x="22" y="22" width="980" height="724" stroke-width=".6"/><path d="M16 50V16H50M974 16H1008V50M16 718V752H50M974 752H1008V718" stroke-width="3"/></g></svg>'''

def transform_html(s):
    needle='<link rel="stylesheet" href="runtime/static-loading.css">'
    if s.count(needle)!=1:raise ValueError("R3 UI expected one stylesheet anchor")
    s=s.replace(needle,needle+'\n<link rel="stylesheet" href="runtime/royal-campaign-ui-r3.css">')
    # Existing safe-area CSS already supports Safari where the viewport exposes insets.
    v='width=device-width, user-scalable=no, initial-scale=1.0'
    if s.count(v)!=1:raise ValueError("R3 UI unexpected viewport source")
    return s.replace(v,v+', viewport-fit=cover')

def overlay(package):
    # Logo is sourced from the authorized R2 main home-screen design, not generated here.
    icon=Path(__file__).resolve().parent.parent/'app-icon'/'icon-180.png'
    b=icon.read_bytes()
    if not b.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError("expected PNG logo")
    return {'runtime/royal-campaign-ui-r3.css':CSS.encode(),
            'assets/campaign-r3/engraved-charts.svg':CHART.encode(),
            'assets/campaign-r3/royal-icon.png':b}
