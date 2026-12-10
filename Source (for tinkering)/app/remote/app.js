// The phone remote (v1). Served by the app itself (Contents/Resources/remote); no internet needed. It talks to the app
// over one WebSocket (/api/ws): the app pushes "library" (parts, looks, sets, playlists), "live" (what plays, ~10 a
// second) and "layout" (these pages, shared by every phone); commands go back as JSON ({cmd: ...}, app/REMOTE.txt).
'use strict';

const $ = (s, el = document) => el.querySelector(s);
function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  if (attrs) for (const k in attrs) {
    const v = attrs[k];
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'text') el.textContent = v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const c of kids.flat()) if (c != null && c !== false) el.append(c.nodeType ? c : document.createTextNode(String(c)));
  return el;
}
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const buzz = () => { if (navigator.vibrate) navigator.vibrate(8); };

const SLOT_NAME = { source: 'Source', motion: 'Motion', folds: 'Folds', look: 'Look', palette: 'Palette', posts: 'Posts',
  back: 'Back', backstyle: 'Back style', backswap: 'Swap', backpal: 'Back colour' };
const MOODS = ['dark', 'bright', 'sparse', 'chaotic', 'driving'];

const DEFAULT_LAYOUT = { version: 1, pages: [
  { name: 'Play', panels: [{ type: 'now' }, { type: 'drop' }, { type: 'looks' }] },
  { name: 'Mix', panels: [{ type: 'slots' }, { type: 'pool' }] },
  { name: 'Control', panels: [{ type: 'toggles' }, { type: 'sliders' }, { type: 'tap' }] },
  { name: 'Lists', panels: [{ type: 'playlist' }, { type: 'sets' }, { type: 'save' }] },
] };

const S = {
  pin: '', ws: null, rid: 1, lib: null, live: null, layout: null, saved: null,
  editing: false, page: 0, panels: [], retry: 0, opened: false,
};

// ------------------------------------------------------------------ talking to the app

function flash(text, err) {
  const f = $('#flash');
  f.textContent = text;
  f.className = 'flash show' + (err ? ' err' : '');
  clearTimeout(flash.t);
  flash.t = setTimeout(() => { f.className = 'flash' + (err ? ' err' : ''); }, err ? 3500 : 1600);
}

function send(cmd, quiet) {
  buzz();
  const rid = S.rid++;
  const msg = Object.assign({ rid }, cmd);
  if (quiet) send.quiet.add(rid);
  if (S.ws && S.ws.readyState === 1) S.ws.send(JSON.stringify(msg));
  else fetch('/api/cmd', { method: 'POST', headers: { 'X-Bog-Pin': S.pin, 'Content-Type': 'application/json' }, body: JSON.stringify(msg) })
    .then(r => r.json()).then(onResult).catch(() => flash('not connected', true));
}
send.quiet = new Set();

function onResult(r) {
  const quiet = send.quiet.delete(r.rid);
  if (!r.ok) flash(r.error || 'refused', true);
  else if (r.said && !quiet) flash(r.said);
}

async function pair(pin) {
  try {
    const r = await fetch('/api/hello', { headers: { 'X-Bog-Pin': pin } });
    return r.status === 200;
  } catch (e) { return null; }
}

async function start() {
  const q = new URLSearchParams(location.search);
  if (q.get('pin')) {
    localStorage.setItem('bogPin', q.get('pin'));
    history.replaceState(null, '', location.pathname);
  }
  S.pin = localStorage.getItem('bogPin') || '';
  const ok = S.pin ? await pair(S.pin) : false;
  if (ok === false) return showPair();
  connect();
}

function showPair(msg) {
  $('#pair').classList.remove('hidden');
  $('#pairMsg').textContent = msg || '';
  const go = async () => {
    const pin = $('#pin').value.trim();
    const ok = await pair(pin);
    if (ok) {
      S.pin = pin;
      localStorage.setItem('bogPin', pin);
      $('#pair').classList.add('hidden');
      connect();
    } else $('#pairMsg').textContent = ok === null ? 'cannot reach the app' : 'wrong PIN';
  };
  $('#pinGo').onclick = go;
  $('#pin').onkeydown = e => { if (e.key === 'Enter') go(); };
}

function connect() {
  const ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/api/ws?pin=' + encodeURIComponent(S.pin));
  S.ws = ws;
  ws.onopen = () => { S.retry = 0; S.opened = true; $('#conn').classList.add('ok'); };
  ws.onmessage = e => {
    let m;
    try { m = JSON.parse(e.data); } catch (x) { return; }
    if (m.type === 'live') onLive(m);
    else if (m.type === 'library') { S.lib = m; build(); }
    else if (m.type === 'layout') onLayout(m.layout);
    else if (m.type === 'result') onResult(m);
  };
  ws.onclose = async () => {
    $('#conn').classList.remove('ok');
    if (S.ws !== ws) return;
    S.ws = null;
    const ok = await pair(S.pin);
    if (ok === false) return showPair('the PIN changed: pair again');
    setTimeout(connect, Math.min(5000, 500 * ++S.retry));
  };
}
// a phone that slept: connect again at once
document.addEventListener('visibilitychange', () => {
  if (!document.hidden && (!S.ws || S.ws.readyState > 1)) connect();
});

