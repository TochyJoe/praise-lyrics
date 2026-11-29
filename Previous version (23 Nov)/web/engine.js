/* Praise Lyrics engine: draws the normal lyrics (top centre) and the big
   animated lyrics on a transparent canvas, locked to a beat clock. */
(() => {
'use strict';

const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const frac = x => x - Math.floor(x);
const mod = (x, n) => ((x % n) + n) % n;
const outExpo = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);
const outBack = (x, s = 1.9) => { x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1; };
const arc = x => x <= 0 || x >= 1 ? 0 : Math.sin(Math.PI * x);

const PALETTES = {
  gold:  { main: '#FFFFFF', accent: '#FFC629', ink: '#0B0A14' },
  fire:  { main: '#FFF1DC', accent: '#FF5A1F', ink: '#1A0705' },
  naija: { main: '#FFFFFF', accent: '#2BE07A', ink: '#04140B' },
  white: { main: '#FFFFFF', accent: '#FFFFFF', ink: '#0B0A14' },
};

const BIG = 'Bahnschrift,"Segoe UI Black","Segoe UI",sans-serif';
const TOP = '"Segoe UI","Noto Sans",Arial,sans-serif';
const CAP = 0.71;

/* ---------- text preparation ---------- */

const LOOKALIKE = { 'а': 'a', 'е': 'e', 'о': 'o', 'р': 'p', 'с': 'c', 'х': 'x', 'у': 'y', 'і': 'i',
  'А': 'A', 'Е': 'E', 'О': 'O', 'Р': 'P', 'С': 'C', 'Х': 'X', 'К': 'K', 'М': 'M', 'Н': 'H', 'Т': 'T', 'В': 'B' };

function clean(s) {
  return (s || '')
    .replace(/\r\n?|[\u2028\u2029\u000B]/g, '\n')
    .replace(/[\u00AD\u200B-\u200F\u2060\uFEFF\u202A-\u202E]/g, '')
    .replace(/[\u00A0\u2000-\u200A\u205F\u3000\t]/g, ' ')
    .replace(/\p{Extended_Pictographic}/gu, '')
    .replace(/[Ѐ-ӿ]/g, c => LOOKALIKE[c] || c)
    .normalize('NFC')
    .replace(/ș/g, 'ṣ').replace(/Ș/g, 'Ṣ')
    .replace(/ﬁ/g, 'fi').replace(/ﬂ/g, 'fl')
    .replace(/[′`´]/g, '’')
    .split('\n').map(l => l.replace(/ +/g, ' ').trim()).filter(Boolean).join('\n');
}

const bare = w => w.normalize('NFD').replace(/[\u0300-\u036F]/g, '').replace(/[^A-Za-z]/g, '').toUpperCase();

const REPEAT = /\(?\s*(?:[x×]\s*\d+|\d+\s*[x×]|\d+\s*ce|twice|thrice)\s*\)?/gi;

function bigLine(l) {
  return l.replace(REPEAT, ' ')
    .replace(/[([{][^)\]}]*[)\]}]?/g, ' ')
    .replace(/^\s*\d+\s*[.)]\s*/, '')
    .replace(/^\s*(solo|lead(?:er)?|all|choir|chorus|resp(?:onse)?|call|verse|bridge)\s*\d*\s*:\s*/i, '')
    .replace(/["“”]/g, '')
    .replace(/(^|\s)[-–—]+(?=\s|$)/g, ', ')
    .replace(/\s+([,.;:!?…]+)/g, '$1')
    .replace(/ +/g, ' ').trim();
}

/* Words in capitals; stop[i] is true where the singer would breathe after word i. */
function tokens(l) {
  const words = [], stop = [];
  for (const raw of bigLine(l).split(' ')) {
    const w = raw.replace(/[,.;:!?…]+$/, '').replace(/^[,.;:!?…]+/, '');
    if (w) { words.push(w.toLocaleUpperCase('en')); stop.push(w !== raw); }
    else if (stop.length) stop[stop.length - 1] = true;
  }
  return { words, stop };
}

/* Turns one ProPresenter slide into 1..n big phrases of at most 8 words. */
function phrasesOf(text) {
  let repeat = /[x×]\s*\d|\d\s*[x×]/i.test(text);
  const lines = [];
  for (const raw of text.split('\n')) {
    const t = tokens(raw);
    if (!t.words.length) continue;
    const last = lines[lines.length - 1];
    if (last && last.words.join(' ') === t.words.join(' ')) repeat = true;
    else lines.push(t);
  }
  const total = lines.reduce((n, l) => n + l.words.length, 0);
  if (!total || total > 34) return [];
  if (lines.length === 2 && total <= 9) {
    const [a, b] = lines;
    return [{ words: a.words.concat(b.words), stop: a.stop.concat(b.stop), hint: a.words.length, repeat }];
  }
  const out = [];
  for (const l of lines) {
    const n = l.words.length;
    if (n <= 8) { out.push({ ...l, hint: 0, repeat }); continue; }
    const parts = Math.ceil(n / 7);
    let at = 0;
    for (let p = 1; p <= parts; p++) {
      let end = Math.round(p * n / parts);
      if (p < parts) for (const d of [0, 1, -1, 2, -2]) {
        const e = end + d;
        if (e > at && e - at <= 8 && n - e <= 8 * (parts - p) && l.stop[e - 1]) { end = e; break; }
      }
      out.push({ words: l.words.slice(at, end), stop: l.stop.slice(at, end), hint: 0, repeat: false });
      at = end;
    }
  }
  return out;
}

/* ---------- engine ---------- */

class Engine {
  constructor(width, height) {
    this.cfg = { bpm: 120, anchor: 0, feel: 'straight', energy: 'auto', pattern: 'auto', hold: 'auto',
      big: true, top: true, palette: 'gold', topSize: 68, bigScale: 1, width, height, names: [] };
    this.probe = new OffscreenCanvas(8, 8).getContext('2d');
    this.sprites = new Map();
    this.layouts = new Map();
    this.scene = null;
    this.prev = null;
    this.slideId = null;
    this.phrases = [];
    this.index = 0;
    this.pass = 0;
    this.nextSeen = null;
    this.top = null;
    this.topPrev = null;
    this.history = [];
    this.setSize(width, height);
  }

  setSize(w, h) {
    this.W = w; this.H = h;
    this.k = Math.min(w / 1920, h / 1080);
    this.sprites.clear(); this.layouts.clear();
    if (this.scene) this.scene.layout = null;
    if (this.prev) this.prev = null;
    this.topDirty = true;
  }

  setConfig(cfg) {
    const old = this.cfg;
    this.cfg = { ...old, ...cfg };
    this.names = new Set((this.cfg.names || []).map(bare));
    const c = this.cfg;
    if (c.width !== this.W || c.height !== this.H) this.setSize(c.width, c.height);
    if (c.palette !== old.palette || c.bigScale !== old.bigScale || c.topSize !== old.topSize || c.top !== old.top
      || String(c.names) !== String(old.names)) {
      this.sprites.clear(); this.layouts.clear(); this.topDirty = true;
      this.prev = null;
    }
    if (c.pattern !== old.pattern && this.scene) this.restart = true;
    this.pal = PALETTES[c.palette] || PALETTES.gold;
  }

  setSlide(slide, now) {
    if (!slide || slide.id === this.slideId) return;
    this.slideId = slide.id;
    const text = clean(slide.text);
    if (text === this.text) { this.restart = true; return; }
    this.text = text;
    this.topPrev = this.top ? { sp: this.top.sp, at: now } : null;
    this.top = text ? { text, at: now, sp: null } : null;
    this.phrases = phrasesOf(text);
    this.index = 0; this.pass = 0;
    this.begin(now);
  }

  next(counter, now) {
    if (this.nextSeen === null) { this.nextSeen = counter; return; }
    if (counter !== this.nextSeen) { this.nextSeen = counter; this.advance(now); }
  }

  get wide() { return this.W / this.H > 2.2; }

  /* ----- clock ----- */
  beatAt(now) { return (now - this.cfg.anchor) * this.cfg.bpm / 60000; }
  get beatMs() { return 60000 / this.cfg.bpm; }
  get level() {
    const e = this.cfg.energy;
    if (e !== 'auto') return +e;
    return this.cfg.bpm < 100 ? 1 : this.cfg.bpm < 126 ? 2 : 3;
  }
  get amp() { return [0, 0.5, 1, 1.45][this.level]; }

  /* ----- director ----- */
  pick(p) {
    const forced = this.cfg.pattern;
    if (forced !== 'auto') return forced;
    const n = p.words.length, chars = p.words.join(' ').length;
    let list;
    if (n <= 2 && chars <= 16) list = ['shout', 'echo'];
    else if (chars <= (p.repeat || this.wide ? 28 : 20)) list = p.repeat ? ['echo', 'drum', 'answer'] : p.hint ? ['answer', 'drum', 'echo'] : ['drum', 'echo', 'answer'];
    else list = p.hint ? ['answer', 'drum'] : ['drum', 'answer'];
    let name = list[this.pass % list.length];
    const h = this.history;
    if (list.length > 1 && h.length >= 2 && h[h.length - 1] === name && h[h.length - 2] === name)
      name = list[(this.pass + 1) % list.length];
    return name;
  }

  holdBeats(p) {
    const h = this.cfg.hold;
    if (h === 'manual') return Infinity;
    if (h !== 'auto') return +h * 4;
    if (this.phrases.length === 1) return 16;
    return p.words.length <= 3 ? 4 : 8;
  }

  begin(now) {
    this.prev = this.scene ? { scene: this.scene, at: now } : null;
    const p = this.phrases[this.index];
    if (!p) { this.scene = null; return; }
    const name = this.pick(p);
    this.history.push(name); if (this.history.length > 4) this.history.shift();
    const b = this.beatAt(now);
    const hold = this.holdBeats(p);
    this.scene = { p, name, at: now, layout: null,
      until: hold === Infinity ? Infinity : Math.max(b + 2, Math.round((b + hold) / 4) * 4) };
  }

  advance(now) {
    if (!this.phrases.length) return;
    this.index++;
    if (this.index >= this.phrases.length) { this.index = 0; this.pass++; }
    this.begin(now);
  }

  /* ----- measuring and sprites ----- */
  font(g, fs) { g.font = `700 condensed ${fs}px ${BIG}`; }

  measure(t) {
    const g = this.probe;
    this.font(g, 200);
    const m = g.measureText(t);
    return { w: m.width / 200, asc: Math.max(CAP, m.actualBoundingBoxAscent / 200), desc: Math.max(0, m.actualBoundingBoxDescent / 200) };
  }

  sprite(t, fs, style, sy = 1) {
    fs = Math.round(fs);
    const key = style + '|' + fs + '|' + sy.toFixed(2) + '|' + t;
    let s = this.sprites.get(key);
    if (s) return s;
    if (this.sprites.size > 260) this.sprites.clear();
    const m = this.measure(t), pad = Math.ceil(fs * 0.17), { main, accent, ink } = this.pal;
    const c = new OffscreenCanvas(Math.ceil(m.w * fs) + pad * 2, Math.ceil((m.asc + m.desc) * fs * sy) + pad * 2);
    const g = c.getContext('2d');
    this.font(g, fs);
    g.lineJoin = 'round'; g.miterLimit = 2; g.textBaseline = 'alphabetic';
    const x = pad, y = pad + m.asc * fs * sy;
    const at = (dx, dy) => g.setTransform(1, 0, 0, sy, x + dx, y + dy);
    at(0, 0);
    if (style === 'line') {
      g.strokeStyle = ink; g.lineWidth = fs * 0.085; g.strokeText(t, 0, 0);
      g.strokeStyle = main; g.lineWidth = fs * 0.042; g.strokeText(t, 0, 0);
      g.globalCompositeOperation = 'destination-out'; g.fillText(t, 0, 0);
    } else {
      const edge = new OffscreenCanvas(c.width, c.height), eg = edge.getContext('2d');
      this.font(eg, fs);
      eg.lineJoin = 'round'; eg.miterLimit = 2; eg.textBaseline = 'alphabetic';
      eg.setTransform(1, 0, 0, sy, x, y);
      eg.strokeStyle = ink; eg.lineWidth = fs * 0.062; eg.strokeText(t, 0, 0);
      g.setTransform(1, 0, 0, 1, 0, 0);
      const steps = Math.max(3, Math.round(fs * 0.063 / 4));
      for (let i = steps; i >= 0; i--) g.drawImage(edge, i / steps * fs * 0.027, i / steps * fs * 0.063);
      at(0, 0);
      g.fillStyle = g.strokeStyle = style === 'accent' ? accent : main;
      g.lineWidth = fs * 0.016; g.strokeText(t, 0, 0);
      g.fillText(t, 0, 0);
    }
    s = { c: c.transferToImageBitmap(), ax: pad + m.w * fs / 2, ay: y - CAP * fs * sy / 2 };
    this.sprites.set(key, s);
    return s;
  }

  get zone() {
    const k = this.k;
    let top = 56 * k;
    if (this.cfg.top && this.top) {
      if (!this.top.sp) this.top.sp = this.topSprite(this.top.text);
      top = (40 + 26) * k + this.top.sp.h;
    }
    const bottom = this.H - 52 * k;
    return { cx: this.W / 2, cy: (top + bottom) / 2, w: this.W * 0.92, h: bottom - top };
  }

  styleOf(w) { return this.names && this.names.has(bare(w)) ? 'accent' : 'main'; }

  /* Finds the row breaks that give the biggest letters, then fits every row to the
     same width so the phrase locks together as one block. Breaks prefer the places
     where the singer breathes. */
  layoutRows(p, { maxRows, minRows = 1, zw, zh, stretch = 1.22 }) {
    const key = [p.words.join(' '), p.hint, maxRows, minRows, zw | 0, zh | 0, stretch].join('|');
    const hit = this.layouts.get(key);
    if (hit) return hit;
    const n = p.words.length, ms = p.words.map(t => this.measure(t));
    const space = this.measure('N N').w - this.measure('NN').w, gap = 0.17;
    let best = null;
    for (let mask = 0; mask < (1 << (n - 1)); mask++) {
      const rows = [[0]];
      for (let i = 1; i < n; i++) (mask >> (i - 1)) & 1 ? rows.push([i]) : rows[rows.length - 1].push(i);
      const R = rows.length;
      if (R > maxRows || R < Math.min(minRows, n)) continue;
      const ws = rows.map(r => r.reduce((a, i) => a + ms[i].w, 0) + space * (r.length - 1));
      const asc = rows.map(r => Math.max(...r.map(i => ms[i].asc))), desc = rows.map(r => Math.max(...r.map(i => ms[i].desc)));
      let fs = ws.map(w => zw / w);
      const low = Math.min(...fs);
      fs = fs.map(f => Math.min(f, low * 1.7));
      const gaps = fs.slice(1).reduce((a, f, i) => a + (f + fs[i]) / 2 * gap, 0);
      const h = fs.reduce((a, f, i) => a + f * (asc[i] + desc[i]), 0) + gaps;
      const scale = Math.min(1, zh / h), sy = clamp(zh / (h * scale), 1, stretch);
      fs = fs.map(f => f * scale);
      const mean = fs.reduce((a, f) => a + f, 0) / R;
      let score = (0.6 * Math.min(...fs) + 0.4 * mean) * Math.sqrt(sy);
      for (let i = 0; i < n - 1; i++) {
        const broken = (mask >> i) & 1;
        if (p.hint === i + 1) { if (!broken && maxRows > 1) score *= 0.6; }
        else if (p.stop[i] && !broken && maxRows > 1) score *= 0.84;
        else if (broken && !p.stop[i]) {
          score *= 0.97;
          if (ms[i + 1].w < 0.75 && i + 2 === n) score *= 0.9;
        }
      }
      if (!best || score > best.score) best = { score, fs, rows, ws, asc, desc, gap, sy };
    }
    const { sy } = best, out = { rows: [], count: n, sy };
    let y = 0;
    best.rows.forEach((r, ri) => {
      const fs = Math.floor(best.fs[ri]);
      y += best.asc[ri] * fs * sy;
      const row = { fs, y: y - CAP * fs * sy / 2, w: best.ws[ri] * fs, words: [], first: r[0] };
      let x = -row.w / 2;
      for (const i of r) {
        const w = ms[i].w * fs;
        row.words.push({ i, t: p.words[i], x: x + w / 2, w, style: this.styleOf(p.words[i]) });
        x += w + space * fs;
      }
      out.rows.push(row);
      y += best.desc[ri] * fs * sy + (ri < best.rows.length - 1 ? gap * (fs + best.fs[ri + 1]) / 2 * sy : 0);
    });
    out.h = y;
    for (const row of out.rows) row.y -= y / 2;
    out.fs = out.rows.reduce((a, r) => a + r.fs, 0) / out.rows.length;
    const half = p.hint || this.middleStop(p);
    for (const row of out.rows) row.group = half && out.rows.some(r => r.first === half) ? +(row.first >= half)
      : +(out.rows.indexOf(row) >= out.rows.length / 2);
    this.layouts.set(key, out);
    return out;
  }

  middleStop(p) {
    let at = 0, off = 99;
    p.stop.forEach((s, i) => {
      const d = Math.abs(i + 1 - p.words.length / 2);
      if (s && i < p.words.length - 1 && d < off) { off = d; at = i + 1; }
    });
    return at;
  }

  /* Wide walls: the call stands on the left half, the answer on the right half. */
  layoutSides(p, zw, zh) {
    const n = p.words.length, ms = p.words.map(t => this.measure(t).w);
    let at = p.hint || this.middleStop(p);
    if (!at) {
      let off = Infinity;
      for (let i = 1; i < n; i++) {
        const d = Math.abs(ms.slice(0, i).reduce((a, b) => a + b, 0) - ms.slice(i).reduce((a, b) => a + b, 0));
        if (d < off) { off = d; at = i; }
      }
    }
    const key = ['sides', p.words.join(' '), at, zw | 0, zh | 0].join('|');
    const hit = this.layouts.get(key);
    if (hit) return hit;
    const out = { rows: [], count: n, sides: true };
    for (const g of [0, 1]) {
      const a = g ? at : 0, b = g ? n : at;
      const l = this.layoutRows({ words: p.words.slice(a, b), stop: p.stop.slice(a, b), hint: 0 },
        { maxRows: 3, zw: zw * 0.465, zh: zh * 0.9, stretch: 1.4 });
      for (const row of l.rows) out.rows.push({ ...row, group: g, dx: (g ? 1 : -1) * zw * 0.257, sy: l.sy });
    }
    out.fs = out.rows.reduce((a, r) => a + r.fs, 0) / out.rows.length;
    out.sy = out.rows[0].sy;
    this.layouts.set(key, out);
    return out;
  }

  layoutFor(sc) {
    const z = sc.zone, bs = this.cfg.bigScale, zw = z.w * bs, zh = z.h * Math.min(1, bs);
    const chars = sc.p.words.join(' ').length;
    if (sc.name === 'shout') {
      const l = this.layoutRows(sc.p, { maxRows: chars > 22 ? 3 : 2, zw: zw * 0.93, zh: zh * 0.74, stretch: 1.42 });
      if (!l.letters) {
        const g = this.probe, seg = new Intl.Segmenter('en', { granularity: 'grapheme' });
        l.letters = [];
        l.rows.forEach(row => row.words.forEach(wd => {
          this.font(g, row.fs);
          let pre = '';
          for (const { segment } of seg.segment(wd.t)) {
            const x0 = g.measureText(pre).width;
            pre += segment;
            const x1 = g.measureText(pre).width;
            l.letters.push({ t: segment, x: wd.x - wd.w / 2 + (x0 + x1) / 2, y: row.y, fs: row.fs, style: wd.style });
          }
        }));
      }
      return l;
    }
    if (sc.name === 'echo' && this.wide)
      return this.layoutRows({ ...sc.p, hint: 0 }, { maxRows: chars > 16 ? 2 : 1, zw: zw * 0.66, zh: zh * 0.84, stretch: 1.32 });
    if (sc.name === 'echo') {
      const two = chars > 20;
      return this.layoutRows({ ...sc.p, hint: 0 }, { maxRows: two ? 2 : 1, zw: zw * 0.96, zh: zh / (two ? 1.75 : 2.6) });
    }
    if (sc.name === 'answer' && this.wide && sc.p.words.length > 1) return this.layoutSides(sc.p, zw, zh);
    if (sc.name === 'answer') return this.layoutRows(sc.p, { maxRows: 4, minRows: 2, zw: zw * 0.93, zh: zh * 0.9 });
    return this.layoutRows(sc.p, { maxRows: 4, zw: zw * 0.95, zh: zh * 0.88 });
  }

  put(g, sp, x, y, s, rot, sx, sy, skew, a) {
    if (a <= 0) return;
    g.save();
    g.globalAlpha *= a;
    g.translate(x, y);
    if (rot) g.rotate(rot);
    if (skew) g.transform(1, 0, skew, 1, 0, 0);
    g.scale(s * (sx || 1), s * (sy || 1));
    g.drawImage(sp.c, -sp.ax, -sp.ay);
    g.restore();
  }

  /* ----- the four patterns ----- */

  /* DRUM: every word is hit in on the beat, then a hop travels through the line. */
  drum(g, sc, l, now) {
    const tb = (now - sc.at) / this.beatMs, beat = this.beatAt(now), amp = this.amp, n = l.count, fs = l.fs, sy = l.sy;
    const step = this.cfg.feel === 'triplet' ? 3 : 2;
    let sub = 1 / step;
    if (n * sub > 2.5) sub = 2.5 / n;
    const landed = Math.min(n - 1, Math.floor(tb / sub));
    const kick = tb < n * sub + 1 ? Math.exp(-(tb - landed * sub) * 7) : 0;
    const settled = clamp((tb - n * sub) / 0.5);
    const cell = beat * step, hopper = mod(Math.floor(cell), Math.max(n, step * 2)), hp = frac(cell);
    const down = mod(Math.floor(beat), 4) === 0 ? 1 : 0.4;
    const pulse = 1 + 0.035 * amp * down * Math.exp(-4.5 * frac(beat)) * settled;
    g.save();
    g.translate(0, kick * fs * 0.022 * amp);
    g.scale(pulse, pulse);
    for (const row of l.rows) for (const w of row.words) {
      const ms = (tb - w.i * sub) * this.beatMs;
      if (ms < 0) continue;
      const e = outExpo(ms / 210);
      const side = w.i % 2 ? 1 : -1;
      const hop = w.i === hopper ? arc(hp) * settled : 0;
      this.put(g, this.sprite(w.t, row.fs, w.style, sy), w.x, row.y - hop * row.fs * 0.085 * amp,
        1 + 0.8 * (1 - e) + hop * 0.03 * amp, side * 0.11 * (1 - e), 1, 1, 0, clamp(ms / 40));
    }
    g.restore();
  }

  /* ANSWER: call and response. The two halves lock in from opposite sides, then step against each other. */
  answer(g, sc, l, now) {
    const tb = (now - sc.at) / this.beatMs, beat = this.beatAt(now), amp = this.amp;
    const ib = Math.floor(beat), ph = frac(beat);
    const lead = mod(Math.floor(beat / 2), 2);
    const solo = l.rows.length === 1;
    l.rows.forEach(row => {
      const dir = row.group ? 1 : -1, ms = (tb - row.group * 0.5) * this.beatMs;
      if (ms < 0) return;
      const e = clamp(ms / 300), settled = clamp((ms - 300) / 250);
      const to = mod(ib, 2) ? 1 : -1;
      const sway = to * (1 - 2 * (1 - outExpo(ph * 2.4))) * settled;
      const active = !solo && row.group === lead;
      const punch = 1 + (active ? 0.045 : 0.014) * amp * Math.exp(-5 * ph) * settled;
      const x = (row.dx || 0) + dir * this.W * (l.sides ? 0.6 : 0.95) * (1 - outBack(e, 0.9)) + dir * sway * row.fs * (l.sides ? 0.028 : 0.04) * amp;
      g.save();
      g.translate(x, row.y);
      g.transform(1, 0, dir * 0.35 * (1 - outExpo(e)) - dir * sway * 0.018 * amp, 1, 0, 0);
      g.scale(punch, punch);
      for (const w of row.words) {
        const st = solo || tb <= 1.5 ? w.style : active ? 'accent' : 'main';
        this.put(g, this.sprite(w.t, row.fs, st, row.sy || l.sy), w.x, 0, 1, 0, 1, 1, 0, 1);
      }
      g.restore();
    });
  }

  /* ECHO: the line repeats as a rolling stack, one step per beat. Whatever passes
     through the middle band is solid; the rest is outline, so the visuals show through. */
  echo(g, sc, l, now) {
    const tb = (now - sc.at) / this.beatMs, beat = this.beatAt(now), amp = this.amp, z = sc.zone;
    const wide = this.wide, span = wide ? Math.max(...l.rows.map(r => r.w)) : l.h;
    const pitch = span + l.fs * (wide ? 0.42 : 0.2), ph = frac(beat);
    const room = wide ? this.W : z.h;
    const hit = outExpo((now - sc.at) / 210);
    const open = outBack(clamp((tb - 0.35) / 0.55), 1.2);
    const roll = tb >= 1.5 ? 1 : 0;
    if (roll && sc.roll === undefined) sc.roll = Math.floor(beat);
    const f = roll && Math.floor(beat) > sc.roll ? outExpo(ph * 2.1) % 1 : 0;
    const reach = clamp(Math.round((room / 2 - span / 2) / pitch + 0.2), 1, 3);
    const punch = 1 + 0.04 * amp * Math.exp(-5 * ph) * roll;
    const block = (style, along, a, cross) => {
      for (const row of l.rows) for (const w of row.words)
        this.put(g, this.sprite(w.t, row.fs, style || w.style, l.sy), w.x + (wide ? along : cross), row.y + (wide ? cross : along), 1, 0, 1, 1, 0, a);
    };
    g.save();
    g.beginPath(); g.rect(-this.W / 2, -z.h / 2 - 6, this.W, z.h + 12); g.clip();
    if (tb > 0.35) for (let j = -reach; j <= reach + 1; j++) {
      const d = j - f, ad = Math.abs(d);
      const edge = clamp((reach + 0.65 - ad) / 0.5);
      const side = mod(j + Math.floor(beat), 2) ? 1 : -1;
      const cross = side * l.fs * 0.06 * amp * Math.exp(-4 * ph) * roll * clamp(ad);
      block('line', d * pitch * open, edge * clamp((tb - 0.35) * 5), cross);
    }
    g.globalCompositeOperation = 'destination-out';
    for (const side of [-1, 1]) {
      const p0 = side * (room / 2 + 8), p1 = side * (room / 2 - room * (wide ? 0.09 : 0.2));
      const fade = wide ? g.createLinearGradient(p0, 0, p1, 0) : g.createLinearGradient(0, p0, 0, p1);
      fade.addColorStop(0, 'rgba(0,0,0,1)'); fade.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = fade;
      if (wide) g.fillRect(Math.min(p0, p1), -z.h / 2 - 8, Math.abs(p0 - p1), z.h + 16);
      else g.fillRect(-this.W / 2, Math.min(p0, p1), this.W, Math.abs(p0 - p1));
    }
    g.restore();
    g.save();
    const moving = f > 0 && f < 0.999;
    if (moving) {
      g.beginPath();
      if (wide) g.rect(-pitch / 2, -this.H, pitch, this.H * 2); else g.rect(-this.W / 2, -pitch / 2, this.W, pitch);
      g.clip();
    }
    const s = (1 + 0.7 * (1 - hit)) * punch;
    g.scale(s, s);
    block(null, -f * pitch, clamp((now - sc.at) / 40), 0);
    if (moving) block(null, (1 - f) * pitch, 1, 0);
    g.restore();
  }

  /* SHOUT: a short cry fills the screen and the letters dance. */
  shout(g, sc, l, now) {
    const tb = (now - sc.at) / this.beatMs, beat = this.beatAt(now), amp = this.amp, L = l.letters, sy = l.sy;
    const ib = Math.floor(beat), ph = frac(beat), four = mod(ib, 4) === 3;
    const stagger = Math.min(0.11, 0.9 / L.length);
    const settled = clamp((tb - L.length * stagger - 0.3) / 0.4);
    const punch = 1 + 0.045 * amp * (mod(ib, 2) === 0 ? 1 : 0.5) * Math.exp(-5 * ph) * settled;
    if (this.level >= 2 && settled > 0 && mod(ib, 2) === 0 && ph < 0.75) {
      const q = ph / 0.75, grow = 1 + 0.16 * amp * outExpo(q);
      g.save();
      g.globalAlpha *= 0.7 * (1 - q) * settled;
      g.scale(grow, grow);
      for (const a of L) this.put(g, this.sprite(a.t, a.fs, 'line', sy), a.x, a.y, 1, 0, 1, 1, 0, 1);
      g.restore();
    }
    g.save();
    g.scale(punch, punch);
    L.forEach((a, i) => {
      const ms = (tb - i * stagger) * this.beatMs;
      if (ms < 0) return;
      const b = outBack(clamp(ms / 260), 2.2);
      const hop = (four
        ? arc(clamp((ph - i / L.length * 0.55) / 0.45))
        : mod(i + ib, 2) === 0 ? arc(clamp(ph * 1.5)) : 0) * settled;
      const tilt = four ? 0 : (i % 2 ? 1 : -1) * 0.045 * amp * hop;
      this.put(g, this.sprite(a.t, a.fs, a.style, sy), a.x, a.y + a.fs * 0.55 * (1 - b) - hop * a.fs * 0.075 * amp,
        0.35 + 0.65 * b, tilt, 1, 1 + hop * 0.04 * amp, 0, clamp(ms / 50));
    });
    g.restore();
  }

  /* ----- normal lyrics, top centre ----- */
  topSprite(text) {
    const size = this.cfg.topSize * this.k * (this.wide ? 1.25 : 1), maxW = this.W * 0.86, { ink } = this.pal;
    const p = this.probe;
    const build = fs => {
      p.font = `700 ${fs}px ${TOP}`;
      const rows = [];
      for (const line of text.split('\n')) {
        if (p.measureText(line).width <= maxW) { rows.push(line); continue; }
        const ws = line.split(' '), need = Math.ceil(p.measureText(line).width / maxW), target = p.measureText(line).width / need;
        let cur = '';
        for (const w of ws) {
          const t = cur ? cur + ' ' + w : w;
          const room = p.measureText(t).width;
          if (cur && (room > maxW || (room > target * 1.08 && rows.length < need))) { rows.push(cur); cur = w; } else cur = t;
        }
        if (cur) rows.push(cur);
      }
      return rows;
    };
    const limit = size * 2.55;
    let fs = Math.round(size), rows = build(fs);
    while (rows.length * fs * 1.22 > limit && fs > size * 0.55) { fs = Math.round(fs * 0.94); rows = build(fs); }
    p.font = `700 ${fs}px ${TOP}`;
    const pad = Math.ceil(fs * 0.25), lh = fs * 1.22, w = Math.max(...rows.map(r => p.measureText(r).width));
    const c = new OffscreenCanvas(Math.ceil(w) + pad * 2, Math.ceil(rows.length * lh) + pad * 2);
    const g = c.getContext('2d');
    g.font = p.font; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round';
    rows.forEach((r, i) => {
      const y = pad + lh * i + fs * 0.98;
      g.strokeStyle = ink; g.lineWidth = fs * 0.2; g.strokeText(r, c.width / 2, y);
      g.fillStyle = '#FFFFFF'; g.fillText(r, c.width / 2, y);
    });
    return { c, pad, h: rows.length * lh };
  }

  drawTop(g, now) {
    if (!this.cfg.top) return;
    const y = 40 * this.k;
    if (this.topDirty) { if (this.top) this.top.sp = null; this.topPrev = null; this.topDirty = false; }
    if (this.topPrev && this.topPrev.sp) {
      const a = 1 - (now - this.topPrev.at) / 90;
      if (a > 0) { g.globalAlpha = a; g.drawImage(this.topPrev.sp.c, (this.W - this.topPrev.sp.c.width) / 2, y - this.topPrev.sp.pad); }
      else this.topPrev = null;
    }
    if (this.top) {
      if (!this.top.sp) this.top.sp = this.topSprite(this.top.text);
      g.globalAlpha = clamp((now - this.top.at) / 120);
      g.drawImage(this.top.sp.c, (this.W - this.top.sp.c.width) / 2, y - this.top.sp.pad);
    }
    g.globalAlpha = 1;
  }

  /* ----- frame ----- */
  drawScene(g, sc, now) {
    if (!sc.zone || sc === this.scene) sc.zone = this.zone;
    sc.layout = this.layoutFor(sc);
    g.save();
    g.translate(sc.zone.cx, sc.zone.cy);
    this[sc.name](g, sc, sc.layout, now);
    g.restore();
  }

  render(g, now) {
    g.setTransform(1, 0, 0, 1, 0, -(this.offset || 0));
    g.globalAlpha = 1;
    g.clearRect(0, 0, this.W, this.H);
    if (this.restart) { this.restart = false; if (this.scene) this.begin(now); }
    if (this.scene && this.beatAt(now) >= this.scene.until) this.advance(now);
    if (this.cfg.big) {
      if (this.prev) {
        const q = (now - this.prev.at) / 90, z = this.prev.scene.zone || this.zone;
        if (q < 1) {
          g.save();
          g.globalAlpha = 1 - q;
          g.translate(z.cx, z.cy); g.scale(1 - 0.06 * q, 1 - 0.06 * q); g.translate(-z.cx, -z.cy);
          this.drawScene(g, this.prev.scene, this.prev.at);
          g.restore();
        } else this.prev = null;
      }
      if (this.scene) this.drawScene(g, this.scene, now);
    }
    this.drawTop(g, now);
    this.warm();
  }

  jobsFor(sc) {
    const l = sc.layout || (sc.zone = this.zone, sc.layout = this.layoutFor(sc)), jobs = [];
    if (sc.name === 'shout') {
      for (const a of l.letters) jobs.push([a.t, a.fs, a.style, l.sy]);
      if (this.level >= 2) for (const a of l.letters) jobs.push([a.t, a.fs, 'line', l.sy]);
      return jobs;
    }
    for (const row of l.rows) for (const w of row.words) {
      const sy = row.sy || l.sy;
      jobs.push([w.t, row.fs, w.style, sy]);
      if (sc.name === 'echo') jobs.push([w.t, row.fs, 'line', sy]);
      if (sc.name === 'answer') jobs.push([w.t, row.fs, 'accent', sy], [w.t, row.fs, 'main', sy]);
    }
    return jobs;
  }

  warm() {
    const sc = this.scene;
    if (!sc || !this.cfg.big) return;
    if (!sc.jobs) {
      sc.jobs = this.jobsFor(sc);
      const ahead = (this.index + 1) % this.phrases.length, pass = this.pass;
      if (ahead <= this.index) this.pass++;
      const p = this.phrases[ahead];
      sc.jobs.push(...this.jobsFor({ p, name: this.pick(p) }));
      this.pass = pass;
    }
    while (sc.jobs.length) {
      const [t, fs, style, sy] = sc.jobs.shift();
      if (this.sprites.has(style + '|' + Math.round(fs) + '|' + sy.toFixed(2) + '|' + t)) continue;
      this.sprite(t, fs, style, sy);
      return;
    }
  }

  /* True while something is moving and every frame matters. */
  get busy() { return !!(this.prev || this.topPrev || this.top || (this.scene && this.cfg.big)); }
}

globalThis.PraiseEngine = { Engine, PALETTES, clean, phrasesOf };
})();
