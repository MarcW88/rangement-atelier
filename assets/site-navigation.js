const toggle = document.querySelector('.burger');
const menu = document.querySelector('#site-navigation');
const mobile = window.matchMedia('(max-width: 48rem)');

function updateMenu(open) {
  document.body.classList.toggle('nav-open', mobile.matches && open);
  menu.hidden = mobile.matches && !open;
  toggle.hidden = !mobile.matches;
  toggle.setAttribute('aria-expanded', String(mobile.matches && open));
}

updateMenu(false);
mobile.addEventListener('change', () => updateMenu(false));
toggle.addEventListener('click', () => updateMenu(menu.hidden));
menu.addEventListener('keydown', (event) => {
  if (event.key !== 'Escape') return;
  const group = event.target.closest('details[open]');
  if (group) {
    group.open = false;
    group.querySelector('summary').focus();
  } else if (mobile.matches) {
    updateMenu(false);
    toggle.focus();
  }
});

menu.addEventListener('click', (event) => {
  const link = event.target.closest('a[href]');
  if (!mobile.matches || !link) return;
  const url = new URL(link.href);
  if (url.origin !== location.origin || url.pathname !== location.pathname || !url.hash) return;
  const target = document.getElementById(url.hash.slice(1));
  if (!target) return;
  updateMenu(false);
  target.setAttribute('tabindex', '-1');
  target.focus({ preventScroll: true });
});