// ------------------------------------------------------------------ helpers on the library

const slotOf = key => S.lib && S.lib.slots.find(s => s.key === key);
const label = (key, name) => { const s = slotOf(key); const p = s && s.parts.find(p => p.name === name); return p ? p.label : name; };
const thumbUrl = look => '/thumbs/' + encodeURIComponent(look.thumb) + '?pin=' + encodeURIComponent(S.pin);

function swatch(part) {
  if (!part.stops || !part.stops.length) return null;
  return h('span', { class: 'sw' }, part.stops.map(c => { const i = h('i'); i.style.background = c; return i; }));
}

function sheet(title, build) {
  const box = $('#sheetBox');
  box.innerHTML = '';
  box.append(h('h3', { text: title }));
  build(box);
  box.append(h('button', { class: 'big', style: 'margin-top:10px', onclick: closeSheet, text: 'Close' }));
  $('#sheet').classList.remove('hidden');
}
function closeSheet() { $('#sheet').classList.add('hidden'); }
$('#sheet').addEventListener('click', e => { if (e.target.id === 'sheet') closeSheet(); });

function longPress(el, fn) {
  let t = null, fired = false;
  el.addEventListener('pointerdown', () => { fired = false; t = setTimeout(() => { fired = true; buzz(); fn(); }, 520); });
  for (const ev of ['pointerup', 'pointerleave', 'pointercancel']) el.addEventListener(ev, () => clearTimeout(t));
  el.addEventListener('click', e => { if (fired) { e.stopImmediatePropagation(); e.preventDefault(); } }, true);
}

// a slider that does not jump back while a finger is on it, and sends at most ten times a second
function slider(title, min, max, step, get, set, fmt) {
  const out = h('b');
  const input = h('input', { type: 'range', min, max, step });
  let busy = false, last = 0, timer = null;
  const fire = () => { last = Date.now(); set(parseFloat(input.value)); };
  input.addEventListener('pointerdown', () => { busy = true; });
  input.addEventListener('pointerup', () => { busy = false; });
  input.addEventListener('input', () => {
    out.textContent = (fmt || String)(parseFloat(input.value));
    clearTimeout(timer);
    if (Date.now() - last > 100) fire(); else timer = setTimeout(fire, 100);
  });
  input.addEventListener('change', () => { busy = false; clearTimeout(timer); fire(); });
  const el = h('div', { class: 'slider' }, h('label', null, title, out), input);
  return {
    el, update(L) {
      if (busy || document.activeElement === input) return;
      const v = get(L);
      if (v == null) return;
      input.value = v;
      out.textContent = (fmt || String)(v);
    },
  };
}

// ------------------------------------------------------------------ the panels

