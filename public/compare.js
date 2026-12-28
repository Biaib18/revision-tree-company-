'use strict';
(() => {
  const panel = document.getElementById('compare');
  const fields = [...panel.querySelectorAll('input')];
  const result = document.getElementById('difference');
  const usd = new Intl.NumberFormat('en-US', {style: 'currency', currency: 'USD'});
  const money = cents => usd.format(cents / 100);
  // Allow dollars copied from a written quote. Sum whole cents to avoid rounding drift.
  function cents(input) {
    const text = input.value.trim();
    const valid = !text || /^\$?(?:\d{1,8}|\d{1,2},\d{3},\d{3}|\d{1,3},\d{3})(?:\.\d{1,2})?$/.test(text);
    input.setAttribute('aria-invalid', String(!valid));
    if (!valid) return NaN;
    return Math.round(Number(text.replace(/[$,]/g, '')) * 100);
  }
  function update() {
    const totals = ['a','b'].map(column => {
      const inputs = fields.filter(input => input.dataset.bid === column);
      const sum = inputs.reduce((n, input) => n + cents(input), 0);
      const value = !inputs[0].value.trim() && Number.isFinite(sum) ? null : sum;
      document.getElementById('total-' + column).textContent = Number.isFinite(value) ? money(value) : '—';
      return value;
    });
    const [a,b] = totals;
    if (totals.some(Number.isNaN)) result.textContent = 'Check the highlighted amounts. Use dollars and cents, such as 125.50.';
    else if (totals.includes(null)) result.textContent = 'Enter both quotes to see the difference.';
    else if (a === b) result.textContent = 'Both quotes total ' + money(a) + '.';
    else result.textContent = 'Quote ' + (a < b ? 'A' : 'B') + ' is ' + money(Math.abs(a-b)) + ' lower.';
  }
  panel.addEventListener('input', update);
  document.getElementById('clear-bids').addEventListener('click', () => {
    fields.forEach(input => { input.value = ''; });
    update();
    fields[0].focus();
  });
  window.addEventListener('pageshow', update);
  panel.hidden = false;
})();
