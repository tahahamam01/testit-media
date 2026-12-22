const {chromium}=require('playwright');(async()=>{const [w,n,F]=process.argv.slice(2).map(Number);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+process.cwd()+'/anim.html');await p.evaluate(async()=>{await Promise.all([...document.fonts].map(f=>f.load()))});
for(let i=w;i<F;i+=n){await p.evaluate(t=>draw(t),i/30);await p.screenshot({path:`fr/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:93})}await b.close()})()
