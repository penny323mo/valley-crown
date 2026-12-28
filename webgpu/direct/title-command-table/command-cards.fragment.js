 // Display only a team roster schematic and exact known topology dimensions.
 // Board visuals are not terrain screenshots or claims of all modes being open.
 const commandBoard=Object.freeze({2:{size:197,hex:false},4:{size:257,hex:false},6:{size:337,hex:true}});
 function rosterDiagram(n){
  const meta=commandBoard[n];if(!meta)throw Error("Unknown actual roster size");
  const board=el("div","vct-roster-diagram");board.dataset.grid=meta.hex?"hex":"square";
  board.setAttribute("role","img");board.setAttribute("aria-label",Math.floor(n/2)+" 對 "+Math.floor(n/2)+" 隊伍編制示意，非戰場地圖");
  for(const side of["home","opponent"]){
   if(side==="opponent")board.append(el("span","vct-roster-versus","VS"));
   const group=el("div","vct-roster-side");group.dataset.team=side;
   for(let j=0;j<n/2;j++){const badge=el("span","vct-roster-mark");badge.setAttribute("aria-hidden","true");group.append(badge);}
   board.append(group);
  }
  return board;
 }
 function accessBadge(row){
  const available=!!row?.enabled&&routeQualified(row);return {available,node:el("span","vct-route-badge",available?"可開始":"尚未開放")};
 }
