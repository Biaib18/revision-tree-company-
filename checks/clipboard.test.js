// Run from the repository root with node checks/clipboard.test.js
const source = require('node:fs').readFileSync('public/site.js', 'utf8');

async function check(action, fails) {
  const events = {};
  const valid = {reportValidity: () => true, focus() {}};
  const form = {
    elements: {job: {value: 'Tree removal', addEventListener() {}}, area: valid, notes: valid},
    addEventListener(type, fn) { events[type] = fn; }
  };
  const draft = {hidden: true, value: '', select() {}};
  const feedback = {textContent: ''};
  const nodes = {'#request form': form, '#draft': draft, '#feedback': feedback};
  const document = {
    querySelector: key => nodes[key] || {addEventListener(type, fn) { events[key] = fn; }},
    querySelectorAll: key => key === '[data-estimate]' ? [{
      dataset: {estimate: 'Yard cleanup'}, addEventListener(type, fn) { events.service = fn; }
    }] : []
  };
  const pending = [];
  const navigator = {clipboard: {writeText: () => new Promise((resolve, reject) =>
    pending.push({resolve, reject}))}};
  class Data {
    get(key) { return {job: form.elements.job.value, area: 'Test area', notes: 'Sample'}[key]; }
  }
  new Function('document', 'navigator', 'FormData', 'window', 'location', source)(
    document, navigator, Data, {}, {});
  const first = events['#copy']();
  if (action === 'input' || action === 'service') events[action]();
  if (action === 'repeat') {
    const second = events['#copy']();
    pending[1].resolve();
    await second;
  }
  if (action === 'email') events['#email']();
  if (action === 'sms') events['#text']();
  const before = feedback.textContent;
  if (fails) pending[0].reject(new Error('Denied'));
  else pending[0].resolve();
  await first;
  if (action === 'normal') {
    return fails ? !draft.hidden && draft.value.includes('Test area') :
      draft.hidden && feedback.textContent.startsWith('Copied.');
  }
  return draft.hidden && !draft.value && feedback.textContent === before;
}

(async () => {
  const errors = [];
  for (const action of ['normal', 'input', 'service', 'repeat', 'email', 'sms']) {
    for (const fails of [true, false]) {
      if (!await check(action, fails)) errors.push(action + (fails ? ' denied' : ' allowed'));
    }
  }
  if (errors.length) throw new Error(errors.join(', '));
  console.log('12 clipboard scenarios passed');
})().catch(error => { console.error(error); process.exitCode = 1; });
