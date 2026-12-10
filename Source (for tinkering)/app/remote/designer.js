// The designer: the big-screen view of the app's control surface (app/REMOTE.txt, DESIGNER). Same app, same WebSocket
// and commands as the phone view (app.js); this page adds the editing: every part with its facts, a look builder, sets
// and playlists edited in place, the never list, and a generator that makes combinations from chosen parts (random or
// stepping through them) to fire live, keep and save. Every write goes through the app (it keeps backups first).
// Cost numbers are shown as information only: nothing here picks, filters or orders by them.
'use strict';

const $ = (s, el = document) => el.querySelector(s);
function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  if (attrs) for (const k in attrs) {
    const v = attrs[k];
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v;
    else if (k === 'style') el.style.cssText = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'text') el.textContent = v;
    else if (k === 'value') el.value = v;
    else if (k === 'checked') el.checked = !!v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const c of kids.flat(3)) if (c != null && c !== false) el.append(c.nodeType ? c : document.createTextNode(String(c)));
  return el;
}
const btn = (text, onclick, cls, title) => h('button', { class: cls || '', onclick, title }, text);
const lower = s => String(s || '').toLowerCase();
const uniq = a => [...new Set(a)];
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

const SLOT_NAME = { source: 'Source', motion: 'Motion', folds: 'Folds', look: 'Look', palette: 'Palette', posts: 'Posts',
  back: 'Back', backstyle: 'Back style', backswap: 'Back swap', backpal: 'Back colour' };
const SLOT_JSON = { source: 'sources', motion: 'motions', folds: 'geoms', look: 'looks', palette: 'palettes', posts: 'posts',
  back: 'backs', backstyle: 'backstyles', backswap: 'backswaps', backpal: 'backpals' };
// the order of a look's line (GROUP_LINE_ORDER in the app)
const LINE_ORDER = ['source', 'motion', 'look', 'palette', 'folds', 'posts', 'back', 'backstyle', 'backswap', 'backpal'];
const MULTI = new Set(['folds', 'posts']);
const MOODS = ['dark', 'bright', 'sparse', 'chaotic', 'driving'];
const AUTO_CHOICES = ['off', '4', '8', '16', '30', 'drop', '2drops', 'bar', '2bars', '4bars', '8bars', 'phrase', '2phrases'];
const RULE_CHOICES = ['until next', '30 s', '1 min', '2 min', '4 min', '1 drop', '2 drops', '4 drops', '8 bars', '16 bars',
  '1 phrase', '2 phrases', '2 drops or 3 min', '2 min on the phrase'];
const TABS = [['looks', 'Looks'], ['builder', 'Builder'], ['sets', 'Sets'], ['playlists', 'Playlists'], ['generator', 'Generator'],
  ['parts', 'Parts'], ['never', 'Never']];

const D = {
  pin: '', ws: null, rid: 1, lib: null, live: null, meta: { collections: {}, presets: [] }, wait: new Map(), retry: 0,
  tab: localStorage.getItem('bogDesignerTab') || 'looks', libV: 0, thumbV: Date.now() % 100000, deferred: false, waitingLib: 0,
  usage: {}, inSets: {},
  looks: { q: '', section: '', set: '', mood: '', uses: '', sel: new Set(), sort: 'file' },
  parts: { slot: 'source', q: '', col: '', hit: '', sort: 'label', used: '' },
  sets: { sel: null, draft: null },
  pls: { sel: null, draft: null },
  never: {},
};

// ------------------------------------------------------------------ talking to the app

function flash(text, err) {
  const f = $('#flash');
  f.textContent = text;
  f.className = 'flash show' + (err ? ' err' : '');
  clearTimeout(flash.t);
  flash.t = setTimeout(() => { f.className = 'flash' + (err ? ' err' : ''); }, err ? 4500 : 1800);
}

/** One command; resolves with the app's reply ({ok, error, said, data}). */
function send(cmd) {
  const rid = D.rid++;
  const msg = Object.assign({ rid }, cmd);
  return new Promise(resolve => {
    if (D.ws && D.ws.readyState === 1) {
      D.wait.set(rid, resolve);
      D.ws.send(JSON.stringify(msg));
      setTimeout(() => { if (D.wait.has(rid)) { D.wait.delete(rid); resolve({ ok: true, queued: true }); } }, 30000);
    } else {
      fetch('/api/cmd', { method: 'POST', headers: { 'X-Bog-Pin': D.pin, 'Content-Type': 'application/json' }, body: JSON.stringify(msg) })
        .then(r => r.json()).then(resolve).catch(() => resolve({ ok: false, error: 'not connected' }));
    }
  });
}

/** A command with its reply shown: errors as a red line, what the app said otherwise. Writes wait for the library. */
async function run(cmd, opts = {}) {
  let r = await send(cmd);
  // a look write that met a reload still running: once more, a moment later
  if (!r.ok && /changed|try again/.test(r.error || '') && !opts.noRetry) {
    await new Promise(res => setTimeout(res, 1500));
    r = await send(cmd);
  }
  if (!r.ok) flash(r.error || 'refused', true);
  else if (r.queued) flash('the app is busy (a lab preset loading?): it will run');
  else if (opts.ok) flash(opts.ok);
  else if (r.said) flash(r.said);
  if (r.ok && opts.write) waitLibrary();
  return r;
}

function waitLibrary() {
  D.waitingLib = D.libV;
  D.thumbV++; // a saved look may have a new thumbnail
  $('#busy').classList.remove('hidden');
  clearTimeout(waitLibrary.t);
  waitLibrary.t = setTimeout(() => $('#busy').classList.add('hidden'), 8000);
}

async function pair(pin) {
  try { return (await fetch('/api/hello', { headers: { 'X-Bog-Pin': pin } })).status === 200; } catch (e) { return null; }
}

async function start() {
  const q = new URLSearchParams(location.search);
  if (q.get('pin')) { localStorage.setItem('bogPin', q.get('pin')); history.replaceState(null, '', location.pathname); }
  D.pin = localStorage.getItem('bogPin') || '';
  buildTabs();
  const ok = D.pin ? await pair(D.pin) : false;
  if (ok === false) return showPair();
  connect();
}

function showPair(msg) {
  $('#pair').classList.remove('hidden');
  $('#pairMsg').textContent = msg || '';
  const go = async () => {
    const pin = $('#pin').value.trim();
    const ok = await pair(pin);
    if (ok) { D.pin = pin; localStorage.setItem('bogPin', pin); $('#pair').classList.add('hidden'); connect(); }
    else $('#pairMsg').textContent = ok === null ? 'cannot reach the app' : 'wrong PIN';
  };
  $('#pinGo').onclick = go;
  $('#pin').onkeydown = e => { if (e.key === 'Enter') go(); };
}

function connect() {
  const ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/api/ws?pin=' + encodeURIComponent(D.pin));
  D.ws = ws;
  ws.onopen = () => { D.retry = 0; $('#conn').classList.add('ok'); loadMeta(false); };
  ws.onmessage = e => {
    let m;
    try { m = JSON.parse(e.data); } catch (x) { return; }
    if (m.type === 'live') onLive(m);
    else if (m.type === 'library') onLibrary(m);
    else if (m.type === 'result') {
      const w = D.wait.get(m.rid);
      if (w) { D.wait.delete(m.rid); w(m); }
    }
  };
  ws.onclose = async () => {
    $('#conn').classList.remove('ok');
    if (D.ws !== ws) return;
    D.ws = null;
    const ok = await pair(D.pin);
    if (ok === false) return showPair('the PIN changed: pair again');
    setTimeout(connect, Math.min(5000, 500 * ++D.retry));
  };
}

async function loadMeta(fresh) {
  try {
    const r = await fetch('/api/partsmeta' + (fresh ? '?fresh=1' : ''), { headers: { 'X-Bog-Pin': D.pin } });
    if (r.ok) { D.meta = await r.json(); if (D.tab === 'parts' || D.tab === 'generator') render(); }
  } catch (e) { /* the collections are extra facts */ }
}

// ------------------------------------------------------------------ the library and what it says

function onLibrary(lib) {
  D.lib = lib;
  D.libV++;
  if (D.waitingLib && D.libV > D.waitingLib) { D.waitingLib = 0; $('#busy').classList.add('hidden'); }
  // what uses what: part -> looks, look -> sets
  D.usage = {};
  for (const lk of lib.looks) for (const k in lk.slots) for (const n of lk.slots[k].allowed.concat(lk.slots[k].always)) {
    const u = (D.usage[k] = D.usage[k] || {});
    (u[n] = u[n] || new Set()).add(lk.name);
  }
  D.inSets = {};
  for (const s of lib.sets) for (const g of s.groups) (D.inSets[lower(g)] = D.inSets[lower(g)] || []).push(s.name);
  buildTabs();
  // typing in a field: the page waits until it is left
  const a = document.activeElement;
  if (a && $('#main').contains(a) && /INPUT|TEXTAREA|SELECT/.test(a.tagName)) { D.deferred = true; return; }
  render();
}
document.addEventListener('focusout', () => setTimeout(() => {
  const a = document.activeElement;
  if (D.deferred && !(a && $('#main').contains(a) && /INPUT|TEXTAREA|SELECT/.test(a.tagName))) { D.deferred = false; render(); }
}, 50));

const slotOf = key => D.lib && D.lib.slots.find(s => s.key === key);
const partsOf = key => (slotOf(key) || { parts: [] }).parts;
const partOf = (key, name) => partsOf(key).find(p => p.name === name);
const label = (key, name) => { const p = partOf(key, name); return p ? p.label : name; };
const lookOf = name => D.lib && D.lib.looks.find(l => lower(l.name) === lower(name));
const thumbUrl = lk => '/thumbs/' + encodeURIComponent(lk.thumb) + '?pin=' + encodeURIComponent(D.pin) + '&v=' + D.thumbV;
const collection = (key, name) => ((D.meta.collections || {})[SLOT_JSON[key]] || {})[name] || '';
const isHit = name => /_hit$/.test(name);

function swatch(p) {
  if (!p || !p.stops || !p.stops.length) return null;
  return h('span', { class: 'sw' }, p.stops.map(c => { const i = h('i'); i.style.background = c; return i; }));
}

/** The never list as a test: does this combination put a banned pair together? */
function banned(combo) {
  const has = (slot, part) => { const v = combo[slot]; return Array.isArray(v) ? v.includes(part) : v === part; };
  return (D.lib.never || []).some(n => has(n.a.slot, n.a.part) && has(n.b.slot, n.b.part));
}

/** Turns on what the parts that are on need (the tape post needs the tape fold), as the app does. */
function withRequires(combo) {
  for (const k of ['folds', 'posts']) for (const n of combo[k] || []) {
    const req = (partOf(k, n) || {}).requires || {};
    for (const rk in req) for (const r of req[rk]) {
      if (MULTI.has(rk)) { combo[rk] = combo[rk] || []; if (!combo[rk].includes(r)) combo[rk].push(r); }
    }
  }
  return combo;
}

// mixer.py's parse_rule (a playlist entry's rule), to say "not a rule" before the app does
function ruleOk(text) {
  let s = lower(text).trim().replace(/\s+/g, ' ');
  if (!s) return true;
  if (['until next', 'until next one', 'manual', 'keys', 'by hand', 'on the phrase', 'next phrase', 'the next phrase', 'phrase'].includes(s)) return true;
  const m = s.match(/^(.+?) (?:on|then on) the (?:next )?phrase$/);
  if (m) s = m[1].trim();
  const units = ['s', 'sec', 'secs', 'second', 'seconds', 'm', 'min', 'mins', 'minute', 'minutes'];
  return s.split(' or ').every(t => {
    t = t.trim();
    let x;
    if ((x = t.match(/^(?:(\d+) ?)?(bars?|phrases?)$/))) return !x[1] || +x[1] > 0;
    if (/^\d+:[0-5]\d$/.test(t)) return true;
    if ((x = t.match(/^(\d+(?:\.\d+)?) ?([a-z]+)$/)) && units.includes(x[2])) return +x[1] > 0;
    if ((x = t.match(/^(?:(\d+) ?)?drops?$/))) return !x[1] || +x[1] > 0;
    return /^(?:on the |next )drop$/.test(t);
  });
}
function autoOk(v) {
  v = lower(v).replace(/\s/g, '');
  if (!v) return true;
  return /^(off|0|no|none)$/.test(v) || /^\d+(\.\d+)?(s|sec|secs|seconds?)?$/.test(v) && parseFloat(v) > 0 || /^(\d*)(drops?|bars?|phrases?)$/.test(v) && !/^0/.test(v);
}

// ------------------------------------------------------------------ the modal: questions and pickers

