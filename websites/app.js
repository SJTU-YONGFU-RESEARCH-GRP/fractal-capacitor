// MOMCAP Interactive Benchmark & Discovery Platform

let DATA = null;
let dbSize = 20;
let dbSort = { key: 'density', dir: -1 };
let compareList = [];

let paretoDs = 'all';
let paretoY = 'q_5ghz';
let paretoXScale = 'linear';
let paretoYScale = 'log';
let paretoOnly = false;
let paretoMode = '3d';
let paretoMinDens = 0.0;
let paretoMinQ = 0;
let paretoMinCsub = 0;

let scaleMetric = 'density';
let scaleSet = 'key';
let scaleXScale = 'linear';
let scaleYScale = 'linear';
let brkSize = 10;
let brkSet = 'key';

const chartZoom = { pareto: 1.0, scaling: 1.0, breakdown: 1.0 };

const FAMILY_COLORS = {
  'AI Declarative IR': '#22bfd7',
  'Parallel & Vernier Combs': '#8275e8',
  'Woven & 3D Lattices': '#0d9488',
  'Space-Filling Curves & Trees': '#f38469',
  'Symmetric Spirals': '#f38469',
};

const SCALING_PALETTE = [
  '#151b20', '#22bfd7', '#f38469', '#8275e8', '#0d9488', '#ffc83e', '#b7df69', '#d946ef',
  '#ef4444', '#3b82f6', '#10b981', '#f97316', '#6366f1', '#14b8a6', '#eab308', '#ec4899'
];

async function init() {
  const res = await fetch('data/momcap_data.json?v=2');
  DATA = await res.json();
  setupTabs();
  setupDatabaseControls();
  setupGalleryControls();
  setupBenchmarkControls();
  setupModals();

  renderDatabase();
  renderGallery();
  renderPareto();
  renderScaling();
  renderBreakdown();
  fetchGithubStars();
}

async function fetchGithubStars() {
  try {
    const r = await fetch('https://api.github.com/repos/SJTU-YONGFU-RESEARCH-GRP/fractal-capacitor');
    if (r.ok) {
      const d = await r.json();
      const el = document.getElementById('github-star-count');
      if (el && typeof d.stargazers_count === 'number') el.textContent = d.stargazers_count;
    }
  } catch (_) { }
}

window.setZoom = function (key, delta) {
  chartZoom[key] = delta === 0 ? 1.0 : Math.min(2.5, Math.max(0.5, chartZoom[key] + delta));
  document.getElementById(`${key}-zoom-lbl`).textContent = `${Math.round(chartZoom[key] * 100)}%`;
  const svg = document.querySelector(`#${key}-chart svg`);
  if (svg) {
    const baseW = Number(svg.getAttribute('data-base-w') || 820);
    svg.style.width = `${Math.round(baseW * chartZoom[key])}px`;
    svg.style.maxWidth = 'none';
  }
};

function applyZoomStyle(key, baseW) {
  const z = chartZoom[key];
  if (z === 1.0) return `max-width:${baseW}px; width:100%;`;
  return `width:${Math.round(baseW * z)}px; max-width:none;`;
}

function getDisplayName(topology) {
  return (DATA && DATA.display_names && DATA.display_names[topology]) || topology;
}

function getLayoutImage(topology) {
  const fname = `3L_${topology}_20um.png`;
  if (DATA && DATA.available_images && DATA.available_images.includes(fname)) {
    return `assets/images/${fname}?v=3`;
  }
  return null;
}

window.showHoverPreview = function (topology, ev, subtitle) {
  const box = document.getElementById('hover-preview');
  const img = getLayoutImage(topology);
  if (!img) {
    box.style.display = 'none';
    return;
  }
  const dname = getDisplayName(topology);
  box.innerHTML = `
    <img src="${img}" alt="${dname} 4-panel layout">
    <div class="hover-preview-meta">
      <div class="hover-preview-title">${dname}</div>
      ${subtitle ? `<div class="mono" style="opacity:0.85;">${subtitle}</div>` : ''}
    </div>
  `;
  box.style.display = 'block';
  moveHoverPreview(ev);
};

window.moveHoverPreview = function (ev) {
  const box = document.getElementById('hover-preview');
  if (box.style.display === 'none') return;
  const pad = 16;
  const w = 280;
  const h = box.offsetHeight || 280;
  let x = ev.clientX + pad;
  let y = ev.clientY + pad;
  if (x + w > window.innerWidth - 8) x = ev.clientX - w - pad;
  if (y + h > window.innerHeight - 8) y = window.innerHeight - h - 8;
  if (y < 8) y = 8;
  box.style.left = `${x}px`;
  box.style.top = `${y}px`;
};

window.hideHoverPreview = function () {
  document.getElementById('hover-preview').style.display = 'none';
};

function setupTabs() {
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
      hideHoverPreview();
    });
  });
}

function setupDatabaseControls() {
  document.getElementById('db-search').addEventListener('input', renderDatabase);
  document.querySelectorAll('.db-size-btn').forEach(b => {
    b.addEventListener('click', () => {
      document.querySelectorAll('.db-size-btn').forEach(x => x.classList.remove('active'));
      b.classList.add('active');
      dbSize = Number(b.dataset.size);
      renderDatabase();
    });
  });
  document.querySelectorAll('#db-table th[data-sort]').forEach(th => {
    th.addEventListener('click', () => {
      const key = th.dataset.sort;
      if (dbSort.key === key) dbSort.dir *= -1;
      else { dbSort.key = key; dbSort.dir = key === 'topology' ? 1 : -1; }
      renderDatabase();
    });
  });
}

