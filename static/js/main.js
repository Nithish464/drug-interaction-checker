/**
 * RxGraph — Drug Interaction Knowledge Graph
 * Frontend JS: autocomplete, interaction checker, vis-network graph rendering
 */

/* ── Globals ──────────────────────────────────────────── */
const $ = id => document.getElementById(id);
const inputA  = $('inputA');
const inputB  = $('inputB');
const suggestA = $('suggestA');
const suggestB = $('suggestB');
const checkBtn = $('checkBtn');
const resultBody = $('resultBody');
const classFilter = $('classFilter');
const resetGraphBtn = $('resetGraphBtn');

let resolvedA = null;   // { id, name, drug_class }
let resolvedB = null;
let network   = null;
let allData   = { nodes: null, edges: null };

/* ── Debounce ─────────────────────────────────────────── */
function debounce(fn, ms) {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
}

/* ── Stats bar ────────────────────────────────────────── */
async function loadStats() {
  try {
    const s = await fetch('/api/stats').then(r => r.json());
    $('statDrugs').textContent        = s.drug_count;
    $('statInteractions').textContent = s.interaction_count;

    // Populate class filter
    classFilter.innerHTML = '<option value="">Full graph</option>';
    for (const cls of s.drug_classes) {
      const o = document.createElement('option');
      o.value = cls; o.textContent = cls;
      classFilter.appendChild(o);
    }
  } catch(e) { console.warn('stats fetch failed', e); }
}

/* ── Autocomplete ─────────────────────────────────────── */
function attachAutocomplete(input, suggest, onResolve) {
  let activeIdx = -1;
  let latestSuggestions = [];

  const clear = () => {
    suggest.innerHTML = '';
    suggest.classList.remove('is-open');
    activeIdx = -1;
    latestSuggestions = [];
  };

  const open = items => {
    latestSuggestions = items;
    suggest.innerHTML = '';
    activeIdx = -1;
    items.forEach((item, i) => {
      const div = document.createElement('div');
      div.className = 'suggest__item';
      div.setAttribute('role', 'option');
      div.innerHTML = `
        <span class="suggest__name">${escHtml(item.name)}</span>
        <span class="suggest__class">${escHtml(item.drug_class)}</span>`;
      div.addEventListener('mousedown', e => {
        e.preventDefault();
        select(item);
      });
      suggest.appendChild(div);
    });
    suggest.classList.toggle('is-open', items.length > 0);
  };

  const select = item => {
    input.value = item.name;
    input.classList.add('field__input--resolved');
    onResolve(item);
    clear();
  };

  const fetch_ = debounce(async q => {
    if (q.length < 2) { clear(); return; }
    try {
      const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
      const items = await res.json();
      open(items);
    } catch(e) { clear(); }
  }, 160);

  input.addEventListener('input', () => {
    input.classList.remove('field__input--resolved');
    onResolve(null);
    fetch_(input.value.trim());
  });

  input.addEventListener('keydown', e => {
    const items = suggest.querySelectorAll('.suggest__item');
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      activeIdx = Math.min(activeIdx + 1, items.length - 1);
      items.forEach((el, i) => el.setAttribute('aria-selected', i === activeIdx));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      activeIdx = Math.max(activeIdx - 1, -1);
      items.forEach((el, i) => el.setAttribute('aria-selected', i === activeIdx));
    } else if (e.key === 'Enter') {
      if (activeIdx >= 0 && latestSuggestions[activeIdx]) {
        select(latestSuggestions[activeIdx]);
      } else if (resolvedA && resolvedB) {
        doCheck();
      }
    } else if (e.key === 'Escape') {
      clear();
    }
  });

  document.addEventListener('click', e => {
    if (!input.contains(e.target) && !suggest.contains(e.target)) clear();
  });
}

attachAutocomplete(inputA, suggestA, item => { resolvedA = item; });
attachAutocomplete(inputB, suggestB, item => { resolvedB = item; });

/* ── Interaction check ────────────────────────────────── */
checkBtn.addEventListener('click', doCheck);

async function doCheck() {
  const a = resolvedA ? resolvedA.id : inputA.value.trim();
  const b = resolvedB ? resolvedB.id : inputB.value.trim();

  if (!a || !b) {
    flashHint('Please enter both drugs before checking.'); return;
  }

  checkBtn.disabled = true;
  resultBody.innerHTML = `<div class="empty-state"><div class="spinner"></div><p>Checking interaction…</p></div>`;

  try {
    const res = await fetch(`/api/check?a=${encodeURIComponent(a)}&b=${encodeURIComponent(b)}`);
    const data = await res.json();
    renderResult(data);
    if (data.visualization) renderGraph(data.visualization, [data.drug_a?.id, data.drug_b?.id]);
  } catch(e) {
    resultBody.innerHTML = `<div class="empty-state"><p>Network error. Is the server running?</p></div>`;
  } finally {
    checkBtn.disabled = false;
  }
}

