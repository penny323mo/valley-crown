// Verify the real visible result and restart on the exact clean export.
'use strict';
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {join}=require('node:path');
const budget=720000;
function panelPixels(png) {
  const py=`from PIL import Image
import sys
im=Image.open(sys.argv[1]).convert("RGB")
pts=[im.getpixel((x,y)) for x in range(267,283) for y in range(131,163)]
print(sum(max(abs(a-b) for a,b in zip(p,(24,39,43)))<=4 for p in pts))`;
  return Number(execFileSync('python3',['-c',py,png],{encoding:'utf8',timeout:10000}).trim());
}
async function teamTerminal(page,{out}){
  const status=page.locator('#valley-team-status[role="status"]');
  const initial='4 人對局已開始';
  await page.bringToFront();
  try {
    await page.waitForFunction(()=>document.querySelector('#valley-team-status')?.dataset.phase==='running',null,{timeout:15000});
  } catch(error) {
    await page.screenshot({path:join(out,'clean-terminal-status-missing.png'),timeout:12000}).catch(()=>{});
    throw error;
  }
  assert.equal(await status.getAttribute('data-phase'),'running');
  assert.equal(await status.textContent(),initial);
  assert.equal(await page.evaluate(()=>typeof window.__teamWebQA),'undefined');
  const url=page.url();
  let mainNavigations=0;
  page.on('framenavigated',f=>{if(f===page.mainFrame())mainNavigations++;});
  const capture=async(name)=>{
    const file=join(out,'clean-terminal-'+name+'.png');
    await page.screenshot({path:file,timeout:12000});
    return panelPixels(file);
  };
  const start=await capture('opening');
  assert(start<100,'opening unexpectedly already contains the result card');
  const begin=Date.now();
  for(;;){
    if(await status.getAttribute('data-phase')==='finished')break;
    if(Date.now()-begin>=budget)throw Error('No natural match result in 720 seconds; incomplete, not a draw');
    await page.waitForTimeout(8000);
  }
  const result=await status.textContent();
  const m=/^(石衛|灰原)勝出。(守住過半旗點 120 秒|攻陷敵方所有主城)$/u.exec(result);
  assert(m,'unknown public result '+result);
  const winner=await capture('winner');
  await page.waitForTimeout(1300);
  const winnerRepeat=await capture('winner-repeat');
  assert(winner>420&&winnerRepeat>420,'public result arrived without a visible canvas card');
  assert.equal(await status.textContent(),result);
  // In 844x390 the primary action lies at the center x and under the card
  // heading. Real browser touch, no method calls into the game.
  const tap=[422,245];
  await page.touchscreen.tap(...tap);
  await page.waitForFunction(expected=>{
    const n=document.querySelector('#valley-team-status');
    return n?.dataset.phase==='running'&&n.textContent===expected;
  },initial,{timeout:18000});
  const rematch=await capture('rematch');
  assert(rematch<100,'result card remained after the fresh match');
  assert.equal(page.url(),url);
  assert.equal(mainNavigations,0);
  assert.equal(await page.evaluate(()=>typeof window.__teamWebQA),'undefined');
  return {verdict:'full natural match and same-size restart',source:'public status and canvas card',
    winner:m[1]==='石衛'?'stoneward':'ash',renderedWinner:result,rematchHeader:initial,
    panelPixels:[start,winner,winnerRepeat,rematch],wallMs:Date.now()-begin,tap};
}
module.exports={teamTerminal};
