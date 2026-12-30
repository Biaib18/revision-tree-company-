'use strict';
(() => {
  const header = document.querySelector('header');
  const menu = document.getElementById('menu');
  const services = header.querySelector('details');
  const small = matchMedia('(max-width: 960px)');
  function close() {
    menu.setAttribute('aria-expanded', 'false');
    services.open = false;
  }
  function arrange() {
    close();
    menu.hidden = !small.matches;
  }
  header.classList.add('interactive');
  arrange();
  small.addEventListener('change', arrange);
  menu.addEventListener('click', () => {
    if (menu.getAttribute('aria-expanded') === 'true') close();
    else menu.setAttribute('aria-expanded', 'true');
  });
  document.addEventListener('click', e => {
    if (!header.contains(e.target) || e.target.closest('a')) close();
    else if (!services.contains(e.target)) services.open = false;
  });
  header.addEventListener('focusout', e => {
    if (e.relatedTarget && !header.contains(e.relatedTarget)) close();
    else if (e.relatedTarget && !services.contains(e.relatedTarget)) services.open = false;
  });
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    if (services.open) {
      services.open = false;
      services.querySelector('summary').focus();
    } else if (menu.getAttribute('aria-expanded') === 'true') {
      close();
      menu.focus();
    }
  });
  window.addEventListener('pageshow', close);
})();
