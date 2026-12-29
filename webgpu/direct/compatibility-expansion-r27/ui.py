"""R27 responsive regiment register. R26's verified role plaques retained.
Layout-only: do not alter selected actors, command bindings, native exclusions,
or pointer routing. Three roles fit one row on qualified iPhone landscape;
narrow displays wrap compactly and keep the full register scrollable.
"""

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R27 regiment layout anchor {s.count(a)} {a[:120]}')
    return s.replace(a,b,1)

# Scope to native group selection exclusively; do not move the minimap, deck,
# inspector controls, or other UI states.
CSS=r'''
/* R27: a native regiment roster, not a stack of cropped web cards.
   The group panel's noninteractive seal is decorative; its exact role icon
   remains on the plaques. All factual counts and native commands are retained. */
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"]{
 align-self:end;align-items:stretch;height:auto;min-height:0;
 max-height:min(210px,44dvh);padding:5px 6px;gap:0;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-inspect-text{
 display:grid;grid-template-columns:minmax(0,1fr) max-content;
 grid-auto-rows:max-content;align-content:start;align-self:stretch;
 flex:1 1 auto;min-width:0;min-height:0;max-height:100%;
 gap:4px 5px;overflow-x:hidden;overflow-y:auto;
 overscroll-behavior:contain;scrollbar-width:thin;touch-action:pan-y;
}
.vc-battle.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-inspect-text>*{
 grid-column:1/-1;min-width:0;
}
/* The old floated seal occupied a separate line in the inspector's grid. */
.vc-battle.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r24-selection-seal{
 display:none!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-inspect-text>h2{
 grid-column:1;grid-row:1;align-self:center;
 font:750 11px/1.2 system-ui,-apple-system,"PingFang TC",sans-serif;
 letter-spacing:.02em;color:#e0c797;margin:0;
 white-space:normal;overflow-wrap:anywhere;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-inspect-text>strong{
 grid-column:2;grid-row:1;align-self:center;
 font:850 14px/1.15 system-ui,-apple-system,"PingFang TC",sans-serif;
 margin:0;padding:0;border:0;color:#fff0c3;text-align:end;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-r24-selection-plate{
 gap:4px;margin:0;padding:3px 0;border-block:1px solid #ab91564f;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-r24-stat{
 min-height:16px;padding:1px 2px;gap:3px;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-r24-stat small{font-size:10px;line-height:1.15}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-r24-stat b{font-size:12px;line-height:1.15}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-squad-register:not([hidden]){
 display:grid;grid-template-columns:repeat(auto-fit,minmax(min(68px,100%),1fr));
 grid-auto-rows:minmax(60px,auto);gap:3px!important;
 max-height:none;margin:0;overflow:visible;align-items:stretch;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-squad-chip[data-r26-regiment]{
 grid-template-columns:minmax(0,1fr);grid-template-rows:27px auto;
 padding:2px 3px!important;align-content:center;min-height:60px;gap:2px!important;
 border-color:#b69963!important;outline:0;
 background:linear-gradient(165deg,#525541,#303b2d 45%,#202b24 88%)!important;
 box-shadow:inset 0 1px #d0be7830,inset 0 -1px #151e19!important;
}
.vc-battle.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-emblem{
 width:28px;height:27px;align-self:center;justify-self:center;
}
.vc-battle.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-info{gap:1px}
.vc-battle.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-title{gap:2px;align-items:baseline}
.vc-battle.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-title .vc-r17-role-name{
 font-size:11px;line-height:1.1;letter-spacing:0;overflow-wrap:anywhere;
}
.vc-battle.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-title b{
 font-size:12px!important;line-height:1.1;
}
.vc-battle.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-modes{
 gap:1px 4px;line-height:1.1!important;
}
.vc-battle.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-modes>span{font-size:10px}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-r17-group-modes{
 color:#d4ddbf;font-size:10px;line-height:1.22;
 border-top:1px solid #ab91564f;padding-top:4px;
 white-space:normal;overflow:visible;text-overflow:clip;
}
/* On a wide, shallow display allocate room for three 68px vertical plaques in
   one row. Native commands retain the remainder; no world overlays are added. */
@media(orientation:landscape) and (min-width:800px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud.vc-native-squad-r15 .vc-bottom:has(>.vc-inspector[data-r24-plate="group"]){
  grid-template-columns:clamp(76px,12vw,108px) minmax(0,clamp(232px,28vw,300px)) minmax(0,1fr);
 }
}
@media(orientation:landscape) and (min-width:620px) and (max-width:799px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud.vc-native-squad-r15 .vc-bottom:has(>.vc-inspector[data-r24-plate="group"]){
  grid-template-columns:clamp(74px,12vw,98px) minmax(0,clamp(208px,32vw,270px)) minmax(0,1fr);
 }
}
@media(orientation:landscape) and (max-width:619px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud.vc-native-squad-r15 .vc-bottom:has(>.vc-inspector[data-r24-plate="group"]){
  grid-template-columns:74px minmax(0,min(40vw,214px)) minmax(0,1fr);
 }
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-inspect-text>h2{font-size:10px}
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-inspect-text>strong{font-size:12px}
}
@media(orientation:portrait){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"]{
  max-height:min(210px,27dvh);
 }
}
/* In very tight viewports, two-column or single-column fallback remains
   scrollable. Keep the role glyph beside its label for short panels. */
@media(orientation:landscape) and (max-width:719px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-squad-register:not([hidden]){
  grid-template-columns:repeat(auto-fit,minmax(min(91px,100%),1fr));grid-auto-rows:minmax(35px,auto);
 }
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-squad-chip[data-r26-regiment]{
  grid-template-columns:24px minmax(0,1fr);grid-template-rows:auto;min-height:35px;
 }
 .vc-battle.vc-r27-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-emblem{width:24px}
}
/* Keep larger regiments scrollable, and native command cards accessible. */
'''
def transform_html(s):
    return once(s,'<link rel="stylesheet" href="runtime/compatibility-command-dais-r26.css">','<link rel="stylesheet" href="runtime/compatibility-command-dais-r26.css">\n<link rel="stylesheet" href="runtime/compatibility-regiment-hud-r27.css">')

def transform_console(s):
    return once(s,'host.classList.add("vc-r26-command-dais");','host.classList.add("vc-r26-command-dais","vc-r27-regiment-hud");')

def overlay(p):
    return {'runtime/compatibility-regiment-hud-r27.css':CSS.encode()}
