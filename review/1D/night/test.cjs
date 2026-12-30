const fs=require('fs'),path=require('path'),{spawn}=require('child_process'),{pathToFileURL}=require('url'),assert=require('assert');
process.chdir(__dirname);
const profile=path.resolve('review-profile-'+process.pid);
const c=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--no-first-run','--disable-background-networking','--disable-sync','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+profile],{stdio:'ignore',windowsHide:true});
let id=0,tasks={},sid,ws,fail=[];
function send(method,params={}){return new Promise((resolve,reject)=>{tasks[++id]=m=>m.error?reject(m.error):resolve(m.result);ws.send(JSON.stringify({id,method,params,sessionId:sid}))})}
async function js(expression){const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception.description);return r.result.value}
const wait=t=>new Promise(r=>setTimeout(r,t));
const timeout=setTimeout(()=>{c.kill();process.exit(2)},180000);
(async()=>{
const file=path.join(profile,'DevToolsActivePort');
for(let i=0;i<90&&!fs.existsSync(file);i++) await wait(150);
const [port,url]=fs.readFileSync(file,'utf8').trim().split(/\r?\n/);
ws=new WebSocket('ws://127.0.0.1:'+port+url);
await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
ws.onmessage=e=>{let m=JSON.parse(e.data);if(m.id)tasks[m.id](m);if(m.method==='Runtime.exceptionThrown')fail.push(m.params.exceptionDetails.text)};
const {targetId}=await send('Target.createTarget',{url:'about:blank'});
sid=(await send('Target.attachToTarget',{targetId,flatten:true})).sessionId;
const size=(width,height)=>send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
const shot=async n=>fs.writeFileSync(n+'.jpg',Buffer.from((await send('Page.captureScreenshot',{format:'jpeg',quality:91})).data,'base64'));
await size(1280,800);await send('Runtime.enable');
await send('Page.navigate',{url:pathToFileURL(path.resolve('Studio.html')).href});
for(let i=0;i<80;i++){await wait(150);if(await js("typeof at==='number'&&at===0"))break}
assert.equal(await js('at'),0);
async function tap(sel,touch=false){
 const [x,y]=await js("(()=>{let r=document.querySelector('"+sel+"').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(touch){await send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});await send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})}
 else for(let type of ['mouseMoved','mousePressed','mouseReleased'])await send('Input.dispatchMouseEvent',{type,x,y,button:'left',clickCount:1});
 await wait(100);
}
const seek=async n=>{await js('go('+n+',true)');await wait(200);assert.equal(await js('at'),n)};
await shot('entrance');
await tap('#prompt');await wait(1800);console.log('enter',await js('[at,goal,scrollY]'));assert.equal(await js('at'),86)
await shot('room');await tap('nav button:nth-child(3)');await wait(1150);assert.equal(await js('at'),134);
await shot('gallery');await tap('.pin');assert(await js('dialog.open'));await tap('#replay');await wait(350);assert(await js('modalTick>0'));await tap('#close');
await tap('#index');await tap('#list button:nth-child(4)');await shot('detail');assert(await js("photo.complete&&photo.naturalWidth>0"));await tap('#close');
for(const [name,n] of [['rack',211],['wall',267],['desk',324],['edit',421],['end',516]]){
 await seek(n);await shot(name);console.log(name,await js('spots.innerText'))
}
await send('Input.dispatchKeyEvent',{type:'keyDown',key:'ArrowLeft'});await wait(200);assert.equal(await js('at'),515);
await send('Input.dispatchMouseEvent',{type:'mouseWheel',deltaY:-1400,deltaX:0,x:384,y:350});await wait(900);console.log('reverse',await js('at'));assert(await js('at<470'));
await seek(0);await tap('#play');await wait(950);assert(await js('playing&&at>5'));await tap('#play');assert(await js('!playing'));
await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
await size(390,844);await wait(300);
await send('Emulation.setTouchEmulationEnabled',{enabled:true});
await tap('nav button:nth-child(4)',true);await wait(300);await shot('phone');assert.equal(await js('at'),267);
await tap('#links button',true);assert(await js('dialog.open'));await tap('#close',true);
await seek(324);await tap('#links button',true);await shot('mobile-editor');assert(await js('!editor.hidden&&dialog.scrollWidth<=dialog.clientWidth'));await tap('#run',true);await wait(250);assert(await js('timer>0'));await tap('#close',true);
await send('Emulation.setTouchEmulationEnabled',{enabled:false});
await size(1280,800);await wait(240);
for(let j=0;j<7;j++){await tap('nav button:nth-child('+(j+1)+')');await wait(160);assert.equal(await js('at'),[0,86,134,267,324,421,516][j])}
for(const [i,count] of [[134,3],[267,1],[324,1]]){
 await seek(i);
 for(let j=1;j<=count;j++){
  await tap('.pin:nth-child('+j+')');assert(await js('dialog.open&&(!editor.hidden||(photo.complete&&photo.naturalWidth>0))'));if(i===267){
  assert(await js('!document.querySelector("#before").hidden'));
  const xy=await js('(()=>{const r=media.getBoundingClientRect();return [r.x+r.width*.25,r.y+80]})()');
  for(let type of ['mousePressed','mouseReleased'])await send('Input.dispatchMouseEvent',{type,x:xy[0],y:xy[1],button:'left',clickCount:1});
  assert.equal(await js('document.querySelector("#adjust").value'),25);
  for(let n of [0,55,100])assert(await js('(()=>{const a=document.querySelector("#adjust");a.value='+n+';a.oninput();return document.querySelector("#split").style.left===a.value+"%"})()'));
 }
 if(i===324){
  assert(await js('!editor.hidden'));
  await tap('#run');await wait(400);assert(await js('timer>0&&pos>1'));await tap('#run');assert(await js('!timer'));
  for(let n=0;n<=19;n++)assert(await js('(()=>{roll.value='+n+';roll.oninput();return seq.length===174&&cuts[2]===100-'+n+'&&seq[cuts[2]].id===2})()'));
  await js('roll.onchange()');await tap('#prev');assert(await js('pos===80'));await tap('#next');assert(await js('pos===81'));
  await tap('#cursor');assert(await js('pos>81&&pos<92'));
  await tap('#razor');assert(await js('cuts.length===5'));await tap('#lift');assert(await js('seq.length<174'));
  await tap('#undo');assert(await js('seq.length===174&&cuts.length===5'));await tap('#reset');assert(await js('cuts.length===4&&rolled===0'));
  await js('seekEdit(68)');await wait(200);
  await shot('trim');
 }
 await tap('#close');
 }
}
for(const [w,h] of [[320,568],[390,844],[768,1024],[844,390],[1280,800],[1488,783],[1920,960]]){
 await size(w,h);await wait(180);
 for(let i of [0,74,86,134,182,211,267,324,352,370,421,516]){
  await seek(i);
  if(w===1488 && [74,182].includes(i))await shot('wide'+i);
  assert(await js("(()=>{let r=plate.getBoundingClientRect(),s=stage.getBoundingClientRect(),p=document.querySelector('#prompt').getBoundingClientRect();return Math.abs(r.left+r.right-s.left-s.right)<2&&(innerWidth<1488||r.left>s.left+25)&&(![74,182].includes(at)||aside.hidden)&&(at!==0||!p.width||p.bottom<=s.bottom+.5)})()"), 'coverage '+w+' frame '+i);
  const issues=await js(`(()=>{let items=[...document.querySelectorAll('.pin,#links button')].filter(el=>el.offsetWidth).map(el=>el.getBoundingClientRect());return [document.documentElement.scrollWidth>innerWidth,items.some(a=>a.left<0||a.right>innerWidth||a.top<0||a.bottom>innerHeight),items.some((a,k)=>items.slice(k+1).some(b=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top))]})()`);
  if(issues.some(Boolean))fail.push(['layout',w,i,issues]);
 }
}
await send('Emulation.setEmulatedMedia',{features:[]});await seek(421);await shot('edit');await tap('#punch button');assert(await js('dialog.open&&!editor.hidden&&timer>0'));await tap('#close');assert(await js('!timer'));await tap('#punch input');assert(await js('dialog.open&&!editor.hidden&&pos===Math.round(seq.length/2)'));await tap('#close');console.log('exceptions',fail);assert(!fail.length);console.log('passed');fs.writeFileSync('browser-check.json',JSON.stringify({chapterButtons:7,detailHotspots:5,trimPositions:20,lightingComparison:true,reverse:true,playPause:true,touchEmulation:true,keyboardStep:true,reducedMotion:true,widths:[320,390,768,844,1280,1488,1920],sideMargins:true,editor:true,exceptions:fail},null,2))
})().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{clearTimeout(timeout);sid=undefined;if(ws?.readyState===1)await Promise.race([send('Browser.close'),wait(800)]);else c.kill();ws?.close();process.exit(process.exitCode||0)})