/* ── Result renderer ──────────────────────────────────── */
function renderResult(d) {
  if (d.status === 'error') {
    resultBody.innerHTML = `
      <div class="empty-state fade-in">
        ${warningIcon()}
        <p>${escHtml(d.message)}</p>
      </div>`;
    return;
  }

  if (d.status === 'same_drug') {
    resultBody.innerHTML = `
      <div class="empty-state fade-in">
        ${warningIcon()}
        <p>Both fields refer to the same drug (${escHtml(d.drug?.name || '')}).</p>
      </div>`;
    return;
  }

  const duoHtml = d.drug_a && d.drug_b ? `
    <div class="drug-duo">
      <div class="drug-pill">
        <div class="drug-pill__name">${escHtml(d.drug_a.name)}</div>
        <div class="drug-pill__class">${escHtml(d.drug_a.drug_class)}</div>
      </div>
      <div class="drug-duo__arrow">
        <svg viewBox="0 0 24 24" width="18" height="18"><path d="M5 12h14M14 7l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
      </div>
      <div class="drug-pill">
        <div class="drug-pill__name">${escHtml(d.drug_b.name)}</div>
        <div class="drug-pill__class">${escHtml(d.drug_b.drug_class)}</div>
      </div>
    </div>` : '';

  if (d.status === 'direct') {
    const sev = d.severity;
    resultBody.innerHTML = `
      <div class="result-card fade-in">
        ${duoHtml}
        <div class="severity-strip severity-strip--${sev}">
          <div class="sev-badge">${sevIcon(sev)}</div>
          <div class="sev-info">
            <div class="sev-label">${cap(sev)} interaction</div>
            <div class="sev-mechanism">${escHtml(d.mechanism)}</div>
          </div>
          <span class="sev-tag sev-tag--${sev}">${sev.toUpperCase()}</span>
        </div>
        <div class="info-block">
          <div class="info-block__head">Clinical explanation</div>
          <div class="info-block__body">${escHtml(d.explanation)}</div>
        </div>
        <div class="info-block">
          <div class="info-block__head">Recommendation</div>
          <div class="info-block__body">${escHtml(d.recommendation)}</div>
        </div>
      </div>`;
    return;
  }

  if (d.status === 'indirect') {
    const bridges = d.bridges.map(b => `
      <div class="bridge-item">
        <span class="bridge-dot"></span>
        <span class="bridge-text">
          Both interact with <strong>${escHtml(b.via_drug.name)}</strong>
          (<span class="sev-tag sev-tag--${b.edge_a_severity}">${b.edge_a_severity}</span>
          / <span class="sev-tag sev-tag--${b.edge_b_severity}">${b.edge_b_severity}</span>)
        </span>
      </div>`).join('');

    resultBody.innerHTML = `
      <div class="result-card fade-in">
        ${duoHtml}
        <div class="severity-strip severity-strip--indirect">
          <div class="sev-badge">${infoIcon()}</div>
          <div class="sev-info">
            <div class="sev-label">Indirect caution</div>
            <div class="sev-mechanism">No direct interaction found, but shared interaction bridges identified</div>
          </div>
        </div>
        <div class="info-block">
          <div class="info-block__head">Shared interaction bridges (graph analysis)</div>
          <div class="bridges">${bridges}</div>
        </div>
        <div class="info-block">
          <div class="info-block__body">
            No direct pharmacokinetic or pharmacodynamic interaction between these two drugs is
            in the database. However, both share significant interactions with the drug(s) listed
            above — clinicians may want to keep this context in mind when managing polypharmacy.
          </div>
        </div>
      </div>`;
    return;
  }

  if (d.status === 'none_known') {
    resultBody.innerHTML = `
      <div class="result-card fade-in">
        ${duoHtml}
        <div class="severity-strip severity-strip--none">
          <div class="sev-badge">${checkIcon()}</div>
          <div class="sev-info">
            <div class="sev-label" style="color:var(--teal)">No known interaction</div>
            <div class="sev-mechanism">No direct or indirect bridge found in this database</div>
          </div>
        </div>
        <div class="info-block">
          <div class="info-block__body">
            This combination has no documented interaction in the demo dataset.
            Always verify with a clinical reference such as Lexicomp, Micromedex, or a pharmacist
            before assuming safety — especially for drugs added to treatment in unusual combinations.
          </div>
        </div>
      </div>`;
    return;
  }

  resultBody.innerHTML = `<div class="empty-state"><p>Unexpected response from server.</p></div>`;
}

/* ── Network graph ────────────────────────────────────── */
const SEV_COLORS = { major: '#FF4757', moderate: '#F5A623', minor: '#34D399' };
const NODE_BASE  = '#1A2440';
const NODE_HL    = '#00D4C8';

