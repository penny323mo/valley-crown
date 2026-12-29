#!/usr/bin/env python3
"""Additive R34 native role livery. Keep exact authoritative source/rig/atlas/pose."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f"R34 unit anchor absent/ambiguous: {a[:110]}")
    return s.replace(a,b,1)

def transform_wardrobe(s):
    s=once(s,'''// These are linear tint factors over R20's existing cloth PBR atlas, not
// untextured paint. Muted sage/slate and walnut tones are period-appropriate;
// original faction-bound hems and same-team headgear remain visible.
const palette=Object.freeze([
 // neutral pale work shirt, darker oat/linen trousers and mud-spattered hem
 {shirt:[.92,.94,.97],pants:[.75,.83,.87],gaiters:[.90,.87,.83]},
 // green/brown dyed working tunic, pale chest bib, cool breeches
 {shirt:[.54,.73,.55],pants:[.82,.87,.95],gaiters:[.88,.88,.82]},
 // rust/walnut dyed tunic, pale linen bib, deep earth trousers
 {shirt:[.80,.53,.35],pants:[.91,.69,.49],gaiters:[.90,.77,.63]}
]);
const teamPalette=team=>team===0?[.32,.59,.67]:[.77,.38,.25];''','''// Native source tunic is pale flax under these linear multiplicative dyes.
// Broad indigo, woad, teal, madder and walnut fields remain distinct from
// the natural flax sleeves, supporting faction recognition at RTS distance.
// All patch regions live inside the exact native clothing UV islands.
const teams=Object.freeze([
 [
  {shirt:[.24,.48,.66],pants:[.75,.83,.87],gaiters:[.90,.87,.83]},
  {shirt:[.24,.55,.55],pants:[.82,.87,.95],gaiters:[.88,.88,.82]},
  {shirt:[.31,.43,.57],pants:[.91,.80,.66],gaiters:[.90,.83,.73]}
 ],[
  {shirt:[.69,.25,.18],pants:[.82,.75,.63],gaiters:[.90,.84,.77]},
  {shirt:[.52,.22,.20],pants:[.83,.77,.70],gaiters:[.85,.81,.74]},
  {shirt:[.74,.38,.19],pants:[.91,.69,.49],gaiters:[.90,.77,.63]}
 ]
]);
const teamPalette=team=>team===0?[.32,.59,.67]:[.77,.38,.25];''')
    s=once(s,'params=palette[variant],teamTint=teamPalette(team);','params=teams[team][variant],teamTint=teamPalette(team);')
    s=once(s,'''   // Mid-torso working garment with subtly different dyed sleeves/panels
   // surrounding a flax bib. Broad low-frequency color visible from RTS view.
   // Native R20 faction hems/collars still override the non-faction pigment.
   const bib=(1-smooth(.105,.205,w))*smooth(.83,.99,y)*(1-smooth(1.16,1.27,y));
   const side=smooth(.13,.26,w)*smooth(.85,1.06,y);
   const cuff=smooth(.35,.46,w)*smooth(.90,1.00,y);
   const collar=(1-smooth(.12,.22,w))*smooth(1.31,1.425,y);
   const hem=(1-smooth(.66,.79,y))*(1-smooth(.29,.36,w));
   const faction=Math.max(cuff,collar,hem);
   for(let k=0;k<3;k++){
    const natural=lerp(params.shirt[k],.98,bib*.8);
    const tailored=orig[k]*natural*(1-side*.07)*fold*dirt;
    rgb[k]=lerp(tailored,lerp(orig[k],teamTint[k],.12),faction);
   }''','''   // Near-overhead silhouette: a substantial dyed over-tunic from sternum
   // and shoulders to waist, pale linen sleeves, woven edge and simple
   // dark flax waist tie. Source garment chart [0.616,1.478] in bind space;
   // blend only inside that exact native shirt chart. Deeper side folds and
   // variable dye preserve textile relief rather than flat fluorescent paint.
   const sleeve=smooth(.215,.325,w);
   const neck=(1-smooth(.08,.15,w))*smooth(1.325,1.44,y);
   const wovenHem=1-smooth(.655,.725,y);
   const waist=smooth(.805,.829,y)*(1-smooth(.850,.880,y))*(1-smooth(.18,.26,w));
   const seam=(1-smooth(.012,.027,Math.abs(w-.171)))*smooth(.83,.89,y)*(1-smooth(1.27,1.33,y));
   const turnback=smooth(.365,.405,w)*(1-smooth(.445,.465,w))*smooth(.96,1.08,y);
   const fabric=sleeve*.93,flax=[.96,.91,.79],edge=[.72,.59,.39],tie=[.43,.34,.25];
   for(let k=0;k<3;k++){
    const dyed=lerp(params.shirt[k],flax[k],Math.max(fabric,neck*.93));
    let tailored=orig[k]*dyed*fold*dirt;
    tailored=lerp(tailored,orig[k]*edge[k]*dirt,Math.max(wovenHem*.73,seam*.69));
    tailored=lerp(tailored,orig[k]*tie[k]*dirt,waist*.79);
    rgb[k]=lerp(tailored,lerp(orig[k],teamTint[k],.43)*fold,turnback*.93);
   }''')
    s=once(s,'status:"ACTUAL_R26_NATIVE_WORKER_DYED_WARDROBE"','status:"ACTUAL_R34_NATIVE_FACTION_WORKER_LIVERY"')
    s=once(s,'''  garment_style:["natural flax and slate breeches","sage work tunic with flax bib and cool wool breeches","walnut working tunic with flax bib and worn earth breeches"][variant],''','''  garment_style:(team===0?["indigo wool over-tunic","teal woad working tunic","slate dyed field tunic"]:["madder-red wool over-tunic","umber-red working tunic","ochre-russet field tunic"])[variant]+" with natural flax sleeves and bound waist",''')
    s=once(s,'  native_faction_bound_collars_and_cuffs:true,shared_variant_geometry:true,','  actualR34BroadFactionDyedTorso:true,actualR34NaturalSleevesAndWaistTie:true,native_faction_bound_collars_and_cuffs:true,shared_variant_geometry:true,')
    return s

def transform_scene(s):
    s=once(s,'./compatibility-native-workwardrobe-r26.mjs','./compatibility-native-workwardrobe-r34.mjs')
    # Existing native curved shield UV, material and resource ownership. No new geometry/mip/texture.
    s=once(s,'palette=team===0?[35,95,110]:[140,58,43]','palette=team===0?[45,103,130]:[162,60,40]')
    s=once(s,'''  color=color.map((k,c)=>mix(k,oak[c],scuff));
  let rough=.81+seam*.09,metal=0,h=.50+grain*.012+grain2*.009-seam*.055;''','''  color=color.map((k,c)=>mix(k,oak[c],scuff));
  // Quartered field in deep dye and a broad painted ivory pale. The
  // source solar boss and ray crest are laid over this charge below.
  // Existing UVs/curvature, rim, mounting, wood grain, wear and normal
  // maps remain single owned textures. Wide fields survive small RTS scale.
  const quarter=smooth(-.015,.015,px)*smooth(-.015,.015,py)+(1-smooth(-.015,.015,px))*(1-smooth(-.015,.015,py));
  color=color.map(k=>mix(k,k*.70,quarter*.74));
  const pale=(1-smooth(.077,.096,Math.abs(px)))*smooth(.018,.053,lip);
  const linenCharge=[208,192,152],chargeWear=(.83+.17*grainFine+.08*stain)*(1-scuff*.34);
  color=color.map((k,c)=>mix(k,linenCharge[c]*chargeWear,pale*.91));
  let rough=.81+seam*.09,metal=0,h=.50+grain*.012+grain2*.009-seam*.055;''')
    s=once(s,'source_sun_emblem_preserved:true,actualR16ShieldLargeCrest:true','source_sun_emblem_preserved:true,actualR34QuarteredEnamelFieldIvoryPale:true,actualR16ShieldLargeCrest:true')
    s=once(s,'maps:"256x256 faction enamel, oak plank grain, metal fillets, hammered rivets, PBR normal and packed roughness/metalness"','maps:"256x256 quartered faction enamel and broad ivory pale, solar crest, oak grain, hammered rivets, PBR normal and packed roughness/metalness"')
    return s

def overlay(src):
    p=Path(src)/'runtime'/'compatibility-native-workwardrobe-r26.mjs'
    return {'runtime/compatibility-native-workwardrobe-r34.mjs':transform_wardrobe(p.read_text()).encode()}