function renderDatabase() {
  const q = document.getElementById('db-search').value.trim().toLowerCase();
  let rows = DATA.scaling.filter(r => r.target_um === dbSize && r.num_layers === 3);
  if (dbSize === 20 && Array.isArray(DATA.ai_gallery)) {
    const seen = new Set(rows.map(r => r.topology));
    for (const g of DATA.ai_gallery) {
      if (!seen.has(g.topology)) {
        rows.push({
          ...g,
          num_layers: 3,
          target_um: 20,
          is_ai: g.topology.startsWith('decl_'),
        });
        seen.add(g.topology);
      }
    }
  }
  if (q) rows = rows.filter(r => r.topology.toLowerCase().includes(q) || getDisplayName(r.topology).toLowerCase().includes(q));

  rows.sort((a, b) => {
    if (dbSort.key === 'topology') {
      return getDisplayName(a.topology).localeCompare(getDisplayName(b.topology)) * dbSort.dir;
    }
    const va = a[dbSort.key], vb = b[dbSort.key];
    if (typeof va === 'string') return va.localeCompare(vb) * dbSort.dir;
    return (va - vb) * dbSort.dir;
  });

  const tbody = document.querySelector('#db-table tbody');
  tbody.innerHTML = rows.map(r => {
    const key = `${r.topology}|${r.num_layers}|${r.target_um}`;
    const checked = compareList.includes(key) ? 'checked' : '';
    const dname = getDisplayName(r.topology);
    const aiBadge = r.is_ai ? `<span class="tag tag-cyan" style="margin-left:6px;font-size:0.7rem;">Agentic</span>` : '';
    const sub = `${r.density.toFixed(3)} fF/µm² · Q=${r.q_5ghz.toLocaleString()}`;
    const imgSrc = getLayoutImage(r.topology);
    const rowClick = imgSrc ? `onclick="openImageModal('${r.topology}', '${imgSrc}')"` : '';
    return `<tr style="${imgSrc ? 'cursor:pointer;' : ''}" ${rowClick} onmouseenter="showHoverPreview('${r.topology}', event, '${sub}')" onmousemove="moveHoverPreview(event)" onmouseleave="hideHoverPreview()">
      <td><span style="font-weight:700;">${dname}</span>${aiBadge}</td>
      <td class="mono">${r.c_total_ff.toFixed(1)}</td>
      <td class="mono" style="font-weight:700;">${r.density.toFixed(3)}</td>
      <td class="mono">${r.density_per_layer.toFixed(3)}</td>
      <td class="mono">${r.r_series_ohm.toFixed(3)}</td>
      <td class="mono">${r.q_5ghz.toLocaleString()}</td>
      <td class="mono">${r.c_csub_ratio.toFixed(1)}</td>
      <td onclick="event.stopPropagation()"><input type="checkbox" ${checked} onchange="toggleCompare('${key}', this)"></td>
    </tr>`;
  }).join('');
}

window.toggleCompare = function (key, cb) {
  if (cb.checked) {
    if (compareList.length >= 3) {
      cb.checked = false;
      alert('You can compare up to 3 topologies at a time.');
      return;
    }
    compareList.push(key);
  } else {
    compareList = compareList.filter(k => k !== key);
  }
  document.getElementById('compare-count-badge').textContent = compareList.length;
};

function setupGalleryControls() {
  ['w-dens', 'w-q', 'w-csub', 'w-nov'].forEach(id => {
    document.getElementById(id).addEventListener('input', () => {
      syncWeightLabels();
      renderGallery();
    });
  });
  syncWeightLabels();
}

function syncWeightLabels() {
  const wd = Number(document.getElementById('w-dens').value);
  const wq = Number(document.getElementById('w-q').value);
  const wc = Number(document.getElementById('w-csub').value);
  const wn = Number(document.getElementById('w-nov').value);
  const tot = Math.max(1, wd + wq + wc + wn);
  document.getElementById('w-dens-val').textContent = (wd / tot).toFixed(2);
  document.getElementById('w-q-val').textContent = (wq / tot).toFixed(2);
  document.getElementById('w-csub-val').textContent = (wc / tot).toFixed(2);
  document.getElementById('w-nov-val').textContent = (wn / tot).toFixed(2);
}

function renderGallery() {
  const wd = Number(document.getElementById('w-dens').value);
  const wq = Number(document.getElementById('w-q').value);
  const wc = Number(document.getElementById('w-csub').value);
  const wn = Number(document.getElementById('w-nov').value);
  const tot = Math.max(1, wd + wq + wc + wn);

  const items = DATA.ai_gallery;
  const maxD = Math.max(...items.map(x => x.density_per_layer), 1e-6);
  const maxQ = Math.max(...items.map(x => Math.log10(Math.max(1, x.q_5ghz))), 1e-6);
  const maxC = Math.max(...items.map(x => x.c_csub_ratio), 1e-6);
  const maxN = Math.max(...items.map(x => x.novelty), 1e-6);

  const scored = items.map(x => {
    const sD = x.density_per_layer / maxD;
    const sQ = Math.log10(Math.max(1, x.q_5ghz)) / maxQ;
    const sC = x.c_csub_ratio / maxC;
    const sN = x.novelty / maxN;
    const score = (wd * sD + wq * sQ + wc * sC + wn * sN) / tot;
    return { ...x, score };
  }).sort((a, b) => b.score - a.score);

  document.getElementById('ai-gallery-grid').innerHTML = scored.map((item, idx) => {
    const rawImg = item.image.startsWith('assets/images/') ? item.image : `assets/images/${item.image}`;
    const imgSrc = `${rawImg}?v=3`;
    const dname = getDisplayName(item.topology);
    return `
    <div class="gallery-card">
      <div class="gallery-thumb" onclick="openImageModal('${item.topology}', '${imgSrc}')">
        <img src="${imgSrc}" alt="${dname} layout" loading="lazy">
      </div>
      <div class="gallery-body">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
          <span class="tag tag-yellow">#${idx + 1} &middot; ${(item.score * 100).toFixed(1)}</span>
          ${item.is_pareto ? '<span class="tag tag-lime">&#9733; Pareto</span>' : '<span class="tag tag-cyan">IP Pattern</span>'}
        </div>
        <div class="gallery-title">${dname}</div>
        <div class="gallery-metrics">
          <div class="metric-pill"><span>Dens/L</span><strong class="mono">${item.density_per_layer.toFixed(3)}</strong></div>
          <div class="metric-pill"><span>Q@5G</span><strong class="mono">${Math.round(item.q_5ghz).toLocaleString()}</strong></div>
          <div class="metric-pill"><span>C/Csub</span><strong class="mono">${item.c_csub_ratio.toFixed(1)}</strong></div>
          <div class="metric-pill"><span>Novelty</span><strong class="mono">${item.novelty.toFixed(2)}</strong></div>
        </div>
      </div>
    </div>
  `;
  }).join('');
}

