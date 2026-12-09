const PeoplyTheme = (() => {
  function apply(theme) {
    const t = theme === 'dark' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', t);
    document.documentElement.setAttribute('data-bs-theme', t);
    localStorage.setItem('peoply_theme', t);
    const icon = document.getElementById('themeToggleIcon');
    if (icon) {
      icon.setAttribute('data-lucide', t === 'dark' ? 'sun' : 'moon');
      if (window.lucide) lucide.createIcons();
    }
    window.dispatchEvent(new CustomEvent('peoply:themechange', { detail: { theme: t } }));
  }

  function init() {
    const saved = localStorage.getItem('peoply_theme') || 'light';
    apply(saved);
  }

  async function toggle() {
    const current = document.documentElement.getAttribute('data-theme') || 'light';
    const next = current === 'dark' ? 'light' : 'dark';
    apply(next);
    if (PeoplyAPI.getTokens().access) {
      try {
        await PeoplyAPI.patch('/auth/me/', { theme_preference: next });
      } catch {}
    }
  }

  init();
  return { apply, toggle, init };
})();

