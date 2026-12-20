// Save as rebuild/web_qa/team-terminal-local.cjs. No observer or engine hooks.
'use strict';
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {rmSync}=require('node:fs');
const {join}=require('node:path');
const budget=720000;
const resultText={石衛勝出:'stoneward',灰原勝出:'ash'};
const delay=ms=>new Promise(r=>setTimeout(r,ms));
function ocr(file){
  const preprocess=`from PIL import Image,ImageOps
import sys
im=Image.open(sys.argv[1]).convert("RGB").crop((12,39,600,61))
mask=ImageOps.grayscale(im).point(lambda v: 0 if v>=106 else 255)
ImageOps.expand(mask.resize((mask.width*4,mask.height*4),Image.Resampling.NEAREST),border=24,fill=255).save(sys.stdout.buffer,format="PNG")
`;
  const img=execFileSync('python3',['-c',preprocess,file],{timeout:10000});
  const raw=execFileSync('tesseract',['stdin','stdout','-l','chi_tra+eng','--psm','7'],{input:img,encoding:'utf8',timeout:15000,stdio:['pipe','pipe','pipe']});
  const line=raw.normalize('NFKC').replace(/\s+/gu,'');
  const winners=Object.keys(resultText).filter(t=>line.includes(t));
  assert(winners.length<=1,'ambiguous rendered outcome: '+line);
  return {line,winner:winners[0]||null,positiveRunningHeader:/^[46].{0,28}\d[:：]\d/u.test(line) && !line.includes('勝出')};
}
async function teamTerminal(page,{out,four}){
  const langs=execFileSync('tesseract',['--list-langs'],{encoding:'utf8'});
  assert(/^chi_tra$/m.test(langs),'install tesseract-ocr-chi-tra to verify real Traditional Chinese canvas result text');
  assert.equal(await page.evaluate(()=>typeof window.__teamWebQA),'undefined');
  await page.bringToFront();
  const sample=async(name)=>{
    const file=join(out,'clean-terminal-'+name+'.png');
    await page.screenshot({path:file,timeout:12000});
    return {file,...ocr(file)};
  };
  const start=await sample('opening');
  assert(!start.winner && start.positiveRunningHeader && start.line.startsWith('4'),'OCR failed to verify starting four-seat header: '+start.line);
  const deadline=Date.now()+budget;
  let candidate=null,last;
  while(Date.now()<deadline){
    await delay(7500);
    last=await sample('latest');
    if(last.winner){
      if(candidate?.winner===last.winner){
        const end=await sample('winner');
        assert.equal(end.winner,last.winner,'winner disappeared without user input');
        const verify=await sample('winner-repeat');
        assert.equal(verify.winner,end.winner,'repeated screenshot must show same winner');
        await page.touchscreen.tap(Math.round(four[0]),Math.round(four[1]));
        let reset,lastReset;
        for(let i=0;i<15;i++){
          await delay(900);
          lastReset=await sample('rematch');
          if(!lastReset.winner && lastReset.positiveRunningHeader && lastReset.line.startsWith('4') &&
             lastReset.line!==end.line && /(?:旗|旂)0[:：]0/u.test(lastReset.line)){reset=lastReset;break;}
        }
        assert(reset,'same-size touch did not visibly restore 4-seat starting flag counts: '+lastReset?.line);
        assert.equal(await page.evaluate(()=>typeof window.__teamWebQA),'undefined');
        rmSync(last.file,{force:true});
        return {verdict:'full natural match and same-size restart',winner:resultText[end.winner],renderedWinner:end.winner,rawHeader:end.line,rematchHeader:reset.line,wallMs:Date.now()-(deadline-budget),tap:four};
      }
      candidate=last;
    }else candidate=null;
  }
  throw Error('No independently readable stable result before 720s watchdog; incomplete, not a draw. Last OCR: '+last?.line);
}
module.exports={teamTerminal,ocr};

