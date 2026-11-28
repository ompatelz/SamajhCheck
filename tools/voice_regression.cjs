/* Synthetic SpeechRecognition events test our handlers, NOT a speech service. */
const browserTools=require('./browser.cjs');
const {spawn}=require('child_process');
const readline=require('readline');
const fs=require('fs');
const assert=require('assert');
(async()=>{
 const browser=await browserTools.launch();const page=await browser.newPage();
 const bridge=spawn('python',['tools/api_bridge.py'],{env:{...process.env,PYTHONIOENCODING:'utf-8'}});
 const pending=new Map();let id=0,failNextCommit=false,failNextResume=false;
 readline.createInterface({input:bridge.stdout}).on('line',line=>{const r=JSON.parse(line);pending.get(r.id)?.(r);pending.delete(r.id)});
 await page.setRequestInterception(true);
 page.on('request',async req=>{
  if(!req.url().startsWith('http://127.0.0.1:8000'))return req.abort();
  if(failNextResume&&req.method()==='GET'&&new URL(req.url()).pathname.startsWith('/api/sessions/')){
   failNextResume=false;return req.respond({status:503,contentType:'application/json',body:JSON.stringify({detail:'Temporary network failure for regression test'})});
  }
  const rid=++id,result=new Promise(resolve=>pending.set(rid,resolve));
  bridge.stdin.write(JSON.stringify({id:rid,method:req.method(),path:new URL(req.url()).pathname,headers:req.headers(),body:req.postData()})+'\n');
  const r=await result;delete r.headers['content-length'];
  if(failNextCommit&&req.method()==='POST'&&new URL(req.url()).pathname.endsWith('/answers')){
   failNextCommit=false;return req.respond({status:503,contentType:'application/json',body:JSON.stringify({detail:'Saved on server, response lost in synthetic test'})});
  }
  await req.respond({status:r.status,headers:r.headers,body:Buffer.from(r.body,'base64')});
 });
 await page.evaluateOnNewDocument(()=>{
  localStorage.setItem('samj-auto-speak','false');localStorage.setItem('samj-provider','browser');
  class SyntheticSpeechRecognition {
   start(){window.syntheticRecognition=this;this.onstart?.()}
   stop(){queueMicrotask(()=>this.onend?.())}
  }
  window.SpeechRecognition=SyntheticSpeechRecognition;
 });
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('http://127.0.0.1:8000',{waitUntil:'networkidle0'});
 await page.select('#language','en');await page.click('#start');await page.waitForSelector('#answer');
 const parses=await page.evaluate(()=>({safe:parseVoiceCommand('One sixth is bigger, confirm?'),confirm:parseVoiceCommand('confirm'),hindi:parseVoiceCommand('हाँ सही है।')}));
 assert.equal(parses.safe,null);assert.equal(parses.confirm,'confirm');assert.equal(parses.hindi,'confirm');
 async function say(text){
  await page.click('#mic');
  assert.equal(await page.evaluate(()=>recording),true);
  await page.evaluate(t=>{
   const result=[{transcript:t}];result.isFinal=false;
   window.syntheticRecognition.onresult({resultIndex:0,results:[result]});
  },text);
  await page.click('#mic');
  await page.waitForFunction(()=>!recording);
 }
 await say('One eighth is bigger because eight is bigger.');
 await page.waitForFunction(()=>document.querySelector('#answer').value.includes('One eighth'));
 await page.click('#check');await page.waitForSelector('#confirm');
 const original=await page.$eval('#answer',e=>e.value);
 await say('repeat');
 assert.equal(await page.$eval('#answer',e=>e.value),original);
 assert(await page.$('#confirm'));
 failNextCommit=true;
 await say('confirm');await page.waitForFunction(()=>!busy&&document.querySelector('#error')&&!document.querySelector('#error').hidden);
 assert(await page.evaluate(()=>!!draft?.event_id));
 await say('confirm');await page.waitForFunction(()=>state.phase==='probe');
 assert.equal(await page.evaluate(()=>state.revision),1);
 await say('One fourth is bigger because four is bigger.');
 await page.click('#check');await page.waitForSelector('#confirm');
 await say('confirm');await page.waitForFunction(()=>state.phase==='repair');
 assert(await page.$('#mic'));assert.equal(await page.$('#answer'),null);
 await say('continue');await page.waitForFunction(()=>state.phase==='independent');
 await say('finish');await page.waitForSelector('.evidence-wrap');
 assert.equal(await page.evaluate(()=>state.evidence.status),'not_enough_independent_evidence');
 assert.equal(await page.$$('.event-feedback').then(items=>items.length),await page.evaluate(()=>state.evidence.events.length));
 await page.click('.event-feedback summary');
 assert(await page.$eval('.event-feedback',e=>e.open));
 await page.evaluate(()=>home());failNextResume=true;
 await page.click('#resume');await page.waitForFunction(()=>!busy);
 assert(await page.evaluate(()=>!!session));
 assert(await page.$('#resume'));
 await page.click('#resume');await page.waitForSelector('.evidence-wrap');
 assert.deepEqual(errors,[]);
 const result={status:'passed',source:'Synthetic SpeechRecognition event injection; no human microphone or provider transcription',
  checks:['exact command matching','embedded command word ignored','Hindi confirm command','manual stop preserves interim transcript','repeat preserves answer and draft','spoken confirmation','stable event retry after lost commit response','repair-view microphone','spoken continue','spoken finish creates honest partial record','feedback on every final event','expandable feedback','session survives transient resume failure'],page_errors:errors};
 fs.writeFileSync('test-results/voice-handler-results.json',JSON.stringify(result,null,2));
 console.log(JSON.stringify(result,null,2));await browser.close();bridge.kill();
})().catch(e=>{console.error(e);process.exit(1)});
