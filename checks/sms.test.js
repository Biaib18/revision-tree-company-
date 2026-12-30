// Exercise the same submit handler with a mock location object.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
for (const userAgent of ['iPhone','Android']) for (const job of ['Tree removal', 'Junk removal']) {
  const listeners = {};
  const valid = {reportValidity:()=>true};
  const form = {elements:{area:valid,notes:valid,job:{value:job,addEventListener(){}}},addEventListener(){}};
  const context = {navigator:{userAgent},window:{},location:{},document:{
    querySelectorAll:()=>[],querySelector:key=>key==='#request form'?form:{addEventListener:(type,fn)=>listeners[key]=fn}
  }, FormData:class{get(name){return {job,area:'Four Hills',notes:'[TEST] A & B'}[name]}}};
  vm.runInNewContext(fs.readFileSync('public/site.js','utf8'),context);
  listeners['#email']();
  const email = new URL(context.location.href);
  assert.equal(email.protocol,'mailto:');
  assert.equal(email.pathname,'fbm.robert@gmail.com');
  assert.equal(email.searchParams.get('body'),'Hi Robert, could I get a free estimate for '+job.toLowerCase()+' in Four Hills? [TEST] A & B');
  listeners['#text']();
  const delimiter=userAgent==='iPhone'?'&':'?';
  assert.equal(context.location.href,'sms:+15053010830'+delimiter+'body='+encodeURIComponent('Hi Robert, could I get a free estimate for '+job.toLowerCase()+' in Four Hills? [TEST] A & B'));
}
console.log('SMS link generation passed for iPhone and Android user agents. No external messaging.');
