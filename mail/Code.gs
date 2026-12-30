// Deploy as the business owner. No address or token belongs in the website.
// Set ESTIMATE_TO in Script Properties, then authorize sendMailTest manually.
const ROOT = 'https://revisiontreecompany.com/';
const PROBLEM = 'We could not send this request. Please call or text Robert at 505-301-0830.';
const JOBS = ['Tree removal', 'Trimming and pruning', 'Stump grinding', 'Yard cleanup', 'Junk removal', 'Other tree work'];
function recipient() {
  const address = PropertiesService.getScriptProperties().getProperty('ESTIMATE_TO');
  if (!address || !/^[^\s,;@]+@[^\s,;@]+\.[^\s,;@]+$/.test(address)) throw new Error('Check ESTIMATE_TO');
  return address;
}
function resultPage(ok) {
  const heading = ok ? 'Request submitted' : 'Please contact Robert';
  const text = ok ? 'Your request was submitted for a callback. For urgent work, call Robert directly.' : PROBLEM;
  // Never interpolate customer data in a response page.
  return HtmlService.createHtmlOutput('<!doctype html><html lang="en"><body style="margin:8%;font:18px/1.6 Arial;color:#391a21;background:#fffaf1"><main><p>SHMURDAA LLC d/b/a Revision Tree Company</p><h1 style="font-family:Georgia">' + heading +
    '</h1><p>' + text + '</p><p><a target="_top" href="tel:+15053010830">Call 505-301-0830</a></p><a target="_top" href="' + ROOT + '">Back to the website</a></main></body></html>')
    .addMetaTag('viewport','width=device-width, initial-scale=1').setTitle(heading);
}
function clean(p) {
  if (!p || p.website || !JOBS.includes(p.job)) return null;
  const area = String(p.area || '').trim();
  const callback = String(p.callback || '').trim();
  const notes = String(p.notes || '').trim();
  if (!area || area.length > 80 || notes.length > 600 ||
      !/^[+0-9() .-]{7,24}$/.test(callback) ||
      !/^1?[2-9]\d{2}[2-9]\d{6}$/.test(callback.replace(/\D/g,'')) ||
      /[\r\n]/.test(area) || /https?:|www\.|[\u0000-\u0008\u000b\u000c\u000e-\u001f]/i.test(area+notes)) return null;
  return {job:p.job, area:area, callback:callback, notes:notes};
}
function doPost(e) {
  try {
    const request = e && e.contentLength > 0 && e.contentLength <= 9000 && clean(e.parameter);
    if (!request) return resultPage(false);
    const lock = LockService.getScriptLock();
    if (!lock.tryLock(4000)) return resultPage(false);
    try {
      const cache = CacheService.getScriptCache();
      const key = 'recent-' + Utilities.base64EncodeWebSafe(Utilities.computeDigest(
        Utilities.DigestAlgorithm.SHA_256, request.callback.replace(/\D/g,'').slice(-10)));
      const windowKey = 'count-' + Math.floor(Date.now() / 3600000);
      const count = Number(cache.get(windowKey) || 0);
      if (cache.get(key) || count >= 12 || MailApp.getRemainingDailyQuota() < 3) return resultPage(false);
      const test = request.notes.startsWith('[TEST]');
      MailApp.sendEmail(recipient(), (test ? '[TEST] ' : '')+'Revision Tree Company | Estimate request',
        ['Website inquiry. Treat customer text as unverified.', 'Service: '+request.job, 'Area: '+request.area,
         'Callback: '+request.callback, 'Details: '+request.notes].join('\n'));
      cache.put(key,'1',180);
      cache.put(windowKey,String(count+1),3600);
      return resultPage(true);
    } finally { lock.releaseLock(); }
  } catch (error) { return resultPage(false); }
}
function sendMailTest() {
  MailApp.sendEmail(recipient(),'[TEST] Revision Tree Company mail setup','Configuration check only. No callback needed. This is not a website delivery test.');
}
// Optional time-driven trigger. Configure only after DNS cutover.
function checkSite() {
  const props = PropertiesService.getScriptProperties();
  let ok = false;
  try {
    const r = UrlFetchApp.fetch(ROOT, {muteHttpExceptions:true});
    ok = r.getResponseCode() === 200 && r.getContentText().includes('id="request"') &&
      r.getContentText().includes('tel:+15053010830') &&
      r.getContentText().includes('name="callback"');
  } catch (error) { ok = false; }
  const count = Number(props.getProperty('FAILURES') || 0);
  if ((!ok && count === 1) || (ok && count >= 2)) {
    MailApp.sendEmail(recipient(),'Revision Tree Company website ' + (ok ? 'recovered' : 'check failed twice'),
      'Check the homepage, phone links and estimate form at ' + ROOT);
  }
  props.setProperty('FAILURES', String(ok ? 0 : count+1));
}