const PANELS = {
  now: {
    title: 'Now playing',
    make() {
      const lines = {};
      const grid = h('div', { class: 'now-lines' });
      for (const [k, t] of [['source', 'Source'], ['motion', 'Motion'], ['look', 'Look'], ['palette', 'Palette'], ['folds', 'Folds'],
        ['posts', 'Posts'], ['back', 'Back'], ['from', 'From'], ['set', 'Set'], ['mood', 'Mood']]) {
        lines[k] = h('span');
        grid.append(h('b', { text: t }), lines[k]);
      }
      const meters = {};
      const mrow = h('div', { class: 'meters' });
      for (const k of ['kick', 'snare', 'hats', 'bass']) { meters[k] = h('i'); mrow.append(h('div', { class: 'meter' }, meters[k], h('span', { text: k }))); }
      const stats = h('div', { class: 'stats' });
      return {
        el: h('div', null, grid, mrow, stats),
        update(L) {
          const c = L.combo;
          lines.source.textContent = label('source', c.source);
          lines.motion.textContent = label('motion', c.motion);
          lines.look.textContent = label('look', c.look);
          lines.palette.textContent = label('palette', c.palette);
          lines.folds.textContent = c.folds.map(n => label('folds', n)).join(', ') || '–';
          lines.posts.textContent = c.posts.map(n => label('posts', n)).join(', ') || '–';
          lines.back.textContent = c.back && c.back !== 'none' ? label('back', c.back) + ' · ' + label('backstyle', c.backstyle) : '–';
          lines.from.textContent = L.encounter.on ? 'encounter: ' + L.encounter.name : (L.pool.on ? 'the pool' : (L.from || '–'));
          lines.set.textContent = L.namedSet || L.set.join(' + ') || 'everything';
          lines.mood.textContent = L.mood.text || '–';
          meters.kick.style.height = clamp(L.levels.kick * 100, 0, 100) + '%';
          meters.snare.style.height = clamp(L.levels.snare * 100, 0, 100) + '%';
          meters.hats.style.height = clamp(L.levels.hats * 100, 0, 100) + '%';
          meters.bass.style.height = clamp(L.levels.bass * 50, 0, 100) + '%';
          stats.innerHTML = '';
          stats.append(...[
            h('span', { text: 'intensity ' + L.intensity.value.toFixed(2) }),
            h('span', { class: L.flash.ok ? '' : 'bad', text: 'flashes ' + L.flash.lastSecond + '/s (cap ' + L.flash.cap + ')' }),
            h('span', { text: L.frames.fps + ' fps, worst ' + L.frames.worstMs + ' ms' }),
            h('span', { text: 'cost ' + L.cost.ms + '/' + L.cost.budget + ' ms' }),
            L.auto.on ? h('span', { text: 'auto ' + L.auto.text }) : null,
            L.hold ? h('span', { class: 'bad', text: 'HELD' }) : null].filter(Boolean));
        },
      };
    },
  },

  drop: {
    title: 'Drop',
    make() {
      return {
        el: h('div', { class: 'stack' },
          h('button', { class: 'drop', onclick: () => send({ cmd: 'drop' }, true), text: 'DROP' }),
          h('div', { class: 'row' },
            h('button', { onclick: () => send({ cmd: 'previous' }), text: '◀ Back' }),
            h('button', { class: 'accent', onclick: () => send({ cmd: 'random' }), text: 'Random' }),
            h('button', { onclick: () => send({ cmd: 'love' }), text: '♥ Love' }))),
      };
    },
  },

  looks: {
    title: 'Looks',
    make(cfg) {
      const grid = h('div', { class: 'looks' });
      const filter = h('input', { class: 'filter', type: 'search', placeholder: 'Filter looks', value: cfg.filter || '' });
      const btns = [];
      const fill = () => {
        grid.innerHTML = '';
        btns.length = 0;
        const words = filter.value.toLowerCase().split(/\s+/).filter(Boolean);
        for (const lk of (S.lib ? S.lib.looks : [])) {
          const hay = (lk.name + ' ' + lk.text).toLowerCase();
          if (!words.every(w => hay.includes(w))) continue;
          const img = h('img', { src: thumbUrl(lk), loading: 'lazy', alt: '' });
          img.onerror = () => img.remove();
          const b = h('button', { class: 'look', onclick: () => send({ cmd: 'look.play', name: lk.name }) }, img, h('span', { text: lk.name }));
          longPress(b, () => lookMenu(lk));
          b._name = lk.name;
          btns.push(b);
          grid.append(b);
        }
      };
      filter.addEventListener('input', fill);
      fill();
      return {
        el: h('div', null, filter, grid),
        update(L) {
          for (const b of btns) {
            b.classList.toggle('cur', b._name === L.lookInForce || b._name === L.from);
            b.classList.toggle('inset', L.set.includes(b._name));
          }
        },
      };
    },
  },

  slots: {
    title: 'Parts',
    make(cfg) {
      let cur = cfg.slot || 'source';
      const tabs = h('div', { class: 'tabs-mini' });
      const chips = h('div', { class: 'chips' });
      const lockBtn = h('button', { class: 'small', onclick: () => send({ cmd: 'rows', slot: cur }) });
      const tabBtns = {};
      let chipEls = [];
      const fill = () => {
        chips.innerHTML = '';
        chipEls = [];
        const s = slotOf(cur);
        if (!s) return;
        for (const p of s.parts) {
          const c = h('button', { class: 'chip', onclick: () => send(s.multi ? { cmd: 'toggle', slot: cur, part: p.name } : { cmd: 'set', slot: cur, part: p.name }) },
            swatch(p), p.label);
          c._name = p.name;
          chipEls.push(c);
          chips.append(c);
        }
        for (const k in tabBtns) tabBtns[k].classList.toggle('on', k === cur);
        if (S.live) this_.update(S.live);
      };
      for (const s of (S.lib ? S.lib.slots : [])) {
        tabBtns[s.key] = h('button', { onclick: () => { cur = s.key; cfg.slot = cur; fill(); }, text: SLOT_NAME[s.key] || s.key });
        tabs.append(tabBtns[s.key]);
      }
      const this_ = {
        el: h('div', null, tabs, h('div', { class: 'row', style: 'margin-bottom:8px' }, lockBtn,
          h('button', { class: 'small', onclick: () => send({ cmd: 'step', slot: cur, dir: -1 }), text: '◀' }),
          h('button', { class: 'small', onclick: () => send({ cmd: 'step', slot: cur, dir: 1 }), text: '▶' })), chips),
        update(L) {
          const v = L.combo[cur];
          for (const c of chipEls) c.classList.toggle('on', Array.isArray(v) ? v.includes(c._name) : v === c._name);
          const rolls = L.rows[cur];
          lockBtn.textContent = rolls ? 'Random: on' : 'Locked';
          lockBtn.className = 'small ' + (rolls ? '' : 'lock');
          for (const k in tabBtns) tabBtns[k].classList.toggle('lock', !L.rows[k] && k !== cur);
        },
      };
      fill();
      return this_;
    },
  },

  toggles: {
    title: 'Switches',
    make() {
      const b = {};
      const btn = (k, text, fn) => (b[k] = h('button', { onclick: fn, text }));
      const rows = h('div', { class: 'chips' });
      const rowBtns = {};
      for (const k of Object.keys(SLOT_NAME)) {
        rowBtns[k] = h('button', { class: 'chip', onclick: () => send({ cmd: 'rows', slot: k }), text: SLOT_NAME[k] });
        rows.append(rowBtns[k]);
      }
      rows.append(h('button', { class: 'chip', onclick: () => send({ cmd: 'rows', all: 'on' }), text: 'All random' }));
      // Tears and Cuts: steps, not a slider (each change makes the lab presets again, in the background)
      const tears = h('div', { class: 'chips' });
      const tearBtns = {};
      for (const name of ['Off', 'A little', 'Some', 'A lot', 'Full']) {
        tearBtns[name] = h('button', { class: 'chip', onclick: () => send({ cmd: 'tear', step: name }), text: name });
        tears.append(tearBtns[name]);
      }
      const tearNote = h('div', { class: 'muted' }, 'Tears and cuts, on the drop and the last bar only');
      const el = h('div', { class: 'stack' },
        h('div', { class: 'grid2' },
          btn('auto', 'Auto', () => send({ cmd: 'auto', on: !(S.live && S.live.auto.on) })),
          btn('mode', 'every …', () => send({ cmd: 'auto', cycle: true })),
          btn('smart', 'Smart', () => send({ cmd: 'smart', on: !(S.live && S.live.smart && S.live.smart.on) })),
          btn('smartnow', '–', () => {}),
          btn('walk', 'Walk', () => send({ cmd: 'walk', on: !(S.live && S.live.walk.on) })),
          btn('walknext', 'Next look', () => send({ cmd: 'walk', action: 'next' })),
          btn('hold', 'Hold', () => send({ cmd: 'hold' })),
          btn('stay', 'Stay 3 min', () => send({ cmd: 'walk', action: 'stay' })),
          btn('playlist', 'Playlist', () => send({ cmd: 'playlist', action: 'toggle' })),
          btn('chapters', 'Chapters', () => send({ cmd: 'setting', key: 'moodDrives', value: !(S.live && S.live.settings.moodDrives) })),
          btn('enc', 'Encounters', () => send({ cmd: 'setting', key: 'encounters', value: !(S.live && S.live.settings.encounters) })),
          btn('lab', 'Lab', () => send({ cmd: 'lab', on: !(S.live && S.live.lab.on) }))),
        h('div', { class: 'muted' }, 'Random rows (red = locked: a random pick keeps it)'),
        rows, tearNote, tears);
      return {
        el,
        update(L) {
          const on = (k, v) => b[k].classList.toggle('on', !!v);
          on('auto', L.auto.on); b.mode.textContent = L.auto.text;
          on('smart', L.smart && L.smart.on); b.smartnow.disabled = true;
          b.smartnow.textContent = L.smart ? (L.smart.on || L.smart.readOff ? L.smart.text : 'off: as before') : '–';
          on('walk', L.walk.on); on('hold', L.hold); on('playlist', L.playlist.on);
          on('chapters', L.settings.moodDrives); on('enc', L.settings.encounters); on('lab', L.lab.on);
          b.walknext.disabled = b.stay.disabled = !L.walk.on;
          for (const k in rowBtns) rowBtns[k].className = 'chip ' + (L.rows[k] ? '' : 'lock');
          if (L.tear) {
            const active = L.tear.active || L.tear.name;
            for (const k in tearBtns) tearBtns[k].classList.toggle('on', active === k);
            tearNote.textContent = 'Tears and cuts, on the drop and the last bar only: ' + active +
              (L.tear.remaking ? ' (making the lab presets again…)' : '') +
              (L.tear.next ? '. Next time the lab starts: ' + L.tear.next : '');
          }
        },
      };
    },
  },

  sliders: {
    title: 'Intensity and rate',
    make() {
      const pct = v => Math.round(v * 100) + '%';
      const list = [
        slider('Intensity', 0, 1.5, 0.05, L => L.intensity.value, v => send({ cmd: 'intensity', value: v }, true), v => v.toFixed(2)),
        slider('Auto-cycle every (s)', 2, 60, 1, L => L.auto.seconds, v => send({ cmd: 'auto', seconds: v }, true)),
        slider('Kick reaction', 0, 1, 0.05, L => L.react.kick, v => send({ cmd: 'react', kick: v }, true), pct),
        slider('Snare reaction', 0, 1, 0.05, L => L.react.snare, v => send({ cmd: 'react', snare: v }, true), pct),
        slider('Hats reaction', 0, 1, 0.05, L => L.react.hats, v => send({ cmd: 'react', hats: v }, true), pct),
        slider('Bass reaction', 0, 1, 0.05, L => L.react.bass, v => send({ cmd: 'react', bass: v }, true), pct),
        slider('No back (share)', 0, 1, 0.05, L => L.settings.randomBackNoneShare, v => send({ cmd: 'setting', key: 'randomBackNoneShare', value: v }, true), pct),
      ];
      return {
        el: h('div', null, list.map(s => s.el),
          h('div', { class: 'row' },
            h('button', { onclick: () => send({ cmd: 'intensity', dir: -1 }), text: '− Less' }),
            h('button', { onclick: () => send({ cmd: 'intensity', dir: 1 }), text: '+ More' }))),
        update(L) { for (const s of list) s.update(L); },
      };
    },
  },

  tap: {
    title: 'Tempo',
    make() {
      const bpm = h('div', { class: 'bpm' });
      const dots = h('span', { class: 'dots' }, h('i'), h('i'), h('i'), h('i'));
      const tap = h('button', { class: 'tap', text: 'TAP' });
      tap.addEventListener('pointerdown', e => { e.preventDefault(); send({ cmd: 'tempo', action: 'tap' }, true); });
      // the beat gate: black between the beats, the picture at the start of each one
      const gate = h('button', { onclick: () => send({ cmd: 'gate.toggle' }), text: 'Gate' });
      const gateLen = h('button', { onclick: () => send({ cmd: 'gate.length' }), text: 'Gate length' });
      return {
        el: h('div', { class: 'stack' }, bpm, h('div', { style: 'text-align:center' }, dots), tap,
          h('div', { class: 'grid3' },
            h('button', { onclick: () => send({ cmd: 'tempo', action: 'halve' }), text: '½' }),
            h('button', { onclick: () => send({ cmd: 'tempo', action: 'double' }), text: '×2' }),
            h('button', { onclick: () => send({ cmd: 'tempo', action: 'bar1' }), text: 'Bar 1' }),
            h('button', { onclick: () => send({ cmd: 'tempo', action: 'earlier' }), text: '−10 ms' }),
            h('button', { onclick: () => send({ cmd: 'tempo', action: 'later' }), text: '+10 ms' }),
            h('button', { onclick: () => send({ cmd: 'tempo', action: 'auto' }), text: 'From audio' })),
          h('div', { class: 'grid2' }, gate, gateLen)),
        update(L) {
          const t = L.tempo;
          const g = L.gate || {};
          gate.classList.toggle('on', !!g.on);
          gateLen.textContent = 'Gate: ' + (g.name || 'medium');
          bpm.innerHTML = '';
          bpm.append(t.found ? t.bpm.toFixed(1) : '---', h('small', { text: (t.tapped ? 'tapped · ' : '') + (t.locked ? 'locked' : t.found ? 'counting on' : 'listening') + ' · bar ' + t.bar + '/16' + (t.taps ? ' · tap ' + t.taps + '/4' : '') }));
          [...dots.children].forEach((d, i) => d.classList.toggle('lit', i === t.beat - 1));
        },
      };
    },
  },

  save: {
    title: 'Save',
    make() {
      const name = h('input', { placeholder: 'Name for a new look' });
      return {
        el: h('div', { class: 'stack' },
          name,
          h('button', { class: 'accent big', onclick: () => {
            const n = name.value.trim();
            if (!n) return flash('a name first', true);
            send({ cmd: 'look.save', name: n });
            name.value = '';
          }, text: 'Save this as a look' }),
          h('div', { class: 'grid2' },
            h('button', { onclick: () => send({ cmd: 'save' }), text: 'Save the mix' }),
            h('button', { onclick: () => send({ cmd: 'set.save' }), text: 'Save the set' }),
            h('button', { onclick: () => send({ cmd: 'love' }), text: '♥ Love' }),
            h('button', { onclick: () => { if (confirm('Never this source with this look again?')) send({ cmd: 'never' }); }, text: 'Never' }))),
      };
    },
  },

  pool: {
    title: 'Random from these',
    make() {
      // tick parts per row; folds and posts: once = may be on, twice = always on. Rows with nothing ticked stay open.
      let sel = {};
      try { sel = JSON.parse(localStorage.getItem('bogPool') || '{}'); } catch (e) { sel = {}; }
      const keep = () => localStorage.setItem('bogPool', JSON.stringify(sel));
      const body = h('div');
      const open = {};
      const slotsArg = () => {
        const o = {};
        for (const k in sel) {
          const v = Object.entries(sel[k]).filter(([, t]) => t).map(([n, t]) => (t === 2 ? '+' : '') + n);
          if (v.length) o[k] = v;
        }
        return o;
      };
      const count = k => Object.values(sel[k] || {}).filter(Boolean).length;
      const fill = () => {
        body.innerHTML = '';
        for (const s of (S.lib ? S.lib.slots : [])) {
          const sec = h('div', { class: 'slot-sec' });
          const head = h('h3', null, h('span', { class: 'grow', text: (SLOT_NAME[s.key] || s.key).toUpperCase() + (count(s.key) ? '  (' + count(s.key) + ')' : '  (any)') }),
            h('button', { class: 'small', onclick: () => { open[s.key] = !open[s.key]; fill(); }, text: open[s.key] ? 'Hide' : 'Pick' }),
            count(s.key) ? h('button', { class: 'small', onclick: () => { delete sel[s.key]; keep(); fill(); }, text: 'Clear' }) : null);
          sec.append(head);
          if (open[s.key]) {
            const chips = h('div', { class: 'chips' });
            for (const p of s.parts) {
              const t = (sel[s.key] || {})[p.name] || 0;
              chips.append(h('button', { class: 'chip ' + (t === 2 ? 'always' : t ? 'may' : ''), onclick: () => {
                sel[s.key] = sel[s.key] || {};
                const cur = sel[s.key][p.name] || 0;
                sel[s.key][p.name] = s.multi ? (cur + 1) % 3 : (cur ? 0 : 1);
                keep(); fill();
              } }, swatch(p), (t === 2 ? '+ ' : '') + p.label));
            }
            sec.append(chips);
          }
          body.append(sec);
        }
      };
      fill();
      const poolBtn = h('button', { onclick: () => {
        if (S.live && S.live.pool.on) send({ cmd: 'pool', on: false });
        else send({ cmd: 'pool', on: true, slots: slotsArg() });
      }, text: 'Pool' });
      return {
        el: h('div', null,
          h('div', { class: 'muted' }, 'Tick what a random pick may use. Folds and posts: tap twice for always on. Untouched rows: anything.'),
          body,
          h('div', { class: 'grid2', style: 'margin-top:10px' },
            h('button', { class: 'accent', onclick: () => send({ cmd: 'random', slots: slotsArg() }), text: 'Random from these' }),
            poolBtn,
            h('button', { onclick: () => {
              sel = {};
              const c = S.live && S.live.combo;
              if (c) for (const k in c) {
                if (Array.isArray(c[k])) { if (c[k].length) { sel[k] = {}; c[k].forEach(n => { sel[k][n] = 1; }); } }
                else if (c[k] && !((k === 'backstyle' || k === 'backswap' || k === 'backpal') && c.back === 'none')) sel[k] = { [c[k]]: 1 };
              }
              keep(); fill();
            }, text: 'From the screen' }),
            h('button', { onclick: () => { sel = {}; keep(); fill(); }, text: 'Clear all' }),
            h('button', { onclick: () => saveLookSheet(slotsArg()), text: 'Save as a look…' }))),
        update(L) {
          poolBtn.classList.toggle('on', L.pool.on);
          poolBtn.textContent = L.pool.on ? 'Pool ON (auto uses it)' : 'Pool: R and auto use these';
        },
        lib() { fill(); },
      };
    },
  },

  playlist: {
    title: 'Playlist',
    make() {
      const list = h('div', { class: 'list' });
      const head = h('div', { class: 'row', style: 'margin-bottom:8px' });
      const pick = h('button', { class: 'small', onclick: () => {
        sheet('Playlists', box => {
          const l = h('div', { class: 'list' });
          (S.lib.playlists || []).forEach((p, i) => l.append(h('button', { onclick: () => { send({ cmd: 'playlist', list: i }); closeSheet(); } }, p.name, h('small', { text: p.entries.length + ' entries' }))));
          box.append(l);
        });
      } });
      const on = h('button', { onclick: () => send({ cmd: 'playlist', action: 'toggle' }), text: 'On' });
      head.append(h('button', { onclick: () => send({ cmd: 'playlist', action: 'prev' }), text: '◀' }), on,
        h('button', { onclick: () => send({ cmd: 'playlist', action: 'next' }), text: '▶' }),
        h('button', { onclick: () => send({ cmd: 'playlist', action: 'restart' }), text: '↺' }));
      const left = h('div', { class: 'muted' });
      let shown = -1, btns = [];
      const fill = L => {
        const pl = S.lib && S.lib.playlists[L ? L.playlist.list : 0];
        list.innerHTML = '';
        btns = [];
        if (!pl) { list.append(h('div', { class: 'muted', text: 'No playlists yet (mixer_playlists.txt).' })); return; }
        pick.textContent = pl.name + ' ▾';
        pl.entries.forEach((e, i) => {
          const b = h('button', { onclick: () => send({ cmd: 'playlist', list: L.playlist.list, entry: i }) }, e.label, h('small', { text: e.rule }));
          if (e.problem) b.append(h('span', { class: 'problem', text: e.problem }));
          btns.push(b);
          list.append(b);
        });
      };
      return {
        el: h('div', null, h('div', { class: 'row', style: 'margin-bottom:8px' }, pick), head, left, list),
        update(L) {
          if (shown !== L.playlist.list || !btns.length) { shown = L.playlist.list; fill(L); }
          on.classList.toggle('on', L.playlist.on);
          on.textContent = L.playlist.on ? 'On' : 'Off';
          left.textContent = L.playlist.on ? L.playlist.entry + ' · ' + L.playlist.left : '';
          btns.forEach((b, i) => b.classList.toggle('on', L.playlist.on && i === L.playlist.index));
        },
        lib() { shown = -1; },
      };
    },
  },

  sets: {
    title: 'Sets and chapters',
    make() {
      const list = h('div', { class: 'list' });
      const btns = [];
      for (const st of (S.lib ? S.lib.sets : [])) {
        const b = h('button', { onclick: () => send({ cmd: 'set.recall', name: st.name }) }, st.name, h('small', { text: (st.moods || []).join(', ') }));
        b._name = st.name;
        btns.push(b);
        list.append(b);
      }
      const moods = h('div', { class: 'grid3' }, MOODS.map(m => h('button', { onclick: () => send({ cmd: 'chapter', mood: m }), text: m })),
        h('button', { class: 'accent', onclick: () => send({ cmd: 'chapter' }), text: 'Next' }));
      const chap = h('div', { class: 'muted' });
      return {
        el: h('div', { class: 'stack' }, list, h('button', { onclick: () => send({ cmd: 'set.clear' }), text: 'Clear the set (everything)' }),
          h('div', { class: 'muted', text: 'Chapter for a mood:' }), moods, chap),
        update(L) {
          for (const b of btns) b.classList.toggle('on', b._name === L.namedSet);
          chap.textContent = L.mood.text;
        },
      };
    },
  },
};

