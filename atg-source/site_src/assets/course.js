(() => {
  'use strict';

  const root = document.documentElement;
  const body = document.body;
  root.classList.add('js-enabled');
  const systemTheme = window.matchMedia('(prefers-color-scheme: dark)');
  const themeToggle = document.querySelector('[data-theme-toggle]');
  const themeReset = document.querySelector('[data-theme-system]');
  let themePreference = root.dataset.themePreference || 'system';

  function applyTheme(preference, save = false) {
    themePreference = preference === 'light' || preference === 'dark' ? preference : 'system';
    const dark = themePreference === 'dark' || (themePreference === 'system' && systemTheme.matches);
    root.dataset.theme = dark ? 'dark' : 'light';
    root.dataset.themePreference = themePreference;
    const themeMeta = document.querySelector('meta[name="theme-color"]');
    if (themeMeta) themeMeta.content = dark ? '#131c23' : '#ffffff';
    if (themeToggle) {
      const action = dark ? 'Switch to light mode' : 'Switch to dark mode';
      themeToggle.setAttribute('aria-label', action);
      themeToggle.title = action;
      themeToggle.querySelector('[data-theme-label]').textContent = dark ? 'Light' : 'Dark';
      themeToggle.querySelector('[data-theme-moon]').toggleAttribute('hidden', dark);
      themeToggle.querySelector('[data-theme-sun]').toggleAttribute('hidden', !dark);
      themeToggle.hidden = false;
    }
    if (themeReset) themeReset.hidden = themePreference === 'system';
    if (save) {
      try {
        if (themePreference === 'system') localStorage.removeItem('atg-theme');
        else localStorage.setItem('atg-theme', themePreference);
      } catch (_) { /* The switch still works when browser storage is unavailable. */ }
    }
  }

  applyTheme(themePreference);
  themeToggle?.addEventListener('click', () => applyTheme(root.dataset.theme === 'dark' ? 'light' : 'dark', true));
  themeReset?.addEventListener('click', () => applyTheme('system', true));
  systemTheme.addEventListener('change', () => {
    if (themePreference === 'system') applyTheme('system');
  });
  window.addEventListener('storage', event => {
    if (event.key === 'atg-theme' || event.key === null) applyTheme(event.newValue || 'system');
  });
  const mobile = window.matchMedia('(max-width: 960px)');
  const sidebar = document.querySelector('#course-navigation');
  const menuToggle = document.querySelector('[data-menu-toggle]');
  const menuClose = document.querySelector('[data-menu-close]');
  const backdrop = document.querySelector('[data-nav-backdrop]');
  const article = document.querySelector('#lecture-content');

  const focusable = element => [...element.querySelectorAll(
    'a[href], button:not([disabled]), input:not([disabled]), summary, [tabindex="0"]'
  )].filter(item => !item.hidden && item.getClientRects().length);

  function closeMenu(restoreFocus = true) {
    const wasOpen = body.classList.contains('nav-open');
    body.classList.remove('nav-open');
    if (backdrop) backdrop.hidden = true;
    if (menuToggle) {
      menuToggle.setAttribute('aria-expanded', 'false');
      menuToggle.setAttribute('aria-label', 'Open course contents');
    }
    if (sidebar) {
      sidebar.removeAttribute('role');
      sidebar.removeAttribute('aria-modal');
    }
    if (wasOpen && restoreFocus && mobile.matches && menuToggle) menuToggle.focus();
  }

  function openMenu() {
    if (!mobile.matches || !sidebar) return;
    body.classList.add('nav-open');
    if (backdrop) backdrop.hidden = false;
    menuToggle.setAttribute('aria-expanded', 'true');
    menuToggle.setAttribute('aria-label', 'Close course contents');
    sidebar.setAttribute('role', 'dialog');
    sidebar.setAttribute('aria-modal', 'true');
    requestAnimationFrame(() => {
      if (menuClose) menuClose.focus();
      else focusable(sidebar)[0]?.focus();
    });
  }

  if (menuToggle && sidebar) {
    menuToggle.hidden = false;
    if (menuClose) menuClose.hidden = false;
    menuToggle.addEventListener('click', () => {
      if (body.classList.contains('nav-open')) closeMenu();
      else openMenu();
    });
    menuClose?.addEventListener('click', () => closeMenu());
    backdrop?.addEventListener('click', () => closeMenu());
    sidebar.addEventListener('click', event => {
      if (event.target.closest('a[href]')) closeMenu(false);
    });
    mobile.addEventListener('change', () => closeMenu(false));
    document.addEventListener('keydown', event => {
      if (!body.classList.contains('nav-open')) return;
      if (event.key === 'Escape') {
        event.preventDefault();
        closeMenu();
      } else if (event.key === 'Tab') {
        const items = focusable(sidebar);
        const first = items[0];
        const last = items[items.length - 1];
        if (!first) return;
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault(); last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault(); first.focus();
        }
      }
    });
    if (!mobile.matches) {
      const current = sidebar.querySelector('[aria-current="page"], .current');
      if (current) {
        const bounds = sidebar.getBoundingClientRect();
        const position = current.getBoundingClientRect();
        if (position.bottom > bounds.bottom - 40) sidebar.scrollTop += position.bottom - bounds.bottom + 60;
      }
    }
  }

  /* Keep wide mathematical tables readable without moving the whole page. */
  const tables = [];
  article?.querySelectorAll('table').forEach(table => {
    let wrapper = table.parentElement;
    if (!wrapper.classList.contains('table-scroll')) {
      wrapper = document.createElement('div');
      wrapper.className = 'table-scroll';
      table.before(wrapper);
      wrapper.append(table);
    }
    wrapper.setAttribute('role', 'region');
    wrapper.setAttribute('aria-label', table.querySelector('caption')?.textContent.trim() || 'Table; scroll horizontally if needed');
    tables.push(wrapper);
  });
  function updateTables() {
    tables.forEach(wrapper => {
      if (wrapper.scrollWidth > wrapper.clientWidth + 2) wrapper.tabIndex = 0;
      else wrapper.removeAttribute('tabindex');
    });
  }
  updateTables();

  article?.querySelectorAll('h2[id], h3[id], h4[id]').forEach(heading => {
    if (heading.querySelector('.heading-anchor')) return;
    const link = document.createElement('a');
    link.className = 'heading-anchor';
    link.href = '#' + encodeURIComponent(heading.id);
    link.setAttribute('aria-label', 'Link to section: ' + heading.textContent.trim());
    link.textContent = '#';
    heading.append(link);
  });

  /* A small reading indicator; no state is stored. */
  let progressScheduled = false;
  function updateProgress() {
    progressScheduled = false;
    if (!article) return;
    const header = document.querySelector('.site-header');
    const headerHeight = header?.getBoundingClientRect().height || 0;
    const rect = article.getBoundingClientRect();
    const total = Math.max(1, rect.height - window.innerHeight + headerHeight + 24);
    const progress = Math.min(1, Math.max(0, (headerHeight + 24 - rect.top) / total));
    root.style.setProperty('--reading-progress', String(progress));
  }
  function scheduleProgress() {
    if (!progressScheduled) {
      progressScheduled = true;
      requestAnimationFrame(updateProgress);
    }
  }
  window.addEventListener('scroll', scheduleProgress, { passive: true });
  window.addEventListener('resize', () => { updateTables(); scheduleProgress(); }, { passive: true });
  if (article && 'ResizeObserver' in window) new ResizeObserver(() => { updateTables(); scheduleProgress(); }).observe(article);
  scheduleProgress();

  /* Search is loaded only on demand and stays within this course. */
  const dialog = document.querySelector('#course-search');
  const searchInput = document.querySelector('#course-search-input');
  const searchStatus = document.querySelector('#search-status');
  const searchResults = document.querySelector('#search-results');
  const searchButtons = [...document.querySelectorAll('[data-search-open]')];
  if (!dialog || !searchInput || !searchStatus || !searchResults || typeof dialog.showModal !== 'function') return;

  let lastFocused = null;
  let documents = null;
  let indexPromise = null;
  let searchTimer = null;
  let searchVersion = 0;
  const base = new URL('./', document.baseURI);
  const normalize = text => String(text || '').normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase().replace(/\s+/g, ' ').trim();
  const cleanText = text => String(text || '').replace(/\s+/g, ' ').trim();
  const escapeRegex = text => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

  async function loadIndex() {
    if (documents) return documents;
    if (!indexPromise) indexPromise = fetch(new URL('search-index.json', base))
      .then(response => {
        if (!response.ok) throw new Error('Search index unavailable');
        return response.json();
      })
      .then(data => {
        const list = Array.isArray(data) ? data : (data.entries || data.pages || data.documents || []);
        documents = list.flatMap(item => {
          if (!item || !item.title || !item.url) return [];
          let url;
          try { url = new URL(item.url, base); } catch { return []; }
          if (url.origin !== base.origin || !url.pathname.startsWith(base.pathname)) return [];
          const title = cleanText(item.title);
          const text = cleanText(item.text || item.content || '');
          return [{ title, text, url: url.href, normalizedTitle: normalize(title), normalizedText: normalize(text) }];
        });
        return documents;
      })
      .catch(error => { indexPromise = null; throw error; });
    return indexPromise;
  }

  function markedText(text, terms) {
    const fragment = document.createDocumentFragment();
    if (!terms.length) { fragment.append(document.createTextNode(text)); return fragment; }
    const pattern = new RegExp('(' + terms.map(escapeRegex).join('|') + ')', 'gi');
    let previous = 0;
    for (const match of text.matchAll(pattern)) {
      fragment.append(document.createTextNode(text.slice(previous, match.index)));
      const mark = document.createElement('mark');
      mark.textContent = match[0];
      fragment.append(mark);
      previous = match.index + match[0].length;
    }
    fragment.append(document.createTextNode(text.slice(previous)));
    return fragment;
  }

  function excerpt(doc, terms, query) {
    let start = doc.normalizedText.indexOf(query);
    if (start < 0) {
      const positions = terms.map(term => doc.normalizedText.indexOf(term)).filter(position => position >= 0);
      start = positions.length ? Math.min(...positions) : 0;
    }
    start = Math.max(0, start - 65);
    const end = Math.min(doc.text.length, start + 220);
    const snippet = doc.text.slice(start, end);
    return (start ? '…' : '') + snippet + (end < doc.text.length ? '…' : '');
  }

  async function search() {
    const version = ++searchVersion;
    const query = normalize(searchInput.value);
    searchResults.replaceChildren();
    if (query.length < 2) {
      searchStatus.textContent = query ? 'Enter at least two characters.' : 'Search all lectures and reference pages.';
      return;
    }
    searchStatus.textContent = 'Searching…';
    let index;
    try { index = await loadIndex(); }
    catch {
      if (version === searchVersion) searchStatus.textContent = 'Search could not load. You can still browse every lecture using the course contents.';
      return;
    }
    if (version !== searchVersion) return;
    const words = [...new Set(query.match(/[\p{L}\p{N}]+/gu) || [query])].slice(0, 12);
    const hits = [];
    for (const doc of index) {
      const combined = doc.normalizedTitle + ' ' + doc.normalizedText;
      if (!words.every(word => combined.includes(word))) continue;
      let score = doc.normalizedTitle.includes(query) ? 150 : 0;
      if (doc.normalizedText.includes(query)) score += 25;
      for (const word of words) {
        if (doc.normalizedTitle.includes(word)) score += 35;
        let at = doc.normalizedText.indexOf(word);
        let count = 0;
        while (at >= 0 && count < 8) { count++; at = doc.normalizedText.indexOf(word, at + word.length); }
        score += count;
      }
      hits.push({ doc, score });
    }
    hits.sort((a, b) => b.score - a.score || a.doc.title.localeCompare(b.doc.title));
    const shown = hits.slice(0, 12);
    searchStatus.textContent = hits.length
      ? `${hits.length} matching ${hits.length === 1 ? 'page' : 'pages'}${hits.length > shown.length ? `; showing the first ${shown.length}` : ''}.`
      : 'No matching pages. Try a shorter phrase or a different term.';
    for (const { doc } of shown) {
      const li = document.createElement('li');
      const link = document.createElement('a');
      link.className = 'search-result-link';
      link.href = doc.url;
      const title = document.createElement('span');
      title.className = 'search-result-title';
      title.append(markedText(doc.title, words));
      const snippet = document.createElement('span');
      snippet.className = 'search-result-snippet';
      snippet.append(markedText(excerpt(doc, words, query), words));
      link.append(title, snippet);
      li.append(link);
      searchResults.append(li);
    }
  }

  function openSearch() {
    if (dialog.open) return;
    const active = document.activeElement;
    lastFocused = mobile.matches && sidebar?.contains(active) ? menuToggle : active;
    closeMenu(false);
    document.querySelectorAll('.download-menu[open]').forEach(menu => menu.removeAttribute('open'));
    body.classList.add('search-open');
    dialog.showModal();
    searchInput.focus();
    if (searchInput.value) { searchInput.select(); search(); }
  }

  searchButtons.forEach(button => { button.hidden = false; button.addEventListener('click', openSearch); });
  document.querySelector('[data-search-close]')?.addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => {
    body.classList.remove('search-open');
    if (lastFocused?.isConnected) lastFocused.focus();
  });
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
  });
  searchInput.addEventListener('input', () => {
    clearTimeout(searchTimer);
    searchVersion++;
    searchResults.replaceChildren();
    searchTimer = setTimeout(search, 140);
  });
  searchInput.addEventListener('keydown', event => {
    if (event.key === 'Enter') {
      const first = searchResults.querySelector('a');
      if (first) { event.preventDefault(); first.click(); }
    }
  });
  document.addEventListener('keydown', event => {
    const target = event.target;
    const editing = target instanceof HTMLElement && (target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName));
    if ((event.key.toLowerCase() === 'k' && (event.ctrlKey || event.metaKey)) || (event.key === '/' && !editing && !event.ctrlKey && !event.metaKey && !event.altKey)) {
      event.preventDefault(); openSearch();
    }
    if (event.key === 'Escape') document.querySelectorAll('.download-menu[open]').forEach(menu => menu.removeAttribute('open'));
  });
  document.addEventListener('click', event => {
    if (!event.target.closest('.download-menu')) document.querySelectorAll('.download-menu[open]').forEach(menu => menu.removeAttribute('open'));
  });
})();
