const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const rows=[[]], props={},sent=[];
const sheet={
  getLastRow:()=>rows.length, getDataRange:()=>({getValues:()=>rows}),
  getRange:(r,c,n)=>({getValues:()=>rows.slice(r-1,r-1+n).map(a=>[a[c-1]]),setValue:v=>rows[r-1][c-1]=v}),
  appendRow:r=>rows.push(r.map(v=>typeof v==='string'?v.replace(/^'/,''):v)),
  getParent:()=>({getUrl:()=>'private'})
};
const file={getUrl:()=>'/d/example/view',isTrashed:()=>false,getParents:()=>({next:()=>({getId:()=>props.FOLDER})}),getBlob:()=>({getBytes:()=>[1]})};
const env={
  PropertiesService:{getScriptProperties:()=>({getProperty:k=>props[k],setProperties:p=>Object.assign(props,p)})},
  ContentService:{MimeType:{JSON:1},createTextOutput:t=>({setMimeType:()=>JSON.parse(t)})},
  LockService:{getScriptLock:()=>({tryLock:()=>true,releaseLock(){}})},
  SpreadsheetApp:{openById:()=>({getSheets:()=>[sheet]}),flush(){}},
  Utilities:{base64EncodeWebSafe:v=>v,computeDigest:(_,v)=>v,DigestAlgorithm:{},formatDate:()=>'',newBlob(){},getUuid(){},base64Decode:()=>[...Array(105),255,217],base64Encode:()=>'image'},
  DriveApp:{getFolderById:()=>({createFile:()=>file}),getFileById:()=>file},
  MailApp:{sendEmail:(...v)=>sent.push(v)}
};
vm.runInNewContext(fs.readFileSync('reviews/Code.gs','utf8'),env);
const post=v=>env.doPost({contentLength:200,postData:{contents:JSON.stringify(v)}}).ok;
const list=()=>env.doGet({parameter:{}}).reviews;
const item={rating:1,display:'QA',permission:true,elapsed:5000,body:'=TEST_ONLY()',images:['/9j/AAAA']};
for(const bad of [{website:'spam'},{permission:false},{rating:0},{elapsed:50},{images:['abc']},{body:'https://example.org'}]) assert(!post({...item,...bad}));
assert(post(item));assert(!post(item));assert(post({...item,rating:5}));
assert.equal(sent.length,2);assert(!sent[0].join('').includes(item.body));assert.equal(list().length,0);
rows[1][0]='Publish';rows[2][0]='Publish text only';
assert.equal(list().length,2);assert.equal(list()[1].body,item.body);
assert.equal(list()[0].images.length,0);assert.equal(list()[1].images.length,1);
assert(!JSON.stringify(list()).includes('private'));
rows[1][0]='Hold: privacy';assert.equal(list().length,1);
console.log('Mock review storage, moderation at both rating extremes, images, spam and notification checks passed.');
