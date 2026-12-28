"""R14 landscape compact, native-authoritative command rail.

Keep all actual rows, labels, receipts, cost chips and pointer binding. The
native exclusion rects are still authoritative even when the web rail is
smaller; a real deck_close command (never a synthetic click) reopens those
world coordinates.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f"R14 UI anchor {s.count(a)}: {a[:100]}")
    return s.replace(a,b,1)

def transform_html(s):
    needle='<link rel="stylesheet" href="runtime/compatibility-inspector-r7.css">'
    return once(s,needle,needle+'\n<link rel="stylesheet" href="runtime/compatibility-compact-deck-r14.css">')

def transform_console(s):
    # Move the *existing* close element to the far right of the native
    # navigation rail. Do not duplicate it or alter its native identity.
    s=once(s,'  let closePlaced=false;\n','')
    s=once(s,'   if(grouped&&!closePlaced&&cmd.method!=="set_deck_category"){navButtons.append(deckToggle);closePlaced=true;}\n','')
    s=once(s,'  if(grouped&&!closePlaced)navButtons.append(deckToggle);','  if(grouped)navButtons.append(deckToggle);')
    # The web cards' smaller visual footprint does not remove native reserved
    # rectangles. Guide a blocked tap to the real native close token.
    s=once(s,'worldFeedback.reject(xy,"此處為原生指令保留區 · 請使用指令卡");',
      'worldFeedback.reject(xy,actualDeckToggle?.action==="deck_close"?"此處為原生指令保留區 · 先收起指令，再點戰場":"此處為原生指令保留區 · 請使用指令卡");')
    return s

CSS=r"""
/* Only compact grouped native decks in landscape. All commands stay present;
   sizing is visual and never changes actual native exclusion rectangles. */
.vc-battle.vc-command-r2.vc-premium-current .vc-native-deck-toggle[data-actual-action="deck_close"]{
 border:1px solid #eed8a1!important;
 background:linear-gradient(165deg,#69533c,#292a22)!important;
 color:#fff1be!important;font-weight:850;box-shadow:inset 0 1px 0 #e7c98666,0 2px 4px #0009!important;
 min-width:44px;min-height:44px;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-native-deck-toggle[data-actual-action="deck_close"]::after{
 content:"回戰場";display:block;font-size:9px;line-height:1.05;color:#ffe7a5;pointer-events:none;
}
@media (orientation:landscape) and (max-width:1024px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-field-grouped .vc-bottom{
   /* The deck sits flush right; transparent grid space remains world input. */
   grid-template-columns:clamp(74px,12vw,104px) clamp(92px,16vw,136px) minmax(0,1fr);
   gap:4px;align-items:end;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped,
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped:not(:has(.vc-field-action-buttons>.vc-cmd:nth-child(3))){
   width:100%;max-width:422px;justify-self:end;min-height:0;height:auto;
   box-sizing:border-box;padding:3px;gap:0;grid-template-columns:minmax(0,1fr);
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-cmds{
   display:grid;grid-template-columns:minmax(0,1fr);grid-auto-rows:auto;gap:3px;
   align-items:start;min-width:0;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-nav-rail{
   padding:0 0 2px;border-right:0;border-bottom:1px solid #af98624d;gap:2px;
 }
 /* Decorative category heading adds no information; keep the native context
    in the action rail below and all category labels on buttons. */
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-nav-rail>.vc-field-rail-caption{display:none}
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-nav-buttons{
   display:flex;flex-wrap:wrap;gap:2px;align-items:stretch;min-width:0;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-nav-buttons>.vc-cmd,
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-nav-buttons>.vc-native-deck-toggle{
   flex:1 1 44px;min-width:44px;min-height:44px;height:44px;max-width:none;
   box-sizing:border-box;margin:0;padding:2px;gap:2px;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-nav-buttons>.vc-cmd{
   flex-direction:row;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-nav-buttons>.vc-cmd>.vc-label{
   font-size:10px;line-height:1.12;white-space:normal;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-nav-buttons>.vc-cmd>:is(svg,.vc-real-command-portrait){
   flex:0 0 14px;width:14px;height:14px;object-fit:contain;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-rail{
   gap:1px;padding:0;min-width:0;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-rail>.vc-field-rail-caption{
   font-size:10px;line-height:1.1;text-align:start;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons{
   display:grid;grid-template-columns:repeat(auto-fit,minmax(64px,1fr));gap:3px;min-width:0;align-items:stretch;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd,
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped:not(:has(.vc-field-action-buttons>.vc-cmd:nth-child(3))) .vc-field-action-buttons>.vc-cmd{
   display:flex;flex-direction:column;justify-content:center;align-items:center;gap:1px;
   min-width:44px;min-height:56px;height:auto;max-height:none;box-sizing:border-box;
   padding:2px;white-space:normal;overflow:hidden;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>:is(svg,.vc-real-command-portrait),
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped:not(:has(.vc-field-action-buttons>.vc-cmd:nth-child(3))) .vc-field-action-buttons>.vc-cmd>:is(svg,.vc-real-command-portrait){
   width:30px;height:26px;max-width:100%;flex:none;object-fit:contain;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>.vc-label{
   font-size:11px;line-height:1.1;min-width:0;max-width:100%;width:auto;overflow-wrap:anywhere;border-top:0;padding:0;background:none;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>.vc-command-price{
   display:flex;flex-wrap:wrap;justify-content:center;align-items:center;max-width:100%;min-width:0;gap:1px;font-size:9px;line-height:1;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>.vc-production-role-r12{
   font-size:9px;line-height:1.1;overflow-wrap:anywhere;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>.vc-native-budget-r8{
   position:static;max-width:100%;font-size:8px;padding:1px 2px;order:4;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped>.vc-deck-caption{display:none}
}
@media (orientation:landscape) and (max-width:620px){
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-nav-buttons>.vc-cmd{
   flex-direction:column;gap:1px;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>:is(svg,.vc-real-command-portrait),
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped:not(:has(.vc-field-action-buttons>.vc-cmd:nth-child(3))) .vc-field-action-buttons>.vc-cmd>:is(svg,.vc-real-command-portrait){
   width:26px;height:23px;
 }
}
"""

def overlay(p):
    return {'runtime/compatibility-compact-deck-r14.css':CSS.encode()}
