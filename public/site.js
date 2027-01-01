'use strict';
const form = document.querySelector('#request form');
form.hidden = false;
const select = form.elements.job;
const draft = document.querySelector('#draft');
const feedback = document.querySelector('#feedback');
const prompts = {
  'Tree removal': 'How many trees? Any roofs or fences nearby?',
  'Trimming and pruning': 'Which branches need attention? What do they hang over?',
  'Stump grinding': 'How many stumps? Approximate width and gate access?',
  'Yard cleanup': 'What’s in the pile? How far is it from the driveway?',
  'Junk removal': 'What items need hauling? Any stairs, gates or heavy items?',
  'Other tree work': 'Describe the work and anything that affects access.'
};
function updatePrompt() {
  form.elements.notes.placeholder = prompts[select.value];
  const grindingNote = document.querySelector("#grinding-note");
  if (grindingNote) grindingNote.hidden = select.value !== "Stump grinding";
}
updatePrompt();
select.addEventListener('change', updatePrompt);
// Ignore clipboard results after an edit or a newer contact action.
let draftVersion = 0;
const clearDraft = () => {
  draftVersion++;
  draft.hidden = true;
  draft.value = '';
  feedback.textContent = '';
};
document.querySelectorAll('[data-estimate]').forEach(link => {
  link.addEventListener('click', () => {
    if (link.dataset.estimate) {
      select.value = link.dataset.estimate;
      updatePrompt();
    }
    clearDraft();
    if (link.dataset.estimate) form.elements.area.focus({preventScroll: true});
  });
});
form.addEventListener('input', clearDraft);
if (!form.elements.callback) form.addEventListener('submit', event => event.preventDefault());
function message() {
  const data = new FormData(form);
  return ('Hi Robert, could I get a free estimate for ' + data.get('job').toLowerCase() +
    ' in ' + data.get('area').trim() + '? ' + data.get('notes').trim()).trim();
}
document.querySelector('#email').addEventListener('click', () => {
  if (!form.elements.area.reportValidity() || !form.elements.notes.reportValidity()) return;
  clearDraft();
  const subject = 'Revision Tree Company | Estimate request';
  feedback.textContent = 'Press Send in your email app. If it did not open, copy your request and email Robert.';
  location.href = 'mailto:fbm.robert@gmail.com?subject=' + encodeURIComponent(subject) +
    '&body=' + encodeURIComponent(message());
});
document.querySelector('#text').addEventListener('click', () => {
  if (!form.elements.area.reportValidity() || !form.elements.notes.reportValidity()) return;
  clearDraft();
  feedback.textContent = 'If your messaging app didn’t open, copy your request or call Robert.';
  const ios = /iPhone|iPad|iPod/.test(navigator.userAgent) ||
    (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  location.href = 'sms:+15053010830' + (ios ? '&' : '?') + 'body=' + encodeURIComponent(message());
});
document.querySelector('#copy').addEventListener('click', async () => {
  if (!form.elements.area.reportValidity() || !form.elements.notes.reportValidity()) return;
  clearDraft();
  const version = draftVersion;
  const text = message();
  try {
    await navigator.clipboard.writeText(text);
    if (version !== draftVersion) return;
    feedback.textContent = 'Copied. Paste your request into a text to 505-301-0830 or an email to Robert.';
  } catch {
    if (version !== draftVersion) return;
    draft.value = text;
    draft.hidden = false;
    draft.select();
    feedback.textContent = 'Copy the text below and send it to 505-301-0830.';
  }
});
if ('IntersectionObserver' in window) {
  const visible = new Set();
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) visible.add(entry.target);
      else visible.delete(entry.target);
    }
    document.querySelector('.mobile').hidden = visible.size > 0;
  });
  document.querySelectorAll('.hero,footer,#request').forEach(el => observer.observe(el));
}
