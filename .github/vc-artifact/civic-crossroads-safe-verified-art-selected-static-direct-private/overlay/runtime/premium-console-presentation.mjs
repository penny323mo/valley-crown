/** Read-only display derivation. No requests, commands, model, save or hidden rows. */
export const ACTOR_LABEL=Object.freeze({worker:'村民',spear:'長矛兵',bow:'弓箭手',horse:'騎兵',armor:'重甲兵',ram:'攻城槌',guardian:'護盾兵'});
export const SITE_LABEL=Object.freeze({house:'民居',housing:'民居',barracks:'兵營',stable:'馬廄',market:'市場',warehouse:'貨倉',range:'射箭場',town_center:'主城'});
const MODE=Object.freeze({idle:'待命',gather:'採集',move:'移動',attack:'攻擊',build:'建造',repair:'修復',return:'回程'});
export function selectedCurrent(s){
 if(!s?.active||!s.hud||!Array.isArray(s.hud.selected))return {title:'未有選取',rows:[],detail:'點按選取・拖曳框選\n雙指移動及縮放',portraitKey:null};
 const actors=(s.actors??[]).filter(a=>a.seat===s.seat&&a.selected===true&&s.hud.selected.includes(a.id));
 const facility=(s.sites??[]).find(a=>a.owner===s.seat&&a.selected===true&&a.id===s.hud.facility);
 const roleKey=(a)=>a.team===0&&['worker','spear','bow'].includes(a.kind)?`${a.kind}-team0`:null;
 if(actors.length===1){const a=actors[0];return {title:ACTOR_LABEL[a.kind]??a.kind,rows:[a],portraitKey:roleKey(a),detail:[Number.isFinite(a.hp)?`生命 ${a.hp}`:'',MODE[a.mode]??a.mode??'',a.has_cargo&&Number.isSafeInteger(a.cargo_amount)?`載貨 ${a.cargo_amount}`:''].filter(Boolean).join(' · ')};}
 if(actors.length>1){const g=new Map();for(const a of actors)g.set(a.kind,(g.get(a.kind)??0)+1);return {title:`${actors.length} 個單位`,rows:actors,portraitKey:null,detail:[...g].map(([k,n])=>`${ACTOR_LABEL[k]??k} ×${n}`).join(' · ')};}
 if(facility){const portraitKey=facility.done===true&&facility.team===0?({house:'tevy-housing',housing:'tevy-housing',market:'tevy-market',barracks:'complete-barracks'}[facility.kind]??null):null;return{title:SITE_LABEL[facility.kind]??facility.kind,rows:[facility],portraitKey,detail:facility.done===true?'已完成':'建造中'};}
 return {title:'未有選取',rows:[],detail:'點按選取・拖曳框選\n雙指移動及縮放',portraitKey:null};
}
export function exactCurrentCommand(s,session,row){return !!s?.active&&s.input_allowed===true&&s.session===session&&s.hud?.commands?.filter(x=>x.token===row.token&&x.method===row.method&&x.action===row.action&&x.label===row.label).length===1;}
export function observedCostStatus(c,bank,actualPrice){const p=actualPrice(c);if(!p||!Array.isArray(bank)||bank.length!==3||!bank.every(x=>Number.isFinite(x)&&x>=0))return null;return p.map((n,i)=>({amount:n,short:bank[i]<n}));}