function setupBenchmarkControls() {
  document.querySelectorAll('.pareto-ds-btn').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.pareto-ds-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    paretoDs = b.dataset.ds;
    renderPareto();
  }));
  document.querySelectorAll('.pareto-y-btn').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.pareto-y-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    paretoY = b.dataset.y;
    renderPareto();
  }));
  document.querySelectorAll('.pareto-xscale-btn').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.pareto-xscale-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    paretoXScale = b.dataset.scale;
    renderPareto();
  }));
  document.querySelectorAll('.pareto-yscale-btn').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.pareto-yscale-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    paretoYScale = b.dataset.scale;
    renderPareto();
  }));
  document.getElementById('pareto-only-btn').addEventListener('click', e => {
    paretoOnly = !paretoOnly;
    e.currentTarget.classList.toggle('active', paretoOnly);
    renderPareto();
  });
  document.querySelectorAll('.pareto-mode-btn').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.pareto-mode-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    paretoMode = b.dataset.mode;
    renderPareto();
  }));
  ['p-min-dens', 'p-min-q', 'p-min-csub'].forEach(id => {
    document.getElementById(id).addEventListener('input', () => {
      paretoMinDens = Number(document.getElementById('p-min-dens').value) / 100.0;
      const qSlider = Number(document.getElementById('p-min-q').value);
      paretoMinQ = qSlider === 0 ? 0 : Math.round(Math.pow(10, 2.5 + (qSlider / 100) * 3.0));
      paretoMinCsub = Number(document.getElementById('p-min-csub').value);
      syncParetoSliderLabels();
      renderPareto();
    });
  });
  syncParetoSliderLabels();

  document.querySelectorAll('.scale-metric-btn').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.scale-metric-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    scaleMetric = b.dataset.metric;
    renderScaling();
  }));
  document.querySelectorAll('.scale-set-btn').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.scale-set-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    scaleSet = b.dataset.set;
    renderScaling();
  }));
  document.querySelectorAll('.scale-xscale-btn').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.scale-xscale-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    scaleXScale = b.dataset.scale;
    renderScaling();
  }));
  document.querySelectorAll('.scale-yscale-btn').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.scale-yscale-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    scaleYScale = b.dataset.scale;
    renderScaling();
  }));
  document.querySelectorAll('.brk-size-btn').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.brk-size-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    brkSize = Number(b.dataset.size);
    renderBreakdown();
  }));
  document.querySelectorAll('.brk-set-btn').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.brk-set-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    brkSet = b.dataset.set;
    renderBreakdown();
  }));
}

function syncParetoSliderLabels() {
  document.getElementById('p-min-dens-val').textContent = `${paretoMinDens.toFixed(2)} fF/µm²/L`;
  document.getElementById('p-min-q-val').textContent = paretoMinQ.toLocaleString();
  document.getElementById('p-min-csub-val').textContent = paretoMinCsub.toFixed(1);
}

window.resetParetoSliders = function () {
  document.getElementById('p-min-dens').value = 0;
  document.getElementById('p-min-q').value = 0;
  document.getElementById('p-min-csub').value = 0;
  paretoMinDens = 0; paretoMinQ = 0; paretoMinCsub = 0;
  syncParetoSliderLabels();
  renderPareto();
};

function computeDynamicParetoSet(pts) {
  const eligible = pts.filter(p =>
    p.density_per_layer >= paretoMinDens &&
    p.q_5ghz >= paretoMinQ &&
    p.c_csub_ratio >= paretoMinCsub
  );
  const paretoSet = new Set();
  for (let i = 0; i < eligible.length; i++) {
    const a = eligible[i];
    let dominated = false;
    for (let j = 0; j < eligible.length; j++) {
      if (i === j) continue;
      const b = eligible[j];
      if (paretoMode === '3d') {
        const ge = b.density_per_layer >= a.density_per_layer && b.q_5ghz >= a.q_5ghz && b.c_csub_ratio >= a.c_csub_ratio;
        const gt = b.density_per_layer > a.density_per_layer || b.q_5ghz > a.q_5ghz || b.c_csub_ratio > a.c_csub_ratio;
        if (ge && gt) { dominated = true; break; }
      } else {
        const ge = b.density_per_layer >= a.density_per_layer && b[paretoY] >= a[paretoY];
        const gt = b.density_per_layer > a.density_per_layer || b[paretoY] > a[paretoY];
        if (ge && gt) { dominated = true; break; }
      }
    }
    if (!dominated) paretoSet.add(a);
  }
  return { eligibleSet: new Set(eligible), paretoSet };
}

