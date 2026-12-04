// AETHER document reader: project.html?p=<repo>
(async () => {
  const USER = 'Achyut0617';
  const RAW = `https://raw.githubusercontent.com/${USER}/${USER}.github.io/main/`;
  const name = new URLSearchParams(location.search).get('p') || '';
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const get = async (path, type) => {
    for (const base of [RAW, '']) {
      try { const r = await fetch(base + path, { cache: 'no-cache' }); if (r.ok) return type === 'json' ? r.json() : r.text(); } catch {}
    }
    throw new Error('not found');
  };

  let data;
  try { data = await get('data/projects.json', 'json'); } catch { $('doc').innerHTML = '<p>Could not load project data.</p>'; return; }
  const p = data.projects.find(x => x.name.toLowerCase() === name.toLowerCase());
  if (!p) { $('doc-title').textContent = 'Project not found'; $('doc').innerHTML = '<p><a href="index.html#projects">Back to all projects</a></p>'; return; }

  document.title = `${p.title} · AETHER doc · Achyut Yesare`;
  $('doc-title').textContent = p.title;
  $('doc-tagline').textContent = p.tagline || '';
  $('doc-links').innerHTML = `<a class="btn small" href="${esc(p.url)}" target="_blank" rel="noopener">Code on GitHub</a>` +
    (p.homepage ? `<a class="btn small" href="${esc(p.homepage)}" target="_blank" rel="noopener">Live</a>` : '') +
    (p.release ? `<a class="btn small" href="${esc(p.release.url)}" target="_blank" rel="noopener">Release ${esc(p.release.tag)}</a>` : '') +
    `<button type="button" class="btn small" id="print">Save as PDF</button>`;
  $('print').addEventListener('click', () => print());
  const specs = [...(p.metrics || []).map(m => ({ label: m.label, value: m.value })), ...(p.specs || [])];
  if (p.hardware) specs.push({ label: 'Runs on', value: p.hardware });
  $('doc-specs').innerHTML = specs.map(s => `<div><dt>${esc(s.label)}</dt><dd>${esc(s.value)}</dd></div>`).join('');
  const gb = p.generated_by || 'readme-mapper';
  const by = gb !== 'readme-mapper' ? `written by ${gb.split(':').slice(1).join(':')} (${gb.split(':')[0] === 'github' ? 'GitHub Models' : gb.split(':')[0]}) from the repository, numbers checked against it` : 'assembled from the README';
  $('doc-gen').textContent = `Document ${by} · data built ${new Date(data.generated_at).toLocaleString()}`;

  let md;
  try { md = await get(p.doc || `data/docs/${p.name}.md`); } catch { md = '_No document yet. It is generated on the next sync._'; }
  const html = (window.marked && window.DOMPurify)
    ? DOMPurify.sanitize(marked.parse(md, { gfm: true }))
    : `<pre style="white-space:pre-wrap">${esc(md)}</pre>`;
  const doc = $('doc');
  doc.innerHTML = html;

  // Mermaid blocks
  doc.querySelectorAll('pre code.language-mermaid').forEach(code => {
    const div = document.createElement('div');
    div.className = 'mermaid';
    div.textContent = code.textContent;
    code.parentElement.replaceWith(div);
  });
  if (window.mermaid) try {
    mermaid.initialize({ startOnLoad: false, theme: 'dark', securityLevel: 'strict',
      themeVariables: { primaryColor: '#1B2C3A', primaryTextColor: '#E6EEF2', lineColor: '#63C7D6', primaryBorderColor: '#34506a', fontFamily: 'IBM Plex Sans' } });
    await mermaid.run({ querySelector: '.mermaid' });
  } catch {}

  // Stage navigation
  const heads = [...doc.querySelectorAll('h2')];
  heads.forEach((h, i) => {
    h.id = 'stage-' + (i + 1);
    const a = document.createElement('a');
    a.href = '#' + h.id; a.className = 'anchor'; a.textContent = '#';
    a.setAttribute('aria-label', 'Copy link to this stage');
    a.addEventListener('click', () => navigator.clipboard?.writeText(location.href.split('#')[0] + '#' + h.id));
    h.appendChild(a);
  });

  // Reading progress
  const bar = document.createElement('div');
  bar.className = 'progress'; bar.setAttribute('aria-hidden', 'true');
  document.body.appendChild(bar);
  const onScroll = () => {
    const r = doc.getBoundingClientRect();
    const done = Math.min(1, Math.max(0, -r.top / Math.max(1, r.height - innerHeight)));
    bar.style.transform = `scaleX(${done})`;
  };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  if (location.hash) document.querySelector(location.hash)?.scrollIntoView();
  $('toc').innerHTML = '<p>AETHER stages</p>' + heads.map(h => `<a href="#${h.id}">${esc(h.textContent.replace(/#$/, ''))}</a>`).join('');
  const links = [...$('toc').querySelectorAll('a')];
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) links.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id));
  }), { rootMargin: '-20% 0px -70% 0px' });
  heads.forEach(h => io.observe(h));
})();
