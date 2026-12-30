// Big Red Report on PS5: the bridge the desktop app gets from Electron's preload.js (window.BRR_NATIVE),
// built on file:// requests. Loaded before every script of the game; tools/ps5ify.py makes the other changes, on a copy.
//   game code   /data/bigredrpt/game/      (installed by the title at start)
//   game data   /data/bigredrpt/bigred/    (your copy, put there by tools/add_game.py, with files.js as its list)
'use strict';
(function () {
  const DATA = new URL('../bigred/', location.href).href;
  const log = (...a) => console.log('[brr-ps5]', ...a);
  addEventListener('error', e => log('error', e.message || (e.target && (e.target.src || e.target.href)) || '?', (e.filename || '').split('/').pop() + ':' + e.lineno), true);
  addEventListener('unhandledrejection', e => log('rejection', String((e.reason && (e.reason.stack || e.reason.message)) || e.reason).slice(0, 600)));

  // file:// answers XMLHttpRequest with status 0; fetch() refuses the scheme altogether
  const load = url => new Promise((ok, ko) => {
    const x = new XMLHttpRequest(); x.open('GET', url); x.responseType = 'arraybuffer';
    x.onload = () => (x.status === 0 || x.status === 200) && x.response ? ok(x.response) : ko(new Error('HTTP ' + x.status + ' ' + url));
    x.onerror = () => ko(new Error('cannot read ' + url)); x.send();
  });
  const MIME = { mp3: 'audio/mpeg', json: 'application/json', js: 'text/javascript', png: 'image/png', jpg: 'image/jpeg', wasm: 'application/wasm' };
  const realFetch = window.fetch.bind(window);
  window.fetch = async (req, init) => {
    const url = new URL(typeof req === 'string' ? req : req.url || String(req), location.href);
    if (url.protocol !== location.protocol || url.protocol === 'https:') return realFetch(req, init);
    return new Response(await load(url.href), { status: 200, headers: { 'Content-Type': MIME[url.pathname.split('.').pop().toLowerCase()] || 'application/octet-stream' } });
  };

  // ---------- the game's files ----------
  // files.js: window.BRR_PS5_FILES = { chunk, files: [{ rel, size, parts? }] }. A big file (the CD image) is stored in
  // pieces of `chunk` bytes, <rel>.000, .001..., because file:// has no ranges and reading 500 MB for one song is not an option.
  const list = () => (window.BRR_PS5_FILES && window.BRR_PS5_FILES.files) || [];
  const enc = rel => rel.split('/').map(encodeURIComponent).join('/');
  const cache = new Map(); let cached = 0; const CACHE = 96 * 1048576;
  function piece(path) {
    let p = cache.get(path);
    if (p) { cache.delete(path); cache.set(path, p); return p.data; }
    p = { size: 0, data: load(DATA + enc(path)) }; cache.set(path, p);
    p.data.then(b => {
      p.size = b.byteLength; cached += p.size;
      for (const [k, v] of cache) { if (cached <= CACHE) break; if (v === p || !v.size) continue; cache.delete(k); cached -= v.size; }
    }, () => { if (cache.get(path) === p) cache.delete(path); });
    return p.data;
  }
  async function read(rel, start, end) {
    const f = list().find(x => x.rel === rel); if (!f) throw new Error('no such file: ' + rel);
    const s = Math.max(0, start || 0), e = Math.min(end == null ? f.size : end, f.size); if (e <= s) return new ArrayBuffer(0);
    if (!f.parts) return (await piece(rel)).slice(s, e);
    const C = window.BRR_PS5_FILES.chunk, out = new Uint8Array(e - s);
    for (let k = Math.floor(s / C); k * C < e; k++) {
      const b = new Uint8Array(await piece(rel + '.' + String(k).padStart(3, '0'))), a = Math.max(s, k * C), z = Math.min(e, k * C + b.length);
      if (z <= a) throw new Error('short piece ' + k + ' of ' + rel);
      out.set(b.subarray(a - k * C, z - k * C), a - s);
    }
    return out.buffer;
  }
  const MSG = 'Big Red Racing (1995) game files not found. On your PC run:  python tools/add_game.py <BIGRED folder>  and start the game again.';
  window.BRR_NATIVE = {
    getCfg: async () => ({ platform: 'ps5', version: '', fullscreen: true }), setCfg: async c => c,
    list: async () => list().map(f => ({ rel: f.rel, size: f.size })), read,
    pickDir: async () => { const m = document.getElementById('folder_msg'); if (m) m.textContent = MSG; return null; },
    findDir: async () => null, checkDir: async () => ({ ok: list().some(f => /\.LEV$/i.test(f.rel)), n: list().length }),
    play: async () => true, quit: async () => {}, openUrl: async () => {}, checkUpdate: async () => null, lanList: async () => [], lanHost: async () => null, onUpdProgress: () => {},
  };
  addEventListener('DOMContentLoaded', () => {
    const zip = document.getElementById('pickzip'); if (zip) zip.remove();   // no file picker on the console
    if (!list().length) { const m = document.getElementById('folder_msg'); if (m) { m.setAttribute('data-notr', ''); m.textContent = MSG; } }
  });

  // ---------- first start: language and settings for the TV (only when nothing is saved yet) ----------
  try {
    if (!localStorage.getItem('brr_lang')) localStorage.setItem('brr_lang', window.BRR_PS5_LANG || 'en');
    // screen and quality have no controls on the console (tools/ps5ify.py): set here, once per PS5V
    const PS5V = 2, o = JSON.parse(localStorage.getItem('brr_opt') || 'null') || { uiz: '115', hudsc: 115, cfgv: 0 };
    if (o.ps5v !== PS5V) {
      Object.assign(o, { ps5v: PS5V, reso: '1080', autoRes: true, scale: 100, fpslim: '60', fps: false, det: 'auto', far: 2500, shadows: 2, ssao: 'si', bloom: 'si', aa: '1', relief: 'si', gloss: 'si', parts: '1',
        hudw: 'full', touch: 'no', autopause: false }, o.msrc === 'mias' || o.msrc === 'mezcla' ? { msrc: 'cd' } : {});
      localStorage.setItem('brr_opt', JSON.stringify(o));
    }
  } catch (e) { log('no localStorage', e.message); }

  // ---------- diagnostics, in /data/bigredrpt/ps5browser.log ----------
  addEventListener('load', () => {
    const c = document.getElementById('c'), gl = c && c.getContext('webgl2'), x = gl && gl.getExtension('WEBGL_debug_renderer_info');
    log('loaded in', Math.round(performance.now()), 'ms;', innerWidth + 'x' + innerHeight, 'dpr', devicePixelRatio, '; webgl2', gl ? gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER) : 'NO', '; files', list().length, '; version', window.BRR && window.BRR.VERSION);
    setTimeout(async () => {
      try { const b = await load(new URL('music/start.mp3', location.href).href); log('file read ok,', b.byteLength, 'bytes'); } catch (e) { log('file read FAILED', e.message); }
      try { const r = indexedDB.open('brr-probe', 1); r.onsuccess = () => { log('indexedDB ok'); r.result.close(); }; r.onerror = () => log('indexedDB FAILED', r.error && r.error.message); } catch (e) { log('indexedDB FAILED', e.message); }
      const a = new Audio('music/start.mp3'); a.muted = true; a.oncanplaythrough = () => { log('audio element ok,', a.duration, 's'); a.oncanplaythrough = null; a.src = ''; }; a.onerror = () => { if (a.oncanplaythrough) log('audio element FAILED', a.error && a.error.message); }; a.load();
    }, 6000);
    let n = 0, worst = 0, last = performance.now(), t0 = last;
    const tick = t => { n++; worst = Math.max(worst, t - last); last = t; if (t - t0 >= 15000) { const g = [...(navigator.getGamepads ? navigator.getGamepads() : [])].filter(Boolean);
      log('fps', (n * 1000 / (t - t0)).toFixed(1), 'worst frame', worst.toFixed(0), 'ms; canvas', c ? c.width + 'x' + c.height : '-', '; pads', g.length); n = 0; worst = 0; t0 = t; } requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  });
})();
