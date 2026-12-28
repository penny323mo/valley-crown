"""R4 actual portrait command cards. CSS-only; retains the exact native DOM,
labels, cost chips, all action routes and pointer authority. No new state.
Applied only to the separate R4 page; sources and old routes remain unchanged.
"""

CSS = r'''
/* R4 war-room command desk. Every coloured tab is an existing real native
   category; every portrait is the verified model portrait supplied by the
   existing renderer. Original SVG line icons remain visible for every other
   command (including pending/cancel); no picture stands in for an action. */
.vc-battle.vc-command-r2.vc-premium-current {
 --r4-night:#0e1b20;--r4-slate:#23343a;--r4-brass:#d8b979;
 --r4-pale:#f5ecca;--r4-muted:#b9cacc;--r4-ready:#b8d4ad;
 --r4-building:#bd934f;--r4-military:#c68b7d;--r4-economic:#8fbf91;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck {
 padding:6px;gap:4px;border:1px solid #a68b58!important;
 background:linear-gradient(180deg,#2a3838 0,#19272c 9px,#102023 85%)!important;
 box-shadow:0 5px 8px #041014b0,inset 0 0 0 2px #081719,
  inset 0 0 0 3px #d8b97950!important;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-cmd {
 --r4-accent:#b5b9af;--r4-glyph:#f4e3b6;--r4-well:#37464a;
 position:relative;isolation:isolate;min-width:44px;min-height:44px;
 white-space:normal;color:var(--r4-pale);
 border:1px solid #7c8e8b!important;border-top-color:var(--r4-accent)!important;
 border-radius:4px!important;
 background:linear-gradient(170deg,#33464a,#1c2b2d 55%,#152229)!important;
 box-shadow:inset 0 1px #f3e3b522,inset 0 -2px #07151d,
  0 2px 3px #050d0f99!important;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-native-action-card {
 /* Art has a warm parchment edge and dark label strip. Original native
    label stays fully readable; source icon and costs are never replaced. */
 background:radial-gradient(ellipse at 50% 15%,#77908a66,transparent 50%),
 linear-gradient(160deg,var(--r4-well),#2a3d41 70%,#111e24)!important;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-native-action-card::before {
 content:"";position:absolute;inset:2px;border:1px solid #ead7a22e;
 pointer-events:none;z-index:-1;border-radius:2px;
 background:linear-gradient(45deg,transparent 49.8%,#f2d89d08 50%,transparent 50.3%);
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-native-action-card:has(>.vc-real-command-portrait) {
 background:radial-gradient(ellipse at 50% 22%,#b1a07b 0%,#65766b 40%,#273b3b 67%,#192b31 100%)!important;
}
/* Portrait wells are a frame around the real source image, not an unrelated
   fabricated portrait. Existing selection bust crop is preserved separately. */
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-cmd>.vc-real-command-portrait {
 pointer-events:none;filter:drop-shadow(0 2px 2px #03090d) drop-shadow(0 0 5px #f9db952b);
 object-fit:contain;align-self:center;justify-self:center;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-cmd>svg {
 background:radial-gradient(ellipse at 50% 35%,#788c82,#334848 65%,#17262b);
 border:1px solid #d6ba7d6f;border-radius:4px;
 padding:4px;stroke:var(--r4-glyph);stroke-width:1.7;
 box-shadow:inset 0 0 0 2px #0b1b2050,0 1px 3px #051012c8;
 pointer-events:none;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-native-action-card>.vc-label {
 color:#fff7e0;font-weight:750;text-shadow:0 1px 2px #000;
 font-size:11px;line-height:1.16;white-space:pre-line;max-width:100%;
 overflow-wrap:anywhere;
}
/* The native price numbers remain unchanged. Show three resources as
   separated stamped chips and keep shortage distinct (border + colour). */
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-command-price {
 width:100%;min-width:0;max-width:100%;display:flex;gap:2px;
 background:none;border:0;justify-content:center;align-items:center;
 flex-wrap:wrap;margin:0;padding:0;font-variant-numeric:tabular-nums;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-cost-chip {
 font:750 10px/1.2 system-ui,-apple-system,sans-serif;gap:2px;
 padding:2px 3px;border-radius:3px;min-width:22px;
 background:#0e2227;color:#fff0ca;border:1px solid #a6bea155;
 box-shadow:inset 0 1px #d0d7b416;white-space:nowrap;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-cost-chip svg {
 width:12px!important;height:12px!important;stroke-width:1.7;flex:none;
 padding:0;border:0;background:none;box-shadow:none;filter:none;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-resource-ready {
 border-color:#b9bc8b!important;border-top:2px solid var(--r4-ready)!important;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-resource-short {
 border-color:#cb806f!important;border-top:2px solid #e09783!important;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-cost-chip.vc-observed-short {
 background:#713628!important;border:1px solid #ffd0b9!important;
 color:#fff1df!important;box-shadow:inset 0 0 0 1px #663627!important;
}
/* Rosette for the selected tab; distinct native categories make the nav
   visually discoverable without inventing an extra press or state. */
.vc-battle.vc-command-r2.vc-premium-current .vc-native-category[data-actual-action="build"] {
 --r4-accent:var(--r4-building);--r4-well:#745832;--r4-glyph:#ffd997;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-native-category[data-actual-action="train"] {
 --r4-accent:var(--r4-military);--r4-well:#5b3d3a;--r4-glyph:#ffd5c5;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-native-category[data-actual-action="economy"] {
 --r4-accent:var(--r4-economic);--r4-well:#3b694d;--r4-glyph:#d6f2c4;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-native-category {
 border-color:var(--r4-accent)!important;
 background:linear-gradient(160deg,var(--r4-well),#17272a 83%)!important;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-native-category.vc-field-category-current {
 background:linear-gradient(150deg,var(--r4-well),#263835 80%)!important;
 border-color:#ffe6a0!important;
 box-shadow:inset 0 0 0 2px #f5d18ca0,inset 0 0 0 4px #121f23,0 2px 4px #000a!important;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-native-category.vc-field-category-current::after {
 content:"";position:absolute;bottom:2px;left:calc(50% - 7px);width:14px;height:3px;
 background:#ffe6a0;border-radius:1px;box-shadow:0 0 6px #d8b979a0;pointer-events:none;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-field-category-current>.vc-label {color:#fff3d3}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-native-page,
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-native-deck-toggle {
 background:linear-gradient(150deg,#394a4d,#17262b)!important;border-color:#82928d!important;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-field-nav-buttons .vc-cmd>svg {
 width:21px;height:21px;padding:2px;background:none;border:0;box-shadow:none;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-field-nav-buttons .vc-cmd>.vc-label {
 font-size:11px;font-weight:750;white-space:pre-line;line-height:1.1;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-field-rail-caption {
 display:flex;align-items:center;gap:6px;color:#e7d2a3;
 text-transform:none;font:750 10px/1.1 system-ui,-apple-system,sans-serif;
 letter-spacing:.035em;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-field-rail-caption::after {
 content:"";height:1px;background:linear-gradient(90deg,#ba9a627a,transparent);flex:1;pointer-events:none;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-field-nav-rail {
 padding-bottom:3px;border-bottom:1px solid #b5a17055;
}
/* Exact current selection portrait frame. No apparent HP bar invented from
   missing max HP: rely exclusively on the current native HP/cargo/mode facts. */
.vc-battle.vc-command-r2.vc-premium-current .vc-inspector:not(.vc-empty-inspector) {
 border:1px solid #b89a59!important;border-left:3px solid #a3c7ae!important;
 background:linear-gradient(145deg,#3e4f49,#172a2b 50%,#142227)!important;
 box-shadow:inset 0 0 0 2px #071b20,inset 0 0 0 3px #d9b87c42,0 3px 7px #0009!important;
 align-items:center;gap:5px;padding:6px;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-inspector:not(.vc-empty-inspector) .vc-selection-portrait {
 border:2px solid #c0a16b;border-radius:3px;
 background:radial-gradient(ellipse at 50% 35%,#a89e79,#596f65 54%,#263a3d);
 box-shadow:inset 0 0 0 2px #172628,0 3px 5px #07191ba0;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-inspector .vc-inspect-text {gap:4px;min-width:0;overflow:hidden}
.vc-battle.vc-command-r2.vc-premium-current .vc-inspector:not(.vc-empty-inspector) h2 {
 color:#d7bd86;font-size:10px;letter-spacing:.12em;border-bottom:1px solid #b7a1744d;padding-bottom:3px;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-inspector .vc-inspect-text strong {
 color:#fff1ce;font-size:16px;font-weight:800;line-height:1.1;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-inspector-facts .vc-inspect-fact {
 background:#1c3032;border:1px solid #59716c;font-size:10px;padding:2px 3px;
 min-height:16px;white-space:nowrap;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-inspector-facts .vc-fact-hp {
 background:#304736;color:#dff4d1;border-color:#81a07c;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-inspector-facts .vc-fact-cargo {
 background:#58432b;color:#fff0c5;border-color:#b1955c;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-inspector-facts .vc-fact-mode {
 background:#29444a;color:#d8edec;border-color:#64858a;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-squad-register .vc-squad-chip {
 background:#132e34;border-color:#9eb49c;min-height:22px;color:#f1f4dc;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-cmd:not(:disabled):active {
 background:linear-gradient(155deg,#956643,#443223 80%)!important;
 border-color:#ffdf98!important;box-shadow:inset 0 2px 5px #0009!important;
}
.vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-cmd:disabled {opacity:.55}
/* At ordinary landscape widths, full portrait thumbnails above compact
   label+cost rows. Small viewport keeps horizontal cards (2 rows if needed),
   never drops a command or clips it into an unscrollable fixed-height rail. */
@media (orientation:landscape) and (min-width:761px) and (min-height:341px) {
 .vc-battle.vc-command-r2.vc-premium-current.vc-field-grouped .vc-bottom {
  grid-template-columns:clamp(84px,12vw,120px) clamp(128px,17.5vw,178px) minmax(0,1fr);gap:6px;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-cmds {
  grid-template-columns:minmax(0,1fr);gap:3px;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons {
  grid-template-columns:repeat(auto-fit,minmax(82px,1fr));gap:4px;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd {
  min-height:81px;max-height:none;height:auto;min-width:44px;
  display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(38px,auto) auto auto;
  gap:1px;padding:3px 3px 4px;align-content:center;justify-items:center;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>
 :is(svg,.vc-real-command-portrait) {grid-column:1;grid-row:1;width:52px;height:43px;max-width:100%;object-fit:contain}
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>svg {width:40px;height:40px;max-width:100%}
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>.vc-label {
  grid-column:1;grid-row:2;width:100%;padding:2px 1px;line-height:1.16;
  border-top:1px solid #dbc79c38;background:#102024b0;border-radius:2px;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>.vc-command-price {grid-column:1;grid-row:3}
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd:not(:has(>.vc-command-price))>.vc-label {grid-row:2/4}
 .vc-battle.vc-command-r2.vc-premium-current .vc-inspector .vc-selection-portrait:has(.vc-actual-selection-bust) {
  flex-basis:62px;width:62px;height:62px;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-inspector:not(.vc-empty-inspector) {min-height:84px;max-height:110px}
}
@media (orientation:landscape) and (max-width:760px), (orientation:landscape) and (max-height:340px) {
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped {padding:4px}
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons {grid-template-columns:repeat(auto-fit,minmax(88px,1fr));gap:3px}
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd {
  min-width:44px;min-height:58px;height:auto;grid-template-columns:minmax(28px,33%) minmax(0,1fr);grid-template-rows:auto auto;
  display:grid;gap:2px 3px;padding:4px 3px;align-content:center;align-items:center;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>
 :is(svg,.vc-real-command-portrait) {grid-column:1;grid-row:1/3;width:34px;height:34px;max-width:100%}
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>.vc-label {
  grid-column:2;grid-row:1;font-size:10px;line-height:1.15;
 }
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd>.vc-command-price {grid-column:2;grid-row:2}
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck.vc-field-grouped .vc-field-action-buttons>.vc-cmd:not(:has(>.vc-command-price))>.vc-label {grid-row:1/3}
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-cost-chip {font-size:10px;padding:1px 2px;min-width:0;gap:1px}
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-cost-chip svg {width:10px!important;height:10px!important}
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-field-nav-buttons .vc-native-category {min-width:44px;min-height:44px}
 .vc-battle.vc-command-r2.vc-premium-current .vc-inspector .vc-inspect-text strong {font-size:13px}
 .vc-battle.vc-command-r2.vc-premium-current .vc-inspector-facts .vc-inspect-fact {font-size:9px;padding:1px 2px;min-height:14px}
}
'''


def transform_html(source):
    anchor='<link rel="stylesheet" href="runtime/royal-campaign-ui-r3.css">'
    if source.count(anchor) != 1:
        raise ValueError('R4 HUD expects exact R3 stylesheet anchor')
    return source.replace(anchor, anchor+'\n<link rel="stylesheet" href="runtime/royal-action-cards-r4.css">',1)


def overlay(package):
    return {'runtime/royal-action-cards-r4.css': CSS.encode('utf-8')}
