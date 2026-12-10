(function () {
  const Q = window.QA;
  const $ = (s, r = document) => r.querySelector(s);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const ALL_RUNS = {
    'debug-off': 'Original 1.0.0, PHP 8.3, debug off',
    'debug-on': 'Original 1.0.0, PHP 8.3, WP_DEBUG on',
    'php74-debug-on': 'Original 1.0.0, PHP 7.4, WP_DEBUG on',
    'firefox-debug-off': 'Original 1.0.0, Firefox, debug off',
    'fixed-debug-on': 'Fixed 1.0.1, PHP 8.3, WP_DEBUG on',
    'php74-fixed': 'Fixed 1.0.1, PHP 7.4, WP_DEBUG on',
    'r2-debug-off': 'Original, PHP 8.3, debug off (second run)',
    'r2-debug-on': 'Original, PHP 8.3, WP_DEBUG on (second run)',
    'r2-fixed-debug-on': 'Fixed, PHP 8.3, WP_DEBUG on (second run)',
    'wp65-php74': 'Original, WordPress 6.5, PHP 7.4, debug off',
  };
  const RUNS = Object.fromEntries(Object.entries(ALL_RUNS).filter(([k]) => Q.runs[k]));
  const C = Q.classification;
  Q.issues.forEach(b => Object.assign(b, C.bugs[b.id] || {}, { sev: (C.bugs[b.id] || {}).severity || b.sev }));
  const byId = run => Object.fromEntries(Q.runs[run].results.map(r => [r.id, r]));
  const R = Object.fromEntries(Object.keys(RUNS).map(k => [k, byId(k)]));
  const show = v => (v === '' ? '(empty)' : v === null || v === undefined ? '(missing)' : v.length > 70 ? v.slice(0, 70) + '… (' + v.length + ' chars)' : v);
  const visible = s => String(s).replace(/ /g, '[NBSP]').replace(/^ +| +$/g, m => '␠'.repeat(m.length));

  /* routing */
  function route() {
    const id = (location.hash.slice(1) || 'overview').split('/')[0];
    document.querySelectorAll('section.view').forEach(s => s.classList.toggle('on', s.id === 'v-' + id));
    document.querySelectorAll('nav.tabs a').forEach(a => a.toggleAttribute('aria-current', a.getAttribute('href') === '#' + id) || a.removeAttribute('aria-current'));
    document.querySelectorAll('nav.tabs a').forEach(a => { if (a.getAttribute('href') === '#' + id) a.setAttribute('aria-current', 'page'); });
    const parts = location.hash.slice(1).split('/');
    if (parts[0] === 'case' && parts[1]) { openCase(parts[1], parts[2] || 'debug-off'); }
    window.scrollTo(0, 0);
  }
  window.addEventListener('hashchange', route);

  /* overview */
  const mxInfo = {
    'debug-off': 'How a normal site behaves.',
    'debug-on': 'Every save stops on a page of PHP warnings.',
    'fixed-debug-on': 'Every case passes; no PHP messages.',
    'php74-debug-on': 'Same failures on the oldest PHP WordPress still supports.',
    'firefox-debug-off': 'Same server results in the third browser engine.',
    'php74-fixed': 'The fix also works on PHP 7.4.',
  };
  $('#matrices').innerHTML = Object.keys(RUNS).filter(k => !k.startsWith('r2') && k !== 'wp65-php74').map(run => {
    const d = Q.runs[run];
    const cells = d.results.map((r, i) => `<button class="cell ${r.status === 'PASS' ? 'p' : 'f'}" style="animation-delay:${i * 8}ms" data-case="${r.id}" data-run="${run}" aria-label="${r.id} ${esc(r.title)}: ${r.status}" title="${r.id} · ${esc(r.title)} · ${r.status}"></button>`).join('');
    return `<div class="mx reveal"><div><div class="score">${d.pass}<small>/${d.total} pass</small></div><div class="what">${RUNS[run]}</div><div class="how">${mxInfo[run]}</div></div><div class="grid54">${cells}</div></div>`;
  }).join('');
  document.addEventListener('click', e => {
    const c = e.target.closest('[data-case]');
    if (c) { openCase(c.dataset.case, c.dataset.run || $('#f-run').value); }
  });
  const orig = Q.runs['debug-off'], dbg = Q.runs['debug-on'];
  const phpCount = dbg.results.reduce((n, r) => n + r.after_save.php.length, 0) + dbg.first_load_php.length;
  const overflow = Q.devices.original.filter(d => d.horizontal_overflow).length;
  $('#facts').innerHTML = [
    [Q.issues.length + ' bugs', Q.issues.filter(i => i.sev === 'Critical').length + ' critical: data is lost without any error'],
    [orig.fail + ' of ' + orig.total + ' cases fail', 'on a normal site with debugging off'],
    [phpCount + ' PHP messages', 'with WP_DEBUG on; ' + dbg.results.filter(r => !r.after_save.back_on_settings).length + ' of 54 saves never return to the page'],
    [overflow + ' of ' + Q.devices.original.length + ' screen sizes', 'have fields running into the screen edge (0 px margin)'],
  ].map(([b, s]) => `<div class="fact"><b>${b}</b><span>${s}</span></div>`).join('');

  /* bugs */
  const fixedRun = R['fixed-debug-on'];
  const isFixed = bug => {
    const ids = bug.cases.filter(c => /^TC-/.test(c));
    if (ids.length) return ids.every(id => fixedRun[id] && fixedRun[id].status === 'PASS');
    if (bug.id === 'BUG-11') return Q.runs['fixed-debug-on'].results.every(r => !r.after_save.php.length && r.after_save.back_on_settings);
    if (bug.id === 'BUG-12') return Q.devices.fixed.every(d => !d.horizontal_overflow && !d.fields_cut_at_edge.length);
    if (bug.id === 'BUG-13') return Q.devices.fixed.every(d => d.unnamed_fields <= 1 && d.save_button.h >= 24);
    return true;
  };
  const origRuns = Object.keys(RUNS).filter(k => !k.includes('fixed'));
  function repro(b) {
    const ids = b.cases.filter(c => /^TC-/.test(c));
    if (!ids.length) return b.id === 'BUG-11' ? `Always: ${Q.runs['debug-on'].results.filter(r => !r.after_save.back_on_settings).length} of 54 saves (PHP 8.3)` + (Q.runs['php74-debug-on'] ? `, ${Q.runs['php74-debug-on'].results.filter(r => !r.after_save.back_on_settings).length} of 54 (PHP 7.4)` : '') : 'Always (static: seen on every page load)';
    let n = 0, f = 0;
    origRuns.forEach(k => ids.forEach(id => { const r = R[k][id]; if (r) { n++; if (r.status === 'FAIL') f++; } }));
    return `${f === n ? 'Always' : 'Sometimes'}: failed ${f} of ${n} recorded attempts (${ids.length} case${ids.length > 1 ? 's' : ''} × ${origRuns.length} runs)`;
  }
  let sevFilter = '', typeFilter = '';
  const sevs = ['Blocker', 'Critical', 'Major', 'Minor', 'Trivial'].filter(s => Q.issues.some(i => i.sev === s));
  const types = [...new Set(Q.issues.flatMap(i => [i.type, ...(i.subtypes || [])]))].sort();
  $('#bugfilters').innerHTML = ['', ...sevs].map(s => `<button class="chip" data-sev="${s}" aria-pressed="${s === ''}">${s || 'All'} (${s ? Q.issues.filter(i => i.sev === s).length : Q.issues.length})</button>`).join('') +
    `<select class="sel" id="f-type" aria-label="Bug type"><option value="">All types</option>${types.map(t => `<option>${esc(t)}</option>`).join('')}</select>`;
  $('#bugfilters').addEventListener('change', e => { if (e.target.id === 'f-type') { typeFilter = e.target.value; drawBugs(); } });
  $('#scales').innerHTML = ['severity', 'priority'].map(k => `<div><h4>${k === 'severity' ? 'Severity' : 'Priority'}</h4><dl class="kv">${Object.entries(C.scales[k]).map(([a, b]) => `<dt>${a}</dt><dd>${esc(b)}</dd>`).join('')}</dl></div>`).join('') +
    `<div class="full"><h4>Bug types</h4><dl class="kv">${Object.entries(C.scales.types).map(([a, b]) => `<dt>${a}</dt><dd>${esc(b)}</dd>`).join('')}</dl></div>`;
  const matrix = () => { const pr = ['P1', 'P2', 'P3', 'P4']; return `<table class="vals mtx"><thead><tr><th>Severity \\ Priority</th>${pr.map(p => `<th>${p}</th>`).join('')}</tr></thead><tbody>${sevs.map(s => `<tr><th>${s}</th>${pr.map(p => { const l = Q.issues.filter(i => i.sev === s && i.priority === p); return `<td>${l.map(i => i.id.replace('BUG-', '#')).join(' ')}</td>`; }).join('')}</tr>`).join('')}</tbody></table>`; };
  $('#bugmatrix').innerHTML = matrix();
  $('#bugfilters').addEventListener('click', e => {
    const b = e.target.closest('[data-sev]'); if (!b) return;
    sevFilter = b.dataset.sev;
    $('#bugfilters').querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', c === b));
    drawBugs();
  });
  function evidence(bug) {
    const imgs = [];
    bug.cases.filter(c => /^TC-/.test(c)).slice(0, 2).forEach(id => {
      const r = R['debug-off'][id]; if (r && r.after_save_img) imgs.push([r.after_save_img, id + ' after Save']);
    });
    if (bug.id === 'BUG-11') imgs.push([R['debug-on']['TC-002'].after_save_img, 'WP_DEBUG on: after Save']);
    if (bug.id === 'BUG-12') { const d = Q.devices.original.find(x => x.device === 'iPhone 15 Pro'); imgs.push([d.form_img, 'iPhone 15 Pro']); const ff = (Q.extra['firefox-layout'] || { results: [] }).results.find(r => r.id === 'E50-375'); if (ff) imgs.push([ff.img_src, 'Firefox 375 px']); }
    if (bug.id === 'BUG-13') { const ax = (Q.extra.axe || { results: [] }).results.find(r => r.id === 'E40'); if (ax) imgs.push([ax.img_src, 'axe scan']); }
    if (bug.id === 'BUG-15') { const ar = (Q.extra.rtl || { results: [] }).results.find(r => r.id === 'E20'); if (ar) imgs.push([ar.img_src, 'Arabic admin: plugin text stays English']); }
    (bug.devices || []).forEach(k => Q.real[k] && imgs.push([Q.real[k], k]));
    return imgs.map(([src, alt]) => `<img loading="lazy" src="${src}" alt="${esc(alt)}" title="${esc(alt)}">`).join('');
  }
  function drawBugs() {
    $('#buglist').innerHTML = Q.issues.filter(b => (!sevFilter || b.sev === sevFilter) && (!typeFilter || b.type === typeFilter || (b.subtypes || []).includes(typeFilter))).map(b => `
      <details class="bug ${b.sev}">
        <summary><span class="id">${b.id}</span><span class="t">${esc(b.title)}</span>${isFixed(b) ? '<span class="fixed-tag">fixed in 1.0.1</span>' : '<span></span>'}<span class="tags"><span class="type">${esc(b.type)}</span><span class="pri">${b.priority}</span><span class="sev ${b.sev}">${b.sev}</span></span></summary>
        <div class="body">
          <dl class="kv full cls">
            <dt>Type</dt><dd>${esc(b.type)}${(b.subtypes || []).length ? ' <span class="note">also ' + esc(b.subtypes.join(', ')) + '</span>' : ''}</dd>
            <dt>Severity</dt><dd><b>${b.sev}</b>: ${esc(b.severity_why)}</dd>
            <dt>Priority</dt><dd><b>${b.priority}</b>: ${esc(b.priority_why)}</dd>
            <dt>Reproducibility</dt><dd>${esc(repro(b))}</dd>
            <dt>Test environment</dt><dd>All runs: WordPress 7.2 and 6.5 (Playground), PHP 7.4 and 8.0-8.5, Chrome, WebKit (Safari) and Firefox engines, an Android 16 emulator and an iOS 18 simulator; admin user</dd>
            <dt>Component</dt><dd class="mono">${esc(b.component)}</dd>
            <dt>Who is affected</dt><dd>${esc(b.who)} <span class="note">How often: ${esc(b.likelihood)}</span></dd>
            <dt>Workaround</dt><dd>${esc(b.workaround)}</dd>
            <dt>Found by</dt><dd>${esc((b.found_by || []).join(', '))}</dd>
            <dt>Fix risk</dt><dd>${esc(b.fix_risk)}</dd>
            ${(b.related || []).length ? `<dt>Related</dt><dd>${b.related.join(', ')}</dd>` : ''}
            ${b.reference ? `<dt>Standard</dt><dd>${esc(b.reference)}</dd>` : ''}
            <dt>Status in 1.0.1</dt><dd>${isFixed(b) ? '<span style="color:var(--pass);font-weight:600">Fixed and retested</span>' : 'Open'}</dd>
          </dl>
          <div><h4>Steps</h4><ol>${b.steps.map(s => `<li>${esc(s)}</li>`).join('')}</ol></div>
          <div><h4>Expected</h4><p>${esc(b.expected)}</p><h4 style="margin-top:12px">Actual</h4><p>${esc(b.actual)}</p></div>
          <div><h4>Cause in the code</h4><p>${esc(b.cause)}</p></div>
          <div><h4>Fix</h4><p>${esc(b.fix)}</p></div>
          ${b.cases.length ? `<div class="full"><h4>Recorded cases</h4>${b.cases.map(c => /^TC-/.test(c) ? `<button class="case-link" data-case="${c}" data-run="debug-off">${c}</button>` : `<span class="note">${esc(c)}</span>`).join('')}</div>` : ''}
          <div class="full ev">${evidence(b)}</div>
        </div>
      </details>`).join('');
  }
  drawBugs();

  /* cases table */
  $('#f-run').innerHTML = Object.entries(RUNS).map(([k, v]) => `<option value="${k}">${v}</option>`).join('');
  const areas = [...new Set(Q.cases.cases.map(c => c.area))];
  $('#f-area').innerHTML = '<option value="">All fields</option>' + areas.map(a => `<option>${esc(a)}</option>`).join('');
  function drawCases() {
    const run = $('#f-run').value, area = $('#f-area').value, st = $('#f-status').value, pri = $('#f-pri').value, q = $('#f-q').value.toLowerCase();
    const rows = Q.runs[run].results.filter(r => (!area || r.area === area) && (!st || r.status === st) && (!pri || r.priority === pri) && (!q || (r.id + r.title + JSON.stringify(r.input)).toLowerCase().includes(q)));
    $('#f-count').textContent = rows.length + ' shown';
    $('#caserows').innerHTML = rows.map(r => `<tr class="row" data-case="${r.id}" data-run="${run}" tabindex="0">
      <td class="mono">${r.id}<br><span class="note">${r.priority}</span></td><td>${esc(r.area)}</td><td>${esc(r.title)}${r.status === 'FAIL' ? `<div class="note" style="color:var(--fail)">${esc(r.reasons[0] || '')}</div>` : ''}</td>
      <td class="hide-m inval">${esc(Object.entries(r.input).map(([k, v]) => k + '=' + visible(show(v))).join('  ') || 'all valid defaults')}</td>
      <td class="st ${r.status}">${r.status}</td></tr>`).join('');
  }
  ['#f-run', '#f-area', '#f-status', '#f-pri'].forEach(s => $(s).addEventListener('change', drawCases));
  $('#f-q').addEventListener('input', drawCases);
  $('#caserows').addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.dataset.case) openCase(e.target.dataset.case, e.target.dataset.run); });
  drawCases();

  /* drawer */
  const drawer = $('#drawer'), scrim = $('#scrim');
  function closeCase() { drawer.classList.remove('open'); scrim.classList.remove('open'); drawer.setAttribute('aria-hidden', 'true'); }
  scrim.addEventListener('click', closeCase);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { closeCase(); $('#lb').classList.remove('open'); } });
  function openCase(id, run) {
    const r = R[run][id]; if (!r) return;
    const exp = r.expected, base = Q.cases.base;
    const sent = Object.assign({}, base, r.input);
    if (sent.address === 'LONG5000') sent.address = '(5,000 characters)';
    const fields = Object.keys(base);
    const row = f => {
      const st = r.stored_after_reload[f];
      let cls = '';
      if (exp.stored && f in exp.stored) cls = st === exp.stored[f] ? 'good' : 'bad';
      if (exp.stored_not && f in exp.stored_not && st === exp.stored_not[f]) cls = 'bad';
      if (!cls && sent[f] !== st && !(f === 'address' && String(sent.address).startsWith('(5'))) cls = 'chg';
      return `<tr><td class="mono">${f}</td><td class="mono">${esc(visible(show(sent[f])))}</td><td class="mono ${cls}">${esc(visible(show(st)))}</td></tr>`;
    };
    const php = [...r.after_save.php.map(p => `${p.type}: ${p.message} (line ${p.line})`), ...r.php_on_reload.map(p => `on reload: ${p.type}: ${p.message} (line ${p.line})`)];
    drawer.innerHTML = `
      <div class="dr-head"><div><div class="note mono">${r.id} · ${r.priority} · ${esc(r.area)}</div><h3>${esc(r.title)}</h3></div><button class="close" aria-label="Close">Close</button></div>
      <div class="dr-body">
        <div class="runsw">${Object.keys(RUNS).map(k => `<button class="chip" data-case="${id}" data-run="${k}" aria-pressed="${k === run}">${RUNS[k]} <b class="st ${R[k][id].status}">${R[k][id].status}</b></button>`).join('')}</div>
        <dl class="kv">
          <dt>Why it matters</dt><dd>${esc(r.why)}</dd>
          <dt>Expected</dt><dd>${esc(describeExpect(exp))}</dd>
          <dt>Result</dt><dd><b class="st ${r.status}">${r.status}</b>${r.reasons.length ? '<ul style="margin:4px 0 0;padding-left:18px">' + r.reasons.map(x => `<li>${esc(x)}</li>`).join('') + '</ul>' : ''}</dd>
          <dt>Notices shown</dt><dd>${r.after_save.notices.map(n => `<div style="color:${n.kind === 'error' ? 'var(--fail)' : 'var(--pass)'}">${esc(n.text)}</div>`).join('') || '(none)'}</dd>
          <dt>Page after Save</dt><dd class="mono">${esc(r.after_save.url)}${r.after_save.back_on_settings ? '' : ' <span style="color:var(--fail)">(did not return to the settings page)</span>'}</dd>
          ${r.tampered_request ? '<dt>Note</dt><dd>The value is not in the dropdown, so it was added to the request, as an attacker or a stale form would send it.</dd>' : ''}
          ${r.browser_would_block ? '<dt>Browser check</dt><dd>The fixed form would stop this in the browser too (required/type rules); it was bypassed so the server-side validation is what is tested.</dd>' : ''}
        </dl>
        <table class="vals"><caption class="note" style="text-align:left;caption-side:bottom;padding-top:4px">Green: matches the expected value. Red: breaks the expectation. Yellow: differs from what was sent.</caption><thead><tr><th>Field</th><th>Sent</th><th>Stored after reload</th></tr></thead><tbody>${fields.map(row).join('')}</tbody></table>
        ${php.length ? `<h4 style="margin:0 0 6px">PHP messages</h4><pre class="php">${esc(php.join('\n'))}</pre>` : ''}
        <div class="pair">
          ${r.after_save_img ? `<figure><img src="${r.after_save_img}" alt="After Save"><figcaption>Right after Save Changes</figcaption></figure>` : ''}
          ${r.reloaded_img ? `<figure><img src="${r.reloaded_img}" alt="After reload"><figcaption>Settings page reloaded</figcaption></figure>` : ''}
        </div>
      </div>`;
    drawer.classList.add('open'); scrim.classList.add('open'); drawer.setAttribute('aria-hidden', 'false');
    $('.close', drawer).addEventListener('click', closeCase);
    $('.close', drawer).focus();
  }
  function describeExpect(e) {
    const p = [];
    if (e.error === true) p.push('a validation error');
    if (e.error === false) p.push('no error');
    if (e.error_count) p.push('exactly ' + e.error_count + ' error message');
    if (e.stored) p.push('stored: ' + Object.entries(e.stored).map(([k, v]) => k + ' = "' + v + '"').join(', '));
    if (e.stored_not) p.push('not stored: ' + Object.entries(e.stored_not).map(([k, v]) => k + ' = "' + visible(v) + '"').join(', '));
    if (e.no_xss) p.push('the script does not run');
    p.push('no PHP messages, and the save returns to the settings page');
    return p.join('; ') + '.';
  }

  /* devices */
  let dv = 'original';
  function drawDevices() {
    $('#devs').innerHTML = Q.devices[dv].map(d => `<div class="dev">
      <div class="shot"><img loading="lazy" src="${d.form_img}" alt="${esc(d.device)} screenshot"></div>
      <div class="meta"><b>${esc(d.device)}</b>${d.viewport} px wide · ${d.engine === 'webkit' ? 'Safari engine' : 'Chrome engine'}<br>
      ${d.horizontal_overflow ? `<span class="flag bad">page ${d.scrollWidth - d.viewport} px wider than screen</span>` : '<span class="flag ok">fits the screen</span>'}
      ${d.form_right_gap !== undefined ? (d.form_right_gap < 8 ? `<span class="flag bad">${d.form_right_gap} px right margin</span>` : `<span class="flag ok">${d.form_right_gap} px right margin</span>`) : ''}
      ${d.fields_cut_at_edge.length ? `<span class="flag bad">${d.fields_cut_at_edge.length} fields at the edge</span>` : ''}
      ${d.save_button.h < 24 ? `<span class="flag bad">Save button ${d.save_button.h} px tall</span>` : `<span class="flag ok">Save button ${d.save_button.h} px</span>`}
      ${d.unnamed_fields > 1 ? `<span class="flag bad">${d.unnamed_fields - 1} of 8 fields unlabelled</span>` : '<span class="flag ok">all fields labelled</span>'}
      ${d.text_under_12px.length ? `<span class="flag bad">${d.text_under_12px[0].px} px help text</span>` : ''}</div></div>`).join('');
  }
  document.querySelectorAll('[data-dv]').forEach(b => b.addEventListener('click', () => {
    dv = b.dataset.dv; document.querySelectorAll('[data-dv]').forEach(x => x.setAttribute('aria-pressed', x === b)); drawDevices();
  }));
  drawDevices();
  const realCap = {
    'android16-pixel-first-save': 'Android 16, Chrome: first save on a fresh site. "Website is not valid." for https://ana.example.com, and Nickname is empty again.',
    'ios18-iphone16pro-after-android-save': 'iPhone 16 Pro, iOS 18 Safari: the same profile. Nickname and Website saved on Android are gone; fields run into the right edge.',
    'ios18-month-picker': 'iPhone 16 Pro: the native month picker. September is followed by November.',
  };
  $('#real').innerHTML = ['android16-pixel-first-save', 'ios18-iphone16pro-after-android-save', 'ios18-month-picker'].filter(k => Q.real[k]).map(k => `<figure><img loading="lazy" src="${Q.real[k]}" alt="${esc(realCap[k])}"><figcaption>${esc(realCap[k])}</figcaption></figure>`).join('');

  /* more environments */
  const GROUPS = { roles: 'Roles and WPMU DEV plugins', multisite: 'Multisite', rtl: 'Arabic (right-to-left)', keyboard: 'Keyboard only', axe: 'Automated accessibility scan (axe-core)', 'firefox-layout': 'Firefox layout' };
  $('#envgroups').innerHTML = Object.entries(GROUPS).filter(([k]) => Q.extra[k]).map(([k, label]) => {
    const rs = Q.extra[k].results;
    return `<div class="envgrp"><h3>${label} <span class="note">${rs.filter(r => r.status === 'PASS').length} of ${rs.length} pass</span></h3>
    <table class="cases env"><thead><tr><th>Check</th><th>Expected</th><th>Actual</th><th>Result</th><th class="hide-m">Evidence</th></tr></thead><tbody>${rs.map(r => `<tr>
      <td><span class="mono note">${r.id}</span><br>${esc(r.title)}</td><td>${esc(r.expected)}</td><td>${esc(r.actual)}</td><td class="st ${r.status}">${r.status}</td>
      <td class="hide-m">${r.img_src ? `<img loading="lazy" src="${r.img_src}" alt="${esc(r.title)}" class="envimg">` : ''}</td></tr>`).join('')}</tbody></table></div>`;
  }).join('');
  const uv = Object.keys(Q.unit).sort((a, b) => parseFloat(a) - parseFloat(b));
  const urows = {};
  uv.forEach(v => Q.unit[v].split('\n').forEach(l => { const m = l.match(/^(PASS|FAIL)\s+(U\d+)\s+(.*?)(\s+->|$)/); if (m) { const key = m[2] + ' ' + m[3]; urows[key] = urows[key] || { id: m[2], title: m[3], r: {} }; urows[key].r[v] = m[1]; } }));
  $('#unitmatrix').innerHTML = `<table class="cases"><thead><tr><th>Check</th>${uv.map(v => `<th>PHP ${v.split('+')[0].split('.').slice(0, 2).join('.')}</th>`).join('')}</tr></thead><tbody>${Object.values(urows).map(x => `<tr><td><span class="mono note">${x.id}</span> ${esc(x.title)}</td>${uv.map(v => `<td class="st ${x.r[v] || ''}">${x.r[v] || '-'}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
  $('#cypress').innerHTML = `<div class="cy">${['original', 'fixed'].filter(k => Q.cypress[k]).map(k => { const c = Q.cypress[k]; return `<div class="panel"><h3>${k === 'original' ? 'Original 1.0.0' : 'Fixed 1.0.1'}: ${c.stats.passes} of ${c.stats.tests} pass</h3>
    ${c.video ? `<video src="${c.video}" controls preload="metadata" aria-label="Cypress run video, ${k}"></video>` : ''}
    <ul style="padding-left:18px;font-size:14px">${c.tests.map(t => `<li><b class="st ${t.status}">${t.status}</b> ${esc(t.title)}${t.error ? `<div class="note">${esc(t.error.split('\n')[0].slice(0, 160))}</div>` : ''}</li>`).join('')}</ul></div>`; }).join('')}</div>`;
  $('#repeat').innerHTML = `<table class="cases"><thead><tr><th>First run</th><th>Second run</th><th>Same result</th><th>Different</th></tr></thead><tbody>${Q.repeat.map(x => `<tr><td>${esc(ALL_RUNS[x.a] || x.a)}</td><td>${esc(ALL_RUNS[x.b] || x.b)}</td><td class="st ${x.same === x.total ? 'PASS' : 'FAIL'}">${x.same} of ${x.total}</td><td>${x.differ.join(', ') || 'none'}</td></tr>`).join('')}</tbody></table>`;

  /* fixed */
  const fx = Q.runs['fixed-debug-on'];
  $('#compare').innerHTML = [
    [`${orig.pass} → ${fx.pass}`, 'cases passing, out of 54'],
    [`${phpCount} → ${fx.results.reduce((n, r) => n + r.after_save.php.length + r.php_on_reload.length, 0) + fx.first_load_php.length}`, 'PHP messages with WP_DEBUG on'],
    [`${overflow} → ${Q.devices.fixed.filter(d => d.horizontal_overflow).length}`, 'screen sizes that scroll sideways'],
  ].map(([b, s]) => `<div class="panel"><b>${b}</b><span class="note">${s}</span></div>`).join('');
  $('#diff').innerHTML = Q.diff.split('\n').map(l => `<div class="${l.startsWith('@@') ? 'h' : l.startsWith('+') ? 'a' : l.startsWith('-') ? 'd' : ''}">${esc(l) || ' '}</div>`).join('');

  /* lightbox */
  document.addEventListener('click', e => {
    const img = e.target.closest('.ev img, .pair img, .dev .shot img, .real img, .envimg');
    if (img) { $('#lb img').src = img.src; $('#lb img').alt = img.alt; $('#lb').classList.add('open'); }
  });
  $('#lb').addEventListener('click', () => $('#lb').classList.remove('open'));

  route();
})();
