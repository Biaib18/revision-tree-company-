const fs = require('node:fs');
const assert = require('node:assert/strict');
const context = require('node:vm');
const cache = new Map();
const sent = [];
const app = {
  HtmlService:{createHtmlOutput:html=>({html,addMetaTag(){return this},setTitle(){return this}})},
  PropertiesService:{getScriptProperties:()=>({getProperty:()=>'test@example.invalid'})},
  CacheService:{getScriptCache:()=>({get:k=>cache.get(k),put:(k,v)=>cache.set(k,v)})},
  LockService:{getScriptLock:()=>({tryLock:()=>true,releaseLock(){}})},
  Utilities:{computeDigest:(a,b)=>b,base64EncodeWebSafe:x=>x,DigestAlgorithm:{}},
  MailApp:{getRemainingDailyQuota:()=>50,sendEmail:(...m)=>sent.push(m)}
};
context.runInNewContext(fs.readFileSync('mail/Code.gs','utf8'),app);
const valid={job:'Tree removal',area:'Four Hills',callback:'505-555-0100',notes:'[TEST] Do not call'};
function post(v){return app.doPost({contentLength:125,parameter:{...valid,...v}}).html}
for (const data of [{website:'spam'},{area:' '},{area:'a\nb'},{callback:'000'},{job:'wrong'},{notes:'www.example.com'},{notes:'x'.repeat(601)}]) assert.match(post(data),/could not send/);
assert.equal(sent.length,0);
assert.match(post({}),/Request submitted/);
assert.match(post({}),/could not send/);
assert.equal(sent.length,1);
assert.equal(sent[0][0],'test@example.invalid');
assert.match(sent[0][1],/^\[TEST\]/);
assert.match(sent[0][2],/Four Hills/);
for(let i=1;i<=11;i++) assert.match(post({callback:String(5055550100+i)}),/Request submitted/);
assert.match(post({callback:'5055550199'}),/could not send/);
assert.equal(sent.length,12);
cache.clear();
assert.match(post({job:'Junk removal'}),/Request submitted/);
assert.match(sent.at(-1)[2],/Service: Junk removal/);
cache.clear();
app.MailApp.sendEmail=()=>{throw Error('offline')};
assert.match(post({}),/could not send/);
console.log('Passed mail validation, routing, spam, throttling and error simulation. No real messages sent.');