function lookMenu(lk) {
  sheet(lk.name, box => {
    box.append(h('div', { class: 'muted', style: 'margin-bottom:8px', text: lk.text }));
    const l = h('div', { class: 'list' });
    l.append(
      h('button', { onclick: () => { send({ cmd: 'look.play', name: lk.name }); closeSheet(); }, text: 'Play it' }),
      h('button', { onclick: () => { send({ cmd: 'group.toggle', name: lk.name }); closeSheet(); }, text: 'In / out of the set' }),
      h('button', { onclick: () => { send({ cmd: 'look.duplicate', name: lk.name }); closeSheet(); }, text: 'Duplicate' }),
      h('button', { onclick: () => { if (confirm('Delete the look ' + lk.name + '? (mixer_groups.txt keeps a backup)')) { send({ cmd: 'look.delete', name: lk.name }); closeSheet(); } }, text: 'Delete…' }));
    box.append(l);
  });
}

function saveLookSheet(slots) {
  sheet('Save as a look', box => {
    const name = h('input', { placeholder: 'Name' });
    const rhythm = h('select', null, ['none', 'slowburn', 'pulse', 'punchy', 'hold', 'float'].map(r => h('option', { value: r, text: 'rhythm: ' + r })));
    const moods = {};
    const mrow = h('div', { class: 'chips' }, MOODS.map(m => {
      const b = h('button', { class: 'chip', onclick: () => { moods[m] = !moods[m]; b.classList.toggle('on', moods[m]); }, text: m });
      return b;
    }));
    box.append(h('div', { class: 'stack' }, name, rhythm, mrow,
      h('button', { class: 'accent big', onclick: () => {
        const n = name.value.trim();
        if (!n) return flash('a name first', true);
        const cmd = { cmd: 'look.save', name: n, slots, moods: MOODS.filter(m => moods[m]) };
        if (rhythm.value !== 'none') cmd.rhythm = rhythm.value;
        send(cmd);
        closeSheet();
      }, text: 'Save' })));
  });
}