function modal(build) {
  const box = $('#modalBox');
  box.innerHTML = '';
  const close = () => $('#modal').classList.add('hidden');
  build(box, close);
  $('#modal').classList.remove('hidden');
  const f = box.querySelector('input, select, button.accent');
  if (f) f.focus();
  return close;
}
$('#modal').addEventListener('click', e => { if (e.target.id === 'modal') $('#modal').classList.add('hidden'); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') $('#modal').classList.add('hidden'); });

/** Yes or no, before anything of his is deleted. */
function ask(text, yes = 'Delete') {
  return new Promise(resolve => modal((box, close) => {
    box.append(h('h3', null, text), h('div', { class: 'row' },
      btn(yes, () => { close(); resolve(true); }, 'accent danger'), btn('Cancel', () => { close(); resolve(false); })));
  }));
}

/** A line of text (a name). */
function prompt2(title, value = '', hint = '') {
  return new Promise(resolve => modal((box, close) => {
    const inp = h('input', { value });
    const ok = () => { close(); resolve(inp.value.trim()); };
    inp.onkeydown = e => { if (e.key === 'Enter') ok(); };
    box.append(h('h3', null, title), inp, hint ? h('div', { class: 'hint' }, hint) : null,
      h('div', { class: 'row' }, btn('OK', ok, 'accent'), btn('Cancel', () => { close(); resolve(null); })));
    setTimeout(() => { inp.focus(); inp.select(); }, 0);
  }));
}

function datalist(id, values) {
  let dl = document.getElementById(id);
  if (!dl) { dl = h('datalist', { id }); document.body.append(dl); }
  dl.innerHTML = '';
  for (const v of values) dl.append(h('option', { value: v }));
  return id;
}

// ------------------------------------------------------------------ the live bar

function liveButtons() {
  const L = D.live || {};
  const t = $('#transport');
  t.innerHTML = '';
  const b = (text, cmd, on, title, cls) => btn(text, () => run(cmd), (on ? 'on ' : '') + (cls || ''), title);
  t.append(
    b('Lab', { cmd: 'lab' }, L.lab && L.lab.on, 'the Mixer Lab on / off (Tab)'),
    b('◀ Back', { cmd: 'previous' }, false, 'the combination before (Shift+Backspace)'),
    b('Random ▶', { cmd: 'random' }, false, 'a new pick by the set rule (R)'),
    b('DROP', { cmd: 'drop' }, false, 'fire the drop (Space)', 'drop'),
    b('Hold', { cmd: 'hold' }, L.hold, 'hold the picture (\\)'),
    h('span', { class: 'sep' }),
    b('Auto', { cmd: 'auto', on: !(L.auto && L.auto.on) }, L.auto && L.auto.on, 'auto-cycle'),
    b('Smart', { cmd: 'smart', on: !(L.smart && L.smart.on) }, L.smart && L.smart.on, 'smart auto-cycle: stays on what looks good, leaves what is dark or boring (off: as before)'),
    b('Walk', { cmd: 'walk' }, L.walk && L.walk.on, 'the walk between looks'),
    b('Pool', { cmd: 'pool', on: false }, L.pool && L.pool.on, 'the pool is on: random picks come from it (click: off)'),
    h('span', { class: 'sep' }),
    b('List', { cmd: 'playlist', action: 'toggle' }, L.playlist && L.playlist.on, 'the playlist on / off'),
    b('⏮', { cmd: 'playlist', action: 'prev' }, false, 'the entry before'),
    b('⏭', { cmd: 'playlist', action: 'next' }, false, 'the next entry'),
    h('span', { class: 'sep' }),
    b('Love', { cmd: 'love' }, false, 'more of this'),
    b('Never', { cmd: 'never' }, false, 'never this source with this look again (mixer_never.txt)'),
  );
  const iv = L.intensity ? L.intensity.value : 1;
  const rng = h('input', { type: 'range', min: 0, max: 1.5, step: 0.05, value: iv, title: 'intensity', style: 'width:110px' });
  rng.onchange = () => run({ cmd: 'intensity', value: +rng.value });
  t.append(h('span', { class: 'sep' }), h('span', { class: 'faint' }, 'intensity'), rng);
}

function onLive(L) {
  const first = !D.live;
  const prev = D.live;
  D.live = L;
  $('#nowText').textContent = L.text || '';
  $('#nowTempo').textContent = L.tempo ? L.tempo.text : '';
  $('#nowFrom').textContent = L.from ? 'look: ' + L.from : '';
  $('#nowSet').textContent = L.namedSet ? 'set: ' + L.namedSet : (L.playlist && L.playlist.on ? 'list: ' + L.playlist.name + ' ' + (L.playlist.entry || '') : '');
  $('#nowStats').textContent = L.frames ? L.frames.fps + ' fps' + (L.flash ? '  ' + L.flash.lastSecond + ' fl/s' : '') : '';
  const dots = $('#nowDots').children;
  for (let i = 0; i < 4; i++) dots[i].classList.toggle('lit', L.tempo && L.tempo.beat === i + 1);
  const key = JSON.stringify([L.lab && L.lab.on, L.hold, L.auto && L.auto.on, L.smart && L.smart.on, L.walk && L.walk.on, L.pool && L.pool.on, L.playlist && L.playlist.on,
    L.intensity && L.intensity.value]);
  if (key !== liveButtons.key) { liveButtons.key = key; liveButtons(); }
  genLiveTick(prev, L);
  // what plays, marked in the lists (cheap: only when it changes)
  const mark = JSON.stringify([L.from, L.namedSet, L.set, L.playlist && [L.playlist.list, L.playlist.index, L.playlist.on]]);
  if (mark !== onLive.mark) { onLive.mark = mark; if (!first) markLive(); }
}

function markLive() {
  const L = D.live || {};
  document.querySelectorAll('[data-look]').forEach(el => el.classList.toggle('live', lower(el.dataset.look) === lower(L.from)));
  document.querySelectorAll('[data-set]').forEach(el => el.classList.toggle('live', el.dataset.set === L.namedSet));
}

// ------------------------------------------------------------------ tabs

function buildTabs() {
  const nav = $('#tabs');
  nav.innerHTML = '';
  const n = D.lib ? { looks: D.lib.looks.length, sets: D.lib.sets.length, playlists: D.lib.playlists.length, never: (D.lib.never || []).length,
    parts: D.lib.slots.reduce((a, s) => a + s.parts.length, 0), generator: G.results.length || '' } : {};
  for (const [k, t] of TABS) {
    nav.append(h('button', { class: D.tab === k ? 'cur' : '', onclick: () => { D.tab = k; localStorage.setItem('bogDesignerTab', k); buildTabs(); render(); } },
      t, n[k] !== undefined && n[k] !== '' ? h('span', { class: 'count' }, n[k]) : null));
  }
}

function render() {
  const m = $('#main');
  if (!D.lib) { m.innerHTML = ''; m.append(h('div', { class: 'empty' }, 'waiting for the app…')); return; }
  const scroll = [...m.querySelectorAll('.body, .side, .pane')].map(e => e.scrollTop);
  m.innerHTML = '';
  ({ looks: renderLooks, builder: renderBuilder, sets: renderSets, playlists: renderPlaylists, generator: renderGenerator,
    parts: renderParts, never: renderNever })[D.tab](m);
  [...m.querySelectorAll('.body, .side, .pane')].forEach((e, i) => { if (scroll[i]) e.scrollTop = scroll[i]; });
  markLive();
}

// ================================================================== LOOKS

function lookUses(lk, q) {
  // "palette:blood" or "blood": the look allows that part
  const [k, n] = q.includes(':') ? q.split(':') : [null, q];
  for (const s in lk.slots) {
    if (k && s !== k) continue;
    if (lk.slots[s].allowed.concat(lk.slots[s].always).some(p => lower(p) === lower(n) || lower(label(s, p)) === lower(n))) return true;
  }
  return false;
}

function renderLooks(m) {
  const S = D.looks, lib = D.lib;
  const pane = h('div', { class: 'pane', style: 'flex:1' });
  m.append(pane);
  const sections = uniq(lib.looks.map(l => l.section).filter(Boolean));
  const q = h('input', { type: 'search', placeholder: 'search looks (name, parts, line)…', value: S.q });
  q.oninput = () => { S.q = q.value; drawGrid(); };
  const sel = (value, opts, set, first) => {
    const s = h('select', null, h('option', { value: '' }, first), opts.map(o => h('option', { value: o }, o)));
    s.value = value;
    s.onchange = () => { set(s.value); drawGrid(); };
    return s;
  };
  const uses = h('input', { placeholder: 'uses part (blood, palette:blood)', value: S.uses, style: 'width:200px' });
  uses.oninput = () => { S.uses = uses.value.trim(); drawGrid(); };
  pane.append(h('div', { class: 'toolbar' }, q,
    sel(S.section, sections, v => S.section = v, 'every section'),
    sel(S.set, lib.sets.map(s => s.name), v => S.set = v, 'in any set'),
    sel(S.mood, MOODS, v => S.mood = v, 'any mood'), uses,
    sel(S.sort === 'file' ? '' : S.sort, ['name', 'section'], v => S.sort = v || 'file', 'file order'),
    h('span', { class: 'grow' }),
    btn('+ New look', () => { builderNew(); goTab('builder'); }, 'accent'),
    btn('From the screen', () => { builderFromScreen(); goTab('builder'); }, '', 'the combination playing now, into the builder')));
  if (lib.problems && lib.problems.groups && lib.problems.groups.length)
    pane.append(h('div', { class: 'problems' }, lib.problems.groups.slice(0, 4).join(' · ')));
  const bulk = h('div');
  const grid = h('div', { class: 'grid' });
  pane.append(bulk, grid);
  function drawGrid() {
    let list = lib.looks.slice();
    const t = lower(S.q);
    if (t) list = list.filter(l => lower(l.name + ' ' + l.text + ' ' + l.section).includes(t));
    if (S.section) list = list.filter(l => l.section === S.section);
    if (S.set) { const st = lib.sets.find(s => s.name === S.set); const names = new Set((st ? st.groups : []).map(lower)); list = list.filter(l => names.has(lower(l.name))); }
    if (S.mood) list = list.filter(l => l.moods.includes(S.mood));
    if (S.uses) list = list.filter(l => lookUses(l, S.uses));
    if (S.sort === 'name') list.sort((a, b) => a.name.localeCompare(b.name));
    if (S.sort === 'section') list.sort((a, b) => a.section.localeCompare(b.section) || a.line - b.line);
    grid.innerHTML = '';
    if (!list.length) grid.append(h('div', { class: 'empty' }, 'no looks here'));
    for (const lk of list) grid.append(lookCard(lk, drawBulk));
    drawBulk();
  }
  function drawBulk() {
    bulk.innerHTML = '';
    const names = [...S.sel].filter(n => lookOf(n));
    if (!names.length) return;
    bulk.append(h('div', { class: 'bulk row' }, h('b', null, names.length + ' marked'),
      btn('Play them as the set', async () => {
        await run({ cmd: 'group.solo', name: names[0] });
        for (const n of names.slice(1)) await send({ cmd: 'group.toggle', name: n, on: true, pick: false });
      }, '', 'the first plays, the others join the set (R and auto-cycle pick from them)'),
      btn('Add to a set…', () => pickSet(names)),
      btn('New set from them', async () => {
        const n = await prompt2('A name for the new set');
        if (n) { const r = await run({ cmd: 'set.create', name: n, looks: names, auto: '8' }, { write: true, ok: 'set made: ' + n }); if (r.ok) S.sel.clear(); }
      }),
      btn('New playlist from them', async () => {
        const n = await prompt2('A name for the new playlist', '', 'each look an entry; the rule can be changed in Playlists');
        if (n) await run({ cmd: 'playlist.create', name: n, rule: '2 min', entries: names.map(x => 'groups=' + x) }, { write: true, ok: 'playlist made: ' + n });
      }),
      btn('Merge into one look…', async () => {
        const n = await prompt2('A name for the merged look', '', 'the union of their parts (the originals stay)');
        if (n) await run({ cmd: 'look.merge', names, to: n }, { write: true });
      }),
      btn('Generator from them', () => { genFromLooks(names); goTab('generator'); }, '', 'their parts become the generator\'s choices'),
      h('span', { class: 'grow' }),
      btn('Delete them…', async () => {
        if (!await ask('Delete ' + names.length + ' looks from mixer_groups.txt? (a copy is kept in backups/)')) return;
        for (const n of names) await run({ cmd: 'look.delete', name: n });
        S.sel.clear(); waitLibrary(); drawGrid();
      }, 'danger'),
      btn('Clear marks', () => { S.sel.clear(); drawGrid(); }, 'ghost')));
  }
  drawGrid();
}

function lookCard(lk, onMark) {
  const S = D.looks;
  const box = h('input', { type: 'checkbox', checked: S.sel.has(lk.name), onclick: e => e.stopPropagation() });
  box.onchange = () => { box.checked ? S.sel.add(lk.name) : S.sel.delete(lk.name); card.classList.toggle('sel', box.checked); onMark(); };
  const th = h('div', { class: 'thumb', title: 'play it', onclick: () => run({ cmd: 'look.play', name: lk.name }) });
  const img = new Image();
  img.onload = () => { th.style.backgroundImage = 'url("' + img.src + '")'; };
  img.onerror = () => th.append(h('div', { class: 'nothumb' }, 'no picture yet (play it once)'));
  img.src = thumbUrl(lk);
  th.append(box, h('button', { class: 'small accent play', onclick: e => { e.stopPropagation(); run({ cmd: 'look.play', name: lk.name }); } }, '▶ Play'));
  const sets = D.inSets[lower(lk.name)] || [];
  const card = h('div', { class: 'look' + (S.sel.has(lk.name) ? ' sel' : ''), 'data-look': lk.name }, th,
    h('div', { class: 'info' },
      h('div', { class: 'lname', title: lk.name }, lk.name),
      h('div', { class: 'row' }, lk.section ? h('span', { class: 'chip' }, lk.section) : null,
        lk.moods.map(m => h('span', { class: 'chip mood' }, m)),
        lk.rhythm && lk.rhythm.on ? h('span', { class: 'chip rh', title: lk.rhythm.text }, 'rhythm ' + (lk.rhythm.preset || 'custom')) : null,
        sets.map(s => h('span', { class: 'chip set' }, s))),
      h('div', { class: 'line', title: lk.text }, lk.text.slice(lk.text.indexOf(':') + 1).trim())),
    h('div', { class: 'acts' },
      btn('Edit', () => { builderLoad(lk.name); goTab('builder'); }, 'small'),
      btn('In set', () => run({ cmd: 'group.toggle', name: lk.name }), 'small', 'in / out of the set playing'),
      btn('Duplicate', () => run({ cmd: 'look.duplicate', name: lk.name }, { write: true }), 'small'),
      btn('Rename', async () => { const n = await prompt2('Rename ' + lk.name, lk.name, 'the named sets that use it follow'); if (n && n !== lk.name) run({ cmd: 'look.rename', name: lk.name, to: n }, { write: true }); }, 'small'),
      btn('Add to set', () => pickSet([lk.name]), 'small'),
      btn('Delete', async () => { if (await ask('Delete the look "' + lk.name + '"? (a copy is kept in backups/)')) run({ cmd: 'look.delete', name: lk.name }, { write: true }); }, 'small danger')));
  return card;
}

function pickSet(names) {
  modal((box, close) => {
    const s = h('select', null, D.lib.sets.map(x => h('option', { value: x.name }, x.name)));
    const nn = h('input', { placeholder: 'or a new set called…' });
    box.append(h('h3', null, 'Add ' + (names.length === 1 ? '"' + names[0] + '"' : names.length + ' looks') + ' to a set'), s, nn,
      h('div', { class: 'row' }, btn('Add', async () => {
        close();
        if (nn.value.trim()) await run({ cmd: 'set.create', name: nn.value.trim(), looks: names, auto: '8' }, { write: true, ok: 'set made' });
        else await run({ cmd: 'set.add', name: s.value, looks: names }, { write: true, ok: 'added to ' + s.value });
      }, 'accent'), btn('Cancel', close)));
  });
}

function goTab(t) { D.tab = t; localStorage.setItem('bogDesignerTab', t); buildTabs(); render(); }

// ================================================================== BUILDER

// rows: {key: {mode: 'out'|'any'|'these', ticks: {name: 1 (may be on / one of) | 2 (always on, folds and posts)}}}
const B = JSON.parse(localStorage.getItem('bogDesignerBuilder') || 'null') || { base: '', name: '', rows: {}, focus: {}, moods: [], rhythm: { preset: 'none' }, near: [], set: '', thumb: true, open: {} };
const keepBuilder = () => localStorage.setItem('bogDesignerBuilder', JSON.stringify(B));
function brow(k) { return (B.rows[k] = B.rows[k] || { mode: 'out', ticks: {} }); }

function builderNew() {
  Object.assign(B, { base: '', name: '', rows: {}, focus: {}, moods: [], rhythm: { preset: 'none' }, near: [], set: '', thumb: true });
  keepBuilder();
}

function builderFromCombo(c, name) {
  builderNew();
  B.name = name || '';
  for (const k of LINE_ORDER) {
    const r = brow(k);
    const v = c[k];
    if (MULTI.has(k)) { r.mode = 'these'; for (const n of v || []) r.ticks[n] = 2; }
    else if (v && !(k.startsWith('back') && k !== 'back' && c.back === 'none')) { r.mode = 'these'; r.ticks[v] = 1; B.focus[k] = v; }
  }
  if (c.back === 'none') for (const k of ['backstyle', 'backswap', 'backpal']) B.rows[k] = { mode: 'out', ticks: {} };
  keepBuilder();
}
function builderFromScreen() { if (D.live) builderFromCombo(D.live.combo); }

function builderLoad(name) {
  const lk = lookOf(name);
  if (!lk) return;
  builderNew();
  B.base = lk.name;
  B.name = lk.name;
  for (const k of LINE_ORDER) {
    const sp = lk.slots[k], r = brow(k);
    if (!sp) continue;
    if (sp.any && !sp.always.length) { r.mode = 'any'; continue; }
    r.mode = 'these';
    for (const n of sp.allowed) r.ticks[n] = 1;
    for (const n of sp.always) r.ticks[n] = 2;
  }
  B.moods = lk.moods.slice();
  const rh = lk.rhythm || {};
  B.rhythm = rh.on ? { preset: rh.preset || 'custom', pace: rh.pace, size: String(rh.size === 4 ? 'all' : rh.size), drop: rh.drop || 'nothing', movers: rh.movers || [],
    bar1Fold: rh.bar1Fold, lastStutter: rh.lastStutter, energy: rh.energy } : { preset: 'none' };
  B.near = (lk.near || []).slice();
  keepBuilder();
}

/** The builder's rows as look.save's slots (every row: null = left out). */
function builderSlots() {
  const out = {};
  for (const k of LINE_ORDER) {
    const r = brow(k);
    if (r.mode === 'out') out[k] = null;
    else if (r.mode === 'any') out[k] = ['*'].concat(Object.keys(r.ticks).filter(n => r.ticks[n] === 2).map(n => '+' + n));
    else out[k] = Object.keys(r.ticks).map(n => (r.ticks[n] === 2 && MULTI.has(k) ? '+' : '') + n);
  }
  return out;
}

/** One combination from the builder: the part in focus (or the first) for each pick row, the ticked folds and posts. */
function builderCombo(randomize) {
  const c = {};
  for (const k of LINE_ORDER) {
    const r = brow(k);
    if (r.mode === 'out') continue;
    const all = partsOf(k).map(p => p.name);
    const ticked = r.mode === 'any' ? all : Object.keys(r.ticks);
    if (MULTI.has(k)) c[k] = r.mode === 'any' ? Object.keys(r.ticks).filter(n => r.ticks[n] === 2) : Object.keys(r.ticks);
    else if (ticked.length) c[k] = randomize ? ticked[Math.floor(Math.random() * ticked.length)] : (B.focus[k] && ticked.includes(B.focus[k]) ? B.focus[k] : ticked[0]);
  }
  return withRequires(c);
}

function builderRhythm() {
  const r = B.rhythm || { preset: 'none' };
  if (r.preset === 'custom') return { preset: 'custom', pace: r.pace || 'bar', size: r.size || '1', drop: r.drop || 'nothing', movers: r.movers || [],
    bar1Fold: !!r.bar1Fold, lastStutter: !!r.lastStutter, energy: r.energy !== false };
  return r.preset || 'none';
}

async function builderSave(asNew) {
  const name = B.name.trim();
  if (!name) return flash('a name for the look, please', true);
  for (const k of ['source', 'motion', 'look']) if (brow(k).mode === 'these' && !Object.keys(brow(k).ticks).length) return flash(SLOT_NAME[k] + ': tick a part, or leave the row out', true);
  const cmd = { cmd: 'look.save', name, slots: builderSlots(), moods: B.moods, rhythm: builderRhythm(), near: B.near, thumb: !!B.thumb };
  if (B.base && !asNew) cmd.base = B.base; else cmd.asNew = true;
  if (B.set) cmd.set = B.set;
  const r = await run(cmd, { write: true });
  if (r.ok) {
    const saved = r.data && r.data.name || name;
    flash('saved: ' + saved + (r.data && r.data.warning ? '  (' + r.data.warning + ')' : ''));
    B.base = saved; B.name = saved; keepBuilder(); render();
  }
}

function renderBuilder(m) {
  const pane = h('div', { class: 'pane', style: 'flex:1' });
  m.append(pane);
  const nm = h('input', { value: B.name, placeholder: 'the look\'s name', style: 'width:280px;font-weight:700' });
  nm.oninput = () => { B.name = nm.value; keepBuilder(); };
  const setSel = h('select', { title: 'also put it into this named set' }, h('option', { value: '' }, 'no set'), D.lib.sets.map(s => h('option', { value: s.name }, 'into set: ' + s.name)));
  setSel.value = B.set || '';
  setSel.onchange = () => { B.set = setSel.value; keepBuilder(); };
  const thumb = h('input', { type: 'checkbox', checked: B.thumb });
  thumb.onchange = () => { B.thumb = thumb.checked; keepBuilder(); };
  pane.append(h('div', { class: 'section' },
    h('div', { class: 'row' }, nm,
      B.base ? h('span', { class: 'chip set' }, 'editing ' + B.base) : h('span', { class: 'chip' }, 'a new look'),
      h('span', { class: 'grow' }),
      btn('▶ Fire this combination', () => run({ cmd: 'combo', combo: builderCombo(false) }), 'accent', 'each row\'s part in focus (outlined) or its first; the ticked folds and posts'),
      btn('Random from it', () => run({ cmd: 'random', slots: builderSlotsForRandom() }), '', 'the app\'s own pick from what is ticked'),
      btn('Fire a random combo', () => run({ cmd: 'combo', combo: builderCombo(true) }), '', 'any of the ticked parts, exactly as it comes out')),
    h('div', { class: 'row', style: 'margin-top:8px' },
      btn('New', () => { builderNew(); render(); }), btn('From the screen', () => { builderFromScreen(); render(); }),
      h('select', { onchange: e => { if (e.target.value) { builderLoad(e.target.value); render(); } } }, h('option', { value: '' }, 'load a look…'),
        D.lib.looks.map(l => h('option', { value: l.name }, l.name))),
      btn('To the generator', () => { genFromBuilder(); goTab('generator'); }, '', 'these rows become the generator\'s choices'),
      h('span', { class: 'grow' }), setSel,
      h('label', { class: 'chk', title: 'take its thumbnail from the screen now (fire it first)' }, thumb, 'thumbnail from the screen'),
      B.base ? btn('Save over "' + B.base + '"', () => builderSave(false), 'accent') : null,
      btn(B.base ? 'Save as a new look' : 'Save the look', () => builderSave(true), B.base ? '' : 'accent'))));
  // the rows
  const rows = h('div', { class: 'section' });
  pane.append(rows);
  for (const k of LINE_ORDER) rows.append(builderRow(k));
  // the look's options
  pane.append(builderOptions());
}

function builderSlotsForRandom() {
  const s = builderSlots(), out = {};
  for (const k in s) if (s[k]) out[k] = s[k];
  return out;
}

function builderRow(k) {
  const r = brow(k), multi = MULTI.has(k), parts = partsOf(k);
  const box = h('div', { class: 'slotrow' });
  const seg = h('span', { class: 'seg' }, [['out', 'left out'], ['any', 'any'], ['these', 'these']].map(([v, t]) =>
    h('button', { class: r.mode === v ? 'cur' : '', onclick: () => { r.mode = v; keepBuilder(); box.replaceWith(builderRow(k)); },
      title: v === 'out' ? 'the row is not in the look (filled from the others in the set, or stays)' : v === 'any' ? 'every part' : 'only the ticked parts' }, t)));
  const ticked = Object.keys(r.ticks);
  const summary = r.mode === 'out' ? 'not in the look' : r.mode === 'any' ? 'any ' + SLOT_NAME[k].toLowerCase() + (ticked.length ? ', always: ' + ticked.map(n => label(k, n)).join(', ') : '')
    : ticked.length ? ticked.map(n => (r.ticks[n] === 2 && multi ? '+' : '') + label(k, n)).join(', ') : multi ? 'none at all' : 'tick one or more';
  const open = !!B.open[k];
  const flt = h('input', { type: 'search', placeholder: 'filter', style: 'width:140px', value: B.open[k + '_q'] || '' });
  box.append(h('div', { class: 'head' }, h('span', { class: 'title' }, SLOT_NAME[k]), seg,
    h('span', { class: 'summary grow' }, summary),
    r.mode !== 'out' ? btn(open ? 'hide parts' : 'parts (' + parts.length + ')', () => { B.open[k] = !open; keepBuilder(); box.replaceWith(builderRow(k)); }, 'small') : null,
    r.mode === 'these' && ticked.length ? btn('clear', () => { r.ticks = {}; keepBuilder(); box.replaceWith(builderRow(k)); }, 'small ghost') : null));
  if (r.mode !== 'out' && open) {
    const ticks = h('div', { class: 'ticks' });
    let shownParts = [];
    const draw = () => {
      ticks.innerHTML = '';
      const q = lower(flt.value);
      shownParts = [];
      for (const p of parts) {
        if (q && !lower(p.name + ' ' + p.label + ' ' + (p.about || '') + ' ' + collection(k, p.name)).includes(q)) continue;
        shownParts.push(p);
        const t = r.ticks[p.name] || 0;
        const el = h('span', { class: 'tick' + (t ? ' t' + (multi ? t : 1) : '') + (B.focus[k] === p.name && !multi ? ' focus' : ''),
          title: (p.about || '') + (p.origin ? '  (from ' + p.origin + ')' : '') + (multi ? '\nclick: may be on / always on / off' : '\nclick: tick; again: untick. Shift-click: fire it now') },
        swatch(p), p.label);
        el.onclick = e => {
          if (e.shiftKey && !multi) { run({ cmd: 'set', slot: k, part: p.name }); B.focus[k] = p.name; keepBuilder(); draw(); return; }
          if (r.mode === 'any' && !multi) r.mode = 'these';
          const v = r.ticks[p.name] || 0;
          const nv = multi ? (v + 1) % 3 : v ? 0 : 1;
          if (nv) r.ticks[p.name] = nv; else delete r.ticks[p.name];
          if (!multi && nv) B.focus[k] = p.name;
          keepBuilder();
          box.querySelector('.summary').textContent = '…';
          draw();
        };
        ticks.append(el);
      }
    };
    flt.oninput = () => { B.open[k + '_q'] = flt.value; keepBuilder(); draw(); };
    box.append(h('div', { class: 'row', style: 'margin-bottom:6px' }, flt,
      btn('tick all shown', () => { for (const p of shownParts) r.ticks[p.name] = r.ticks[p.name] || 1; if (r.mode === 'any') r.mode = 'these'; keepBuilder(); box.replaceWith(builderRow(k)); }, 'small'),
      btn('untick all shown', () => { for (const p of shownParts) delete r.ticks[p.name]; keepBuilder(); box.replaceWith(builderRow(k)); }, 'small'),
      h('span', { class: 'hint' }, multi ? 'click: may be on (yellow) / always on (filled) / off' : 'click: tick · shift-click: fire it now · outlined: the one "Fire" uses')), ticks);
    draw();
  }
  return box;
}

function builderOptions() {
  const lib = D.lib, rc = lib.rhythmChoices || {};
  const box = h('div', { class: 'section' }, h('h2', null, 'The look\'s options'));
  const moods = h('div', { class: 'row' }, h('span', { class: 'title muted', style: 'width:96px' }, 'Moods'), MOODS.map(m =>
    btn(m, e => { B.moods = B.moods.includes(m) ? B.moods.filter(x => x !== m) : B.moods.concat(m); keepBuilder(); e.target.classList.toggle('on'); }, B.moods.includes(m) ? 'on small' : 'small')),
  h('span', { class: 'hint' }, 'the chapters (mood drives) pick looks by these'));
  const r = B.rhythm = B.rhythm || { preset: 'none' };
  const presets = (rc.presets || ['none', 'slowburn', 'pulse', 'punchy', 'hold', 'float']).concat('custom');
  const custom = h('div', { class: 'row', style: 'margin:6px 0 0 104px' });
  const pre = h('select', null, presets.map(p => h('option', { value: p }, p)));
  pre.value = r.preset || 'none';
  const drawCustom = () => {
    custom.innerHTML = '';
    if (r.preset !== 'custom') return;
    const sel = (key, opts, title) => { const s = h('select', { title }, opts.map(o => h('option', { value: o }, o))); s.value = r[key] || opts[0]; s.onchange = () => { r[key] = s.value; keepBuilder(); }; return h('label', { class: 'chk' }, title, s); };
    const chk = (key, title, def) => { const c = h('input', { type: 'checkbox', checked: r[key] === undefined ? def : r[key] }); c.onchange = () => { r[key] = c.checked; keepBuilder(); }; return h('label', { class: 'chk' }, c, title); };
    custom.append(sel('pace', rc.paces || ['none', 'beat', 'bar', '2bars', '4bars', '8bars', 'phrase'], 'pace'),
      sel('size', rc.sizes || ['1', '2', '3', 'all'], 'rows a step'),
      sel('drop', rc.drops || ['nothing'], 'on the drop'),
      chk('bar1Fold', 'bar 1: a fold flips', false), chk('lastStutter', 'last bar stutters', false), chk('energy', 'follows the energy', true),
      h('span', { class: 'muted' }, 'movers:'),
      LINE_ORDER.map(k => { const c = h('input', { type: 'checkbox', checked: (r.movers || []).includes(k) }); c.onchange = () => { r.movers = (r.movers || []).filter(x => x !== k).concat(c.checked ? [k] : []); keepBuilder(); }; return h('label', { class: 'chk' }, c, k); }));
  };
  pre.onchange = () => { r.preset = pre.value; keepBuilder(); drawCustom(); };
  drawCustom();
  const nearIn = h('input', { list: datalist('dl-looks', lib.looks.map(l => l.name)), placeholder: 'a neighbour look (the walk)…', style: 'width:260px' });
  const nearChips = h('span', { class: 'row' });
  const drawNear = () => { nearChips.innerHTML = ''; for (const n of B.near) nearChips.append(h('span', { class: 'chip' }, n, h('button', { onclick: () => { B.near = B.near.filter(x => x !== n); keepBuilder(); drawNear(); } }, '×'))); };
  nearIn.onchange = () => { const v = nearIn.value.trim(); if (v && !B.near.includes(v)) { B.near.push(v); keepBuilder(); drawNear(); } nearIn.value = ''; };
  drawNear();
  box.append(moods,
    h('div', { class: 'row', style: 'margin-top:8px' }, h('span', { class: 'title muted', style: 'width:96px' }, 'Rhythm'), pre,
      h('span', { class: 'hint' }, 'how it moves while it plays: hold = stays put (the drop changes it), pulse, punchy, slowburn, float, or custom')), custom,
    h('div', { class: 'row', style: 'margin-top:8px' }, h('span', { class: 'title muted', style: 'width:96px' }, 'Near'), nearIn, nearChips));
  return box;
}

// ================================================================== SETS

function setDraft(name) {
  const s = D.lib.sets.find(x => x.name === name);
  if (!s) return null;
  const a = s.auto || {};
  const m = (s.text.match(/\bauto\s*=\s*(\S+)/) || [])[1] || '';
  const own = /\bmoods?\s*=/.test(s.text) ? s.moods.slice() : [];
  return { orig: name, name, looks: s.groups.slice(), auto: m, moods: own, dirty: false, given: a.given };
}

function renderSets(m) {
  const S = D.sets, lib = D.lib;
  if (S.sel && !lib.sets.find(s => s.name === S.sel) && !(S.draft && S.draft.dirty)) S.sel = null;
  if (!S.sel && lib.sets.length) S.sel = lib.sets[0].name;
  if (!S.draft || (S.draft.orig !== S.sel) || !S.draft.dirty) S.draft = setDraft(S.sel);
  const split = h('div', { class: 'split' });
  m.append(split);
  const side = h('div', { class: 'side' });
  const list = h('div', { class: 'list' });
  side.append(h('div', { class: 'row', style: 'margin-bottom:8px' }, h('h2', { class: 'grow', style: 'margin:0' }, 'Named sets'),
    btn('+ New set', async () => {
      const n = await prompt2('A name for the new set', '', 'it starts with the look playing now (or the first look); add more after');
      if (!n) return;
      const first = D.live && D.live.from && lookOf(D.live.from) ? D.live.from : lib.looks[0].name;
      const r = await run({ cmd: 'set.create', name: n, looks: [first], auto: '8' }, { write: true });
      if (r.ok) { S.sel = n; S.draft = null; }
    }, 'small accent')));
  lib.sets.forEach((s, i) => {
    const it = h('div', { class: 'item' + (s.name === S.sel ? ' sel' : ''), 'data-set': s.name, onclick: () => { if (S.draft && S.draft.dirty && S.sel !== s.name && !confirm('Leave the changes to ' + S.sel + ' unsaved?')) return; S.sel = s.name; S.draft = null; render(); } },
      h('span', { class: 'handle', title: 'drag to move' }, '⋮⋮'), h('span', { class: 'name' }, s.name),
      h('span', { class: 'meta' }, s.groups.length + (s.moods.length ? ' · ' + s.moods.join(',') : '')));
    sortable(it, list, i, (from, to) => run({ cmd: 'set.move', name: lib.sets[from].name, to }, { write: true }));
    list.append(it);
  });
  side.append(list, h('div', { class: 'hint', style: 'margin-top:10px' }, 'V / B in the app step through these in this order. Drag to reorder.'));
  const body = h('div', { class: 'body' });
  split.append(side, body);
  const d = S.draft;
  if (!d) { body.append(h('div', { class: 'empty' }, 'no named sets yet')); return; }
  const dirty = () => { d.dirty = true; save.disabled = false; save.classList.add('accent'); };
  const nm = h('input', { value: d.name, style: 'width:280px;font-weight:700' });
  nm.oninput = () => { d.name = nm.value; dirty(); };
  const au = h('input', { value: d.auto, list: datalist('dl-auto', AUTO_CHOICES), placeholder: 'auto-cycle', style: 'width:120px', title: 'off, seconds (8), drop, 2drops, bar, 8bars, phrase, 2phrases' });
  au.oninput = () => { d.auto = au.value.trim(); au.style.borderColor = autoOk(d.auto) ? '' : 'var(--red)'; dirty(); };
  const save = btn('Save changes', async () => {
    if (!autoOk(d.auto)) return flash('auto: off, 8 (seconds), drop, 2drops, bar, 8bars, phrase or 2phrases', true);
    const r = await run({ cmd: 'set.edit', name: d.orig, to: d.name, looks: d.looks, auto: d.auto, moods: d.moods }, { write: true, ok: 'saved' });
    if (r.ok) { S.sel = d.name; d.dirty = false; S.draft = null; }
  });
  save.disabled = !d.dirty;
  if (d.dirty) save.classList.add('accent');
  body.append(h('div', { class: 'section' },
    h('div', { class: 'row' }, nm, h('span', { class: 'muted' }, 'auto'), au,
      h('span', { class: 'muted' }, 'moods'), MOODS.map(mo => btn(mo, e => { d.moods = d.moods.includes(mo) ? d.moods.filter(x => x !== mo) : d.moods.concat(mo); e.target.classList.toggle('on'); dirty(); }, d.moods.includes(mo) ? 'small on' : 'small')),
      h('span', { class: 'grow' }), save, btn('Revert', () => { S.draft = null; render(); }, 'ghost')),
    h('div', { class: 'row', style: 'margin-top:8px' },
      btn('▶ Recall it live', () => run({ cmd: 'set.recall', name: d.orig }), 'accent', 'its looks become the set, and a pick'),
      btn('Duplicate', () => run({ cmd: 'set.duplicate', name: d.orig }, { write: true })),
      btn('To the generator', () => { genFromLooks(d.looks); goTab('generator'); }),
      h('span', { class: 'grow' }),
      btn('Delete the set…', async () => { if (await ask('Delete the set "' + d.orig + '"? (its looks stay; a copy is kept in backups/)')) { const r = await run({ cmd: 'set.delete', name: d.orig, confirm: true }, { write: true }); if (r.ok) { S.sel = null; S.draft = null; } } }, 'danger'))));
  // its looks
  const looks = h('div', { class: 'list' });
  const drawLooks = () => {
    looks.innerHTML = '';
    d.looks.forEach((n, i) => {
      const lk = lookOf(n);
      const moveSel = h('select', { class: 'small', title: 'move it to another set (saves at once)' }, h('option', { value: '' }, 'move to…'),
        lib.sets.filter(s => s.name !== d.orig).map(s => h('option', { value: s.name }, s.name)));
      moveSel.onchange = async () => { if (!moveSel.value) return; if (d.dirty) { flash('save the changes first', true); moveSel.value = ''; return; } await run({ cmd: 'look.move', name: n, from: d.orig, to: moveSel.value }, { write: true, ok: 'moved to ' + moveSel.value }); };
      const it = h('div', { class: 'item', 'data-look': n },
        h('span', { class: 'handle' }, '⋮⋮'), h('span', { class: 'name' }, n, lk ? null : h('span', { class: 'chip warn', style: 'margin-left:6px' }, 'no such look')),
        lk ? btn('▶', () => run({ cmd: 'look.play', name: n }), 'small', 'play it') : null,
        lk ? btn('Edit', () => { builderLoad(n); goTab('builder'); }, 'small') : null, moveSel,
        btn('×', () => { d.looks.splice(i, 1); dirty(); drawLooks(); }, 'small ghost', 'take it out of the set'));
      sortable(it, looks, i, (from, to) => { const [x] = d.looks.splice(from, 1); d.looks.splice(to > from ? to - 1 : to, 0, x); dirty(); drawLooks(); });
      looks.append(it);
    });
  };
  drawLooks();
  const add = h('input', { list: datalist('dl-looks', lib.looks.map(l => l.name)), placeholder: 'add a look by name…', style: 'width:300px' });
  const addIt = () => { const v = add.value.trim(); const lk = lookOf(v); if (!lk) return flash('no look called ' + v, true); if (!d.looks.some(x => lower(x) === lower(lk.name))) { d.looks.push(lk.name); dirty(); drawLooks(); } add.value = ''; };
  add.onkeydown = e => { if (e.key === 'Enter') addIt(); };
  const marked = [...D.looks.sel];
  body.append(h('div', { class: 'section' }, h('h2', null, 'Its looks (' + d.looks.length + ')'), looks,
    h('div', { class: 'row', style: 'margin-top:8px' }, add, btn('Add', addIt),
      marked.length ? btn('Add the ' + marked.length + ' marked in Looks', () => { for (const n of marked) if (!d.looks.includes(n)) d.looks.push(n); dirty(); drawLooks(); }) : null,
      D.live && D.live.from ? btn('Add the look playing (' + D.live.from + ')', () => { if (!d.looks.includes(D.live.from)) { d.looks.push(D.live.from); dirty(); drawLooks(); } }) : null),
    h('div', { class: 'hint', style: 'margin-top:6px' }, 'Drag to reorder · Save changes writes mixer_sets.txt (a copy is kept first).')));
}

/** Drag to reorder: el is item index i of the list; onMove(from, to) with to = the index it is dropped before. */
function sortable(el, list, i, onMove) {
  el.draggable = true;
  el.dataset.idx = i;
  el.addEventListener('dragstart', e => { e.dataTransfer.setData('text/plain', String(i)); e.dataTransfer.effectAllowed = 'move'; el.classList.add('dragging'); sortable.list = list; });
  el.addEventListener('dragend', () => el.classList.remove('dragging'));
  el.addEventListener('dragover', e => { if (sortable.list !== list) return; e.preventDefault(); el.classList.add('over'); });
  el.addEventListener('dragleave', () => el.classList.remove('over'));
  el.addEventListener('drop', e => {
    e.preventDefault();
    el.classList.remove('over');
    if (sortable.list !== list) return;
    const from = +e.dataTransfer.getData('text/plain');
    if (from !== i) onMove(from, i);
  });
}

// ================================================================== PLAYLISTS

function plDraft(name) {
  const p = D.lib.playlists.find(x => x.name === name);
  if (!p) return null;
  const hdr = p.text.slice(p.text.indexOf(':') + 1).split('#')[0].trim();
  const tm = hdr.match(/(^|\s)then\s+(.+)$/i);
  return {
    orig: name, name, rule: tm ? hdr.slice(0, tm.index).trim() : hdr, then: tm ? tm[2].trim() : '', dirtyHead: false, dirty: false,
    entries: p.entries.map(e => entryFrom(e)),
  };
}

function entryFrom(e) {
  const t = e.text.split('#')[0];
  const fm = t.match(/^\s*(set|groups|preset)\s*=\s*/i);
  const am = t.match(/(^|\s)auto\s*=\s*(\S+)/i);
  return { orig: e.text.trim(), force: fm ? fm[1].toLowerCase() : '', what: e.what || e.label, rule: e.ownRule ? e.rule : '', auto: am ? am[2] : '',
    kind: e.kind, problem: e.problem || '', changed: false };
}

function entryText(e) {
  if (!e.changed && e.orig) return e.orig;
  let t = (e.force ? e.force + '=' : '') + e.what.trim();
  if (e.rule.trim()) t += '    ' + e.rule.trim();
  if (e.auto.trim()) t += '  auto=' + e.auto.trim();
  return t;
}

function renderPlaylists(m) {
  const S = D.pls, lib = D.lib;
  if (S.sel && !lib.playlists.find(p => p.name === S.sel) && !(S.draft && (S.draft.dirty || S.draft.dirtyHead))) S.sel = null;
  if (!S.sel && lib.playlists.length) S.sel = lib.playlists[0].name;
  if (!S.draft || S.draft.orig !== S.sel || !(S.draft.dirty || S.draft.dirtyHead)) S.draft = plDraft(S.sel);
  const split = h('div', { class: 'split' });
  m.append(split);
  const side = h('div', { class: 'side' });
  const list = h('div', { class: 'list' });
  const L = D.live || {};
  side.append(h('div', { class: 'row', style: 'margin-bottom:8px' }, h('h2', { class: 'grow', style: 'margin:0' }, 'Playlists'),
    btn('+ New playlist', async () => {
      const n = await prompt2('A name for the new playlist');
      if (!n) return;
      const r = await run({ cmd: 'playlist.create', name: n, rule: '2 min', entries: [] }, { write: true });
      if (r.ok) { S.sel = n; S.draft = null; }
    }, 'small accent')));
  lib.playlists.forEach((p, i) => {
    const live = L.playlist && L.playlist.on && L.playlist.list === i;
    const it = h('div', { class: 'item' + (p.name === S.sel ? ' sel' : '') + (live ? ' live' : ''), onclick: () => { if (S.draft && (S.draft.dirty || S.draft.dirtyHead) && S.sel !== p.name && !confirm('Leave the changes to ' + S.sel + ' unsaved?')) return; S.sel = p.name; S.draft = null; render(); } },
      h('span', { class: 'handle' }, '⋮⋮'), h('span', { class: 'name' }, p.name), h('span', { class: 'meta' }, p.entries.length + ' · ' + (p.rule || '')));
    sortable(it, list, i, (from, to) => run({ cmd: 'playlist.move', name: lib.playlists[from].name, to }, { write: true }));
    list.append(it);
  });
  side.append(list, h('div', { class: 'hint', style: 'margin-top:10px' }, '/ in the app plays the playlist picked here (Shift , . picks). Drag to reorder.'));
  if (lib.problems && lib.problems.playlists && lib.problems.playlists.length) side.append(h('div', { class: 'problems', style: 'margin-top:8px' }, lib.problems.playlists.join(' · ')));
  const body = h('div', { class: 'body' });
  split.append(side, body);
  const d = S.draft;
  if (!d) { body.append(h('div', { class: 'empty' }, 'no playlists yet')); return; }
  const idx = lib.playlists.findIndex(p => p.name === d.orig);
  // the name line
  const nm = h('input', { value: d.name, style: 'width:240px;font-weight:700' });
  const rule = h('input', { value: d.rule, list: datalist('dl-rules', RULE_CHOICES), placeholder: 'rule for entries without one', style: 'width:180px' });
  const thenSel = h('select', null, h('option', { value: '' }, 'then: from the top'), h('option', { value: 'stop' }, 'then: stop'),
    lib.playlists.filter(p => p.name !== d.orig).map(p => h('option', { value: p.name }, 'then: ' + p.name)));
  thenSel.value = d.then && lower(d.then) !== 'loop' ? (lower(d.then) === 'stop' || lower(d.then) === 'end' ? 'stop' : d.then) : '';
  const saveHead = btn('Save', async () => {
    if (!ruleOk(d.rule)) return flash('not a rule: ' + d.rule, true);
    const r = await run({ cmd: 'playlist.edit', name: d.orig, to: d.name, rule: d.rule, then: d.then }, { write: true, ok: 'saved' });
    if (r.ok) { S.sel = d.name; d.dirtyHead = false; if (!d.dirty) S.draft = null; else d.orig = d.name; }
  }, d.dirtyHead ? 'accent' : '');
  saveHead.disabled = !d.dirtyHead;
  const headDirty = () => { d.dirtyHead = true; saveHead.disabled = false; saveHead.classList.add('accent'); };
  nm.oninput = () => { d.name = nm.value; headDirty(); };
  rule.oninput = () => { d.rule = rule.value; rule.style.borderColor = ruleOk(d.rule) ? '' : 'var(--red)'; headDirty(); };
  thenSel.onchange = () => { d.then = thenSel.value; headDirty(); };
  const on = L.playlist && L.playlist.on && L.playlist.list === idx;
  body.append(h('div', { class: 'section' },
    h('div', { class: 'row' }, nm, rule, thenSel, saveHead, h('span', { class: 'grow' }),
      btn(on ? '■ Stop' : '▶ Play from the top', async () => { if (on) return run({ cmd: 'playlist', action: 'off' }); await run({ cmd: 'playlist', list: idx, entry: 0 }); }, on ? 'on' : 'accent'),
      btn('Duplicate', () => run({ cmd: 'playlist.duplicate', name: d.orig }, { write: true })),
      btn('Delete…', async () => { if (await ask('Delete the playlist "' + d.orig + '"? (a copy is kept in backups/)')) { const r = await run({ cmd: 'playlist.delete', name: d.orig, confirm: true }, { write: true }); if (r.ok) { S.sel = null; S.draft = null; } } }, 'danger')),
    h('div', { class: 'hint', style: 'margin-top:6px' }, 'Rules: 4 min, 90 s, 1:30, 8 drops, 2 drops or 3 min, 8 bars, 2 phrases, 3 min on the phrase, until next. auto= sets how auto-cycle picks inside an entry.')));
  // the entries
  const saveEntries = btn('Save the entries', async () => {
    const bad = d.entries.find(e => !ruleOk(e.rule) || !autoOk(e.auto) || !e.what.trim());
    if (bad) return flash('entry "' + bad.what + '": ' + (!bad.what.trim() ? 'a name, please' : !ruleOk(bad.rule) ? 'not a rule: ' + bad.rule : 'auto: ' + bad.auto), true);
    const r = await run({ cmd: 'playlist.entries', name: d.orig, entries: d.entries.map(entryText) }, { write: true, ok: 'saved' });
    if (r.ok) { d.dirty = false; S.draft = null; }
  });
  saveEntries.disabled = !d.dirty;
  if (d.dirty) saveEntries.classList.add('accent');
  const dirty = () => { d.dirty = true; saveEntries.disabled = false; saveEntries.classList.add('accent'); };
  const names = uniq(lib.sets.map(s => s.name).concat(lib.looks.map(l => l.name), D.meta.presets || []));
  datalist('dl-entries', names);
  const tbody = h('tbody');
  const drawRows = () => {
    tbody.innerHTML = '';
    d.entries.forEach((e, i) => {
      const what = h('input', { value: e.what, list: 'dl-entries' });
      what.oninput = () => { e.what = what.value; e.changed = true; e.kind = ''; e.problem = ''; dirty(); };
      const ru = h('input', { value: e.rule, list: 'dl-rules', placeholder: d.rule ? '(' + d.rule + ')' : 'until next' });
      ru.oninput = () => { e.rule = ru.value; e.changed = true; ru.style.borderColor = ruleOk(e.rule) ? '' : 'var(--red)'; dirty(); };
      const au = h('input', { value: e.auto, list: 'dl-auto', placeholder: '—', style: 'width:80px' });
      au.oninput = () => { e.auto = au.value; e.changed = true; au.style.borderColor = autoOk(e.auto) ? '' : 'var(--red)'; dirty(); };
      const force = h('select', { title: 'what it names, if it could be two things' }, ['', 'set', 'groups', 'preset'].map(f => h('option', { value: f }, f || 'auto')));
      force.value = e.force;
      force.onchange = () => { e.force = force.value; e.changed = true; dirty(); };
      const cur = on && L.playlist.index === i;
      const tr = h('tr', { class: cur ? 'cur' : '' }, h('td', { class: 'handle' }, '⋮⋮'), h('td', { class: 'faint' }, i + 1),
        h('td', null, what), h('td', { style: 'width:90px' }, force), h('td', { style: 'width:190px' }, ru), h('td', { style: 'width:90px' }, au),
        h('td', { style: 'width:110px' }, e.problem ? h('span', { class: 'chip warn', title: e.problem }, 'problem') : e.kind ? h('span', { class: 'chip' }, e.kind === 'groups' ? 'look(s)' : e.kind) : h('span', { class: 'faint' }, 'unsaved')),
        h('td', { style: 'width:150px;white-space:nowrap' },
          btn('▶', () => { if (d.dirty) return flash('save the entries first', true); run({ cmd: 'playlist', list: idx, entry: i }); }, 'small', 'play from this entry'),
          btn('⧉', () => { d.entries.splice(i + 1, 0, Object.assign({}, e, { orig: '', changed: true })); dirty(); drawRows(); }, 'small ghost', 'duplicate'),
          btn('×', () => { d.entries.splice(i, 1); dirty(); drawRows(); }, 'small ghost', 'take it out')));
      sortable(tr, tbody, i, (from, to) => { const [x] = d.entries.splice(from, 1); d.entries.splice(to > from ? to - 1 : to, 0, x); dirty(); drawRows(); });
      tbody.append(tr);
    });
    if (!d.entries.length) tbody.append(h('tr', null, h('td', { colspan: 8, class: 'empty' }, 'no entries yet: add a set, a look or a pack preset below')));
  };
  drawRows();
  const addWhat = h('input', { list: 'dl-entries', placeholder: 'a named set, a look (or A + B), or a pack preset…', style: 'width:340px' });
  const addRule = h('input', { list: 'dl-rules', placeholder: 'rule (blank: the playlist\'s)', style: 'width:170px' });
  const addIt = () => {
    const v = addWhat.value.trim();
    if (!v) return;
    if (!ruleOk(addRule.value)) return flash('not a rule: ' + addRule.value, true);
    const isSet = lib.sets.some(s => lower(s.name) === lower(v)), isLook = v.split('+').every(x => lookOf(x.trim()));
    d.entries.push({ orig: '', force: isSet ? '' : isLook ? 'groups' : '', what: v, rule: addRule.value.trim(), auto: '', kind: '', problem: '', changed: true });
    addWhat.value = ''; dirty(); drawRows();
  };
  addWhat.onkeydown = e => { if (e.key === 'Enter') addIt(); };
  const marked = [...D.looks.sel];
  body.append(h('div', { class: 'section' }, h('div', { class: 'row', style: 'margin-bottom:6px' }, h('h2', { class: 'grow', style: 'margin:0' }, 'Entries (' + d.entries.length + ')'),
    saveEntries, btn('Revert', () => { d.dirty = false; S.draft = null; render(); }, 'ghost')),
  h('table', null, h('thead', null, h('tr', null, h('th'), h('th', null, '#'), h('th', null, 'plays'), h('th', null, 'names a'), h('th', null, 'moves on'), h('th', null, 'auto'), h('th', null, 'kind'), h('th'))), tbody),
  h('div', { class: 'row', style: 'margin-top:8px' }, addWhat, addRule, btn('Add', addIt),
    marked.length ? btn('Add the ' + marked.length + ' marked looks', () => { for (const n of marked) d.entries.push({ orig: '', force: 'groups', what: n, rule: '', auto: '', kind: '', problem: '', changed: true }); dirty(); drawRows(); }) : null,
    L.namedSet ? btn('Add the set playing (' + L.namedSet + ')', () => { d.entries.push({ orig: '', force: 'set', what: L.namedSet, rule: '', auto: '', kind: '', problem: '', changed: true }); dirty(); drawRows(); }) : null),
  h('div', { class: 'hint', style: 'margin-top:6px' }, 'Drag rows to reorder. Nothing is written until "Save the entries" (mixer_playlists.txt, a copy kept first).')));
}

// ================================================================== GENERATOR

// rows: {key: {mode: 'keep'|'any'|'only'|'exclude', parts: [names], always: [names] (folds, posts), min, max}}
const G = Object.assign({ rows: {}, method: 'random', count: 24, sweep: 'source', order: ['source', 'motion', 'look', 'palette', 'folds', 'posts'],
  results: [], kept: [], pos: -1, every: 8, unit: 's', stepping: false, prefix: 'Gen', setName: '', plName: '', plRule: '2 min', section: '', onlyKept: true,
  open: {}, base: 'live' }, JSON.parse(localStorage.getItem('bogDesignerGen') || '{}'));
G.stepping = false;
const keepGen = () => { const c = Object.assign({}, G); delete c.stepping; localStorage.setItem('bogDesignerGen', JSON.stringify(c)); };
function grow(k) {
  if (!G.rows[k]) G.rows[k] = { mode: k.startsWith('back') ? 'keep' : 'any', parts: [], always: [], min: 0, max: MULTI.has(k) ? 2 : 1 };
  return G.rows[k];
}

/** The parts a row may give. */
function candidates(k) {
  const r = grow(k), all = partsOf(k).map(p => p.name);
  let c = r.mode === 'any' ? all : r.mode === 'only' ? all.filter(n => r.parts.includes(n)) : r.mode === 'exclude' ? all.filter(n => !r.parts.includes(n)) : [];
  if (MULTI.has(k)) c = c.filter(n => !r.always.includes(n));
  return c;
}
const activeRows = () => LINE_ORDER.filter(k => grow(k).mode !== 'keep');

function comboKey(c) { return activeRows().map(k => k + '=' + (Array.isArray(c[k]) ? c[k].slice().sort().join(',') : c[k])).join(' '); }

function sample(a, n) { return shuffle(a.slice()).slice(0, n); }

function randomCombo() {
  const c = {};
  for (const k of activeRows()) {
    const r = grow(k), cand = candidates(k);
    if (MULTI.has(k)) {
      const lo = Math.max(0, Math.min(+r.min || 0, cand.length)), hi = Math.max(lo, Math.min(+r.max || 0, cand.length));
      const n = lo + Math.floor(Math.random() * (hi - lo + 1));
      c[k] = r.always.concat(sample(cand, n));
    } else {
      if (!cand.length) return null;
      c[k] = cand[Math.floor(Math.random() * cand.length)];
    }
  }
  return withRequires(c);
}

/** The combination the steps start from: what plays now (its rows) or each row's first choice. */
function baseCombo() {
  const c = {}, live = D.live ? D.live.combo : {};
  for (const k of activeRows()) {
    const cand = candidates(k), r = grow(k);
    if (MULTI.has(k)) c[k] = r.always.concat(G.base === 'live' ? (live[k] || []).filter(n => cand.includes(n)) : []);
    else c[k] = G.base === 'live' && cand.includes(live[k]) ? live[k] : cand[0];
  }
  return c;
}

function generate() {
  const out = [], seen = new Set(), N = Math.max(1, Math.min(2000, +G.count || 24));
  const add = c => { if (!c) return false; withRequires(c); if (banned(c)) return false; const key = comboKey(c); if (seen.has(key)) return false; seen.add(key); out.push(c); return true; };
  for (const k of activeRows()) if (!MULTI.has(k) && !candidates(k).length) { flash(SLOT_NAME[k] + ': nothing left to choose from', true); return; }
  if (G.method === 'random') {
    for (let tries = 0; out.length < N && tries < N * 60; tries++) add(randomCombo());
  } else if (G.method === 'sweep') {
    // one row steps through all its choices; the rest stay as they start
    const k = G.sweep, base = baseCombo();
    if (grow(k).mode === 'keep') { flash(SLOT_NAME[k] + ' is "leave as it is": choose any / only / exclude for it', true); return; }
    for (const n of candidates(k)) {
      const c = JSON.parse(JSON.stringify(base));
      if (MULTI.has(k)) c[k] = grow(k).always.concat([n]); else c[k] = n;
      add(c);
    }
  } else if (G.method === 'odometer') {
    // every combination, in order: the last row in the order turns fastest (folds and posts: none, or one of them)
    const rows = G.order.filter(k => grow(k).mode !== 'keep').concat(activeRows().filter(k => !G.order.includes(k)));
    const choices = rows.map(k => MULTI.has(k) ? [[]].concat(candidates(k).map(n => [n])).map(v => grow(k).always.concat(v)) : candidates(k));
    const total = choices.reduce((a, c) => a * Math.max(1, c.length), 1);
    const idx = rows.map(() => 0);
    for (let step = 0; step < total && out.length < N; step++) {
      const c = {};
      rows.forEach((k, i) => { c[k] = choices[i][idx[i]]; });
      add(c);
      for (let i = rows.length - 1; i >= 0; i--) { idx[i]++; if (idx[i] < choices[i].length) break; idx[i] = 0; }
    }
    if (total > N) flash(total.toLocaleString() + ' combinations in all: the first ' + N + ' (raise the count for more)');
  } else if (G.method === 'walk') {
    // one row changes a step, in turn, each to its next choice
    let c = baseCombo();
    add(JSON.parse(JSON.stringify(c)));
    const rows = G.order.filter(k => grow(k).mode !== 'keep' && candidates(k).length > (MULTI.has(k) ? 0 : 1));
    if (!rows.length) { flash('nothing to walk: every row has one choice', true); return; }
    const at = {};
    for (let step = 0, tries = 0; out.length < N && tries < N * 8; step++, tries++) {
      const k = rows[step % rows.length], cand = candidates(k);
      at[k] = ((at[k] === undefined ? cand.indexOf(MULTI.has(k) ? (c[k] || [])[0] : c[k]) : at[k]) + 1) % cand.length;
      c = JSON.parse(JSON.stringify(c));
      c[k] = MULTI.has(k) ? grow(k).always.concat([cand[at[k]]]) : cand[at[k]];
      add(c);
    }
  }
  G.results = out;
  G.kept = [];
  G.pos = -1;
  keepGen();
  buildTabs();
  flash(out.length + ' combinations' + (out.length < N && G.method === 'random' ? ' (all there are, with these choices)' : ''));
}

function comboText(c) {
  return activeRows().map(k => Array.isArray(c[k]) ? (c[k].length ? c[k].map(n => label(k, n)).join('+') : '') : label(k, c[k])).filter(Boolean).join(' / ');
}

function fire(i) {
  if (i < 0 || i >= G.results.length) return;
  G.pos = i;
  keepGen();
  run({ cmd: 'combo', combo: G.results[i] });
  document.querySelectorAll('.results tr[data-i]').forEach(tr => tr.classList.toggle('cur', +tr.dataset.i === i));
  const cur = document.querySelector('.results tr.cur');
  if (cur) cur.scrollIntoView({ block: 'nearest' });
  const pl = $('#genPos');
  if (pl) pl.textContent = (i + 1) + ' / ' + G.results.length;
}
function step(dir) {
  if (!G.results.length) return;
  fire((G.pos + dir + G.results.length) % G.results.length);
}

// auto-step: every N seconds, or every N bars / beats from the app's beat clock, or on every drop
function genLiveTick(prev, L) {
  if (!G.stepping || !prev || !L.tempo) return;
  if (G.unit === 'bars' && L.tempo.bar !== prev.tempo.bar && L.tempo.beat === 1) { G.count_ = (G.count_ || 0) + 1; if (G.count_ >= G.every) { G.count_ = 0; step(1); } }
  if (G.unit === 'beats' && L.tempo.beat !== prev.tempo.beat) { G.count_ = (G.count_ || 0) + 1; if (G.count_ >= G.every) { G.count_ = 0; step(1); } }
  if (G.unit === 'drops' && L.flash && prev.flash && L.flash.drops !== prev.flash.drops) step(1);
}
setInterval(() => {
  if (!G.stepping || G.unit !== 's') return;
  G.secs_ = (G.secs_ || 0) + 0.5;
  if (G.secs_ >= G.every) { G.secs_ = 0; step(1); }
}, 500);

function genFromLooks(names) {
  G.rows = {};
  for (const k of LINE_ORDER) {
    const r = grow(k);
    const parts = new Set(), always = new Set();
    let given = false, any = false;
    for (const n of names) {
      const lk = lookOf(n);
      const sp = lk && lk.slots[k];
      if (!sp) continue;
      given = true;
      if (sp.any) any = true;
      sp.allowed.forEach(p => parts.add(p));
    }
    if (!given) { r.mode = k.startsWith('back') ? 'keep' : 'any'; continue; }
    r.mode = any ? 'any' : 'only';
    r.parts = [...parts];
    r.always = [...always];
    if (MULTI.has(k)) { r.min = 0; r.max = Math.min(2, parts.size); }
  }
  keepGen();
}

function genFromBuilder() {
  G.rows = {};
  for (const k of LINE_ORDER) {
    const b = brow(k), r = grow(k);
    if (b.mode === 'out') { r.mode = 'keep'; continue; }
    const ticks = Object.keys(b.ticks);
    r.always = MULTI.has(k) ? ticks.filter(n => b.ticks[n] === 2) : [];
    if (b.mode === 'any') { r.mode = 'any'; r.parts = []; }
    else { r.mode = 'only'; r.parts = MULTI.has(k) ? ticks.filter(n => b.ticks[n] === 1) : ticks; }
    if (MULTI.has(k)) { r.min = 0; r.max = Math.max(0, Math.min(2, r.parts.length || 2)); }
  }
  keepGen();
}

/** The generator's choices as a look's rows (one look that allows all of them), or as the pool / random slots. */
function genSlots() {
  const out = {};
  for (const k of LINE_ORDER) {
    const r = grow(k);
    if (r.mode === 'keep') continue;
    const always = MULTI.has(k) ? r.always.map(n => '+' + n) : [];
    if (r.mode === 'any') out[k] = ['*'].concat(always);
    else if (r.mode === 'only') out[k] = r.parts.concat(always);
    else out[k] = ['*'].concat(r.parts.map(n => '!' + n), always);
  }
  return out;
}

function renderGenerator(m) {
  const pane = h('div', { class: 'split' });
  m.append(pane);
  const left = h('div', { class: 'body', style: 'flex:1.1' });
  const right = h('div', { class: 'body', style: 'flex:1;border-left:1px solid var(--line)' });
  pane.append(left, right);
  // the choices
  const rows = h('div', { class: 'section' }, h('div', { class: 'row', style: 'margin-bottom:6px' }, h('h2', { class: 'grow', style: 'margin:0' }, 'What it may use'),
    btn('From the screen', () => { if (!D.live) return; const c = D.live.combo; for (const k of LINE_ORDER) { const r = grow(k); if (MULTI.has(k)) { r.mode = 'only'; r.parts = (c[k] || []).slice(); r.always = []; } else if (c[k]) { r.mode = 'only'; r.parts = [c[k]]; } } keepGen(); render(); }, 'small', 'each row only what plays now: then open a row up'),
    btn('Everything', () => { G.rows = {}; keepGen(); render(); }, 'small'),
    h('span', { class: 'hint' }, 'the never list always holds')));
  for (const k of LINE_ORDER) rows.append(genRow(k));
  left.append(rows);
  // making them
  const method = h('select', null, [['random', 'random: N different combinations'], ['sweep', 'sweep: one row through all its choices'],
    ['walk', 'walk: one row changes a step, in turn'], ['odometer', 'progress: every combination in order']].map(([v, t]) => h('option', { value: v }, t)));
  method.value = G.method;
  method.onchange = () => { G.method = method.value; keepGen(); render(); };
  const count = h('input', { type: 'number', min: 1, max: 2000, value: G.count, style: 'width:80px' });
  count.onchange = () => { G.count = +count.value; keepGen(); };
  const extra = [];
  if (G.method === 'sweep') {
    const s = h('select', null, LINE_ORDER.map(k => h('option', { value: k }, SLOT_NAME[k])));
    s.value = G.sweep;
    s.onchange = () => { G.sweep = s.value; keepGen(); };
    extra.push(h('span', { class: 'muted' }, 'row'), s);
  }
  if (G.method === 'walk' || G.method === 'odometer') {
    const o = h('input', { value: G.order.join(' '), style: 'width:300px', title: 'the rows in the order they change (walk) or slowest first (progress)' });
    o.onchange = () => { G.order = o.value.split(/[\s,]+/).filter(k => LINE_ORDER.includes(k)); keepGen(); };
    extra.push(h('span', { class: 'muted' }, 'order'), o);
  }
  if (G.method !== 'random') {
    const b = h('select', null, h('option', { value: 'live' }, 'starting from what plays'), h('option', { value: 'first' }, 'starting from each row\'s first'));
    b.value = G.base;
    b.onchange = () => { G.base = b.value; keepGen(); };
    extra.push(b);
  }
  left.append(h('div', { class: 'section' }, h('h2', null, 'Make combinations'),
    h('div', { class: 'row' }, method, h('span', { class: 'muted' }, 'at most'), count, extra, btn('Make them', () => { generate(); render(); }, 'accent')),
    h('div', { class: 'row', style: 'margin-top:8px' },
      btn('Send as the pool', () => run({ cmd: 'pool', on: true, slots: genSlots() }, { ok: 'the pool is on: R and auto-cycle pick from these' }), '', 'the app picks from these choices itself, on R and auto-cycle, until the pool is turned off'),
      btn('Pool off', () => run({ cmd: 'pool', on: false }), 'ghost'),
      btn('One pick from them', () => run({ cmd: 'random', slots: genSlots() }), '', 'the app\'s own pick from these choices'),
      btn('Save the choices as one look…', async () => {
        const n = await prompt2('A name for the look', '', 'one look that allows every choice here (rows left as they are are left out)');
        if (!n) return;
        const slots = {};
        for (const k of LINE_ORDER) slots[k] = genSlots()[k] || null;
        await run({ cmd: 'look.save', name: n, asNew: true, slots, thumb: false }, { write: true });
      }))));
  // the results
  const kept = new Set(G.kept);
  const tbody = h('tbody');
  G.results.forEach((c, i) => {
    tbody.append(h('tr', { 'data-i': i, class: i === G.pos ? 'cur' : '' },
      h('td', { class: 'faint' }, i + 1),
      h('td', null, btn(kept.has(i) ? '★' : '☆', e => { kept.has(i) ? kept.delete(i) : kept.add(i); G.kept = [...kept]; keepGen(); e.target.textContent = kept.has(i) ? '★' : '☆'; e.target.classList.toggle('kept', kept.has(i)); updSave(); }, 'small ghost' + (kept.has(i) ? ' kept' : ''), 'keep it')),
      h('td', { style: 'cursor:pointer', onclick: () => fire(i), title: 'fire it' }, comboText(c)),
      h('td', { style: 'white-space:nowrap;width:110px' }, btn('▶', () => fire(i), 'small'), btn('Builder', () => { builderFromCombo(c); goTab('builder'); }, 'small ghost', 'open it in the builder (to save it with options)'))));
  });
  const every = h('input', { type: 'number', min: 1, value: G.every, style: 'width:60px' });
  every.onchange = () => { G.every = Math.max(1, +every.value); keepGen(); };
  const unit = h('select', null, [['s', 'seconds'], ['beats', 'beats'], ['bars', 'bars'], ['drops', 'every drop']].map(([v, t]) => h('option', { value: v }, t)));
  unit.value = G.unit;
  unit.onchange = () => { G.unit = unit.value; keepGen(); };
  const stepBtn = btn(G.stepping ? '■ Stop stepping' : '⏵ Step by itself', () => { G.stepping = !G.stepping; G.secs_ = 0; G.count_ = 0; stepBtn.textContent = G.stepping ? '■ Stop stepping' : '⏵ Step by itself'; stepBtn.classList.toggle('on', G.stepping); }, G.stepping ? 'on' : '');
  right.append(h('div', { class: 'section' },
    h('div', { class: 'row' }, h('h2', { class: 'grow', style: 'margin:0' }, 'Combinations (' + G.results.length + ')'),
      btn('◀', () => step(-1), '', 'the one before'), h('span', { id: 'genPos', class: 'mono' }, G.pos >= 0 ? (G.pos + 1) + ' / ' + G.results.length : '– / ' + G.results.length),
      btn('▶ Next', () => step(1), 'accent', 'fire the next one'),
      btn('Shuffle', () => { shuffle(G.results); G.kept = []; G.pos = -1; keepGen(); render(); }, 'ghost'),
      btn('Clear', () => { G.results = []; G.kept = []; G.pos = -1; keepGen(); buildTabs(); render(); }, 'ghost')),
    h('div', { class: 'row', style: 'margin:6px 0' }, stepBtn, h('span', { class: 'muted' }, 'every'), every, unit,
      h('span', { class: 'hint' }, 'beats and bars come from the app\'s beat clock')),
    G.results.length ? h('div', { style: 'max-height:46vh;overflow:auto' }, h('table', { class: 'results' }, tbody)) : h('div', { class: 'empty' }, 'choose what it may use, then "Make them"')));
  // saving them
  const prefix = h('input', { value: G.prefix, style: 'width:100px' });
  prefix.oninput = () => { G.prefix = prefix.value; keepGen(); };
  const setIn = h('input', { value: G.setName, list: datalist('dl-sets', D.lib.sets.map(s => s.name)), placeholder: 'into a set (new or there)', style: 'width:200px' });
  setIn.oninput = () => { G.setName = setIn.value; keepGen(); };
  const plIn = h('input', { value: G.plName, list: datalist('dl-pls', D.lib.playlists.map(p => p.name)), placeholder: 'into a playlist (new or there)', style: 'width:200px' });
  plIn.oninput = () => { G.plName = plIn.value; keepGen(); };
  const plRule = h('input', { value: G.plRule, list: datalist('dl-rules', RULE_CHOICES), style: 'width:140px' });
  plRule.oninput = () => { G.plRule = plRule.value; keepGen(); };
  const sec = h('input', { value: G.section, placeholder: 'a heading in mixer_groups.txt (optional)', style: 'width:260px' });
  sec.oninput = () => { G.section = sec.value; keepGen(); };
  const onlyKept = h('input', { type: 'checkbox', checked: G.onlyKept });
  onlyKept.onchange = () => { G.onlyKept = onlyKept.checked; keepGen(); updSave(); };
  const saveBtn = btn('Save as looks', saveGen, 'accent');
  function updSave() { const n = G.onlyKept ? G.kept.length : G.results.length; saveBtn.textContent = 'Save ' + n + ' as looks'; saveBtn.disabled = !n; }
  updSave();
  right.append(h('div', { class: 'section' }, h('h2', null, 'Keep them'),
    h('div', { class: 'row' }, h('label', { class: 'chk' }, onlyKept, 'only the starred'), h('span', { class: 'muted' }, 'names start'), prefix),
    h('div', { class: 'row', style: 'margin-top:6px' }, setIn, plIn, h('span', { class: 'muted' }, 'each'), plRule),
    h('div', { class: 'row', style: 'margin-top:6px' }, sec, saveBtn),
    h('div', { class: 'hint', style: 'margin-top:6px' }, 'Each becomes a look of exactly that combination (folds and posts always on). A set or playlist named here is made, or added to.')));
}

async function saveGen() {
  const pick = G.onlyKept ? G.kept.slice().sort((a, b) => a - b).map(i => G.results[i]) : G.results;
  if (!pick.length) return;
  const looks = pick.map(c => {
    const slots = {};
    for (const k of activeRows()) slots[k] = Array.isArray(c[k]) ? c[k].map(n => '+' + n) : [c[k]];
    const name = (G.prefix ? G.prefix.trim() + ' ' : '') + ['source', 'motion', 'look'].filter(k => c[k] && !Array.isArray(c[k])).map(k => c[k]).join(' ');
    return { name: name.trim() || 'Generated', slots };
  });
  const cmd = { cmd: 'looks.add', looks, section: G.section.trim() };
  if (G.setName.trim()) { cmd.set = G.setName.trim(); cmd.setAuto = '8'; }
  if (G.plName.trim()) { if (!ruleOk(G.plRule)) return flash('not a rule: ' + G.plRule, true); cmd.playlist = G.plName.trim(); cmd.entryRule = G.plRule; }
  const r = await run(cmd, { write: true });
  if (r.ok && r.queued) flash('the app is busy (a lab preset loading): they will be saved in a moment');
  else if (r.ok) flash('saved ' + r.data.names.length + ' looks' + (cmd.set ? ' into ' + cmd.set : '') + (cmd.playlist ? ', playlist ' + cmd.playlist : '') + (r.data.warning ? '  (' + r.data.warning + ')' : ''));
}

function genRow(k) {
  const r = grow(k), multi = MULTI.has(k), parts = partsOf(k);
  const box = h('div', { class: 'slotrow' });
  const redraw = () => { keepGen(); box.replaceWith(genRow(k)); };
  const seg = h('span', { class: 'seg' }, [['keep', 'leave'], ['any', 'any'], ['only', 'only'], ['exclude', 'not']].map(([v, t]) =>
    h('button', { class: r.mode === v ? 'cur' : '', onclick: () => { r.mode = v; redraw(); },
      title: { keep: 'not changed by the combinations (stays as it is on screen)', any: 'any part', only: 'only the ticked parts', exclude: 'any part but the crossed ones' }[v] }, t)));
  const cand = r.mode === 'keep' ? [] : candidates(k);
  const head = h('div', { class: 'head' }, h('span', { class: 'title' }, SLOT_NAME[k]), seg,
    h('span', { class: 'summary grow' }, r.mode === 'keep' ? 'left as it is' : cand.length + ' to choose from' + (multi && r.always.length ? ', always: ' + r.always.map(n => label(k, n)).join(', ') : '')));
  if (multi && r.mode !== 'keep') {
    const mn = h('input', { type: 'number', min: 0, max: 8, value: r.min, style: 'width:50px' });
    const mx = h('input', { type: 'number', min: 0, max: 8, value: r.max, style: 'width:50px' });
    mn.onchange = () => { r.min = Math.max(0, +mn.value); keepGen(); };
    mx.onchange = () => { r.max = Math.max(0, +mx.value); keepGen(); };
    head.append(h('span', { class: 'muted' }, 'on at once'), mn, h('span', { class: 'muted' }, 'to'), mx);
  }
  if (r.mode !== 'keep') head.append(btn(G.open[k] ? 'hide parts' : 'parts', () => { G.open[k] = !G.open[k]; redraw(); }, 'small'));
  box.append(head);
  if (r.mode === 'keep' || !G.open[k]) return box;
  // by attributes: a word (name, label, about, origin), a collection, the hit variants
  const cols = uniq(parts.map(p => collection(k, p.name)).filter(Boolean)).sort();
  const q = h('input', { type: 'search', placeholder: 'filter: word…', style: 'width:150px', value: G.open[k + '_q'] || '' });
  const col = h('select', null, h('option', { value: '' }, 'any collection'), cols.map(c => h('option', { value: c }, c)));
  col.value = G.open[k + '_c'] || '';
  const hit = k === 'source' ? h('select', null, h('option', { value: '' }, 'calm and hit'), h('option', { value: 'calm' }, 'calm only'), h('option', { value: 'hit' }, 'hit variants only')) : null;
  if (hit) hit.value = G.open[k + '_h'] || '';
  const shown = () => parts.filter(p => {
    const w = lower(q.value);
    if (w && !lower(p.name + ' ' + p.label + ' ' + (p.about || '') + ' ' + (p.origin || '') + ' ' + collection(k, p.name)).includes(w)) return false;
    if (col.value && collection(k, p.name) !== col.value) return false;
    if (hit && hit.value === 'hit' && !isHit(p.name)) return false;
    if (hit && hit.value === 'calm' && isHit(p.name)) return false;
    return true;
  });
  const ticks = h('div', { class: 'ticks' });
  const draw = () => {
    ticks.innerHTML = '';
    for (const p of shown()) {
      const inList = r.parts.includes(p.name), always = r.always.includes(p.name);
      const cls = always ? 't2' : r.mode === 'only' ? (inList ? 't1' : '') : r.mode === 'exclude' ? (inList ? 'x' : 't1') : 't1';
      const el = h('span', { class: 'tick ' + cls, title: (p.about || '') + (multi ? '\nshift-click: always on' : '') }, swatch(p), p.label);
      el.onclick = e => {
        if (multi && e.shiftKey) { r.always = always ? r.always.filter(n => n !== p.name) : r.always.concat(p.name); r.parts = r.parts.filter(n => n !== p.name); }
        else {
          if (r.mode === 'any') { r.mode = 'exclude'; r.parts = []; }
          r.parts = inList ? r.parts.filter(n => n !== p.name) : r.parts.concat(p.name);
          r.always = r.always.filter(n => n !== p.name);
        }
        keepGen();
        head.querySelector('.summary').textContent = candidates(k).length + ' to choose from';
        head.querySelectorAll('.seg button').forEach((b, i) => b.classList.toggle('cur', ['keep', 'any', 'only', 'exclude'][i] === r.mode));
        draw();
      };
      ticks.append(el);
    }
  };
  const remember = () => { G.open[k + '_q'] = q.value; G.open[k + '_c'] = col.value; if (hit) G.open[k + '_h'] = hit.value; keepGen(); draw(); };
  q.oninput = remember; col.onchange = remember; if (hit) hit.onchange = remember;
  box.append(h('div', { class: 'row', style: 'margin-bottom:6px' }, q, col, hit,
    btn('only these shown', () => { r.mode = 'only'; r.parts = shown().map(p => p.name); redraw(); }, 'small', 'the row becomes exactly the parts the filter shows'),
    btn('add shown', () => { if (r.mode !== 'only') { r.mode = 'only'; r.parts = []; } r.parts = uniq(r.parts.concat(shown().map(p => p.name))); redraw(); }, 'small'),
    btn('leave shown out', () => { if (r.mode === 'only') r.parts = r.parts.filter(n => !shown().some(p => p.name === n)); else { r.mode = 'exclude'; r.parts = uniq(r.parts.concat(shown().map(p => p.name))); } redraw(); }, 'small'),
    h('span', { class: 'hint' }, (r.mode === 'only' ? 'click: in / out' : 'click: cross out / back in') + (multi ? ' · shift-click: always on' : ''))), ticks);
  draw();
  return box;
}

// ================================================================== PARTS

function renderParts(m) {
  const S = D.parts, lib = D.lib;
  const split = h('div', { class: 'split' });
  m.append(split);
  const side = h('div', { class: 'side', style: 'width:200px' });
  for (const s of lib.slots) side.append(h('div', { class: 'item' + (s.key === S.slot ? ' sel' : ''), onclick: () => { S.slot = s.key; S.col = ''; render(); } },
    h('span', { class: 'name' }, SLOT_NAME[s.key] || s.title), h('span', { class: 'meta' }, s.parts.length)));
  side.append(h('div', { class: 'hint', style: 'margin-top:10px' }, 'Cost (GPU ms a frame) is shown for information only.'),
    btn('Refresh collections', () => loadMeta(true), 'small ghost'));
  const body = h('div', { class: 'body' });
  split.append(side, body);
  const k = S.slot, parts = partsOf(k);
  const cols = uniq(parts.map(p => collection(k, p.name)).filter(Boolean)).sort();
  const q = h('input', { type: 'search', placeholder: 'search name, about, origin…', value: S.q });
  const col = h('select', null, h('option', { value: '' }, 'every collection'), cols.map(c => h('option', { value: c }, c)));
  col.value = S.col;
  const hit = h('select', null, h('option', { value: '' }, 'calm and hit'), h('option', { value: 'calm' }, 'calm only'), h('option', { value: 'hit' }, 'hit variants'));
  hit.value = S.hit;
  const used = h('select', null, h('option', { value: '' }, 'used or not'), h('option', { value: 'used' }, 'in a look'), h('option', { value: 'unused' }, 'in no look yet'));
  used.value = S.used;
  const sort = h('select', null, [['label', 'by name'], ['collection', 'by collection'], ['usage', 'most used'], ['file', 'as listed']].map(([v, t]) => h('option', { value: v }, t)));
  sort.value = S.sort;
  const grid = h('div', { class: 'parts' });
  const usage = n => (D.usage[k] && D.usage[k][n]) ? D.usage[k][n].size : 0;
  const draw = () => {
    S.q = q.value; S.col = col.value; S.hit = hit.value; S.sort = sort.value; S.used = used.value;
    let list = parts.slice();
    const w = lower(S.q);
    if (w) list = list.filter(p => lower(p.name + ' ' + p.label + ' ' + (p.about || '') + ' ' + (p.origin || '') + ' ' + collection(k, p.name)).includes(w));
    if (S.col) list = list.filter(p => collection(k, p.name) === S.col);
    if (S.hit === 'hit') list = list.filter(p => isHit(p.name));
    if (S.hit === 'calm') list = list.filter(p => !isHit(p.name));
    if (S.used === 'used') list = list.filter(p => usage(p.name) > 0);
    if (S.used === 'unused') list = list.filter(p => usage(p.name) === 0);
    if (S.sort === 'label') list.sort((a, b) => a.label.localeCompare(b.label));
    if (S.sort === 'collection') list.sort((a, b) => collection(k, a.name).localeCompare(collection(k, b.name)) || a.label.localeCompare(b.label));
    if (S.sort === 'usage') list.sort((a, b) => usage(b.name) - usage(a.name));
    grid.innerHTML = '';
    for (const p of list) grid.append(partCard(k, p));
    if (!list.length) grid.append(h('div', { class: 'empty' }, 'nothing matches'));
  };
  q.oninput = draw; col.onchange = draw; hit.onchange = draw; sort.onchange = draw; used.onchange = draw;
  body.append(h('div', { class: 'toolbar' }, q, col, k === 'source' || k === 'back' ? hit : null, used, sort,
    h('span', { class: 'hint' }, 'Fire: on screen now · Builder / Generator: add it there')), grid);
  draw();
}

function partCard(k, p) {
  const looks = D.usage[k] && D.usage[k][p.name] ? [...D.usage[k][p.name]] : [];
  const thumbs = looks.map(lookOf).filter(Boolean).slice(0, 4);
  const req = p.requires ? Object.entries(p.requires).map(([rk, v]) => 'needs ' + rk + ': ' + v.join(', ')) : [];
  const live = D.live && D.live.combo ? D.live.combo[k] : null;
  const onNow = Array.isArray(live) ? live.includes(p.name) : live === p.name;
  return h('div', { class: 'part', style: onNow ? 'border-color:var(--green)' : '' },
    h('div', { class: 'row nowrap' }, swatch(p), h('span', { class: 'pl grow' }, p.label), h('span', { class: 'mono faint' }, p.name)),
    p.about ? h('div', { class: 'about' }, p.about) : null,
    h('div', { class: 'row' },
      collection(k, p.name) ? h('span', { class: 'chip col', title: 'its parts file (mixer_parts/)' }, collection(k, p.name)) : null,
      isHit(p.name) ? h('span', { class: 'chip hit' }, 'hit variant') : null,
      p.origin && p.origin !== 'none' ? h('span', { class: 'chip', title: 'the pack preset it came from' }, 'from ' + p.origin) : null,
      req.map(r => h('span', { class: 'chip' }, r)),
      p.steps ? h('span', { class: 'chip' }, 'hard bands') : null,
      h('span', { class: 'chip', title: looks.join(', ') }, looks.length ? 'in ' + looks.length + ' look' + (looks.length > 1 ? 's' : '') : 'in no look'),
      h('span', { class: 'chip cost', title: 'GPU ms a frame (mixer_costs.py): information only' }, 'cost ' + p.cost)),
    thumbs.length ? h('div', { class: 'thumbs' }, thumbs.map(lk => { const i = h('img', { src: thumbUrl(lk), title: lk.name + ' (play it)', onclick: () => run({ cmd: 'look.play', name: lk.name }) }); i.onerror = () => i.remove(); return i; })) : null,
    h('div', { class: 'row' },
      btn(MULTI.has(k) ? (onNow ? 'Turn off' : 'Turn on') : 'Fire', () => run(MULTI.has(k) ? { cmd: 'toggle', slot: k, part: p.name } : { cmd: 'set', slot: k, part: p.name }), 'small accent'),
      btn('+ Builder', () => { const r = brow(k); if (r.mode === 'out' || r.mode === 'any') r.mode = 'these'; r.ticks[p.name] = r.ticks[p.name] || 1; if (!MULTI.has(k)) B.focus[k] = p.name; keepBuilder(); flash(p.label + ' ticked in the builder'); }, 'small'),
      btn('+ Generator', () => { const r = grow(k); if (r.mode !== 'only') { r.mode = 'only'; r.parts = []; } if (!r.parts.includes(p.name)) r.parts.push(p.name); keepGen(); flash(p.label + ' added to the generator\'s ' + SLOT_NAME[k]); }, 'small'),
      looks.length ? btn('Its looks', () => { D.looks.uses = k + ':' + p.name; goTab('looks'); }, 'small ghost') : null,
      btn('Never with…', () => neverWith(k, p.name), 'small ghost')));
}

// ================================================================== NEVER

function neverWith(k, name) {
  modal((box, close) => {
    const s = h('select', null, LINE_ORDER.filter(x => x !== k).map(x => h('option', { value: x }, SLOT_NAME[x])));
    s.value = k === 'look' ? 'source' : 'look';
    const p = h('input', { placeholder: 'part name', style: 'width:220px' });
    const upd = () => { p.setAttribute('list', datalist('dl-never-b', partsOf(s.value).map(x => x.name))); };
    s.onchange = upd; upd();
    box.append(h('h3', null, 'Never ' + label(k, name) + ' (' + SLOT_NAME[k] + ') with…'), h('div', { class: 'row' }, s, p),
      h('div', { class: 'row' }, btn('Add to the never list', async () => {
        close();
        await run({ cmd: 'never.add', a: k + '=' + name, b: s.value + '=' + p.value.trim() }, { write: true, ok: 'never again' });
      }, 'accent'), btn('Cancel', close)));
  });
}

function renderNever(m) {
  const pane = h('div', { class: 'pane', style: 'flex:1;max-width:900px' });
  m.append(pane);
  const list = D.lib.never || [];
  const tb = h('tbody');
  for (const n of list) tb.append(h('tr', null, h('td', null, SLOT_NAME[n.a.slot] + ': ', h('b', null, label(n.a.slot, n.a.part))),
    h('td', null, SLOT_NAME[n.b.slot] + ': ', h('b', null, label(n.b.slot, n.b.part))), h('td', { class: 'mono faint' }, n.text),
    h('td', { style: 'width:90px' }, btn('Take out', async () => { if (await ask('Take "' + n.text + '" out of the never list?', 'Take it out')) run({ cmd: 'never.remove', text: n.text, confirm: true }, { write: true }); }, 'small danger'))));
  let nv = 0;
  const mk = () => {
    const id = 'dl-nv-' + nv++;
    const s = h('select', null, LINE_ORDER.map(x => h('option', { value: x }, SLOT_NAME[x])));
    const p = h('input', { placeholder: 'part', style: 'width:180px' });
    const upd = () => p.setAttribute('list', datalist(id, partsOf(s.value).map(x => x.name)));
    s.onchange = upd; upd();
    return [s, p];
  };
  const [sa, pa] = mk(), [sb, pb] = mk();
  sb.value = 'look'; sb.onchange();
  pane.append(h('div', { class: 'section' }, h('h2', null, 'Never together (' + list.length + ')'),
    h('div', { class: 'hint', style: 'margin-bottom:6px' }, 'No random pick puts these pairs together, and the generator keeps to them too. (mixer_never.txt)'),
    list.length ? h('table', null, tb) : h('div', { class: 'empty' }, 'none yet')),
  h('div', { class: 'section' }, h('h2', null, 'Add a pair'), h('div', { class: 'row' }, sa, pa, h('span', { class: 'muted' }, 'never with'), sb, pb,
    btn('Add', () => run({ cmd: 'never.add', a: sa.value + '=' + pa.value.trim(), b: sb.value + '=' + pb.value.trim() }, { write: true, ok: 'added' }), 'accent'),
    D.live && D.live.combo ? btn('The source and look on screen', () => run({ cmd: 'never' }, { write: true }), '', 'as Shift+N: and a new pick') : null)));
}

// keys (outside text fields): arrows step the generator's combinations
document.addEventListener('keydown', e => {
  if (/INPUT|TEXTAREA|SELECT/.test((document.activeElement || {}).tagName || '') || e.metaKey || e.ctrlKey) return;
  if (D.tab === 'generator' && (e.key === 'ArrowRight' || e.key === 'ArrowDown')) { e.preventDefault(); step(1); }
  if (D.tab === 'generator' && (e.key === 'ArrowLeft' || e.key === 'ArrowUp')) { e.preventDefault(); step(-1); }
});

start();
