(function () {
  'use strict';

  // Theme toggle
  const themeToggle = document.getElementById('theme-toggle');
  const themeIconLight = document.getElementById('theme-icon-light');
  const themeIconDark = document.getElementById('theme-icon-dark');
  const html = document.documentElement;

  function applyTheme(theme) {
    if (theme === 'dark') {
      html.setAttribute('data-theme', 'dark');
      if (themeIconLight) themeIconLight.classList.add('d-none');
      if (themeIconDark) themeIconDark.classList.remove('d-none');
    } else {
      html.removeAttribute('data-theme');
      if (themeIconLight) themeIconLight.classList.remove('d-none');
      if (themeIconDark) themeIconDark.classList.add('d-none');
    }
  }

  function getPreferredTheme() {
    const saved = localStorage.getItem('theme');
    if (saved) return saved;
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  // Initialize theme
  applyTheme(getPreferredTheme());

  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      const currentTheme = html.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
      const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
      localStorage.setItem('theme', newTheme);
      applyTheme(newTheme);
    });
  }

  // Listen for system theme changes
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function (e) {
    if (!localStorage.getItem('theme')) {
      applyTheme(e.matches ? 'dark' : 'light');
    }
  });

  // Password strength meter
  const p = document.getElementById('id_password');
  const bar = document.getElementById('password-bar');
  const help = document.getElementById('password-help');
  if (p && bar) {
    function score() {
      const v = p.value;
      const ok = v.length >= 8 && v.length <= 64 && /[A-Za-z]/.test(v) && /[0-9]/.test(v) && /[^A-Za-z0-9]/.test(v);
      const strong = ok && v.length >= 12 && /[a-z]/.test(v) && /[A-Z]/.test(v);
      bar.style.width = (!v ? '0' : strong ? '100%' : ok ? '65%' : '30%');
      bar.style.background = strong ? '#198754' : ok ? '#d69e18' : '#dc3545';
      help.textContent = !v ? 'Password: 8–64 characters, letters, numbers and symbols.' : strong ? 'Strong password' : ok ? 'Medium password — use 12+ characters with upper and lower case.' : 'Weak password — add a letter, number and symbol (8–64 characters).';
    }
    p.addEventListener('input', score);
    score();
  }

  // Service worker
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => navigator.serviceWorker.register('/static/sw.js').catch(() => {}));
  }
})();