// ------------------------------------------------------------------ pages, tabs, editing

function onLayout(layout) {
  if (S.editing) return; // another phone saved: ours wins when we save (or cancel to see theirs)
  S.layout = layout && layout.pages && layout.pages.length ? layout : JSON.parse(JSON.stringify(DEFAULT_LAYOUT));
  S.saved = JSON.stringify(S.layout);
  build();
}

function build() {
  if (!S.layout) S.layout = JSON.parse(JSON.stringify(DEFAULT_LAYOUT));
  const main = $('#pages'), tabs = $('#tabs');
  const scrolls = [...main.children].map(p => p.scrollTop);
  main.innerHTML = '';
  tabs.innerHTML = '';
  S.panels = [];
  if (!S.lib) return;
  S.layout.pages.forEach((pg, pi) => {
    const page = h('section', { class: 'page' });
    pg.panels.forEach((pc, ci) => {
      const P = PANELS[pc.type];
      if (!P) return;
      const inst = P.make(pc);
      S.panels.push(inst);
      page.append(h('div', { class: 'panel' },
        h('h2', null, h('span', { class: 'grow', text: pc.title || P.title }),
          h('span', { class: 'edit-tools' },
            h('button', { class: 'small', onclick: () => movePanel(pi, ci, -1), text: '↑' }),
            h('button', { class: 'small', onclick: () => movePanel(pi, ci, 1), text: '↓' }),
            h('button', { class: 'small', onclick: () => movePanel(pi, ci, 'page'), text: '⇄' }),
            h('button', { class: 'small lock', onclick: () => { pg.panels.splice(ci, 1); build(); }, text: '✕' }))),
        inst.el));
    });
    if (!pg.panels.length) page.append(h('div', { class: 'muted', style: 'padding:20px', text: 'An empty page: ✎, then + Panel.' }));
    main.append(page);
    tabs.append(h('button', { class: pi === S.page ? 'cur' : '', onclick: () => goPage(pi), text: pg.name }));
  });
  [...main.children].forEach((p, i) => { p.scrollTop = scrolls[i] || 0; });
  S.page = clamp(S.page, 0, S.layout.pages.length - 1);
  requestAnimationFrame(() => { main.scrollLeft = S.page * main.clientWidth; });
  if (S.live) onLive(S.live);
}

