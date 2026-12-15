const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--autoplay-policy=no-user-gesture-required']});
const ctx=await b.newContext({viewport:{width:1280,height:720},deviceScaleFactor:1,recordVideo:{dir:process.argv[3],size:{width:1280,height:720}}});
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://'+process.argv[2]);
await p.waitForFunction(()=>document.getElementById('song').ended,null,{timeout:120000,polling:500});
await p.waitForTimeout(2500);
console.log('ended at',await p.evaluate(()=>document.getElementById('song').currentTime),'errs',JSON.stringify(errs));
await ctx.close();await b.close()})();