function renderGraph(vizData, highlightIds) {
  const canvas = $('networkCanvas');

  // Build vis-network datasets
  const nodes = new vis.DataSet(vizData.nodes.map(n => ({
    id: n.id,
    label: n.label,
    title: n.drug_class,
    color: {
      background: n.highlight ? NODE_HL : NODE_BASE,
      border:     n.highlight ? '#00F0E2' : '#3A4F78',
      highlight:  { background: '#233055', border: NODE_HL },
      hover:      { background: '#233055', border: NODE_HL },
    },
    font: {
      color: n.highlight ? '#080C14' : '#A8BDD6',
      size: n.highlight ? 13 : 11,
      face: 'Inter',
      bold: { color: '#080C14', size: 13 },
    },
    size: n.highlight ? 22 : 14,
    borderWidth: n.highlight ? 2 : 1,
    shadow: n.highlight ? { enabled: true, color: 'rgba(0,212,200,0.45)', size: 16 } : false,
  })));

  const edges = new vis.DataSet(vizData.edges.map(e => ({
    from: e.from, to: e.to,
    color: {
      color:     SEV_COLORS[e.severity] || '#3A4F78',
      highlight: '#FFFFFF',
      hover:     '#FFFFFF',
      opacity:   0.75,
    },
    width: e.severity === 'major' ? 2.5 : e.severity === 'moderate' ? 1.8 : 1.2,
    title: `${cap(e.severity)}: ${e.mechanism}`,
    smooth: { type: 'curvedCW', roundness: 0.15 },
    shadow: e.severity === 'major' ? { enabled: true, color: 'rgba(255,71,87,0.35)', size: 8 } : false,
  })));

  const options = {
    physics: {
      enabled: true,
      solver: 'forceAtlas2Based',
      forceAtlas2Based: {
        gravitationalConstant: -55,
        centralGravity: 0.015,
        springLength: 110,
        springConstant: 0.05,
        damping: 0.42,
        avoidOverlap: 0.6,
      },
      stabilization: { iterations: 180, updateInterval: 20 },
    },
    interaction: {
      hover: true,
      tooltipDelay: 150,
      navigationButtons: false,
      keyboard: false,
    },
    nodes: { shape: 'dot' },
    edges: { arrows: { to: { enabled: false } } },
    background: 'transparent',
  };

  if (network) network.destroy();
  network = new vis.Network(canvas, { nodes, edges }, options);

  // Dim physics after stabilize
  network.on('stabilized', () => {
    network.setOptions({ physics: { enabled: false } });
  });
}

async function loadFullGraph() {
  try {
    const data = await fetch('/api/graph').then(r => r.json());
    renderGraph(data, []);
  } catch(e) { console.warn('graph load failed', e); }
}

/* ── Class filter ─────────────────────────────────────── */
classFilter.addEventListener('change', async () => {
  const cls = classFilter.value;
  if (!cls) { loadFullGraph(); return; }
  try {
    const data = await fetch(`/api/graph/class/${encodeURIComponent(cls)}`).then(r => r.json());
    if (!data.nodes.length) { loadFullGraph(); return; }
    renderGraph(data, []);
  } catch(e) { loadFullGraph(); }
});

resetGraphBtn.addEventListener('click', () => {
  classFilter.value = '';
  loadFullGraph();
  resultBody.innerHTML = `
    <div class="empty-state">
      ${clockIcon()}
      <p>Run a check above to see severity, mechanism, and clinical notes here.</p>
    </div>`;
  resolvedA = null; resolvedB = null;
  inputA.value = ''; inputB.value = '';
  inputA.classList.remove('field__input--resolved');
  inputB.classList.remove('field__input--resolved');
});

/* ── Hint flash ───────────────────────────────────────── */
function flashHint(msg) {
  const hint = $('consoleHint');
  const orig = hint.textContent;
  hint.textContent = msg;
  hint.style.color = 'var(--amber)';
  setTimeout(() => { hint.textContent = orig; hint.style.color = ''; }, 3000);
}

/* ── Icon helpers ─────────────────────────────────────── */
const escHtml = s => String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const cap = s => s.charAt(0).toUpperCase() + s.slice(1);

function sevIcon(sev) {
  const c = sev === 'major' ? 'var(--red)' : sev === 'moderate' ? 'var(--amber)' : 'var(--green)';
  return sev === 'major'
    ? `<svg viewBox="0 0 24 24" width="22" height="22" style="color:${c}"><path d="M12 9v4m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>`
    : sev === 'moderate'
    ? `<svg viewBox="0 0 24 24" width="22" height="22" style="color:${c}"><path d="M13 16h-1v-4h-1m1-4h.01M12 22a10 10 0 110-20 10 10 0 010 20z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>`
    : `<svg viewBox="0 0 24 24" width="22" height="22" style="color:${c}"><path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
}
function infoIcon() {
  return `<svg viewBox="0 0 24 24" width="22" height="22" style="color:var(--amber)"><path d="M13 16h-1v-4h-1m1-4h.01M12 22a10 10 0 110-20 10 10 0 010 20z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>`;
}
function checkIcon() {
  return `<svg viewBox="0 0 24 24" width="22" height="22" style="color:var(--teal)"><path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
}
function warningIcon() {
  return `<svg viewBox="0 0 24 24" width="36" height="36" style="color:var(--amber);opacity:0.7"><path d="M12 9v4m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
}
function clockIcon() {
  return `<svg viewBox="0 0 48 48" width="40" height="40" aria-hidden="true" style="opacity:0.4"><circle cx="24" cy="24" r="19" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M24 14v12l8 6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>`;
}

/* ── Boot ─────────────────────────────────────────────── */
(async () => {
  await loadStats();
  await loadFullGraph();
})();
