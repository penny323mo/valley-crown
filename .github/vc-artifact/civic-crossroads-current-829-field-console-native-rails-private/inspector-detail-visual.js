function writeInspectorDetail(detail,view){
 const raw=String(view.detail??"");const row=view.rows.length===1?view.rows[0]:null;
 const parts=raw.split(" · ");
 const facts=!!(row&&Number.isFinite(row.hp)&&typeof row.mode==="string"&&parts.length<=3&&parts[0]===`生命 ${row.hp}`&&/^[^\n]+$/.test(raw));
 if(detail.classList.contains("vc-inspector-facts")===facts&&detail.textContent===raw)return;
 detail.classList.toggle("vc-inspector-facts",facts);
 if(!facts){detail.textContent=raw;return;}
 const frag=document.createDocumentFragment();
 parts.forEach((part,i)=>{
  if(i)frag.append(make("span","vc-inspect-separator"," · "));
  const cl=i===0?"vc-fact-hp":part.startsWith("載貨 ")?"vc-fact-cargo":"vc-fact-mode";
  frag.append(make("span","vc-inspect-fact "+cl,part));
 });
 detail.replaceChildren(frag);
 if(detail.textContent!==raw)throw Error("Inspector detail text changed");
}