function goPage(i) {
  S.page = i;
  const main = $('#pages');
  main.scrollTo({ left: i * main.clientWidth, behavior: 'smooth' });
  [...$('#tabs').children].forEach((b, k) => b.classList.toggle('cur', k === i));
}
$('#pages').addEventListener('scroll', () => {
  const main = $('#pages');
  const i = Math.round(main.scrollLeft / Math.max(1, main.clientWidth));
  if (i !== S.page) {
    S.page = i;
    [...$('#tabs').children].forEach((b, k) => b.classList.toggle('cur', k === i));
  }
}, { passive: true });

function movePanel(pi, ci, dir) {
  const pages = S.layout.pages;
  if (dir === 'page') {
    sheet('Move to page', box => {
      const l = h('div', { class: 'list' });
      pages.forEach((pg, k) => l.append(h('button', { onclick: () => {
        const [p] = pages[pi].panels.splice(ci, 1);
        pages[k].panels.push(p);
        closeSheet();
        build();
      }, text: pg.name })));
      box.append(l);
    });
    return;
  }
  const [p] = pages[pi].panels.splice(ci, 1);
  pages[pi].panels.splice(clamp(ci + dir, 0, pages[pi].panels.length), 0, p);
  build();
}

$('#editBtn').onclick = () => {
  S.editing = !S.editing;
  document.body.classList.toggle('editing', S.editing);
  $('#editBar').classList.toggle('hidden', !S.editing);
  if (S.editing) S.saved = JSON.stringify(S.layout);
};
$('#editCancel').onclick = () => {
  S.layout = JSON.parse(S.saved);
  S.editing = false;
  document.body.classList.remove('editing');
  $('#editBar').classList.add('hidden');
  build();
};
$('#editDone').onclick = async () => {
  try {
    const r = await fetch('/api/layout', { method: 'PUT', headers: { 'X-Bog-Pin': S.pin, 'Content-Type': 'application/json' }, body: JSON.stringify(S.layout) });
    if (!r.ok) throw new Error();
    S.saved = JSON.stringify(S.layout);
    flash('pages saved (every phone gets them)');
  } catch (e) { return flash('could not save the pages', true); }
  S.editing = false;
  document.body.classList.remove('editing');
  $('#editBar').classList.add('hidden');
};
$('#addPanel').onclick = () => sheet('Add a panel to "' + S.layout.pages[S.page].name + '"', box => {
  const l = h('div', { class: 'list' });
  for (const k in PANELS) l.append(h('button', { onclick: () => { S.layout.pages[S.page].panels.push({ type: k }); closeSheet(); build(); } }, PANELS[k].title, h('small', { text: k })));
  box.append(l);
});
$('#pageMenu').onclick = () => sheet('Page: ' + S.layout.pages[S.page].name, box => {
  const pages = S.layout.pages, i = S.page;
  const name = h('input', { value: pages[i].name });
  const l = h('div', { class: 'list' },
    h('button', { onclick: () => { pages[i].name = name.value.trim() || pages[i].name; closeSheet(); build(); }, text: 'Rename' }),
    h('button', { onclick: () => { pages.splice(i + 1, 0, { name: 'Page ' + (pages.length + 1), panels: [] }); S.page = i + 1; closeSheet(); build(); }, text: 'Add a page after this one' }),
    h('button', { onclick: () => { if (i > 0) { pages.splice(i - 1, 0, pages.splice(i, 1)[0]); S.page = i - 1; } closeSheet(); build(); }, text: 'Move left' }),
    h('button', { onclick: () => { if (i < pages.length - 1) { pages.splice(i + 1, 0, pages.splice(i, 1)[0]); S.page = i + 1; } closeSheet(); build(); }, text: 'Move right' }),
    h('button', { onclick: () => { if (pages.length > 1 && confirm('Delete this page?')) { pages.splice(i, 1); S.page = Math.max(0, i - 1); } closeSheet(); build(); }, text: 'Delete this page' }),
    h('button', { onclick: () => { if (confirm('Back to the default pages?')) { S.layout = JSON.parse(JSON.stringify(DEFAULT_LAYOUT)); S.page = 0; } closeSheet(); build(); }, text: 'Default pages' }));
  box.append(name, h('div', { style: 'height:8px' }), l);
});

// ------------------------------------------------------------------ live

function onLive(L) {
  S.live = L;
  $('#npText').textContent = L.lab.on ? L.text : (L.lab.preset || 'not in the lab');
  $('#npFrom').textContent = L.encounter.on ? 'encounter ' + L.encounter.name : L.pool.on ? 'pool' : (L.lookInForce || L.from || '');
  $('#npTempo').textContent = (L.tempo.found ? L.tempo.bpm.toFixed(1) : '---') + ' BPM · bar ' + L.tempo.bar +
    (L.gate && L.gate.on ? ' · GATE ' + L.gate.length : '');
  [...$('#npDots').children].forEach((d, i) => d.classList.toggle('lit', i === L.tempo.beat - 1));
  for (const p of S.panels) if (p.update) { try { p.update(L); } catch (e) { console.error(e); } }
}

start();
