 function buttons(force=false){
  deck.hidden=commands.length===0;
  if(!commands.length){if(deckToggle.parentNode!==host)host.append(deckToggle);host.classList.remove("vc-field-grouped");deck.classList.remove("vc-field-grouped","vc-structured-deck");page=0;cmds.replaceChildren();pages.hidden=true;key="";return;}
  const cs=getComputedStyle(deck),gap=parseFloat(cs.columnGap)||0,pad=(parseFloat(cs.paddingLeft)||0)+(parseFloat(cs.paddingRight)||0),width=Math.max(44,deck.clientWidth-pad);
  const cg=parseFloat(getComputedStyle(cmds).columnGap)||4,card=verifiedPortraits?Math.max(76,parseFloat(getComputedStyle(host).getPropertyValue("--vc-actual-card-min"))||86):48,step=card+cg;
  const wide=Math.max(1,Math.min(6,Math.floor((width+cg)/step))),n=commands.length<=wide?wide:Math.max(1,Math.min(6,Math.floor((width-44-gap+cg)/step)));if(n!==cols){cols=n;force=true;}
  const categoryRows=commands.filter(c=>c.method==="set_deck_category"),actionRows=commands.filter(c=>c.method==="command"||c.method==="grand_slot"),nativePages=commands.filter(c=>c.method==="presentation_control"&&["deck_next","deck_prev"].includes(c.action));
  const field=exactNativeFieldDeck(commands,actualDeckToggle),grouped=!!field;
  const legacyStructured=categoryRows.length===3&&new Set(categoryRows.map(c=>c.action)).size===3&&categoryRows.every(c=>["build","train","economy"].includes(c.action))&&actionRows.length===2&&nativePages.length===1&&categoryRows.length+actionRows.length+nativePages.length===commands.length&&width>=240;
  const structured=grouped||legacyStructured;
  deck.classList.toggle("vc-structured-deck",structured);deck.classList.toggle("vc-field-grouped",grouped);host.classList.toggle("vc-field-grouped",grouped);cmds.style.setProperty("--deck-cols",structured?3:cols);
  const limit=structured?1:Math.max(1,Math.ceil(commands.length/cols));page=Math.max(0,Math.min(page,limit-1));
  const nk=JSON.stringify([snapshot?.session,page,cols,structured,grouped,grouped?[actualDeckToggle.token,actualDeckToggle.action,actualDeckToggle.label,snapshot.hud.deck_category??null]:null,commands.map(c=>[c.token,c.action,c.label,c.display_cost??null,observedCostStatus(c,snapshot.hud.bank,actualPrice)?.map(x=>x.short)??null]),available()]);if(nk===key&&!force)return;key=nk;
  pages.hidden=limit<=1;deck.hidden=commands.length===0;deck.classList.toggle("vc-with-pages",limit>1);
  if(deckToggle.parentNode!==host)host.append(deckToggle);
  const frag=document.createDocumentFragment(),navRail=grouped?make("div","vc-field-nav-rail"):null,actionRail=grouped?make("div","vc-field-action-rail"):null;
  const navButtons=grouped?make("div","vc-field-nav-buttons"):null,actionButtons=grouped?make("div","vc-field-action-buttons"):null;
  if(grouped){navRail.append(make("div","vc-field-rail-caption","分類 · 頁面"),navButtons);actionRail.append(make("div","vc-field-rail-caption","當前指令"),actionButtons);frag.append(navRail,actionRail);}
  const list=grouped?[...field.cats,...field.nav,...field.actions]:structured?[...categoryRows,...actionRows,...nativePages]:commands.slice(page*cols,(page+1)*cols);
  let closePlaced=false;
  for(const cmd of list){
   if(grouped&&!closePlaced&&cmd.method!=="set_deck_category"){navButtons.append(deckToggle);closePlaced=true;}
   const b=button(undefined,"vc-cmd"),s=make("span","vc-label",cmd.label),portrait=verifiedPortraits?.element(cmd,snapshot.hud);b.append(portrait??svg(cmdIcon(cmd)),s);const price=observedCostStatus(cmd,snapshot.hud.bank,actualPrice);if(price&&verifiedPortraits){const row=make("span","vc-command-price");for(let i=0;i<3;i++)if(price[i].amount){const chip=make("span","vc-cost-chip");chip.classList.toggle("vc-observed-short",price[i].short);chip.append(svg(["food","wood","iron"][i]),document.createTextNode(String(price[i].amount)));row.append(chip);}b.append(row);}b.title=cmd.label;b.setAttribute("aria-label",cmd.label);b.dataset.actualAction=cmd.action;b.dataset.actualToken=cmd.token;b.disabled=!available();if(structured){b.classList.add(cmd.method==="set_deck_category"?"vc-native-category":cmd.method==="presentation_control"?"vc-native-page":"vc-native-action-card");}const sid=snapshot.session;
   bindNativeButton(b,()=>run(()=>{if(!available()||!exactCurrentCommand(client.snapshot,sid,cmd))throw Error("指令已失效，請重新選取");const rid=client.command(cmd.token);onGesture({type:"command",request_id:rid,token:cmd.token,action:cmd.action});}));
   if(grouped){if(cmd.method==="set_deck_category"&&typeof snapshot.hud.deck_category==="string"){const current=snapshot.hud.deck_category===cmd.action;b.classList.toggle("vc-field-category-current",current);b.setAttribute("aria-pressed",String(current));}(cmd.method==="set_deck_category"||cmd.method==="presentation_control"?navButtons:actionButtons).append(b);}else frag.append(b);
  }
  if(grouped&&!closePlaced)navButtons.append(deckToggle);
  if(grouped&&!field.actions.length)actionButtons.append(make("div","vc-field-empty-actions","本頁沒有情境指令"));
  cmds.replaceChildren(frag);prev.disabled=page===0;next.disabled=page+1>=limit;pageText.textContent=structured?"":(page+1)+"/"+limit;captext.textContent=commands.length?"實際情境指令":"未有可用指令";
 }
