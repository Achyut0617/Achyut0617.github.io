// Project cards: load data/projects.json, then sync live with GitHub.
(() => {
  const USER = 'Achyut0617';
  const RAW = `https://raw.githubusercontent.com/${USER}/${USER}.github.io/main/`;
  const API = 'https://api.github.com';
  const LANG = { Python: '#3572A5', 'Jupyter Notebook': '#DA5B0B', JavaScript: '#F1E05A', TypeScript: '#3178C6',
    Rust: '#DEA584', Java: '#B07219', Cuda: '#76B900', 'C++': '#F34B7D', C: '#8D9CA8', HTML: '#E34C26',
    CSS: '#663399', Shell: '#89E051', Makefile: '#427819', Dockerfile: '#384D54', PowerShell: '#5391FE' };
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const ago = iso => {
    if (!iso) return '';
    const s = (Date.now() - new Date(iso)) / 1000;
    if (s < 90) return 'just now';
    const units = [[60, 'min'], [3600, 'h'], [86400, 'd'], [2592000, 'mo'], [31536000, 'y']];
    let u = units[0];
    for (const x of units) if (s >= x[0]) u = x;
    return `${Math.floor(s / u[0])} ${u[1]} ago`;
  };

  const isLLM = p => p.generated_by && p.generated_by !== 'readme-mapper';
  const model = p => (p.generated_by || '').split(':').slice(1).join(':') || 'an LLM';
  let data = null, filter = 'all', sort = 'featured', query = '';

  async function getJSON(url) {
    const r = await fetch(url, { cache: 'no-cache' });
    if (!r.ok) throw new Error(r.status);
    return r.json();
  }
  async function load() {
    try { return await getJSON(RAW + 'data/projects.json'); }     // newest commit on main
    catch { return getJSON('data/projects.json'); }                // same file via Pages
  }

  function chips() {
    const counts = { all: data.projects.length };
    data.projects.forEach(p => counts[p.category] = (counts[p.category] || 0) + 1);
    const cats = [['all', 'All'], ...Object.entries(data.categories)].filter(([k]) => counts[k]);
    $('chips').innerHTML = cats.map(([k, label]) =>
      `<button type="button" data-f="${k}" aria-pressed="${k === filter}">${esc(label)}<span class="n">${counts[k]}</span></button>`).join('');
    $('chips').querySelectorAll('button').forEach(b => b.onclick = () => { filter = b.dataset.f; chips(); render(); syncURL(); });
  }

  function card(p) {
    const fields = new Set(data.card_fields);
    const feature = p.featured && sort === 'featured' && filter === 'all' && data.projects.indexOf(p) < 2;
    const cat = data.categories[p.category] || '';
    const pipe = fields.has('pipeline') && p.pipeline?.length
      ? `<div class="chain" aria-label="Pipeline">${p.pipeline.map((s, i) => `${i ? '<i>›</i>' : ''}<span>${esc(s)}</span>`).join('')}</div>` : '';
    const metrics = fields.has('metrics') && p.metrics?.length
      ? `<div class="metrics">${p.metrics.map(m => `<div class="metric"><b>${esc(m.value)}</b><span>${esc(m.label)}</span></div>`).join('')}</div>` : '';
    const langs = fields.has('languages') && p.languages?.length
      ? `<div class="langbar" aria-hidden="true">${p.languages.map(l => `<i style="width:${l.pct}%;background:${LANG[l.name] || '#5E7384'}"></i>`).join('')}</div>
         <div class="langs">${p.languages.slice(0, 4).map(l => `<span><i style="background:${LANG[l.name] || '#5E7384'}"></i>${esc(l.name)} ${l.pct}%</span>`).join('')}</div>` : '';
    const stats = `<div class="stats">
        ${p.commits ? `<span><b>${p.commits}</b> commits</span>` : ''}
        ${p.files ? `<span><b>${p.files}</b> files</span>` : ''}
        ${p.stars ? `<span><b>${p.stars}</b> ★</span>` : ''}
        ${p.release ? `<span>release <b>${esc(p.release.tag)}</b></span>` : ''}
        ${p.pushed_at ? `<span>pushed <b data-pushed="${esc(p.name)}">${ago(p.pushed_at)}</b></span>` : ''}
      </div>`;
    const specs = fields.has('specs') && p.specs?.length
      ? `<dl>${p.specs.map(s => `<div><dt>${esc(s.label)}</dt><dd>${esc(s.value)}</dd></div>`).join('')}</dl>` : '';
    const stack = fields.has('stack') && p.stack?.length ? `<p class="stack">${p.stack.map(esc).join(' · ')}</p>` : '';
    const commits = fields.has('activity') && p.recent_commits?.length
      ? `<ul class="commits" aria-label="Latest commits">${p.recent_commits.map(c =>
          `<li><code>${esc(c.sha)}</code><a href="${esc(c.url)}" target="_blank" rel="noopener">${esc(c.message)}</a> · ${ago(c.date)}</li>`).join('')}</ul>` : '';
    const hw = p.hardware && !(p.specs || []).some(s => /runs on/i.test(s.label)) ? `<div><dt>Runs on</dt><dd>${esc(p.hardware)}</dd></div>` : '';
    const detail = `<div class="specs" id="specs-${esc(p.name)}"><div>${specs.replace('</dl>', hw + '</dl>')}${stack}${commits}</div></div>`;
    const links = `<div class="links">
        ${fields.has('doc') && !p.isNew ? `<a class="btn small go" href="project.html?p=${encodeURIComponent(p.name)}">AETHER doc</a>
          <span class="docsrc" title="${isLLM(p) ? 'Full 15-stage doc written by ' + model(p) + ' from the repository' : 'Doc assembled from the README; the full version is written on the next sync'}">${isLLM(p) ? 'full doc' : 'from README'}</span>` : ''}
        <a class="btn small" href="${esc(p.url)}" target="_blank" rel="noopener">Code</a>
        ${p.homepage ? `<a class="btn small" href="${esc(p.homepage)}" target="_blank" rel="noopener">Live</a>` : ''}
      </div>`;
    const status = p.isNew ? 'new' : p.status;
    const head = `<div class="meta"><span>${esc(cat)}</span><span class="status ${esc(status)}">${esc(status)}</span></div>
      <h3>${esc(p.title)}</h3>
      ${fields.has('tagline') ? `<p class="tagline">${esc(p.tagline)}</p>` : ''}
      ${feature && p.summary ? `<p class="summary">${esc(p.summary)}</p>` : ''}`;
    const toggle = feature ? '' :
      `<button type="button" class="specs-toggle" aria-expanded="false" aria-controls="specs-${esc(p.name)}">Spec sheet</button>`;
    const body = feature
      ? `<div>${head}${pipe}${metrics}${langs}${stats}${links}</div><div class="side">${detail}</div>`
      : `${head}${pipe}${metrics}${langs}${stats}${toggle}${detail}${links}`;
    return `<article class="card${feature ? ' feature' : ''}" id="p-${esc(p.name)}" data-name="${esc(p.name)}" data-k="${esc(p.category)}"><span class="glare" aria-hidden="true"></span>${body}</article>`;
  }

  function ordered() {
    const list = [...data.projects];
    if (sort === 'recent') list.sort((a, b) => new Date(b.pushed_at || 0) - new Date(a.pushed_at || 0));
    if (sort === 'commits') list.sort((a, b) => (b.commits || 0) - (a.commits || 0));
    const words = query.toLowerCase().split(/\s+/).filter(Boolean);
    const text = p => [p.title, p.name, p.tagline, p.summary, ...(p.stack || []), ...(p.pipeline || []),
      ...(p.specs || []).map(s => s.label + ' ' + s.value), p.hardware].join(' ').toLowerCase();
    return list.filter(p => (filter === 'all' || p.category === filter) && words.every(w => text(p).includes(w)));
  }

  function render() {
    const list = ordered();
    $('cards').innerHTML = list.length ? list.map(card).join('')
      : `<p class="empty">No project matches “${esc(query)}”. Try a tool name such as TensorRT, Qdrant or CUDA.</p>`;
    $('cards').querySelectorAll('.card').forEach(wire);
  }

  // Gestures: tilt toward the pointer, glare follows it, tap to open the spec sheet,
  // the pipeline lights step by step when a card opens, arrow keys move between cards.
  function wire(el) {
    const steps = [...el.querySelectorAll('.chain span')];
    let timer = null;
    const light = () => {
      if (reduce || !steps.length) return;
      clearInterval(timer);
      let i = 0;
      steps.forEach(s => s.classList.remove('lit'));
      timer = setInterval(() => {
        steps.forEach((s, j) => s.classList.toggle('lit', j === i));
        if (++i > steps.length) { clearInterval(timer); steps.forEach(s => s.classList.remove('lit')); }
      }, 260);
    };
    if (fine && !reduce) {
      el.addEventListener('pointermove', e => {
        const r = el.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        el.style.transform = `rotateX(${(0.5 - y) * 4}deg) rotateY(${(x - 0.5) * 5}deg)`;
        el.style.setProperty('--gx', `${x * 100}%`); el.style.setProperty('--gy', `${y * 100}%`);
      });
      el.addEventListener('pointerleave', () => { el.style.transform = ''; });
      el.addEventListener('pointerenter', light);
    }
    const btn = el.querySelector('.specs-toggle');
    const toggle = () => {
      if (!btn) return;
      const open = el.classList.toggle('open');
      btn.setAttribute('aria-expanded', String(open));
      btn.textContent = open ? 'Hide spec sheet' : 'Spec sheet';
      if (open) light();
    };
    if (btn) btn.addEventListener('click', e => { e.stopPropagation(); toggle(); });
    el.addEventListener('click', e => { if (!e.target.closest('a, button')) toggle(); });
  }
  $('cards').addEventListener('keydown', e => {
    if (!['ArrowRight', 'ArrowDown', 'ArrowLeft', 'ArrowUp'].includes(e.key)) return;
    const focusables = [...$('cards').querySelectorAll('.card')].map(c => c.querySelector('.specs-toggle, a'));
    const i = focusables.indexOf(document.activeElement);
    if (i < 0) return;
    e.preventDefault();
    const n = focusables[Math.max(0, Math.min(focusables.length - 1, i + (['ArrowRight', 'ArrowDown'].includes(e.key) ? 1 : -1)))];
    n?.focus(); n?.closest('.card')?.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' });
  });
  $('search').addEventListener('input', e => { query = e.target.value.trim(); render(); syncURL(); });
  $('sort').addEventListener('change', e => { sort = e.target.value; render(); syncURL(); });

  // Shareable state: ?filter=edge&sort=recent&q=jetson#p-revivo
  function syncURL() {
    const u = new URL(location);
    [['filter', filter, 'all'], ['sort', sort, 'featured'], ['q', query, '']].forEach(([k, v, d]) =>
      v && v !== d ? u.searchParams.set(k, v) : u.searchParams.delete(k));
    history.replaceState(null, '', u);
  }
  function readURL() {
    const q = new URLSearchParams(location.search);
    filter = q.get('filter') || 'all'; sort = q.get('sort') || 'featured'; query = q.get('q') || '';
    $('sort').value = sort; $('search').value = query;
  }
  function openFromHash() {
    const m = location.hash.match(/^#p-(.+)$/);
    if (!m) return;
    const el = [...$('cards').querySelectorAll('.card')].find(c => c.dataset.name === decodeURIComponent(m[1]));
    if (!el) return;
    if (!el.classList.contains('open') && el.querySelector('.specs-toggle')) el.querySelector('.specs-toggle').click();
    el.scrollIntoView({ block: 'center' });
  }
  addEventListener('hashchange', openFromHash);

  // Live layer: on every visit, ask GitHub for fresh push times, stars and any brand-new repo.
  async function live() {
    try {
      const repos = await getJSON(`${API}/users/${USER}/repos?per_page=100&sort=pushed`);
      const known = new Map(data.projects.map(p => [p.name.toLowerCase(), p]));
      const excluded = new Set((data.known_excluded || []).map(s => s.toLowerCase()));
      const forks = new Set((data.included_forks || []).map(s => s.toLowerCase()));
      let added = 0;
      repos.forEach(r => {
        const p = known.get(r.name.toLowerCase());
        if (p) { p.pushed_at = r.pushed_at; p.stars = r.stargazers_count; return; }
        if (!data.show_new_repos_automatically || excluded.has(r.name.toLowerCase()) || (r.fork && !forks.has(r.name.toLowerCase()))) return;
        data.projects.push({ name: r.name, title: r.name.replace(/[-_]+/g, ' '), url: r.html_url, homepage: r.homepage,
          category: 'ai', status: 'new', isNew: true, tagline: r.description || 'New repository. Its spec sheet and AETHER doc are generated on the next sync.',
          pipeline: [], specs: [], metrics: [], stack: r.language ? [r.language] : [], languages: [],
          stars: r.stargazers_count, pushed_at: r.pushed_at, recent_commits: [] });
        added++;
      });
      const latest = repos.find(r => !excluded.has(r.name.toLowerCase()) && (!r.fork || forks.has(r.name.toLowerCase())));
      $('sync').classList.add('live');
      $('sync-text').innerHTML = `Live from GitHub · data built <b>${ago(data.generated_at)}</b>` +
        (latest ? ` · last push <b>${esc(latest.name)}</b> ${ago(latest.pushed_at)}` : '') +
        (added ? ` · <b>${added}</b> new repo${added > 1 ? 's' : ''}` : '');
      chips(); render();
    } catch {
      $('sync-text').innerHTML = `Data built <b>${ago(data.generated_at)}</b> · live check unavailable right now`;
    }
  }

  function feed() {
    const a = (data.activity || []).slice(0, 4);
    $('feed').textContent = a.map(c => `${c.repo}: ${c.message}`).join('   ·   ');
  }

  load().then(d => {
    data = d;
    $('sync-text').innerHTML = `${data.projects.length} projects · data built <b>${ago(data.generated_at)}</b>`;
    readURL(); chips(); render(); feed(); openFromHash(); live();
  }).catch(() => {
    $('sync-text').textContent = 'Could not load projects. See them on GitHub.';
  });
})();