function renderPareto() {
  let pts = DATA.pareto.filter(p => p.drc_passed && p.num_layers === 3);
  if (paretoDs === 'ai') pts = pts.filter(p => p.is_ai);
  else if (paretoDs === 'baseline') pts = pts.filter(p => !p.is_ai);

  const { eligibleSet, paretoSet } = computeDynamicParetoSet(pts);
  pts.forEach(p => { p._dyn_pareto = paretoSet.has(p); p._dyn_eligible = eligibleSet.has(p); });
  document.getElementById('pareto-count-lbl').textContent = `${paretoSet.size} / ${pts.length} ★`;

  if (paretoOnly) pts = pts.filter(p => p._dyn_pareto);

  if (pts.length === 0) {
    document.getElementById('pareto-chart').innerHTML = '<p style="padding:24px; text-align:center; font-weight:700;">No designs match the selected filter.</p>';
    return;
  }

  const W = 820, H = 430, pad = { l: 74, r: 28, t: 24, b: 52 };
  const pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;

  const xsRaw = pts.map(p => p.density_per_layer);
  const ysRaw = pts.map(p => p[paretoY]);
  const xs = paretoXScale === 'log' ? xsRaw.map(v => Math.log10(Math.max(1e-3, v))) : xsRaw;
  const ys = paretoYScale === 'log' ? ysRaw.map(v => Math.log10(Math.max(1e-3, v))) : ysRaw;

  const xMin = paretoXScale === 'log' ? Math.min(...xs) - 0.05 : Math.max(0, Math.min(...xs) * 0.92);
  const xMax = paretoXScale === 'log' ? Math.max(...xs) + 0.05 : Math.max(...xs) * 1.05;
  const yMin = paretoYScale === 'log' ? Math.min(...ys) - 0.1 : Math.min(...ys) * 0.95;
  const yMax = paretoYScale === 'log' ? Math.max(...ys) + 0.1 : Math.max(...ys) * 1.05;

  const sx = x => pad.l + ((x - xMin) / Math.max(1e-6, xMax - xMin)) * pw;
  const sy = y => pad.t + ph - ((y - yMin) / Math.max(1e-6, yMax - yMin)) * ph;

  let grid = '';
  for (let i = 0; i <= 5; i++) {
    const xv = xMin + (i / 5) * (xMax - xMin);
    const gx = sx(xv);
    const xLabel = paretoXScale === 'log' ? Math.pow(10, xv).toFixed(2) : xv.toFixed(2);
    grid += `<line x1="${gx}" y1="${pad.t}" x2="${gx}" y2="${pad.t + ph}" stroke="#d9d1b8" stroke-dasharray="3,3"/>`;
    grid += `<text x="${gx}" y="${pad.t + ph + 18}" text-anchor="middle" font-size="11" font-family="JetBrains Mono, monospace">${xLabel}</text>`;

    const yv = yMin + (i / 5) * (yMax - yMin);
    const gy = sy(yv);
    const yLabel = paretoYScale === 'log' ? Math.pow(10, yv).toExponential(1) : yv.toFixed(1);
    grid += `<line x1="${pad.l}" y1="${gy}" x2="${pad.l + pw}" y2="${gy}" stroke="#d9d1b8" stroke-dasharray="3,3"/>`;
    grid += `<text x="${pad.l - 8}" y="${gy + 4}" text-anchor="end" font-size="11" font-family="JetBrains Mono, monospace">${yLabel}</text>`;
  }

  // Dynamic smooth 2-D upper-hull Pareto envelope (monotone PCHIP, never overshoots)
  const eligiblePts = pts.filter(p => p._dyn_eligible);
  const envSorted = [...eligiblePts].sort((a, b) => (a.density_per_layer - b.density_per_layer) || (b[paretoY] - a[paretoY]));
  // Keep only the best (smallest SVG py) point per distinct x
  const byX = [];
  for (const p of envSorted) {
    const px = sx(paretoXScale === 'log' ? Math.log10(Math.max(1e-3, p.density_per_layer)) : p.density_per_layer);
    const py = sy(paretoYScale === 'log' ? Math.log10(Math.max(1e-3, p[paretoY])) : p[paretoY]);
    if (byX.length && Math.abs(px - byX[byX.length - 1].px) < 0.5) {
      if (py < byX[byX.length - 1].py) byX[byX.length - 1] = { px, py };
    } else {
      byX.push({ px, py });
    }
  }
  const hullRaw = [];
  for (const pt of byX) {
    while (hullRaw.length >= 2) {
      const a = hullRaw[hullRaw.length - 2];
      const b = hullRaw[hullRaw.length - 1];
      const cross = (b.px - a.px) * (pt.py - a.py) - (b.py - a.py) * (pt.px - a.px);
      if (cross <= 0) hullRaw.pop();
      else break;
    }
    hullRaw.push(pt);
  }
  let envelopeLine = '';
  if (hullRaw.length >= 2) {
    const nH = hullRaw.length;
    const slopes = [];
    for (let i = 0; i < nH - 1; i++) {
      const dx = Math.max(1e-6, hullRaw[i + 1].px - hullRaw[i].px);
      slopes.push((hullRaw[i + 1].py - hullRaw[i].py) / dx);
    }
    const tangents = new Array(nH).fill(0);
    tangents[0] = slopes[0];
    tangents[nH - 1] = slopes[nH - 2];
    for (let i = 1; i < nH - 1; i++) {
      if (slopes[i - 1] * slopes[i] > 0) {
        tangents[i] = (2 * slopes[i - 1] * slopes[i]) / (slopes[i - 1] + slopes[i]);
      } else {
        tangents[i] = 0;
      }
    }
    let dPath = `M ${hullRaw[0].px.toFixed(1)},${hullRaw[0].py.toFixed(1)}`;
    for (let i = 0; i < nH - 1; i++) {
      const p1 = hullRaw[i];
      const p2 = hullRaw[i + 1];
      const dx = (p2.px - p1.px) / 3;
      const cp1x = p1.px + dx;
      const cp1y = p1.py + tangents[i] * dx;
      const cp2x = p2.px - dx;
      const cp2y = p2.py - tangents[i + 1] * dx;
      dPath += ` C ${cp1x.toFixed(1)},${cp1y.toFixed(1)} ${cp2x.toFixed(1)},${cp2y.toFixed(1)} ${p2.px.toFixed(1)},${p2.py.toFixed(1)}`;
    }
    envelopeLine = `<path d="${dPath}" fill="none" stroke="#64748b" stroke-width="2.2" stroke-dasharray="6,4" stroke-opacity="0.82"/>`;
  }

  const circles = pts.map(p => {
    const cx = sx(paretoXScale === 'log' ? Math.log10(Math.max(1e-3, p.density_per_layer)) : p.density_per_layer);
    const cy = sy(paretoYScale === 'log' ? Math.log10(Math.max(1e-3, p[paretoY])) : p[paretoY]);
    const isPar = p._dyn_pareto;
    const fill = isPar ? (p.is_ai ? '#ffc83e' : '#b7df69') : (FAMILY_COLORS[p.family] || '#22bfd7');
    const opacity = p._dyn_eligible ? '1.0' : '0.22';
    const r = isPar ? 7.8 : 5.5;
    const sub = `${p.density_per_layer} fF/µm²/L · Q=${p.q_5ghz.toLocaleString()}`;
    return `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${fill}" fill-opacity="${opacity}" stroke="#151b20" stroke-opacity="${opacity}" stroke-width="1.6" style="cursor:pointer" onmouseenter="showHoverPreview('${p.topology}', event, '${sub}')" onmousemove="moveHoverPreview(event)" onmouseleave="hideHoverPreview()" onclick="showParetoDetail(${DATA.pareto.indexOf(p)})"></circle>`;
  }).join('');

  const yTitle = paretoY === 'q_5ghz' ? 'Q @ 5 GHz' : 'C_total / C_sub';
  document.getElementById('pareto-chart').innerHTML = `
    <svg data-base-w="${W}" viewBox="0 0 ${W} ${H}" style="${applyZoomStyle('pareto', W)} background:#fffaf0;">
      ${grid}
      <rect x="${pad.l}" y="${pad.t}" width="${pw}" height="${ph}" fill="none" stroke="#151b20" stroke-width="2"/>
      ${envelopeLine}
      ${circles}
      <text x="${pad.l + pw / 2}" y="${H - 10}" text-anchor="middle" font-size="12" font-weight="800" font-family="Inter, sans-serif">Per-Layer Capacitance Density (fF / µm² / layer, ${paretoXScale})</text>
      <text x="16" y="${pad.t + ph / 2}" text-anchor="middle" transform="rotate(-90 16 ${pad.t + ph / 2})" font-size="12" font-weight="800" font-family="Inter, sans-serif">${yTitle} (${paretoYScale})</text>
    </svg>
  `;
}

