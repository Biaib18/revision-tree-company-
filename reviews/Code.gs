// Deploy as a separate standalone Apps Script. No public moderation endpoints.
const db = () => PropertiesService.getScriptProperties();
const sheet = () => SpreadsheetApp.openById(db().getProperty('BOOK')).getSheets()[0];
const json = data => ContentService.createTextOutput(JSON.stringify(data)).setMimeType(ContentService.MimeType.JSON);
function setup() {
  const props = db();
  if (props.getProperty('BOOK')) throw Error('Already configured');
  const book = SpreadsheetApp.create('Revision Tree | Review moderation');
  const s = book.getSheets()[0];
  s.appendRow(['Decision','Received','Name','Stars','Feedback','Photo 1','Photo 2','Notification','Duplicate key','Permission']);
  s.setFrozenRows(1);
  s.setColumnWidth(5,420);
  s.getRange('A2:A').setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(
    ['Pending','Publish','Publish text only','Hold: privacy','Hold: spam','Hold: irrelevant','Hold: rights'],true).setAllowInvalid(false).build());
  props.setProperties({BOOK:book.getId(),FOLDER:DriveApp.createFolder('Revision Tree | Private review photos').getId(),
                       OWNER:Session.getEffectiveUser().getEmail()});
  MailApp.sendEmail(props.getProperty('OWNER'),'Revision Tree | Review setup','Private moderation sheet: '+book.getUrl());
}
function clean(data) {
  if (!data || data.website || data.permission!==true || !Number.isFinite(data.elapsed) || data.elapsed<3000 ||
      !Number.isInteger(data.rating) || data.rating<1 || data.rating>5 ||
      typeof data.display!=='string' || typeof data.body!=='string' ||
      !Array.isArray(data.images) || data.images.length>2) return null;
  const display=data.display.trim(), body=data.body.trim();
  if (!display || display.length>45 || body.length<10 || body.length>1200 ||
      /[\r\n]/.test(display) || /https?:|www\.|@|(?:\d[ ().+-]*){7}|[\x00-\x08\x0b-\x1f]/i.test(display+' '+body)) return null;
  if (!data.images.every(i=>typeof i==='string' && i.length<1500001 && /^\/9j\/[a-zA-Z0-9+/]+=*$/.test(i))) return null;
  return {display,body,rating:data.rating,images:data.images};
}
function doPost(e) {
  const lock=LockService.getScriptLock();
  if (!e || !(e.contentLength>0 && e.contentLength<3100000) || !lock.tryLock(5000)) return json({ok:false});
  const files=[];
  let saved=false;
  try {
    const review=clean(JSON.parse(e.postData.contents));
    if (!review) return json({ok:false});
    const s=sheet(), n=s.getLastRow(), props=db();
    const hour=String(Math.floor(Date.now()/3600000));
    const count=props.getProperty('hour')===hour ? Number(props.getProperty('count')) : 0;
    const key=Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256,
      JSON.stringify([review.display,review.body,review.rating]).toLowerCase()));
    if (count>=6 || (n>1 && s.getRange(Math.max(2,n-199),9,Math.min(n-1,200),1).getValues().some(r=>r[0]===key))) return json({ok:false});
    props.setProperties({hour,count:String(count+1)});
    for (const image of review.images) {
      const bytes=Utilities.base64Decode(image);
      if (bytes.length<100 || (bytes[bytes.length-2]&255)!==255 || (bytes[bytes.length-1]&255)!==217) throw Error('Invalid JPEG');
      files.push(DriveApp.getFolderById(props.getProperty('FOLDER')).createFile(
        Utilities.newBlob(bytes,'image/jpeg',Utilities.getUuid()+'.jpg')));
    }
    // Literal text prevents user-entered formulas from executing in Sheets.
    s.appendRow(['Pending',new Date(),"'"+review.display,review.rating,"'"+review.body,
      ...[0,1].map(i=>files[i]?files[i].getUrl():''),'Pending',key,'Consent v1']);
    SpreadsheetApp.flush();
    saved=true;
    try {
      MailApp.sendEmail(props.getProperty('OWNER'),'Revision Tree | Review awaiting moderation',
        'Check the private sheet. Apply the same privacy, relevance, permission and spam rules at every rating.\n'+s.getParent().getUrl());
      s.getRange(n+1,8).setValue('Sent');
    } catch (_) { /* Pending remains visible to owner */ }
    return json({ok:true});
  } catch (_) {
    if (!saved) files.forEach(file=>file.setTrashed(true));
    return json({ok:saved});
  } finally { lock.releaseLock(); }
}
function doGet(e) {
  const page=Number(e.parameter.page || 0);
  if (!Number.isSafeInteger(page) || page<0) return json({reviews:[],more:false});
  const rows=sheet().getDataRange().getValues().slice(1).reverse().filter(
    r=>r[0]==='Publish' || r[0]==='Publish text only');
  const reviews=rows.slice(page*3,page*3+3).map(row=>{
    const images=[];
    if (row[0]==='Publish') for (const link of row.slice(5,7)) {
      if (!link) continue;
      const id=link.match(/\/d\/([\w-]+)/);
      if (!id) continue;
      try {
        const file=DriveApp.getFileById(id[1]);
        if (!file.isTrashed() && file.getParents().next().getId()===db().getProperty('FOLDER'))
          images.push(Utilities.base64Encode(file.getBlob().getBytes()));
      } catch (_) { /* deleted image */ }
    }
    return {display:String(row[2]),rating:row[3],body:String(row[4]),date:Utilities.formatDate(row[1],'America/Denver','MMM d, yyyy'),images};
  });
  return json({reviews,more:rows.length>3*(page+1)});
}
