"""R25 medieval front-end framing over actual native menu and battle controls.
No new action, token, simulation data, button event or fake battlefield imagery.
"""
def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f'R25 war table anchor {s.count(a)} {a[:100]}')
    return s.replace(a,b,1)
CSS=r'''
/* Royal war table: a unified full-screen game's carved frame and action rail.
 * This is decorative CSS over current native controls, not new game data.
 * Root key art when present remains a background only; no map image fabricated.
 */
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root {
  --vc25-gold:#dfc58b;--vc25-brass:#997b48;--vc25-ink:#101b19;--vc25-paper:#e7d4ad;
  color:var(--vc25-paper);border:0;
}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root::after{
 content:"";position:fixed;inset:7px;inset:max(7px,env(safe-area-inset-top)) max(7px,env(safe-area-inset-right)) max(7px,env(safe-area-inset-bottom)) max(7px,env(safe-area-inset-left));
 border:1px solid #c1a06d55;box-shadow:inset 0 0 0 3px #161d1680,inset 0 0 0 4px #baa07022;
 pointer-events:none;z-index:0;
 background:linear-gradient(135deg,#eac993 0 1px,#8b6a37 1px 2px,transparent 2px) top left/16px 16px no-repeat,
 linear-gradient(225deg,#eac993 0 1px,#8b6a37 1px 2px,transparent 2px) top right/16px 16px no-repeat;
}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-shell{
 position:relative;z-index:1;width:100%;min-height:100%;max-width:none;margin:0;
 display:grid;grid-template-columns:minmax(175px,36%) minmax(0,1fr);align-items:stretch;
 gap:0;padding:max(12px,env(safe-area-inset-top)) max(13px,env(safe-area-inset-right)) max(12px,env(safe-area-inset-bottom)) max(13px,env(safe-area-inset-left));
}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand{
 position:relative;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;
 padding:clamp(14px,3vw,52px);align-self:stretch;border:none;background:linear-gradient(90deg,#08120dd4,#101c1480 65%,#111b1810);box-shadow:none;
 text-align:left;
}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand::after{
 content:"";pointer-events:none;display:block;position:absolute;bottom:8%;left:12%;right:18%;height:1px;
 background:linear-gradient(90deg,#c6aa73,transparent);opacity:.65;clear:none;
}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand>.vct-entry-medallion,
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand>.vct-glyph{
 width:clamp(58px,8.5vw,112px);aspect-ratio:1;height:auto;margin:0 0 15px;float:none;
 color:#ebcf91;border:0;border-radius:0;box-shadow:0 5px 16px #0009;background:none;
}
body .vct-root[data-actual-new-entry="true"].vct-root .vct-brand>.vct-entry-medallion{
 font-size:0;background:url("../vc-r3-icon-180.png") center/contain no-repeat;border:0;
}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand h1{
 color:#f5dca5;font:760 clamp(27px,4.8vw,66px)/1.12 "Songti TC","Noto Serif TC",serif;
 margin:8px 0 6px;text-shadow:0 3px 0 #302914,0 7px 16px #000;letter-spacing:.035em;
}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand .vct-eyebrow{
 color:#d5bc80;font-size:clamp(10px,1.6vw,17px);letter-spacing:.17em;border-bottom:1px solid #b5985d;padding-bottom:7px;
}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand .vct-native-note{font-size:11px;color:#cfc1a0;line-height:1.4;max-width:260px}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-main{
 position:relative;align-self:stretch;justify-content:center;min-width:0;padding:clamp(10px,2.7vw,36px);
 border:0;border-left:1px solid #b69d615e;border-radius:0;box-shadow:none;
 background:linear-gradient(90deg,#14201cee,#14201bd8 45%,#12201aac 100%);
 gap:9px;
}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-heading{
 display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;
 margin:0 0 4px;padding:0 0 7px;border-bottom:2px solid #c2a368;
}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-heading h2{
 font:760 clamp(21px,3vw,38px)/1.12 "Songti TC","Noto Serif TC",serif;letter-spacing:.06em;color:#f5dbaa;
}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-kicker{
 font-size:10px;letter-spacing:.14em;padding:0;background:none;border:none;color:#d4bc83;
}
/* Entry reads as a game command menu, not launch-page cards. Real native
 * choices remain identical DOM buttons with same listeners and token metadata. */
body .vct-root[data-actual-new-entry="true"].vct-root .vct-list{display:flex;flex-direction:column;gap:5px;max-width:100%;}
body .vct-root[data-actual-new-entry="true"].vct-root .vct-button{
 justify-content:flex-start;min-height:clamp(44px,8dvh,68px);font-size:clamp(14px,2.5vw,23px);text-align:left;
 padding:8px 15px;border-radius:0;position:relative;gap:12px;
 border:0;border-bottom:1px solid #c5a3655c;background:linear-gradient(90deg,#35483b8c,transparent);box-shadow:none;
}
body .vct-root[data-actual-new-entry="true"].vct-root .vct-button::before{content:"";width:9px;height:9px;flex:0 0 9px;transform:rotate(45deg);background:#bca16d;box-shadow:0 0 0 1px #122019,0 0 0 2px #bba06c;pointer-events:none}
body .vct-root[data-actual-new-entry="true"].vct-root .vct-primary:not(:disabled){
 color:#ffefc5;letter-spacing:.045em;border:0;border-left:4px solid #e0c187;border-bottom:1px solid #d3b87b;
 background:linear-gradient(90deg,#536148,#263b30 63%,#263b3020);box-shadow:inset 0 1px #c8b27f44;text-shadow:0 2px 3px #0c1211;
}
body .vct-root[data-actual-new-entry="true"].vct-root .vct-primary:not(:disabled)::after{content:"›";font:800 28px/1 Georgia,serif;margin-left:auto;color:#ead19b;pointer-events:none}
body .vct-root[data-actual-new-entry="true"].vct-root .vct-button:disabled{color:#9c9c90;opacity:.65;box-shadow:none;background:#17231f}
/* Campaign choices use one war-table field, tall rectangular plates with a
 * top roster, no floating card shadows. Genuine native unavailable routes
 * retain labels, disabled buttons and contrast. */
body .vct-root[data-actual-new-title="true"].vct-root .vct-command-list{gap:2px;}
body .vct-root[data-actual-new-title="true"].vct-root .vct-command-card{
 border:0;border-left:1px solid #89774c;border-top:3px solid #89774c;border-radius:0;box-shadow:none;
 padding:clamp(6px,1vw,13px);background:linear-gradient(170deg,#28342cc9,#18251fb0);gap:7px;
}
body .vct-root[data-actual-new-title="true"].vct-root .vct-command-card[data-available="true"]{
 border:0;border-left:1px solid #d6b678;border-top:3px solid #e8cb8d;
 background:linear-gradient(165deg,#536044e0,#263b30 74%);box-shadow:none;
}
body .vct-root[data-actual-new-title="true"].vct-root .vct-command-card[data-available="false"]{
 border-left:1px solid #6a725c;border-top:3px solid #6a725c;background:linear-gradient(160deg,#2b332b,#202a24);box-shadow:none;
}
body .vct-root[data-actual-new-title="true"].vct-root .vct-roster-diagram{
 border-radius:0;border:1px solid #c6ab6c;background:repeating-linear-gradient(135deg,#bda36b26 0 1px,transparent 1px 12px),radial-gradient(ellipse at 45% 35%,#746c48,#302f25);height:clamp(40px,11dvh,90px);
}
body .vct-root[data-actual-new-title="true"].vct-root .vct-command-card .vct-button{border-radius:0;min-height:44px}
body .vct-root[data-actual-new-title="true"].vct-root .vct-variant-banner{border-radius:0;height:clamp(44px,16dvh,100px);background:repeating-linear-gradient(0deg,#c8af6a14 0 1px,transparent 1px 5px),linear-gradient(145deg,#5d573b,#2d3f31);}
body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-button:focus-visible{outline:2px solid #fef0c2;outline-offset:1px}
@media(orientation:landscape) and (max-height:460px){
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-shell{grid-template-columns:minmax(135px,30%) minmax(0,1fr);padding:max(9px,env(safe-area-inset-top)) max(10px,env(safe-area-inset-right)) max(9px,env(safe-area-inset-bottom)) max(10px,env(safe-area-inset-left))}
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand{padding:12px}
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-main{padding:8px 10px;gap:4px}
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand h1{font-size:clamp(23px,4.2vw,38px)}
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand>.vct-glyph,
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand>.vct-entry-medallion{width:62px;margin-bottom:7px}
 body .vct-root[data-actual-new-title="true"].vct-root .vct-command-card{gap:4px;padding:4px 6px}
 body .vct-root[data-actual-new-title="true"].vct-root .vct-roster-diagram{height:40px}
}
@media(orientation:portrait){
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-shell{grid-template-columns:1fr;grid-template-rows:auto 1fr;align-content:start;gap:0}
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand{display:grid;grid-template-columns:58px 1fr;align-items:start;align-content:center;padding:16px 12px;gap:0 12px;border-bottom:1px solid #ac915a}
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand>.vct-glyph,
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand>.vct-entry-medallion{grid-row:1/4;width:54px;margin:0}
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand h1{font-size:30px;margin-top:4px}
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-brand::after{display:none}
 body .vct-root:is([data-actual-new-title="true"],[data-actual-new-entry="true"]).vct-root .vct-main{justify-content:flex-start;padding:12px 10px;border-left:0;min-height:0}
 body .vct-root[data-actual-new-title="true"].vct-root .vct-command-list{grid-template-columns:1fr;gap:5px}
}
/* Full-width connected command cornice, without moving native controls or
 * adding hit targets. Top/bottom existing DOM panels retain their layout and
 * all decorative surfaces explicitly ignore pointer events. */
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-top::before{
 content:"";position:absolute;left:-9px;right:-9px;top:-7px;bottom:-3px;
 background:linear-gradient(180deg,#121815ee,#202d26f0 65%,#17231ebf),repeating-linear-gradient(12deg,#b6a06b10 0 1px,transparent 1px 6px);
 border-bottom:2px solid #b99a61;box-shadow:0 5px 12px #101711a0,inset 0 -5px #a68d4f20;z-index:-1;pointer-events:none;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-top{isolation:isolate}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-top .vc-resources{
 border:0!important;border-right:1px solid #b59b63!important;background:none!important;box-shadow:none!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-top .vc-resource{
 border-right:1px solid #99815077;color:#ffe6b6;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-resource strong{font-weight:850;color:#f3e5c5;text-shadow:0 2px 3px #000;font-variant-numeric:tabular-nums}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-resource:nth-child(1) svg{stroke:#efc884}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-resource:nth-child(2) svg{stroke:#b1d8a1}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-resource:nth-child(3) svg{stroke:#c3dce8}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-top :is(.vc-phase,.vc-r9-field-launch,.vc-economy-toggle,.vc-lifetop>.vc-life-action){
 border:1px solid #bc9d63!important;border-radius:0!important;background:linear-gradient(180deg,#5f533c,#2c3329 48%,#17231e)!important;
 box-shadow:inset 0 1px #d5bb81a0,inset 0 -3px #111b17,0 2px 0 #080e0b99!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-top :is(.vc-phase,.vc-r9-field-launch,.vc-economy-toggle,.vc-lifetop>.vc-life-action):active{filter:brightness(1.25)}
@media(orientation:landscape) and (min-width:761px){
 .vc-battle.vc-r23-instrument .vc-top-spacer{position:relative;min-width:0;align-self:stretch}
 .vc-battle.vc-r23-instrument .vc-top-spacer::before{content:"";display:block;position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:clamp(0px,5vw,44px);height:clamp(0px,5vw,44px);background:url("../vc-r3-icon-180.png") center/contain no-repeat;pointer-events:none;opacity:.85;}
}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument:not(.vc-no-commands) .vc-bottom[data-r23-instrument]:not([data-r23-instrument=none]){
 border-top:2px solid #d1b477;background:linear-gradient(180deg,#283329f5,#19261fee 65%,#0e1915f6);box-shadow:inset 0 2px #b8a37144,0 -4px 11px #101a1366;
}
.vc-battle.vc-r23-instrument .vc-map{box-shadow:inset 0 0 0 2px #24291b,inset 0 0 0 3px #cbb37a,0 2px 9px #0008!important;}
.vc-battle.vc-r23-instrument .vc-map canvas{margin:1px 0 2px;}
.vc-battle.vc-r23-instrument .vc-message{color:#fff1cd;letter-spacing:.04em;text-shadow:0 1px 3px #000}
@media(orientation:portrait){.vc-battle.vc-r23-instrument .vc-top::before{left:-5px;right:-5px;top:-5px}}
'''
def transform_html(s):
    return once(s,'<link rel="stylesheet" href="runtime/compatibility-selection-plate-r24.css">','<link rel="stylesheet" href="runtime/compatibility-selection-plate-r24.css">\n<link rel="stylesheet" href="runtime/compatibility-war-table-r25.css">')
def overlay(p):
    return {'runtime/compatibility-war-table-r25.css':CSS.encode()}