window.showParetoDetail = function (idx) {
  const p = DATA.pareto[idx];
  const box = document.getElementById('bubble-detail');
  box.style.display = 'block';
  box.innerHTML = `
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
      <div>
        <strong style="font-size:1.05rem;">${getDisplayName(p.topology)}</strong>
        <span class="tag tag-cyan" style="margin-left:8px;">${p.is_ai ? 'Agentic Design' : p.family}</span>
        ${p._dyn_pareto ? `<span class="tag ${p.is_ai ? 'tag-yellow' : 'tag-lime'}" style="margin-left:6px;">&#9733; Pareto (${p.is_ai ? 'Agentic' : 'Baseline'})</span>` : ''}
      </div>
      <div class="mono" style="font-size:0.86rem;">
        Density/L: <strong>${p.density_per_layer}</strong> &nbsp;|&nbsp;
        Q@5G: <strong>${p.q_5ghz.toLocaleString()}</strong> &nbsp;|&nbsp;
        C/Csub: <strong>${p.c_csub_ratio}</strong> &nbsp;|&nbsp;
        R_s: <strong>${p.r_series_ohm} &Omega;</strong>
      </div>
    </div>
  `;
};

function renderScaling() {
  const focusTopos = [
    'native_pitch_comb', 'dual_spiral', 'kaust_fractal_tree', 'kaust_woven',
    'fingers_aligned', 'peano_alternating', 'decl_cross_lattice_3L', 'decl_meander_weave_3L',
    'decl_chebyshev_zero_jitter_3L', 'decl_chebyshev_4col_tight_3L',
    'decl_moire_6col_tight_3L', 'decl_saddle_7col_tight_3L'
  ];
  let rows = DATA.scaling.filter(r => r.num_layers === 3);
  if (scaleSet === 'key') rows = rows.filter(r => focusTopos.includes(r.topology));
  const byTopo = {};
  rows.forEach(r => { (byTopo[r.topology] = byTopo[r.topology] || []).push(r); });
  Object.keys(byTopo).forEach(k => {
    if (byTopo[k].length < 2) delete byTopo[k];
    else byTopo[k].sort((a, b) => a.target_um - b.target_um);
  });
  rows = Object.values(byTopo).flat();

  const topoKeys = Object.keys(byTopo).sort((a, b) => {
    const va = byTopo[a][byTopo[a].length - 1][scaleMetric];
    const vb = byTopo[b][byTopo[b].length - 1][scaleMetric];
    return vb - va;
  });
  const W = 860, H = Math.max(390, 64 + topoKeys.length * 19), pad = { l: 78, r: 210, t: 24, b: 50 };
  const pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
  const sizes = [10, 20, 35, 50, 100];

  const xRaw = sizes.map(s => scaleXScale === 'log' ? Math.log10(s) : s);
  const xMin = Math.min(...xRaw), xMax = Math.max(...xRaw);

  const vals = rows.map(r => scaleYScale === 'log' ? Math.log10(Math.max(1e-3, r[scaleMetric])) : r[scaleMetric]);
  const yMin = scaleYScale === 'log' ? Math.min(...vals) - 0.1 : 0;
  const yMax = scaleYScale === 'log' ? Math.max(...vals) + 0.1 : Math.max(...vals, 1) * 1.1;

  const sx = s => {
    const xv = scaleXScale === 'log' ? Math.log10(s) : s;
    return pad.l + ((xv - xMin) / Math.max(1e-6, xMax - xMin)) * pw;
  };
  const sy = v => {
    const yv = scaleYScale === 'log' ? Math.log10(Math.max(1e-3, v)) : v;
    return pad.t + ph - ((yv - yMin) / Math.max(1e-6, yMax - yMin)) * ph;
  };

  let grid = '';
  sizes.forEach(s => {
    const gx = sx(s);
    grid += `<line x1="${gx}" y1="${pad.t}" x2="${gx}" y2="${pad.t + ph}" stroke="#d9d1b8" stroke-dasharray="3,3"/>`;
    grid += `<text x="${gx}" y="${pad.t + ph + 18}" text-anchor="middle" font-size="11" font-family="JetBrains Mono, monospace">${s}µm</text>`;
  });
  for (let i = 0; i <= 5; i++) {
    const yv = yMin + (i / 5) * (yMax - yMin);
    const gy = pad.t + ph - (i / 5) * ph;
    const yDisp = scaleYScale === 'log' ? Math.pow(10, yv) : yv;
    const lbl = yDisp >= 100 ? Math.round(yDisp) : yDisp.toFixed(2);
    grid += `<line x1="${pad.l}" y1="${gy}" x2="${pad.l + pw}" y2="${gy}" stroke="#d9d1b8" stroke-dasharray="3,3"/>`;
    grid += `<text x="${pad.l - 8}" y="${gy + 4}" text-anchor="end" font-size="11" font-family="JetBrains Mono, monospace">${lbl}</text>`;
  }

  let paths = '', legend = '';
  topoKeys.forEach((topo, idx) => {
    const col = SCALING_PALETTE[idx % SCALING_PALETTE.length];
    const isAi = topo.startsWith('decl_');
    const dash = isAi ? 'stroke-dasharray="5,3"' : '';
    const pts = byTopo[topo].map(r => `${sx(r.target_um)},${sy(r[scaleMetric])}`).join(' ');
    paths += `<polyline fill="none" stroke="${col}" stroke-width="2.4" ${dash} points="${pts}"/>`;
    byTopo[topo].forEach(r => {
      const sub = `${r.target_um}µm · ${r[scaleMetric]}`;
      paths += `<circle cx="${sx(r.target_um)}" cy="${sy(r[scaleMetric])}" r="4.5" fill="${col}" stroke="#151b20" stroke-width="1" style="cursor:pointer" onmouseenter="showHoverPreview('${topo}', event, '${sub}')" onmousemove="moveHoverPreview(event)" onmouseleave="hideHoverPreview()"></circle>`;
    });
    const ly = pad.t + 14 + idx * 18;
    legend += `<line x1="${pad.l + pw + 12}" y1="${ly}" x2="${pad.l + pw + 30}" y2="${ly}" stroke="${col}" stroke-width="2.8" ${dash}/>`;
    legend += `<text x="${pad.l + pw + 36}" y="${ly + 4}" font-size="10.2" font-family="Inter, sans-serif" font-weight="600" style="cursor:pointer" onmouseenter="showHoverPreview('${topo}', event, '20µm layout')" onmousemove="moveHoverPreview(event)" onmouseleave="hideHoverPreview()">${getDisplayName(topo)}</text>`;
  });

  const yTitleMap = {
    density: 'Total Density (fF / µm²)',
    density_per_layer: 'Per-Layer Density (fF / µm² / layer)',
    c_total_ff: 'Total Capacitance (fF)',
  };
  document.getElementById('scaling-chart').innerHTML = `
    <svg data-base-w="${W}" viewBox="0 0 ${W} ${H}" style="${applyZoomStyle('scaling', W)} background:#fffaf0;">
      ${grid}
      <rect x="${pad.l}" y="${pad.t}" width="${pw}" height="${ph}" fill="none" stroke="#151b20" stroke-width="2"/>
      ${paths}
      ${legend}
      <text x="${pad.l + pw / 2}" y="${H - 10}" text-anchor="middle" font-size="12" font-weight="800" font-family="Inter, sans-serif">Footprint Width (µm, X: ${scaleXScale}, Y: ${scaleYScale})</text>
      <text x="16" y="${pad.t + ph / 2}" text-anchor="middle" transform="rotate(-90 16 ${pad.t + ph / 2})" font-size="12" font-weight="800" font-family="Inter, sans-serif">${yTitleMap[scaleMetric]} (${scaleYScale})</text>
    </svg>
  `;
}

function renderBreakdown() {
  const keyTopos = [
    'fingers_aligned', 'native_pitch_comb', 'dense_tab_comb', 'dual_spiral',
    'kaust_fractal_tree', 'kaust_woven', 'voxel_woven', 'voxel_checkerboard',
    'hilbert_aligned', 'hilbert_alternating', 'peano_aligned', 'peano_alternating',
    'cross_aligned', 'cross_alternating',
    'decl_cross_lattice_3L', 'decl_meander_weave_3L', 'decl_hilbert_dual_3L', 'decl_mortise_tenon_3L',
    'decl_chebyshev_zero_jitter_3L', 'decl_chebyshev_4col_tight_3L',
    'decl_moire_6col_tight_3L', 'decl_saddle_7col_tight_3L',
    'decl_uct_4x4_bar_zalign_3L', 'decl_uct_htree_6x6_zalign_3L',
    'decl_uct_spiral_7x7_zalign_3L', 'decl_uct_s_interlock_7x7_3L'
  ];
  let rows = DATA.scaling.filter(r => r.num_layers === 3 && r.target_um === brkSize);
  if (brkSet === 'key') rows = rows.filter(r => keyTopos.includes(r.topology));
  rows.sort((a, b) => b.density_per_layer - a.density_per_layer);

  const rowH = 26, pad = { l: 205, r: 28, t: 38, b: 48 };
  const W = 860, H = pad.t + pad.b + rows.length * rowH;
  const pw = W - pad.l - pad.r;
  const maxDpl = Math.max(...rows.map(r => r.density_per_layer), 0.1);
  const xMax = Math.ceil((maxDpl + 0.08) * 10) / 10;

  let grid = '';
  const nTicks = Math.round(xMax * 10);
  for (let t = 0; t <= nTicks; t++) {
    const val = t / 10;
    const gx = pad.l + (val / xMax) * pw;
    grid += `<line x1="${gx}" y1="${pad.t}" x2="${gx}" y2="${pad.t + rows.length * rowH}" stroke="#d9d1b8" stroke-dasharray="3,3"/>`;
    grid += `<text x="${gx}" y="${pad.t + rows.length * rowH + 16}" text-anchor="middle" font-size="10.5" font-family="JetBrains Mono, monospace">${val.toFixed(1)}</text>`;
  }

  const topLegend = `
    <rect x="${pad.l}" y="8" width="14" height="14" fill="#22bfd7" stroke="#151b20" stroke-width="1"/>
    <text x="${pad.l + 20}" y="19" font-size="11" font-weight="700" font-family="Inter, sans-serif">C_lat (Lateral)</text>
    <rect x="${pad.l + 130}" y="8" width="14" height="14" fill="#ffc83e" stroke="#151b20" stroke-width="1"/>
    <text x="${pad.l + 150}" y="19" font-size="11" font-weight="700" font-family="Inter, sans-serif">C_area (Vertical)</text>
    <rect x="${pad.l + 270}" y="8" width="14" height="14" fill="#f38469" stroke="#151b20" stroke-width="1"/>
    <text x="${pad.l + 290}" y="19" font-size="11" font-weight="700" font-family="Inter, sans-serif">C_fringe (Diagonal)</text>
  `;

  const bars = rows.map((r, i) => {
    const y = pad.t + i * rowH + 4;
    const h = rowH - 8;
    const dpl = r.density_per_layer;
    const cSum = r.c_lat_ff + r.c_area_ff + r.c_fringe_ff;
    const fracLat = cSum > 0 ? r.c_lat_ff / cSum : r.pct_lat / 100;
    const fracArea = cSum > 0 ? r.c_area_ff / cSum : r.pct_area / 100;
    const fracFringe = cSum > 0 ? r.c_fringe_ff / cSum : r.pct_fringe / 100;
    const wLat = ((dpl * fracLat) / xMax) * pw;
    const wArea = ((dpl * fracArea) / xMax) * pw;
    const wFringe = ((dpl * fracFringe) / xMax) * pw;
    const wTotal = wLat + wArea + wFringe;
    const sub = `${dpl.toFixed(3)} fF/µm²/L · Lat ${r.pct_lat}% · Area ${r.pct_area}% · Fringe ${r.pct_fringe}%`;
    return `
      <g style="cursor:pointer" onmouseenter="showHoverPreview('${r.topology}', event, '${sub}')" onmousemove="moveHoverPreview(event)" onmouseleave="hideHoverPreview()">
        <text x="${pad.l - 8}" y="${y + h - 4}" text-anchor="end" font-size="10.5" font-family="Inter, sans-serif" font-weight="600">${getDisplayName(r.topology)}</text>
        <rect x="${pad.l}" y="${y}" width="${wLat}" height="${h}" fill="#22bfd7" stroke="#151b20" stroke-width="1"/>
        ${wLat >= 26 ? `<text x="${pad.l + wLat / 2}" y="${y + h - 4}" text-anchor="middle" font-size="9.5" font-weight="700" font-family="JetBrains Mono, monospace">${r.pct_lat.toFixed(0)}%</text>` : ''}
        <rect x="${pad.l + wLat}" y="${y}" width="${wArea}" height="${h}" fill="#ffc83e" stroke="#151b20" stroke-width="1"/>
        ${wArea >= 26 ? `<text x="${pad.l + wLat + wArea / 2}" y="${y + h - 4}" text-anchor="middle" font-size="9.5" font-weight="700" font-family="JetBrains Mono, monospace">${r.pct_area.toFixed(0)}%</text>` : ''}
        <rect x="${pad.l + wLat + wArea}" y="${y}" width="${wFringe}" height="${h}" fill="#f38469" stroke="#151b20" stroke-width="1"/>
        ${wFringe >= 26 ? `<text x="${pad.l + wLat + wArea + wFringe / 2}" y="${y + h - 4}" text-anchor="middle" font-size="9.5" font-weight="700" font-family="JetBrains Mono, monospace">${r.pct_fringe.toFixed(0)}%</text>` : ''}
        <text x="${pad.l + wTotal + 5}" y="${y + h - 4}" text-anchor="start" font-size="9.5" font-weight="700" font-family="JetBrains Mono, monospace" fill="#151b20">${dpl.toFixed(3)}</text>
      </g>
    `;
  }).join('');

  document.getElementById('breakdown-chart').innerHTML = `
    <svg data-base-w="${W}" viewBox="0 0 ${W} ${H}" style="${applyZoomStyle('breakdown', W)} background:#fffaf0;">
      ${topLegend}
      ${grid}
      ${bars}
      <text x="${pad.l + pw / 2}" y="${H - 8}" text-anchor="middle" font-size="11.5" font-weight="800" font-family="Inter, sans-serif">Capacitance Density per Layer (fF / µm² / L) at ${brkSize}×${brkSize} µm</text>
    </svg>
  `;
}

function setupModals() {
  document.getElementById('open-compare-btn').addEventListener('click', openCompareModal);
  document.getElementById('close-compare-btn').addEventListener('click', () => {
    document.getElementById('compare-modal').style.display = 'none';
  });
  document.getElementById('close-img-btn').addEventListener('click', () => {
    document.getElementById('img-modal').style.display = 'none';
  });
}

function openCompareModal() {
  const modal = document.getElementById('compare-modal');
  const body = document.getElementById('compare-body');
  if (compareList.length === 0) {
    body.innerHTML = '<p>Select up to 3 topologies from the Benchmark Table using the checkboxes.</p>';
  } else {
    const items = compareList.map(k => {
      const [topo, nl, sz] = k.split('|');
      return DATA.scaling.find(r => r.topology === topo && r.num_layers === Number(nl) && r.target_um === Number(sz))
        || (Number(nl) === 3 && Number(sz) === 20 && Array.isArray(DATA.ai_gallery) ? DATA.ai_gallery.find(g => g.topology === topo) : null);
    }).filter(Boolean);
    body.innerHTML = `<div class="table-wrap"><table><thead><tr><th>Metric</th>${items.map(i => `<th>${getDisplayName(i.topology)}</th>`).join('')}</tr></thead><tbody>
      <tr><td>C_total (fF)</td>${items.map(i => `<td class="mono">${i.c_total_ff}</td>`).join('')}</tr>
      <tr><td>Density (fF/µm²)</td>${items.map(i => `<td class="mono"><strong>${i.density}</strong></td>`).join('')}</tr>
      <tr><td>Density / Layer</td>${items.map(i => `<td class="mono">${i.density_per_layer}</td>`).join('')}</tr>
      <tr><td>R_s (Ω)</td>${items.map(i => `<td class="mono">${i.r_series_ohm}</td>`).join('')}</tr>
      <tr><td>Q @ 5 GHz</td>${items.map(i => `<td class="mono">${i.q_5ghz.toLocaleString()}</td>`).join('')}</tr>
      <tr><td>C_total / C_sub</td>${items.map(i => `<td class="mono">${i.c_csub_ratio}</td>`).join('')}</tr>
      <tr><td>C_lat / C_area / C_fringe (%)</td>${items.map(i => `<td class="mono">${i.pct_lat}% / ${i.pct_area}% / ${i.pct_fringe}%</td>`).join('')}</tr>
    </tbody></table></div>`;
  }
  modal.style.display = 'flex';
}

let modalImgState = { title: '', src: '', panel: -1, imgObj: null };
const PANEL_COORDS = [
  { name: 'Combined (All Layers + Vias)', sx: 16, sy: 60, sw: 800, sh: 800 },
  { name: 'M1 + V1', sx: 832, sy: 60, sw: 800, sh: 800 },
  { name: 'M2 + V2', sx: 16, sy: 920, sw: 800, sh: 800 },
  { name: 'M3', sx: 832, sy: 920, sw: 800, sh: 800 },
];

window.openImageModal = function (title, src) {
  const dname = getDisplayName(title);
  modalImgState = { title: dname, src, panel: -1, imgObj: null };
  document.getElementById('img-modal-title').textContent = dname;
  document.getElementById('img-modal').style.display = 'flex';
  document.querySelectorAll('.subplot-btn').forEach(b => {
    b.classList.toggle('active', Number(b.dataset.panel) === -1);
  });
  document.getElementById('img-modal-body').innerHTML = `
    <p style="margin:0 0 8px; font-size:0.82rem; opacity:0.8;">Click any of the 4 quadrants below (or use the buttons above) to zoom into an individual layer subplot.</p>
    <img id="modal-4panel-img" src="${src}" alt="${title}" style="max-width:100%; max-height:66vh; border:2px solid #151b20; cursor:zoom-in;" onclick="handle4PanelClick(event)">
  `;
  const img = new Image();
  img.onload = () => {
    modalImgState.imgObj = img;
    if (modalImgState.panel !== -1) selectSubplot(modalImgState.panel);
  };
  img.src = src;
};

window.selectSubplot = function (panelIdx) {
  modalImgState.panel = panelIdx;
  document.querySelectorAll('.subplot-btn').forEach(b => {
    b.classList.toggle('active', Number(b.dataset.panel) === panelIdx);
  });
  const body = document.getElementById('img-modal-body');
  const img = modalImgState.imgObj;

  if (panelIdx === -1) {
    body.innerHTML = `
      <p style="margin:0 0 8px; font-size:0.82rem; opacity:0.8;">Click any of the 4 quadrants below (or use the buttons above) to zoom into an individual layer subplot.</p>
      <img id="modal-4panel-img" src="${modalImgState.src}" alt="${modalImgState.title}" style="max-width:100%; max-height:66vh; border:2px solid #151b20; cursor:zoom-in;" onclick="handle4PanelClick(event)">
    `;
  } else {
    if (!img) return;
    const p = PANEL_COORDS[panelIdx];
    const scaleX = img.naturalWidth / 1648;
    const scaleY = img.naturalHeight / 1736;
    const canvas = document.createElement('canvas');
    canvas.width = Math.round(p.sw * scaleX);
    canvas.height = Math.round(p.sh * scaleY);
    const ctx = canvas.getContext('2d');
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(img, p.sx * scaleX, p.sy * scaleY, p.sw * scaleX, p.sh * scaleY, 0, 0, canvas.width, canvas.height);
    body.innerHTML = `
      <p style="margin:0 0 8px; font-size:0.84rem; font-weight:700;">${p.name} — Click image to return to 4-panel view</p>
      <img src="${canvas.toDataURL('image/png')}" alt="${modalImgState.title} ${p.name}" style="max-width:100%; max-height:66vh; border:2px solid #151b20; image-rendering:pixelated; cursor:zoom-out;" onclick="selectSubplot(-1)">
    `;
  }
};

window.handle4PanelClick = function (ev) {
  const rect = ev.target.getBoundingClientRect();
  const rx = (ev.clientX - rect.left) / rect.width;
  const ry = (ev.clientY - rect.top) / rect.height;
  const col = rx < 0.5 ? 0 : 1;
  const row = ry < 0.5 ? 0 : 1;
  selectSubplot(row * 2 + col);
};

function crc32(bytes) {
  let c = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) {
    c ^= bytes[i];
    for (let k = 0; k < 8; k++) c = (c >>> 1) ^ (c & 1 ? 0xedb88320 : 0);
  }
  return (c ^ 0xffffffff) >>> 0;
}

function injectPngDpi(pngBytes, dpi) {
  const ppm = Math.round(dpi / 0.0254);
  const phys = new Uint8Array(21);
  const dv = new DataView(phys.buffer);
  dv.setUint32(0, 9);
  phys[4] = 112; phys[5] = 72; phys[6] = 89; phys[7] = 115; // pHYs
  dv.setUint32(8, ppm);
  dv.setUint32(12, ppm);
  phys[16] = 1; // meters
  dv.setUint32(17, crc32(phys.slice(4, 17)));
  // Insert after IHDR (8 byte signature + 25 byte IHDR = 33)
  const out = new Uint8Array(pngBytes.length + phys.length);
  out.set(pngBytes.slice(0, 33), 0);
  out.set(phys, 33);
  out.set(pngBytes.slice(33), 33 + phys.length);
  return out;
}

window.downloadModalPng = function (dpi) {
  const img = modalImgState.imgObj;
  if (!img) return;
  const pIdx = modalImgState.panel;
  const targetPx = dpi >= 1200 ? 3200 : (dpi >= 600 ? 2400 : 1600);
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');

  if (pIdx === -1) {
    const aspect = img.naturalHeight / img.naturalWidth;
    canvas.width = targetPx;
    canvas.height = Math.round(targetPx * aspect);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
  } else {
    const p = PANEL_COORDS[pIdx];
    const scaleX = img.naturalWidth / 1648;
    const scaleY = img.naturalHeight / 1736;
    canvas.width = targetPx;
    canvas.height = targetPx;
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(img, p.sx * scaleX, p.sy * scaleY, p.sw * scaleX, p.sh * scaleY, 0, 0, targetPx, targetPx);
  }

  canvas.toBlob(async blob => {
    const buf = new Uint8Array(await blob.arrayBuffer());
    const withDpi = injectPngDpi(buf, dpi);
    const outBlob = new Blob([withDpi], { type: 'image/png' });
    const url = URL.createObjectURL(outBlob);
    const a = document.createElement('a');
    const suffix = pIdx === -1 ? '4panel' : `panel${pIdx + 1}`;
    a.href = url;
    a.download = `${modalImgState.title}_${suffix}_${dpi}dpi.png`;
    a.click();
    URL.revokeObjectURL(url);
  }, 'image/png');
};

window.exportChartSvg = function (selector, filename) {
  const svg = document.querySelector(selector);
  if (!svg) return;
  const serializer = new XMLSerializer();
  const source = '<?xml version="1.0" standalone="no"?>\r\n' + serializer.serializeToString(svg);
  const blob = new Blob([source], { type: 'image/svg+xml;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
};

init();
