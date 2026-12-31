// Films a real page as it scrolls, frame by frame, with its own animations stepped at 25 frames a second.
const {chromium}=require('playwright'),fs=require('fs');
const [,,name,url,stopsJ,mob]=process.argv;const stops=JSON.parse(stopsJ);
(async()=>{const b=await chromium.launch();const c=await b.newContext(mob?{viewport:{width:393,height:852},deviceScaleFactor:2,isMobile:true,hasTouch:true}:{viewport:{width:1440,height:900},deviceScaleFactor:1});const p=await c.newPage();
// what the page loads from cdnjs, served from the same packages on npm (where cdnjs is out of reach)
const CDN={'font-awesome/6.5.0':'5x','font-awesome/4.7.0':'fa4','OwlCarousel2/2.3.4':'owl/dist','popper.js/1.14.7':'pop/dist'};CDN['font-awesome/6.5.0']='6.5.1';
await p.route('https://cdnjs.cloudflare.com/**',r=>{for(const[k,d]of Object.entries(CDN)){const i=r.request().url().indexOf(k);if(i>0){const f=__dirname+'/fa/'+d+r.request().url().slice(i+k.length).split('?')[0];if(fs.existsSync(f))return r.fulfill({path:f,headers:{'access-control-allow-origin':'*'}})}}console.log('no',r.request().url());return r.abort()});
if(process.env.HIDE)await p.addInitScript(h=>addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent=h+'{display:none!important}';document.head.append(s)}),process.env.HIDE);
await p.goto(url,{waitUntil:'load',timeout:60000});await p.waitForTimeout(2500);for(const t of['Reject'])await p.getByText(t,{exact:true}).first().click({timeout:1500}).catch(()=>{});
const H=await p.evaluate(()=>document.documentElement.scrollHeight);for(let y=0;y<H;y+=500){await p.evaluate(y=>scrollTo({top:y,behavior:'instant'}),y);await p.waitForTimeout(150)}
await p.evaluate(()=>scrollTo({top:0,behavior:'instant'}));await p.waitForTimeout(1500);
const D=`/tmp/web/f-${name}`;fs.rmSync(D,{recursive:true,force:true});fs.mkdirSync(D);
const io=t=>t<.5?8*t*t*t*t:1-Math.pow(-2*t+2,4)/2;let f=0;let y=0;
const shot=async(yy)=>{await p.evaluate(yy=>{scrollTo({top:yy,behavior:'instant'});const M=window.__m||(window.__m=new Map());for(const a of document.getAnimations()){try{if(!M.has(a)){a.pause();M.set(a,a.currentTime||0)}const t=M.get(a)+40;M.set(a,t);const e=a.effect&&a.effect.getComputedTiming().endTime;if(e!==Infinity&&t>=e){a.finish()}else a.currentTime=t}catch(e){}}},yy);await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));await p.screenshot({path:`${D}/${String(f++).padStart(3,'0')}.jpg`,type:'jpeg',quality:93})};
for(const [to,move,hold] of stops){const y0=y;for(let i=1;i<=move;i++)await shot(y0+(to-y0)*io(i/move));y=to;for(let i=0;i<hold;i++)await shot(y)}
console.log(name,f);await b.close()})()
