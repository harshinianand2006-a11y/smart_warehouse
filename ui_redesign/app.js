const $ = (selector, scope = document) => scope.querySelector(selector);
const $$ = (selector, scope = document) => [...scope.querySelectorAll(selector)];

const sidebar = $('#sidebar');
const menuButton = $('#menuButton');
const toast = $('#toast');

menuButton?.addEventListener('click', () => sidebar.classList.toggle('open'));

$$('.nav-item').forEach((item) => {
  item.addEventListener('click', (event) => {
    $$('.nav-item').forEach((navItem) => navItem.classList.remove('active'));
    item.classList.add('active');
    if (window.innerWidth <= 900) sidebar.classList.remove('open');
  });
});

$$('.segmented').forEach((group) => {
  $$('button', group).forEach((button) => {
    button.addEventListener('click', () => {
      $$('button', group).forEach((option) => option.classList.remove('active'));
      button.classList.add('active');
    });
  });
});

function showToast(message) {
  toast.textContent = message;
  toast.classList.add('show');
  window.clearTimeout(showToast.timeout);
  showToast.timeout = window.setTimeout(() => toast.classList.remove('show'), 2600);
}

$('#addItem')?.addEventListener('click', () => showToast('New item creator opened'));
$('.notification')?.addEventListener('click', () => showToast('You have 3 priority alerts'));
$('.text-button')?.addEventListener('click', () => showToast('Inventory details selected'));

const search = $('.search input');
const rows = $$('#inventory tbody tr');
search?.addEventListener('input', () => {
  const term = search.value.trim().toLowerCase();
  rows.forEach((row) => {
    row.hidden = term.length > 0 && !row.textContent.toLowerCase().includes(term);
  });
});

document.addEventListener('keydown', (event) => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault();
    search?.focus();
  }
  if (event.key === 'Escape') {
    if (search) {
      search.value = '';
      rows.forEach((row) => { row.hidden = false; });
      search.blur();
    }
  }
});
