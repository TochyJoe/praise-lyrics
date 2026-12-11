/* Praise Lyrics engine.
   Follows the ProPresenter slide and draws it on a transparent canvas: the normal lyrics at the top,
   and the big lyrics in a look that suits the slide's length, moving with the beat.
   Everything drawn is a function of the slide, the settings and the clock, so the drawing workers
   and the preview always agree without talking to each other. */
(() => {
'use strict';

/* ---------- maths ---------- */
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const frac = x => x - Math.floor(x);
const mod = (x, n) => ((x % n) + n) % n;
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = x => (x = clamp(x), x * x * (3 - 2 * x));
const outExpo = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);
const outCubic = x => 1 - Math.pow(1 - clamp(x), 3);
const outBack = (x, s = 1.7) => { x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1; };
const arc = x => x <= 0 || x >= 1 ? 0 : Math.sin(Math.PI * x);
/* Settles like a real object: 0 to 1 over about one unit of x, with a little overshoot when bouncy. */
function spring(x, bounce = 0) {
  if (x <= 0) return 0;
  const w = 9, z = 1 - 0.6 * bounce;
  if (z > 0.999) return 1 - Math.exp(-w * x) * (1 + w * x);
  const wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * x) * (Math.cos(wd * x) + z * w / wd * Math.sin(wd * x));
}
/* A beat hit that rises over a few frames and then dies away, so nothing ever jumps in one frame. */
const hit = (ph, decay = 5, attack = 0.06) => ph < 0 ? 0 : ph < attack ? smooth(ph / attack) : Math.exp(-decay * (ph - attack));
function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

/* ---------- colours, fonts and letter styles ---------- */
/* deep: the strong colour Poster puts behind its letters. */
const PALETTES = {
  gold:  { main: '#FFFFFF', accent: '#FFC629', ink: '#0B0A14', deep: '#B4232F', band: ['#5B0F2E', '#0E2F4F', '#3B1A08'] },
  fire:  { main: '#FFF1DC', accent: '#FF7A2F', ink: '#1A0705', deep: '#9A1D0C', band: ['#5A1208', '#3B0A1E', '#2A1209'] },
  naija: { main: '#FFFFFF', accent: '#2BE07A', ink: '#04140B', deep: '#0E6B3A', band: ['#0B3B22', '#06261A', '#23330A'] },
  white: { main: '#FFFFFF', accent: '#FFFFFF', ink: '#0B0A14', deep: '#C8102E', band: ['#1C1F2A', '#2A1C24', '#1C2A26'] },
};
const BIG = 'Bahnschrift,"Segoe UI Black","Segoe UI",sans-serif';
/* 3.12: two real display families, Noto Sans Display and Noto Serif Display (free, OFL; every Igbo, Yoruba and Hausa
   letter and mark), loaded from the app's own folder, never installed into Windows. Each has every width (62.5-100%)
   and weight (100-900) in one file. Until they arrive the old Windows fonts stand in. */
const NSANS = '"Noto Sans Display"', NSERIF = '"Noto Serif Display"';
const FONT_FILES = [['Noto Sans Display', 'NotoSansDisplay.ttf'], ['Noto Serif Display', 'NotoSerifDisplay.ttf']];
let fontsP = null;
function loadFonts() {
  if (fontsP) return fontsP;
  const set = typeof self !== 'undefined' ? self.fonts : null;
  if (!set || typeof FontFace !== 'function' || typeof location === 'undefined') return (fontsP = Promise.resolve());
  const all = Promise.all(FONT_FILES.map(([fam, file]) => {
    const f = new FontFace(fam, `url(/${file})`, { weight: '100 900', stretch: '62.5% 100%' });
    set.add(f);
    return f.load().catch(() => null);
  }));
  // never wait for ever: after 6 s the wall goes on with what it has
  return (fontsP = Promise.race([all, new Promise(r => setTimeout(r, 6000))]).then(() => {}));
}
const TOP = '"Segoe UI","Noto Sans",Arial,sans-serif';
const DISPLAY = '"Segoe UI Variable Display","Segoe UI",sans-serif';
const CAP = 0.71;
/* Every font here shows Igbo, Yoruba and Hausa marks. */
const FONTS = {
  big: fs => `800 condensed ${fs}px ${NSANS},${BIG}`,
  black: fs => `900 semi-condensed ${fs}px ${NSANS},"Segoe UI Black","Segoe UI",sans-serif`,
  serif: fs => `600 ${fs}px ${NSERIF},Cambria,"Times New Roman",serif`,
  /* 3.12: the poster voice (heavy, condensed) and the holy voice (a calm display serif, widely spaced) */
  poster: fs => `900 condensed ${fs}px ${NSANS},${BIG}`,
  holy: fs => `500 ${fs}px ${NSERIF},Cambria,serif`,
  top: fs => `700 ${fs}px ${TOP}`,
  text: fs => `600 ${fs}px ${DISPLAY}`,
  halo: fs => `600 ${fs}px ${DISPLAY}`,
  bahn: fs => `600 ${fs}px ${BIG}`,
  display: fs => `700 ${fs}px ${NSANS},${DISPLAY}`,
  light: fs => `400 ${fs}px ${DISPLAY}`,
  ebrima: fs => `700 ${fs}px Ebrima,${TOP}`,
  corbel: fs => `700 ${fs}px Corbel,${TOP}`,
  candara: fs => `700 ${fs}px Candara,${TOP}`,
  calibri: fs => `700 ${fs}px Calibri,${TOP}`,
  sitka: fs => `600 ${fs}px "Sitka Banner",Cambria,serif`,
  hand: fs => `400 ${fs}px "Ink Free",${TOP}`,
};
/* Letter spacing for each font, as a share of the letter size. */
const TRACK = { poster: 0.004, holy: 0.09, big: 0.01, black: 0.004, serif: 0.06, top: 0, text: 0.01, halo: 0.045, bahn: 0.01, display: 0.01, light: 0.02,
  ebrima: 0.01, corbel: 0.02, candara: 0.02, calibri: 0.02, sitka: 0.06, hand: 0.02 };
/* The fonts the control page offers. Each was checked on this PC for every Igbo, Yoruba and Hausa mark;
   Sitka lacks only the Hausa hooked letters, which come from Cambria. css: how the page shows the button. */
const FONT_CHOICES = [
  { key: 'big', name: 'Bahnschrift Condensed', css: '700 condensed 17px Bahnschrift' },
  { key: 'bahn', name: 'Bahnschrift', css: '600 17px Bahnschrift' },
  { key: 'black', name: 'Segoe UI Black', css: '900 17px "Segoe UI Black"' },
  { key: 'display', name: 'Segoe Display', css: '700 17px "Segoe UI Variable Display"' },
  { key: 'light', name: 'Segoe Regular', css: '400 17px "Segoe UI Variable Display"' },
  { key: 'ebrima', name: 'Ebrima', css: '700 17px Ebrima' },
  { key: 'corbel', name: 'Corbel', css: '700 17px Corbel' },
  { key: 'candara', name: 'Candara', css: '700 17px Candara' },
  { key: 'calibri', name: 'Calibri', css: '700 17px Calibri' },
  { key: 'serif', name: 'Cambria', css: '700 17px Cambria' },
  { key: 'sitka', name: 'Sitka', css: '600 18px "Sitka Banner"' },
  { key: 'hand', name: 'Ink Free', css: '400 18px "Ink Free"' },
];
/* Each style: its name on the control page, the font for big words and for longer text, the room its shadow needs,
   and (Caption) that big words sit on cards, so rows of them leave room for the cards and a small gap between. */
/* How far a Caption card reaches above and below the baseline, as a share of the letter size. */
const cardUp = asc => Math.max(CAP + 0.19, asc + 0.08), cardDown = desc => Math.max(0.31, desc + 0.07);
const STYLES = {
  bold:      { name: 'Clean',   big: 'big',   body: 'text',  pad: 0.3 },
  ankara:    { name: 'Ankara',  big: 'big',   body: 'text',  pad: 0.3 },
  gold:      { name: 'Gold',    big: 'big',   body: 'text',  pad: 0.3 },
  glow:      { name: 'Halo',    big: 'halo',  body: 'halo',  pad: 0.5 },
  signboard: { name: 'Poster',  big: 'black', body: 'black', pad: 0.26 },
  royal:     { name: 'Royal',   big: 'serif', body: 'serif', pad: 0.32 },
  sticker:   { name: 'Caption', big: 'big',   body: 'text',  pad: 0.32, card: true, gap: 0.1 },
  hollow:    { name: 'Outline', big: 'big',   body: 'text',  pad: 0.28 },
};
/* How much work painting a word takes, so each frame paints only a fair share. The share is counted, not timed,
   so all four drawing workers stop at the same word and their strips always match. */
const EFFORT = { glow: 2.6, royal: 1.8, gold: 1.9, bold: 1.6, ankara: 1.9, sticker: 1.6, signboard: 1.5, hollow: 1.5 };
const PER_FRAME = 2.5e5, WARM_PER_FRAME = 1.2e5;
/* Satin gold: light at the top, a quiet fold in the middle, warm at the foot. No chrome bands. */
const SATIN = [[0, '#FFF2CC'], [0.46, '#F0CA6A'], [0.56, '#D8A746'], [1, '#F1D07E']];
const SATIN_LIGHT = [[0, '#FFFFFF'], [0.55, '#FFF5D6'], [1, '#F7E2A6']];
const BANDS = {
  gold: ['#2E1D05', '#3A1608', '#24180A'], royal: ['#35104F', '#26093D', '#43145F'], glow: ['#141A33', '#1A1430', '#10202A'],
  signboard: ['#B4232F', '#14213D', '#141414'], sticker: ['#101016', '#17171F', '#101016'], hollow: ['#141414', '#1C1C1C', '#101010'],
};
const rgb = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16)).join(',');

function ankaraTile(c) {
  const s = 64, cv = new OffscreenCanvas(s, s), g = cv.getContext('2d');
  const dia = (x, y, r, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r, y); g.lineTo(x, y + r); g.lineTo(x - r, y); g.closePath(); g.fill(); };
  g.fillStyle = c[0]; g.fillRect(0, 0, s, s);
  dia(32, 32, 22, c[1]); dia(32, 32, 12, c[2]); dia(32, 32, 5, c[0]);
  for (const [x, y] of [[0, 0], [64, 0], [0, 64], [64, 64]]) { dia(x, y, 12, c[3]); dia(x, y, 5, c[1]); }
  g.fillStyle = c[3];
  for (const [x, y] of [[32, 0], [0, 32], [64, 32], [32, 64]]) g.fillRect(x - 2, y - 2, 4, 4);
  return cv;
}
function stripeTile() {
  const cv = new OffscreenCanvas(16, 16), g = cv.getContext('2d');
  g.strokeStyle = '#FFFFFF'; g.lineWidth = 3;
  for (const o of [-16, 0, 16]) { g.beginPath(); g.moveTo(o, 16); g.lineTo(o + 16, 0); g.stroke(); }
  return cv;
}

/* Paints one word (or letter) into its own small picture, once, in the chosen style.
   Every style reads on any background from a soft two-layer shadow: a wide gentle one and a small close one. */
function paint(e, g, c, st, role, t, fs, x, y, sy, fam, m) {
  const pal = e.pal, OFF = 30000;
  const at = (dx = 0, dy = 0) => g.setTransform(1, 0, 0, sy, x + dx, y + dy);
  const fill = (s, dx, dy) => { at(dx, dy); g.fillStyle = s; g.fillText(t, 0, 0); };
  const stroke = (s, w) => { at(); g.strokeStyle = s; g.lineWidth = fs * w; g.strokeText(t, 0, 0); };
  const cut = () => { at(); g.globalCompositeOperation = 'destination-out'; g.fillText(t, 0, 0); g.globalCompositeOperation = 'source-over'; };
  const grad = stops => { const gr = g.createLinearGradient(0, -CAP * fs, 0, 0.06 * fs); stops.forEach(([o, col]) => gr.addColorStop(o, col)); return gr; };
  /* Just the shadow of the letters: they are drawn far off to the side and only their shadow lands here, so edges stay crisp. */
  const shade = (col, blur, dy, w = 0) => {
    g.save(); g.setTransform(1, 0, 0, sy, x - OFF, y);
    g.shadowColor = col; g.shadowBlur = fs * blur; g.shadowOffsetX = OFF; g.shadowOffsetY = fs * dy;
    if (w) { g.strokeStyle = '#000'; g.lineWidth = fs * w; g.strokeText(t, 0, 0); } else { g.fillStyle = '#000'; g.fillText(t, 0, 0); }
    g.restore();
  };
  const lift = (face, tone = '0,0,0', k = 1) => { shade(`rgba(${tone},${0.34 * k})`, 0.2, 0.05); shade(`rgba(${tone},${0.46 * k})`, 0.05, 0.018); fill(face); };
  /* A rounded card behind the word, the width of the word. */
  const card = (col, shadowA) => {
    const px = fs * 0.065, top = y - cardUp(m.asc) * fs * sy, bot = y + (body ? Math.max(0.26, m.desc + 0.08) : cardDown(m.desc)) * fs * sy;
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
    g.beginPath(); g.roundRect(x - px, top, m.w * fs + px * 2, bot - top, fs * 0.1);
    g.shadowColor = `rgba(0,0,0,${shadowA})`; g.shadowBlur = fs * 0.14; g.shadowOffsetY = fs * 0.035;
    g.fillStyle = col; g.fill(); g.restore();
  };
  const acc = role === 'accent' || role === 'bodyAccent' || role === 'fillAccent';
  const body = role === 'body' || role === 'bodyAccent';
  const named = acc && pal.accent !== '#FFFFFF';         // the palette gives names their own colour
  const face = acc ? pal.accent : pal.main;

  if (role === 'line') { stroke(st === 'gold' || st === 'royal' ? '#EBCB7A' : pal.main, 0.034); cut(); return; }
  if (role === 'sheen') { fill('#FFFFFF'); return; }
  switch (st) {
    case 'gold': {
      // satin gold with a fine darker rim, so it holds its edge over bright pictures too
      shade('rgba(24,12,0,0.34)', 0.2, 0.05); shade('rgba(24,12,0,0.5)', 0.05, 0.018);
      stroke('rgba(96,62,8,0.75)', 0.018); fill(grad(acc ? SATIN_LIGHT : SATIN)); return;
    }
    case 'royal': {
      // ivory capitals, wide spacing; names in satin gold
      lift(acc ? grad(SATIN) : '#FBF4E4', '22,6,34', 1.1); return;
    }
    case 'glow': {
      // lighter letters in a soft halo of light
      const halo = named ? rgb(pal.accent) : '255,228,178';
      shade(`rgba(${halo},0.5)`, body ? 0.32 : 0.4, 0); shade('rgba(0,0,0,0.3)', 0.06, 0.02);
      fill(named ? pal.accent : '#FFFFFF'); return;
    }
    case 'signboard': {
      // print-shop poster: one crisp drop in a strong colour, nothing else
      const d = fs * (body ? 0.035 : 0.045);
      shade('rgba(0,0,0,0.3)', 0.12, 0.07);
      fill(pal.deep, d * 0.85, d); fill(named ? pal.accent : '#FFFFFF'); return;
    }
    case 'sticker': {
      // Caption: each word on a dark card; names on a card of the highlight colour
      if (acc) { card(pal.accent, 0.4); fill(pal.ink); return; }
      card('rgba(14,14,20,0.9)', 0.35); fill('#FFFFFF'); return;
    }
    case 'hollow': {
      // Outline: thin clean outlines that fill on the first beat of the bar; names and long text stay solid
      if (role === 'fill') { fill(face); return; }
      if (body || acc) { lift(face); return; }
      shade('rgba(0,0,0,0.5)', 0.1, 0.03, 0.07); stroke(face, 0.07); cut(); return;
    }
    case 'ankara': {
      // woven letters: a faint wax-print texture on ordinary words, a rich one on names; long text stays plain to read
      if (body) { lift(acc ? (named ? pal.accent : '#E9C46A') : face); return; }
      const pat = g.createPattern(e.weave(acc), 'repeat');
      pat.setTransform(new DOMMatrix([fs / 250, 0, 0, fs / 250, 0, 0]));
      if (!acc) { lift(pat); return; }
      // the rim goes under the letters: Bahnschrift's letters are built from overlapping parts, and a rim on top
      // drew thin boxes where the parts meet (H, A, E, L)
      shade('rgba(0,0,0,0.34)', 0.2, 0.05); shade('rgba(0,0,0,0.46)', 0.05, 0.018);
      stroke('rgba(20,12,4,0.55)', 0.024); fill(pat); return;
    }
    case 'mix': {
      // the Mix: clean white capitals with a firm shade for the LED wall, plus the other fills its looks ask for
      if (role === 'mask') { fill('#FFFFFF'); return; }
      if (role === 'under') {   // under a word filled with a picture: a soft dark shade and a fine light rim
        shade('rgba(0,0,10,0.5)', 0.22, 0.05); shade('rgba(0,0,10,0.55)', 0.05, 0.02);
        stroke('rgba(255,255,255,0.62)', 0.026); return;
      }
      if (role === 'underb') {  // 3.18: the same on a busy loop: a wider, deeper soft shadow, so the letters stand clear of the pattern
        shade('rgba(0,0,10,0.62)', 0.3, 0.04); shade('rgba(0,0,10,0.6)', 0.07, 0.02);
        stroke('rgba(255,255,255,0.7)', 0.026); return;
      }
      if (role === 'underw') {  // under a letter that is a window onto the Resolume loop: a soft glow of light and a
        // crisp light rim, so the letter reads like a lit sign even when the loop inside it is dark or busy
        shade('rgba(255,236,200,0.5)', 0.16, 0); shade('rgba(0,0,10,0.5)', 0.05, 0.02);
        stroke('rgba(255,255,255,0.88)', 0.032); return;
      }
      if (role === 'outline') { shade('rgba(0,0,0,0.45)', 0.1, 0.03, 0.06); stroke('#FFFFFF', 0.05); cut(); return; }
      if (role === 'halo') { shade('rgba(255,206,140,0.75)', 0.38, 0); shade('rgba(255,236,205,0.55)', 0.12, 0); return; }   // light behind, none inside
      if (role === 'engrave') {   // ivory capitals cut into stone: a dark lower edge, a light upper edge, a soft shade
        shade('rgba(0,0,0,0.5)', 0.2, 0.05); fill('rgba(52,36,18,0.95)', 0, fs * 0.024); fill('rgba(255,255,255,0.9)', 0, -fs * 0.012);
        fill(grad([[0, '#FCF8EF'], [0.6, '#EFE5D1'], [1, '#DCCCAE']])); return;
      }
      if (role === 'gold') { shade('rgba(24,12,0,0.34)', 0.2, 0.05); shade('rgba(24,12,0,0.5)', 0.05, 0.018); stroke('rgba(96,62,8,0.75)', 0.018); fill(grad(SATIN)); return; }
      if (role === 'blur') { g.filter = `blur(${(fs * 0.05).toFixed(1)}px)`; fill('#FFFFFF'); g.filter = 'none'; return; }
      if (role === 'holy') {   // 3.12: white, a crisp light edge and a very tight cool light around it (no fog)
        shade('rgba(196,218,255,0.6)', 0.06, 0); shade('rgba(0,0,14,0.55)', 0.03, 0.012);
        stroke('rgba(255,255,255,0.9)', 0.01); fill('#FFFFFF'); return;
      }
      if (role.startsWith('bar')) {
        // a slanted bar in the song's colour with the words cut out of it: the video behind shows through the letters
        const th = THEMES[role.split(':')[1]] || THEMES.adire, light = role.startsWith('barhi');
        const px = fs * 0.2, sl = fs * 0.15, top = y - Math.max(CAP + 0.2, m.asc + 0.1) * fs * sy, bot = y + Math.max(0.22, m.desc + 0.1) * fs * sy;
        const x0 = x - px, x1 = x + m.w * fs + px;
        g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
        g.beginPath(); g.moveTo(x0 + sl, top); g.lineTo(x1 + sl, top); g.lineTo(x1 - sl, bot); g.lineTo(x0 - sl, bot); g.closePath();
        g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = fs * 0.12; g.shadowOffsetY = fs * 0.04;
        g.fillStyle = light ? th.hi : th.bar; g.fill(); g.restore();
        cut(); return;
      }
      lift('#FFFFFF', '0,0,10', 1.25); return;
    }
    default: lift(face);                                  // Clean
  }
}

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
/* Words that lean on the next one, so a row should not end on them; and small words that never get a row to themselves. */
const LEAN = new Set('THE A AN MY YOUR HIS HER OUR THEIR THY OF TO IN ON AT BY FROM WITH FOR AND BUT OR AS I WE HE SHE THEY IS ARE AM WILL SHALL CAN'.split(' '));
const SMALL = /^(THIS|THAT|IT|BE|SO|ME|US|YE)$/;

function bigLine(l) {
  return l.replace(REPEAT, ' ')
    .replace(/([,;])(?=\p{L})/gu, '$1 ')   // "ah,ah,ah" typed without spaces: every word on its own
    .replace(/[([{][^)\]}]*[)\]}]?/g, ' ')
    .replace(/^\s*\d+\s*[.)]\s*/, '')
    .replace(/^\s*(solo|lead(?:er)?|all|choir|chorus|resp(?:onse)?|call|verse|bridge)\s*\d*\s*:\s*/i, '')
    .replace(/["“”]/g, '')
    .replace(/(^|\s)[-–—]+(?=\s|$)/g, ', ')
    .replace(/\s+([,.;:!?…]+)/g, '$1')
    .replace(/ +/g, ' ').trim();
}

/* Words in capitals, the words as written, and where the singer would breathe. */
function tokens(l) {
  const words = [], stop = [], orig = [];
  for (const raw of bigLine(l).split(' ')) {
    const w = raw.replace(/[,.;:!?…]+$/, '').replace(/^[,.;:!?…]+/, '');
    if (w) { words.push(w.toLocaleUpperCase('en')); stop.push(w !== raw); orig.push(raw); }
    else if (stop.length) { stop[stop.length - 1] = true; orig[orig.length - 1] += raw; }
  }
  return { words, stop, orig };
}

/* About how many syllables a word has when sung (the same rule as the server's): Yoruba, Igbo and Hausa words written
   with their marks sound every vowel; English vowel groups count once, without the silent e (praise, made). */
const SOUNDED_E = new Set(['chineke', 'ebube', 'dike', 'eze', 'nne', 'ese', 'ope', 'imole', 'ile', 'ore', 'oke', 'ike', 'ekele', 'olise',
  'mmuo', 'kabiyesi', 'ayeraye', 'alagbara', 'mimo', 'oluwa', 'jesu', 'ose', 'imela', 'nkemjika', 'ebe']);
function sylOf(word) {
  const d = word.normalize('NFD').toLowerCase(), marked = /[\u0300-\u036f]/.test(d);
  const w = d.replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]/g, '');
  if (!w) return 0;
  if (/^[0-9]+$/.test(w)) return w.length;
  let n = marked ? (w.match(/[aeiou]/g) || []).length : (w.match(/[aeiou]+|y(?![aeiou])/g) || []).length;
  if (!marked && n > 1 && /[^aeiouy]e$/.test(w) && !/le$/.test(w) && !SOUNDED_E.has(w)) n--;
  return Math.max(1, n);
}
/* Line by line: where each line starts, in bars or seconds from the start of the slide (the last entry is the end).
   The slide's total time is shared by syllables (plus a breath), so a long line stays longer than a short one; songs
   still run in fairly even musical phrases (a short line is often held), so 30% of the share is equal for every line.
   In bars every line gets whole bars (at least one), so each still starts on the "1". */
function lineStarts(texts, unit, total, worship) {
  const n = texts.length, breath = worship ? 1.5 : 1;
  const syl = texts.map(t => Math.max(1, t.split(/\s+/).reduce((a, x) => a + sylOf(x), 0)) + breath), mean = syl.reduce((a, b) => a + b, 0) / n;
  const w = syl.map(x => 0.7 * x / mean + 0.3), sum = w.reduce((a, b) => a + b, 0);
  let parts;
  if (unit === 'bars') {
    const T = Math.max(n, Math.round(total)), raw = w.map(x => x / sum * T), got = raw.map(x => Math.max(1, Math.floor(x)));
    let left = T - got.reduce((a, b) => a + b, 0);
    const order = raw.map((x, i) => [x - Math.floor(x), i]).sort((a, b) => b[0] - a[0]);
    for (let j = 0; left > 0; j = (j + 1) % n) { got[order[j][1]]++; left--; }
    while (left < 0) { const i = got.indexOf(Math.max(...got)); if (got[i] <= 1) break; got[i]--; left++; }
    parts = got;
  } else parts = w.map(x => Math.min(9, Math.max(2.2, x / sum * total)));
  const starts = [0];
  for (const q of parts) starts.push(starts[starts.length - 1] + q);
  return starts;
}

/* The whole slide as one piece, keeping its own lines. Its length decides the look:
   short slides are big and bold, medium and long ones get a designed layout. */
function slideOf(text) {
  const words = [], stop = [], orig = [], breaks = [], ranges = [];
  for (const raw of text.split('\n')) {
    const t = tokens(raw);
    if (!t.words.length) continue;
    if (words.length) breaks.push(words.length);
    ranges.push([words.length, words.length + t.words.length]);
    words.push(...t.words); stop.push(...t.stop); orig.push(...t.orig);
  }
  const n = words.length;
  if (!n || n > 80) return null;
  const chars = words.join(' ').length;
  return { words, stop, orig, breaks, ranges, n, chars, hint: breaks.length === 1 ? breaks[0] : 0,
    tier: n <= 12 && chars <= 72 ? 'big' : n <= 20 ? 'mid' : 'long' };
}

/* ---------- ornaments, inspired by Uli and Nsibidi line art ---------- */
const ORN = {
  diamond(g, x, y, r, col) {
    if (r <= 0) return;
    g.fillStyle = col; g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r * 0.7, y); g.lineTo(x, y + r); g.lineTo(x - r * 0.7, y); g.closePath(); g.fill();
  },
  dot(g, x, y, r, col) { if (r <= 0) return; g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); },
  /* A line that draws itself from (x0,y0) to (x1,y1), with a soft glow under it that swells on the beat. */
  line(g, x0, y0, x1, y1, col, w, u, glow = 0) {
    if (u <= 0) return;
    const xe = lerp(x0, x1, clamp(u)), ye = lerp(y0, y1, clamp(u));
    g.save(); g.strokeStyle = col; g.lineCap = 'round';
    g.globalAlpha *= 0.18 + 0.32 * glow; g.lineWidth = w * 3.2;
    g.beginPath(); g.moveTo(x0, y0); g.lineTo(xe, ye); g.stroke();
    g.restore();
    g.save(); g.strokeStyle = col; g.lineCap = 'round'; g.lineWidth = w;
    g.beginPath(); g.moveTo(x0, y0); g.lineTo(xe, ye); g.stroke();
    g.restore();
  },
  /* A rule ending in a dot and two smaller dots, like Uli wall lines. */
  rule(g, x0, x1, y, col, w, u, glow) {
    ORN.line(g, x0, y, x1, y, col, w, u, glow);
    if (u < 1) return;
    const d = Math.sign(x1 - x0) || 1;
    ORN.dot(g, x1, y, w * 1.7, col); ORN.dot(g, x1 + d * w * 4.5, y, w * 1.1, col); ORN.dot(g, x1 + d * w * 8, y, w * 0.7, col);
  },
  /* A small spiral curl. */
  curl(g, x, y, r, dx, dy, col, w, u) {
    if (u <= 0) return;
    g.save(); g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round'; g.beginPath();
    const end = 2.6 * Math.PI * clamp(u);
    for (let a = 0; a <= end; a += 0.12) {
      const rr = r * (1 - a / (3 * Math.PI)), px = x + dx * (r - rr * Math.cos(a)), py = y + dy * rr * Math.sin(a);
      a === 0 ? g.moveTo(px, py) : g.lineTo(px, py);
    }
    g.stroke(); g.restore();
  },
};

/* ---------- the nine patterns for short slides ---------- */
/* EXIT: how long the old slide takes to leave. ENTER_GAP: the new slide waits this long, so the two never pile up. */
const BLUR = 7, EXIT = 200, ENTER_GAP = 140;
// Worship changes: the old words dissolve in a third of a second, the new ones start a moment later (a short overlap)
const W_EXIT = 320, W_GAP = 110, W_LEAD = 300;
const AMP = [0.35, 0.6, 1, 1.35, 1.6];
// 3.21.1 (10 Dec): Praise a notch calmer, at the user's request ("a little much"): the beat punches, hops, shakes and
// flashes of every Praise look, and the band's moves, at 3/4 of before. Worship is not touched.
const PRAISE_CALM = 0.75;
const ORDER = ['drum', 'answer', 'flip', 'wave', 'clap', 'echo', 'stomp', 'shout', 'rise'];

const MOVES = {
  /* DRUM: every word is hit in on the beat, with impact marks, then a hop travels through the line. */
  drum: {
    lo: 1, hi: 4, fits: () => true,
    layout: (e, sc) => e.layoutRows(sc, { maxRows: 4, zw: sc.zone.zw * 0.95, zh: sc.zone.zh * 0.88 }),
    draw(e, g, sc, l, now) {
      const n = l.count, step = e.cfg.feel === 'triplet' ? 3 : 2, sub = Math.min(1 / step, 2.5 / n);
      const tf = (w, t) => {
        const f = e.fx(sc, t), ms = (f.tb - w.i * sub) * e.beatMs;
        if (ms < 0) return null;
        const k = outExpo(ms / 230), settled = clamp((f.tb - n * sub) / 0.5);
        const cell = f.beat * step, hopper = mod(Math.floor(cell), Math.max(n, step * 2));
        const hop = w.i === hopper ? arc(frac(cell)) * settled : 0;
        const pulse = 1 + 0.03 * f.amp * f.hd * settled;
        return { x: w.x * pulse, y: (w.y - hop * w.fs * 0.085 * f.amp) * pulse, s: (1 + 0.8 * (1 - k)) * pulse * (1 + hop * 0.03 * f.amp),
          rot: (w.i % 2 ? 1 : -1) * 0.1 * (1 - k), a: clamp(ms / 40) };
      };
      const f = e.fx(sc, now);
      for (const w of l.words) e.word(g, sc, w, w.want, tf(w, now), tf(w, now - BLUR), f);
      if (sc.level >= 2) for (const w of l.words) {
        const q = ((f.tb - w.i * sub) * e.beatMs - 70) / 300;
        if (q > 0 && q < 1) e.impact(g, sc, w.x, w.y, w.w, w.fs, q);
      }
    },
  },

  /* ANSWER: call and response. The halves lock in from opposite sides, then take turns to lead. */
  answer: {
    lo: 0, hi: 4, fits: (e, p) => p.n >= 2 && (p.breaks.length >= 1 || p.n >= 4),
    layout: (e, sc) => e.wide ? e.layoutSides(sc, sc.zone.zw, sc.zone.zh)
      : e.layoutRows(sc, { maxRows: 4, minRows: 2, zw: sc.zone.zw * 0.93, zh: sc.zone.zh * 0.9 }),
    draw(e, g, sc, l, now) {
      const solo = l.rows.length === 1 && !l.sides;
      const tf = (w, t) => {
        const f = e.fx(sc, t), dir = w.group ? 1 : -1, ms = (f.tb - w.group * 0.5) * e.beatMs;
        if (ms < 0) return null;
        const k = clamp(ms / 320), settled = clamp((ms - 320) / 250);
        const to = mod(f.ib, 2) ? 1 : -1, sway = to * (1 - 2 * (1 - outExpo(f.ph * 2.4))) * settled;
        const punch = 1 + lerp(0.014, 0.045, e.lead(w.group, f)) * f.amp * f.hb * settled;
        const off = dir * e.W * (l.sides ? 0.6 : 0.95) * (1 - outBack(k, 0.9)) + dir * sway * w.fs * (l.sides ? 0.028 : 0.04) * f.amp;
        return { x: (w.dx || 0) + off + w.x * punch, y: w.y, s: punch, skew: dir * 0.35 * (1 - outExpo(k)) - dir * sway * 0.018 * f.amp, a: 1 };
      };
      const f = e.fx(sc, now);
      if (l.sides) e.divider(g, sc, l, now, f);
      const blend = solo ? 0 : smooth((f.tb - 1.2) / 0.3);
      for (const w of l.words) {
        const a = tf(w, now), b = tf(w, now - BLUR);
        if (!a) continue;
        const acc = lerp(w.want === 'accent' ? 1 : 0, e.lead(w.group, f), blend);
        if (acc < 0.995) e.word(g, sc, w, 'main', a, b, f);
        if (acc > 0.005) e.word(g, sc, w, 'accent', a, b, f, acc);
      }
    },
  },

  /* FLIP: the words open like cards; then one word per beat turns over and changes colour. */
  flip: {
    lo: 1, hi: 3, fits: () => true,
    layout: (e, sc) => e.layoutRows(sc, { maxRows: 4, zw: sc.zone.zw * 0.94, zh: sc.zone.zh * 0.86 }),
    draw(e, g, sc, l, now) {
      const n = l.count, f = e.fx(sc, now), start = Math.ceil(e.beatAt(sc.at) + n * 0.25 + 1), s = 1 + 0.025 * f.amp * f.hd;
      for (const w of l.words) {
        const tb = f.tb - w.i * 0.25;
        if (tb < 0) continue;
        let sx = spring(tb / 1.2, 0.5), turned = 0;
        const since = f.ib - start - w.i;
        if (since >= 0) {
          turned = Math.floor(since / n) + 1;
          if (mod(since, n) === 0 && f.ph < 0.5) {
            const v = f.ph / 0.5;
            sx *= Math.abs(Math.cos(Math.PI * v));
            if (v < 0.5) turned--;
          }
        }
        const want = turned % 2 ? (w.want === 'accent' ? 'main' : 'accent') : w.want;
        e.word(g, sc, w, want, { x: w.x * s, y: w.y * s, s, sx: Math.max(0.002, sx), a: smooth(tb / 0.3) }, null, f);
      }
    },
  },

  /* WAVE: the letters ripple like a dancing crowd. */
  wave: {
    lo: 1, hi: 3, fits: (e, p) => p.chars <= 48,
    layout: (e, sc) => e.layoutRows(sc, { maxRows: 3, zw: sc.zone.zw * 0.94, zh: sc.zone.zh * 0.88 }),
    draw(e, g, sc, l, now) {
      const L = e.letters(sc, l), per = e.cfg.feel === 'triplet' ? 3 : 2, f0 = e.fx(sc, now);
      const tf = (c, t) => {
        const f = e.fx(sc, t), ms = t - sc.at - c.k * 24;
        if (ms < 0) return null;
        const u = spring(ms / 520, 0.35), settled = clamp((ms - 300) / 600);
        const ph = 2 * Math.PI * (f.beat / per - c.k * 0.045), s = 1 + 0.02 * f.amp * f.hd;
        return { x: c.x * s, y: (c.y + c.fs * 0.55 * (1 - u) - Math.sin(ph) * c.fs * 0.06 * f.amp * settled) * s, s,
          rot: -Math.cos(ph) * 0.05 * f.amp * settled, a: smooth(ms / 180) };
      };
      for (const c of L) e.word(g, sc, c, c.want, tf(c, now), tf(c, now - BLUR), f0);
    },
  },

  /* CLAP: the two halves fly in and clap together on the beat, then clap again on 2 and 4. */
  clap: {
    lo: 2, hi: 4, fits: (e, p) => p.n >= 2,
    layout(e, sc) {
      const l = e.layoutRows(sc, { maxRows: 3, zw: sc.zone.zw * 0.9, zh: sc.zone.zh * 0.84 });
      if (l.half === undefined) l.half = sc.p.hint || e.middleStop(sc.p) || Math.ceil(l.count / 2);
      return l;
    },
    draw(e, g, sc, l, now) {
      const land = Math.ceil(e.beatAt(sc.at) + 0.55), tLand = e.timeOfBeat(land), span = Math.max(1, tLand - sc.at);
      const tf = (w, t) => {
        const f = e.fx(sc, t), dir = w.i < l.half ? -1 : 1, u = (t - sc.at) / span;
        if (u < 0) return null;
        let x = w.x, s = 1;
        if (u < 1) x += dir * e.W * 0.55 * (1 - u * u);
        else {
          const q = (t - tLand) / (e.beatMs * 0.7);
          x -= dir * w.fs * 0.1 * (1 - spring(q, 0.7)) * smooth(q / 0.05);
          const open = Math.sin(Math.PI * frac((f.beat - 1) / 2)) ** 2 * clamp(q / 1.5);
          x += dir * w.fs * 0.08 * f.amp * open;
          s = 1 + 0.02 * f.amp * f.hd;
        }
        return { x: x * s, y: w.y * s, s, a: smooth(u * 3) };
      };
      const f = e.fx(sc, now);
      // the clap ring goes behind the words, not across them
      const col = e.ornColor(sc);
      for (const b of [land, ...[0, 1, 2].map(k => f.ib - k)]) {
        if (b < land || (b !== land && mod(b, 2) !== 1)) continue;
        const q = (now - e.timeOfBeat(b)) / (e.beatMs * 0.6);
        if (q < 0 || q >= 1) continue;
        g.save(); g.globalAlpha *= 0.6 * (1 - q) * smooth(q / 0.06); g.strokeStyle = col; g.lineWidth = Math.max(2, l.fs * 0.05 * (1 - q));
        g.beginPath(); g.ellipse(0, 0, lerp(l.fs * 0.4, l.fs * 2.4, outCubic(q)), lerp(l.fs * 0.25, l.fs * 1.2, outCubic(q)), 0, 0, Math.PI * 2); g.stroke(); g.restore();
      }
      for (const w of l.words) e.word(g, sc, w, w.want, tf(w, now), tf(w, now - BLUR), f);
    },
  },

  /* ECHO: the line repeats as a rolling stack, one step per beat. The middle copy is solid, the rest outline. */
  echo: {
    lo: 2, hi: 4, fits: (e, p) => p.chars <= 30 && p.breaks.length <= 1,
    layout(e, sc) {
      const z = sc.zone, chars = sc.p.chars, p = { ...sc.p, hint: 0 };
      if (e.wide) return e.layoutRows(sc, { maxRows: chars > 16 ? 2 : 1, zw: z.zw * 0.66, zh: z.zh * 0.84, stretch: 1.32 }, p);
      const two = chars > 20;
      return e.layoutRows(sc, { maxRows: two ? 2 : 1, zw: z.zw * 0.96, zh: z.zh / (two ? 1.75 : 2.6) }, p);
    },
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), tb = f.tb, amp = f.amp, z = sc.zone, wide = e.wide, ph = f.ph;
      const span = wide ? Math.max(...l.rows.map(r => r.w)) : l.h, pitch = span + l.fs * (wide ? 0.42 : 0.2);
      const room = wide ? e.W : z.h, hitIn = outExpo((now - sc.at) / 210);
      const open = outBack(clamp((tb - 0.35) / 0.55), 1.2), roll = tb >= 1.5 ? 1 : 0, rollIn = smooth((tb - 1.5) / 0.5);
      const from = Math.floor(e.beatAt(sc.at + 1.5 * e.beatMs));
      const shift = roll && f.ib > from ? outExpo(ph * 2.1) % 1 : 0;
      const reach = clamp(Math.round((room / 2 - span / 2) / pitch + 0.2), 1, 3);
      const punch = 1 + 0.04 * amp * f.hb * rollIn;
      const block = (want, along, a, cross) => {
        for (const w of l.words) e.word(g, sc, w, want || w.want, { x: w.x + (wide ? along : cross), y: w.y + (wide ? cross : along), s: 1, a }, null, f);
      };
      g.save();
      g.beginPath(); g.rect(-e.W / 2, -z.h / 2 - 6, e.W, z.h + 12); g.clip();
      if (tb > 0.35) for (let j = -reach; j <= reach + 1; j++) {
        const d = j - shift, ad = Math.abs(d), edge = clamp((reach + 0.65 - ad) / 0.5);
        const side = mod(j + f.ib, 2) ? 1 : -1, cross = side * l.fs * 0.06 * amp * hit(ph, 4) * rollIn * clamp(ad);
        block('line', d * pitch * open, edge * clamp((tb - 0.35) * 5), cross);
      }
      g.globalCompositeOperation = 'destination-out';
      for (const side of [-1, 1]) {
        const p0 = side * (room / 2 + 8), p1 = side * (room / 2 - room * (wide ? 0.09 : 0.2));
        const fade = wide ? g.createLinearGradient(p0, 0, p1, 0) : g.createLinearGradient(0, p0, 0, p1);
        fade.addColorStop(0, 'rgba(0,0,0,1)'); fade.addColorStop(1, 'rgba(0,0,0,0)');
        g.fillStyle = fade;
        if (wide) g.fillRect(Math.min(p0, p1), -z.h / 2 - 8, Math.abs(p0 - p1), z.h + 16);
        else g.fillRect(-e.W / 2, Math.min(p0, p1), e.W, Math.abs(p0 - p1));
      }
      g.restore();
      g.save();
      const moving = shift > 0 && shift < 0.999;
      if (moving) {
        g.beginPath();
        if (wide) g.rect(-pitch / 2, -e.H, pitch, e.H * 2); else g.rect(-e.W / 2, -pitch / 2, e.W, pitch);
        g.clip();
      }
      const s = (1 + 0.7 * (1 - hitIn)) * punch;
      g.scale(s, s);
      block(null, -shift * pitch, clamp((now - sc.at) / 40), 0);
      if (moving) block(null, (1 - shift) * pitch, 1, 0);
      g.restore();
    },
  },

  /* STOMP: the lines drop from above and land hard on the beat; the wall shakes a little. */
  stomp: {
    lo: 3, hi: 4, fits: (e, p) => p.n <= 9 && p.breaks.length <= 2,
    layout: (e, sc) => e.layoutRows(sc, { maxRows: 3, zw: sc.zone.zw * 0.92, zh: sc.zone.zh * 0.82 }),
    draw(e, g, sc, l, now) {
      const first = Math.ceil(e.beatAt(sc.at) + 0.45), R = l.rows.length;
      const landT = r => e.timeOfBeat(first + r * 0.5), fall = e.beatMs * 0.45, lastLand = landT(R - 1);
      const shake = t => {
        let k = 0;
        for (let r = 0; r < R; r++) k = Math.max(k, hit((t - landT(r)) / e.beatMs, 7, 0.02));
        if (t > lastLand) k = Math.max(k, 0.6 * hit(e.fx(sc, t).d, 7, 0.02));
        return k;
      };
      const tf = (w, t) => {
        const tl = landT(w.row), f = e.fx(sc, t);
        if (t < tl - fall) return null;
        let y = w.y, sx = 1, sy = 1, a = 1;
        if (t < tl) { const u = (t - (tl - fall)) / fall; y -= e.H * 0.7 * (1 - u * u); a = smooth(u * 4); }
        else {
          const q = (t - tl) / (e.beatMs * 0.6), sq = (1 - spring(q, 0.75)) * smooth(q / 0.04);
          const d = 0.05 * f.amp * f.hd * clamp((t - lastLand) / e.beatMs);
          sy = (1 - 0.2 * sq) * (1 - d); sx = (1 + 0.1 * sq) * (1 + d * 0.5);
          y += w.fs * CAP * 0.5 * (1 - sy);
        }
        const k = shake(t) * f.amp;
        return { x: w.x * sx + Math.sin(t * 0.09) * w.fs * 0.02 * k, y: y + Math.cos(t * 0.11) * w.fs * 0.015 * k, s: 1, sx, sy, a };
      };
      const f = e.fx(sc, now);
      for (const w of l.words) e.word(g, sc, w, w.want, tf(w, now), tf(w, now - BLUR), f);
      const col = e.ornColor(sc);
      l.rows.forEach((row, r) => {
        const q = (now - landT(r)) / (e.beatMs * 0.6);
        if (q <= 0 || q >= 1) return;
        g.save(); g.globalAlpha *= 0.7 * (1 - q); g.strokeStyle = col; g.lineWidth = Math.max(2, row.fs * 0.03); g.lineCap = 'round';
        for (const side of [-1, 1]) for (const dy of [0, 0.12]) {
          const x0 = side * (row.w / 2 + row.fs * (0.1 + 0.8 * q)), y0 = row.y + row.fs * (0.36 - dy);
          g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0 + side * row.fs * 0.3 * (1 - q), y0 - row.fs * 0.05); g.stroke();
        }
        g.restore();
      });
    },
  },

  /* SHOUT: a short cry fills the screen and the letters dance. */
  shout: {
    lo: 2, hi: 4, fits: (e, p) => p.n <= 3 && p.chars <= 18,
    layout: (e, sc) => e.layoutRows(sc, { maxRows: sc.p.chars > 12 ? 3 : 2, zw: sc.zone.zw * 0.93, zh: sc.zone.zh * 0.74, stretch: 1.42 }),
    draw(e, g, sc, l, now) {
      const L = e.letters(sc, l), f = e.fx(sc, now), stagger = Math.min(0.11, 0.9 / L.length);
      const settledAt = t => clamp(((t - sc.at) / e.beatMs - L.length * stagger - 0.3) / 0.4);
      const settled = settledAt(now);
      if (sc.level >= 2 && settled > 0 && mod(f.ib, 2) === 0 && f.ph < 0.75) {
        // the ripple may grow only as far as the wall: it used to spill off both sides on long words
        const widest = Math.max(...l.rows.map(r => r.w)), room = Math.max(0.03, (e.W * 0.97) / widest - 1);
        const q = f.ph / 0.75, grow = 1 + Math.min(0.16 * f.amp, room) * outExpo(q), a = 0.7 * (1 - q) * settled * smooth(q / 0.08);
        for (const c of L) e.word(g, sc, c, 'line', { x: c.x * grow, y: c.y * grow, s: grow, a }, null, f);
      }
      const tf = (c, t) => {
        const f = e.fx(sc, t), ms = (f.tb - c.k * stagger) * e.beatMs;
        if (ms < 0) return null;
        const st = settledAt(t), four = mod(f.ib, 4) === 3, b = outBack(clamp(ms / 260), 2.0);
        const hop = (four ? arc(clamp((f.ph - c.k / L.length * 0.55) / 0.45)) : mod(c.k + f.ib, 2) === 0 ? arc(clamp(f.ph * 1.5)) : 0) * st;
        const punch = 1 + 0.045 * f.amp * (mod(f.ib, 2) === 0 ? 1 : 0.5) * f.hb * st;
        return { x: c.x * punch, y: (c.y + c.fs * 0.55 * (1 - b) - hop * c.fs * 0.075 * f.amp) * punch, s: (0.35 + 0.65 * b) * punch,
          rot: four ? 0 : (c.k % 2 ? 1 : -1) * 0.045 * f.amp * hop, sx: 1 - hop * 0.04 * f.amp, sy: 1 + hop * 0.08 * f.amp, a: clamp(ms / 50) };
      };
      for (const c of L) e.word(g, sc, c, c.want, tf(c, now), tf(c, now - BLUR), f);
    },
  },

  /* RISE: for worship. The words float up slowly and breathe. */
  rise: {
    lo: 0, hi: 1, fits: () => true,
    layout: (e, sc) => e.layoutRows(sc, { maxRows: 4, zw: sc.zone.zw * 0.9, zh: sc.zone.zh * 0.82, stretch: 1.1 }),
    draw(e, g, sc, l, now) {
      const f0 = e.fx(sc, now);
      const tf = (w, t) => {
        const f = e.fx(sc, t), tb = f.tb - w.i * 0.14;
        if (tb < 0) return null;
        const u = spring(tb / 1.6, 0), s = 1 + 0.01 * Math.sin(2 * Math.PI * f.beat / 4);
        return { x: w.x * s, y: (w.y + w.fs * 0.6 * (1 - u) + Math.sin(2 * Math.PI * f.beat / 8) * w.fs * 0.018) * s, s, a: smooth(tb / 0.8) };
      };
      for (const w of l.words) e.word(g, sc, w, w.want, tf(w, now), tf(w, now - BLUR), f0);
    },
  },
};

/* ---------- designed layouts for medium and long slides ----------
   The words arrive with style and then hold still, so people can read and sing.
   Only the decoration moves with the beat. */
const LAYOUTS = {
  /* COLUMNS: the slide's lines in two columns either side of a gold divider. */
  columns: {
    layout(e, sc) {
      const p = sc.p, z = sc.zone;
      if (!e.wide || p.ranges.length < 2) return null;
      e.metrics(sc);
      const R = p.ranges, count = k => R.slice(0, k).reduce((a, [i, j]) => a + j - i, 0);
      let k = 1;
      for (let s = 2; s < R.length; s++) if (Math.abs(p.n - 2 * count(s)) < Math.abs(p.n - 2 * count(k))) k = s;
      const lh = 1.24, fit = e.fitLines(sc, [R.slice(0, k), R.slice(k)], z.zw * 0.43, z.zh * 0.84, lh,
        e.H * (p.tier === 'long' ? 0.15 : 0.17), e.H * 0.12, e.H * 0.06);
      if (!fit) return null;
      const gap = z.zw * 0.07, words = [];
      fit.rows.forEach((rows, col) => words.push(...e.placeRows(sc, rows, fit.fs, lh, col ? 'left' : 'right', col ? gap / 2 : -gap / 2).map(w => ({ ...w, col }))));
      const tall = Math.max(...fit.rows.map(r => r.length)) * fit.fs * lh;
      return { fs: fit.fs, words, half: tall / 2 + fit.fs * 0.2, h: tall, count: p.n };
    },
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), ms = now - sc.at, col = e.ornColor(sc), lw = Math.max(2, l.fs * 0.03);
      const v = outCubic((ms - 60) / 520), hy = l.half * v;
      ORN.line(g, 0, 0, 0, -hy, col, lw, v > 0 ? 1 : 0, f.hd);
      ORN.line(g, 0, 0, 0, hy, col, lw, v > 0 ? 1 : 0, f.hd);
      ORN.diamond(g, 0, 0, l.fs * 0.16 * spring((ms - 160) / 420, 0.6) * (1 + 0.3 * f.amp * f.hd), col);
      const cu = outCubic((ms - 520) / 520);
      for (const s of [-1, 1]) for (const d of [-1, 1]) ORN.curl(g, 0, s * l.half, l.fs * 0.2, d, -s, col, lw, cu);
      for (const w of l.words) {
        const tf = t => {
          const m = t - sc.at - w.row * 70 - w.col * 50;
          if (m < 0) return null;
          return { x: w.x + (w.col ? 1 : -1) * l.fs * 1.4 * (1 - spring(m / 560, 0.25)), y: w.y, s: 1, a: smooth(m / 220) };
        };
        e.word(g, sc, w, w.want, tf(now), tf(now - BLUR), f);
      }
    },
  },

  /* RIBBONS: each line rides on its own coloured band, like strips of fabric, sweeping in from alternate sides. */
  ribbons: {
    layout(e, sc) {
      const p = sc.p, z = sc.zone;
      if (p.ranges.length > 4) return null;
      e.metrics(sc);
      const lh = 1.66, fit = e.fitLines(sc, [p.ranges], z.zw * 0.8, z.zh * 0.97, lh, e.H * (p.tier === 'long' ? 0.13 : 0.15), e.H * 0.105, e.H * 0.06);
      if (!fit || fit.rows[0].length > 5) return null;
      const rows = fit.rows[0], fs = fit.fs, R = rows.length, bands = [], words = [];
      rows.forEach(([i, j], r) => {
        const y = (r - (R - 1) / 2) * fs * lh, tw = e.wid(sc, i, j) * fs, cx = R > 1 ? (r % 2 ? 1 : -1) * z.zw * 0.022 : 0;
        bands.push({ y, cx, x0: cx - tw / 2 - fs * 0.75, x1: cx + tw / 2 + fs * 0.75, h: fs * 1.36, from: r % 2 ? 1 : -1, r });
        words.push(...e.placeRows(sc, [[i, j]], fs, 1, 'center', 0).map(w => ({ ...w, x: w.x + cx, y, row: r })));
      });
      return { fs, bands, words, h: R * fs * lh, count: p.n };
    },
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), ms = now - sc.at, cols = BANDS[sc.st] || e.pal.band, orn = e.ornColor(sc), z = sc.zone;
      const s16 = mod(f.beat, 16), sweep = s16 < 1.3 && f.tb > 4 ? smooth(s16 / 1.3) : -1;
      for (const b of l.bands) {
        const d = ms - b.r * 120, u = outCubic(d / 430);
        if (u <= 0) continue;
        const xa = b.from < 0 ? b.x0 : b.x1 - (b.x1 - b.x0) * u, xb = b.from < 0 ? b.x0 + (b.x1 - b.x0) * u : b.x1;
        const sl = b.h * 0.3, top = b.y - b.h / 2, bot = b.y + b.h / 2, path = new Path2D();
        path.moveTo(xa + sl, top); path.lineTo(xb + sl, top); path.lineTo(xb - sl, bot); path.lineTo(xa - sl, bot); path.closePath();
        g.save();
        g.globalAlpha *= 0.93; g.fillStyle = cols[b.r % cols.length]; g.fill(path);
        g.globalAlpha = 0.09; g.fillStyle = e.stripes(g); g.fill(path);
        if (f.hd > 0.01) { g.globalAlpha = 0.08 * f.hd * f.amp; g.fillStyle = '#FFFFFF'; g.fill(path); }
        g.restore();
        if (sc.st === 'ankara') {
          g.save(); g.fillStyle = e.tilePattern(g, false, l.fs * 0.6);
          for (const yy of [top, bot - l.fs * 0.14]) { const p2 = new Path2D(); p2.rect(xa - sl, yy, xb - xa + 2 * sl, l.fs * 0.14); g.save(); g.clip(path); g.fill(p2); g.restore(); }
          g.restore();
        } else {
          ORN.line(g, xa + sl, top, xb + sl, top, orn, Math.max(2, l.fs * 0.028), 1, 0);
          ORN.line(g, xa - sl, bot, xb - sl, bot, orn, Math.max(2, l.fs * 0.028), 1, 0);
        }
        if (u < 1) { g.save(); g.clip(path); }
        for (const w of l.words) {
          if (w.row !== b.r) continue;
          const tf = t => {
            const m = t - sc.at - b.r * 120 - 90;
            if (m < 0) return null;
            return { x: w.x + b.from * l.fs * 0.5 * (1 - spring(m / 520, 0.2)), y: w.y, s: 1, a: smooth(m / 200) };
          };
          e.word(g, sc, w, w.want, tf(now), tf(now - BLUR), f);
        }
        if (u < 1) g.restore();
        const ds = spring((d - 430) / 380, 0.6) * (1 + 0.35 * f.amp * f.hd);
        ORN.diamond(g, b.x0 - sl - l.fs * 0.35, b.y, l.fs * 0.14 * ds, orn);
        ORN.diamond(g, b.x1 + sl + l.fs * 0.35, b.y, l.fs * 0.14 * ds, orn);
        if (sweep >= 0 && u >= 1) {
          const sx = lerp(-z.zw * 0.62, z.zw * 0.62, sweep), hw = l.fs * 0.5;
          g.save(); g.clip(path); g.globalAlpha *= 0.16 * arc(sweep); g.fillStyle = '#FFFFFF';
          g.beginPath(); g.moveTo(sx - hw + sl, top); g.lineTo(sx + hw + sl, top); g.lineTo(sx + hw - sl, bot); g.lineTo(sx - hw - sl, bot); g.closePath(); g.fill();
          g.restore();
        }
      }
    },
  },

  /* HERO: one strong word becomes huge, like a poster; the rest sits around it in reading order. */
  hero: {
    layout(e, sc) {
      const p = sc.p, z = sc.zone, h = e.heroIndex(p);
      if (h < 0) return null;
      e.metrics(sc);
      const ht = p.words[h], hfam = e.famFor(sc.st, 'big'), hm = e.measure(ht, hfam), lh = 1.22;
      const part = (a, b) => p.ranges.map(([i, j]) => [Math.max(i, a), Math.min(j, b)]).filter(([i, j]) => j > i);
      const small = part(0, h).concat(part(h + 1, p.n)), tall = hm.asc + hm.desc;
      for (let hs = Math.min(z.zh * 0.46 / tall, z.zw * 0.8 / hm.w, e.H * 0.42); hs > e.H * 0.13; hs *= 0.93) {
        let rows = [], fs = 0;
        if (small.length) {
          const fit = e.fitLines(sc, [small], z.zw * 0.92, z.zh * 0.97 - hs * tall * 1.05, lh, Math.min(e.H * 0.12, hs * 0.42), Math.min(e.H * 0.1, hs * 0.4), e.H * 0.06);
          if (!fit) continue;
          rows = fit.rows[0]; fs = fit.fs;
          if (hs < fs * 2) return null;
        }
        const above = rows.filter(([i]) => i < h), below = rows.filter(([i]) => i > h), gap = fs * 0.35;
        const total = hs * tall + rows.length * fs * lh + (above.length ? gap : 0) + (below.length ? gap : 0);
        if (total > z.zh * 0.97) continue;
        let y = -total / 2;
        const words = [];
        const put = (rs, base) => words.push(...e.placeRows(sc, rs, fs, lh, 'center', 0).map(w => ({ ...w, y: w.y + base, row: w.row + (base > 0 ? 50 : 0) })));
        if (above.length) { put(above, y + above.length * fs * lh / 2); y += above.length * fs * lh + gap; }
        const hy = y + hm.asc * hs - CAP * hs / 2;
        y += hs * tall + (below.length ? gap : 0);
        if (below.length) put(below, y + below.length * fs * lh / 2);
        return { hero: { i: h, t: ht, x: 0, y: hy, w: hm.w * hs, fs: hs, fam: hfam, want: 'accent', sy: 1 }, words, fs: fs || hs * 0.4, h: total, count: p.n };
      }
      return null;
    },
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), ms = now - sc.at, Hr = l.hero, col = e.ornColor(sc), lw = Math.max(2, Hr.fs * 0.022);
      const tf = t => {
        const m = t - sc.at;
        if (m < 0) return null;
        const f2 = e.fx(sc, t), s = (1 + 0.35 * (1 - spring(m / 620, 0.35))) * (1 + 0.022 * f2.amp * f2.hd * clamp((m - 600) / 300));
        return { x: 0, y: Hr.y, s, a: smooth(m / 170) };
      };
      const u = outCubic((ms - 260) / 520), x0 = Hr.w / 2 + Hr.fs * 0.2, len = Math.max(0, Math.min(e.W * 0.44 - x0, Hr.fs * 1.4));
      if (len > Hr.fs * 0.3) for (const s of [-1, 1]) ORN.rule(g, s * x0, s * (x0 + len), Hr.y, col, lw, u, f.hd);
      e.word(g, sc, Hr, 'accent', tf(now), tf(now - BLUR), f);
      for (const w of l.words) {
        const tw = t => {
          const m = t - sc.at - 150 - (w.row % 50) * 60 - (w.row >= 50 ? 120 : 0);
          if (m < 0) return null;
          return { x: w.x, y: w.y + l.fs * 0.3 * (1 - spring(m / 500, 0.1)), s: 1, a: smooth(m / 220) };
        };
        e.word(g, sc, w, w.want, tw(now), tw(now - BLUR), f);
      }
    },
  },

  /* PLAIN: a tidy centred slide between two gold rules; used when nothing else fits. */
  plain: {
    layout(e, sc) {
      e.metrics(sc);
      const z = sc.zone, lh = 1.22, fit = e.fitLines(sc, [sc.p.ranges], z.zw * 0.92, z.zh * 0.84, lh, e.H * 0.15, e.H * 0.115, 1);
      const rows = fit.rows[0];
      return { fs: fit.fs, words: e.placeRows(sc, rows, fit.fs, lh, 'center', 0), half: rows.length * fit.fs * lh / 2, h: rows.length * fit.fs * lh, count: sc.p.n };
    },
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), ms = now - sc.at, col = e.ornColor(sc), lw = Math.max(2, l.fs * 0.03), u = outCubic((ms - 150) / 600);
      for (const s of [-1, 1]) {
        const y = s * (l.half + l.fs * 0.35);
        ORN.rule(g, 0, -l.fs * 3, y, col, lw, u, f.hd); ORN.rule(g, 0, l.fs * 3, y, col, lw, u, f.hd);
        ORN.diamond(g, 0, y, l.fs * 0.13 * spring((ms - 100) / 400, 0.6) * (1 + 0.3 * f.amp * f.hd), col);
      }
      for (const w of l.words) {
        const tf = t => { const m = t - sc.at - w.row * 80; if (m < 0) return null; return { x: w.x, y: w.y + l.fs * 0.25 * (1 - spring(m / 480, 0.1)), s: 1, a: smooth(m / 220) }; };
        e.word(g, sc, w, w.want, tf(now), tf(now - BLUR), f);
      }
    },
  },
};

/* ---------- version 3: new Praise patterns (big capitals that fill the wall, on the real beat) ---------- */
Object.assign(MOVES, {
  /* SLAM: each word punches onto the wall on its beat, overshoots and settles; then the line jolts with the kick. */
  slam: {
    lo: 2, hi: 4, fits: () => true,
    layout: (e, sc) => e.layoutRows(sc, { maxRows: 3, zw: sc.zone.zw * 0.96, zh: sc.zone.zh * 0.92, stretch: 1.3 }),
    draw(e, g, sc, l, now) {
      const n = l.count, per = n > 8 ? 0.5 : 1, f0 = e.fx(sc, now);
      const tf = (w, t) => {
        const f = e.fx(sc, t), ms = (f.tb - w.i * per) * e.beatMs;
        if (ms < 0) return null;
        const k = clamp(ms / 210), settled = clamp((f.tb - n * per) / 0.5);
        const pulse = 1 + 0.045 * f.amp * f.hb * settled * (mod(f.ib, 4) === 0 ? 1.3 : 0.8);
        return { x: w.x * pulse, y: w.y * pulse + w.fs * 0.03 * f.amp * f.hb * settled, s: lerp(1.9, 1, outBack(k, 2.2)) * pulse,
          rot: (w.i % 2 ? -1 : 1) * 0.08 * (1 - outCubic(k)), a: clamp(ms / 40) };
      };
      for (const w of l.words) {   // a faint copy of each word bursts outward as it lands
        const ms = (f0.tb - w.i * per) * e.beatMs;
        if (ms > 0 && ms < 320) { const q = ms / 320; e.word(g, sc, w, w.want, { x: w.x, y: w.y, s: 1 + 0.35 * outCubic(q), a: 0.3 * (1 - q) }, null, f0); }
      }
      for (const w of l.words) e.word(g, sc, w, w.want, tf(w, now), tf(w, now - BLUR), f0);
    },
  },

  /* JUMP: the line jumps like the crowd and lands on every other beat, letter after letter, with a squash on landing. */
  jump: {
    lo: 2, hi: 4, fits: (e, p) => p.chars <= 40,
    layout: (e, sc) => e.layoutRows(sc, { maxRows: 2, zw: sc.zone.zw * 0.94, zh: sc.zone.zh * 0.72, stretch: 1.2 }),
    draw(e, g, sc, l, now) {
      const L = e.letters(sc, l), f0 = e.fx(sc, now);
      const tf = (c, t) => {
        const f = e.fx(sc, t), ms = t - sc.at - c.k * 18;
        if (ms < 0) return null;
        const enter = outBack(clamp(ms / 380), 1.3), live = clamp((ms - 400) / 400);
        const cyc = frac((f.beat - c.k * 0.03) / 2);
        let dy = 0, sx = 1, sy = 1;
        if (cyc < 0.16) { const q = (1 - cyc / 0.16) * live; sy = 1 - 0.16 * q; sx = 1 + 0.08 * q; }
        else dy = -c.fs * 0.15 * f.amp * Math.sin(Math.PI * (cyc - 0.16) / 0.84) * live;
        return { x: c.x, y: c.y + dy + (1 - enter) * c.fs * 0.8 + c.fs * CAP * 0.5 * (1 - sy), s: 1, sx, sy, a: smooth(ms / 150) };
      };
      for (const c of L) e.word(g, sc, c, c.want, tf(c, now), tf(c, now - BLUR), f0);
    },
  },

  /* GIANT WORD: one key word (a name of God first) fills the whole height of the wall behind the line and changes every bar. */
  giant: {
    lo: 1, hi: 4, fits: (e, p) => p.n >= 2,
    layout(e, sc) {
      const l = e.layoutRows(sc, { maxRows: 3, zw: sc.zone.zw * 0.74, zh: sc.zone.zh * 0.48, stretch: 1.1 });
      if (!l.keys) {
        const names = [], rest = [];
        sc.p.words.forEach(w => { const b = bare(w); if (e.names.has(b)) names.push(w); else if (b.length >= 3 && !LEAN.has(b) && !SMALL.test(b)) rest.push(w); });
        l.keys = [...new Set([...names, ...rest])];
        if (!l.keys.length) l.keys = [sc.p.words[0]];
      }
      return l;
    },
    jobs(e, sc, l) { return l.keys.map(t => ({ t, fs: this.size(e, sc, t), want: 'accent' })); },
    size(e, sc, t) { const m = e.measure(t, sc.fam); return Math.floor(Math.min(sc.zone.h * 1.02 / (m.asc + m.desc), e.W * 0.95 / m.w)); },
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), z = sc.zone, bar = Math.floor(f.tb / 4), bp = f.tb - bar * 4;
      const key = k => l.keys[((k % l.keys.length) + l.keys.length) % l.keys.length];
      const tr = bar <= 0 ? 1 : outExpo(bp / 0.3), punch = 1 + 0.035 * f.amp * f.hb, drift = Math.sin((now - sc.at) / 1000 * 0.18) * e.W * 0.012;
      const giant = (t, dy, a) => {
        if (a <= 0.004) return;
        const fs = this.size(e, sc, t);
        // soft enough to sit behind the line: the words in front must always read first
        e.word(g, sc, { t, x: drift, y: dy, fs, sy: 1, w: e.measure(t, sc.fam).w * fs }, 'accent', { x: drift, y: dy, s: punch, a: a * 0.42 }, null, f);
      };
      g.save(); g.beginPath(); g.rect(-e.W / 2, -z.h / 2, e.W, z.h); g.clip();
      if (tr < 1) giant(key(bar - 1), -tr * z.h, 1 - tr);
      giant(key(bar), (1 - tr) * z.h, clamp(tr * 1.5));
      g.restore();
      const enter = outCubic(clamp((now - sc.at) / 300));
      for (const w of l.words) e.word(g, sc, w, w.want, { x: w.x, y: w.y + (1 - enter) * w.fs * 0.4, s: 1, a: enter }, null, f);
    },
  },

  /* STADIUM RUN: the line runs across the whole wall in three rows, stepping on every beat, the rows in opposite directions. */
  stadium: {
    lo: 2, hi: 4, fits: (e, p) => p.chars <= 40,
    layout(e, sc) {
      const t = sc.p.words.join(' ') + '   •   ', m = e.measure(t, sc.fam), fs = Math.floor(sc.zone.h * 0.3 / (m.asc + m.desc));
      return { t, w: m.w, fs, fs2: Math.floor(fs * 0.62), words: [], count: sc.p.n, h: sc.zone.h };
    },
    jobs(e, sc, l) { return [{ t: l.t, fs: l.fs, want: 'main' }, { t: l.t, fs: l.fs2, want: 'accent' }]; },
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), z = sc.zone, step = Math.floor(f.beat) + outCubic(clamp(frac(f.beat) * 2.6)), fade = smooth((now - sc.at) / 250);
      g.save(); g.beginPath(); g.rect(-e.W / 2, -z.h / 2, e.W, z.h); g.clip();
      for (const [yk, fs, dir, speed, a, want] of [[-0.33, l.fs2, -1, 0.045, 0.34, 'accent'], [0.02, l.fs, 1, 0.07, 1, 'main'], [0.36, l.fs2, -1, 0.045, 0.34, 'accent']]) {
        const uw = l.w * fs, off = ((step * e.W * speed * dir) % uw + uw) % uw, y = yk * z.h, s = want === 'main' ? 1 + 0.04 * f.amp * f.hb : 1;
        for (let x = off - uw - e.W / 2; x < e.W / 2 + uw; x += uw) {
          const it = { t: l.t, x: x + uw / 2, y, fs, sy: 1, w: uw };
          e.word(g, sc, it, want, { x: it.x, y, s, skew: -0.14, a: a * fade }, null, f);
        }
      }
      g.restore();
    },
  },

  /* THE DROP: the line charges up small for a bar, goes silent for a moment, then explodes in on the next downbeat. */
  drop: {
    lo: 3, hi: 4, fits: (e, p) => p.n <= 9,
    layout: (e, sc) => e.layoutRows(sc, { maxRows: 3, zw: sc.zone.zw * 0.95, zh: sc.zone.zh * 0.9, stretch: 1.3 }),
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), tDrop = e.timeOfBeat(Math.ceil(e.beatAt(sc.at) / 4) * 4 + 4);
      if (now < tDrop) {
        const c = clamp((now - sc.at) / (tDrop - sc.at)), hush = clamp((tDrop - now - 0.25 * e.beatMs) / (0.25 * e.beatMs)), r = rng((now / 40) | 0);
        const s = lerp(0.36, 0.56, c * c) * (1 + 0.06 * f.hb * c), jit = c * c * l.fs * 0.03;
        for (const w of l.words) e.word(g, sc, w, c > 0.75 ? 'accent' : w.want, { x: w.x * s + (r() - 0.5) * jit, y: w.y * s + (r() - 0.5) * jit, s, a: (0.5 + 0.5 * c) * hush }, null, f);
        return;
      }
      const d = (now - tDrop) / e.beatMs, s = d < 0.4 ? lerp(2.5, 1, outExpo(d / 0.4)) : 1 + 0.05 * f.amp * f.hb;
      const echoes = d < 1.3 ? [1, 2, 3, 4].map(k => [1 + k * 0.2 * outCubic(d / 1.3), (1 - d / 1.3) * 0.4 / k]) : f.d < 0.9 ? [[1 + 0.25 * outCubic(f.d / 0.9), (1 - f.d / 0.9) * 0.3]] : [];
      for (const [es, ea] of echoes) for (const w of l.words) e.word(g, sc, w, 'accent', { x: w.x * es, y: w.y * es, s: es, a: ea }, null, f);
      for (const w of l.words) e.word(g, sc, w, w.want, { x: w.x * s, y: w.y * s, s, a: clamp(d * 8) }, null, f);
    },
  },
});

/* BUILD-UP: for longer slides. Each line lands on the beat, one per bar, then the block pulses and a light sweeps through it. */
LAYOUTS.build = {
  layout(e, sc) {
    const p = sc.p, z = sc.zone;
    e.metrics(sc);
    const lh = 1.12, fit = e.fitLines(sc, [p.ranges], z.zw * 0.92, z.zh * 0.95, lh, e.H * 0.24, e.H * 0.14, e.H * 0.06);
    if (!fit) return null;
    const rows = fit.rows[0];
    return { fs: fit.fs, words: e.placeRows(sc, rows, fit.fs, lh, 'center', 0), rowsN: rows.length, h: rows.length * fit.fs * lh, count: p.n };
  },
  draw(e, g, sc, l, now) {
    const f = e.fx(sc, now), b0 = Math.ceil(e.beatAt(sc.at)), R = l.rowsN, every = R > 4 ? 2 : 4;
    const landT = r => e.timeOfBeat(b0 + r * every) - e.beatMs * 0.15;
    const allIn = now > landT(R - 1) + e.beatMs * 0.8, pulse = allIn ? 1 + 0.03 * f.amp * f.hb : 1;
    const sweep = allIn && mod(f.beat, 4) < 1.6 ? lerp(-e.W * 0.55, e.W * 0.55, smooth(mod(f.beat, 4) / 1.6)) : null;
    for (const w of l.words) {
      const m = now - landT(w.row);
      if (m < 0) continue;
      const p = spring(m / (e.beatMs * 0.66), 0.55);
      let bump = 0;
      for (let r = w.row + 1; r < R; r++) { const q = (now - landT(r)) / (e.beatMs * 0.5); if (q > 0 && q < 1) bump += arc(q) * l.fs * 0.05; }
      const a = { x: w.x * pulse, y: (w.y - (1 - p) * l.fs * 1.1 + bump) * pulse, s: pulse, a: clamp(m / 60) };
      e.word(g, sc, w, w.want, a, null, f);
      if (sweep !== null) {
        const near = clamp(1 - Math.abs(sweep - w.x) / (l.fs * 3));
        if (near > 0.02) e.put(g, e.spr(sc.st, w.fam || sc.fam, 'sheen', w.t, w.fs, 1), a, 0.4 * near);
      }
    }
  },
};

/* ---------- version 3: Worship looks ----------
   Worship has no steady beat, so these move slowly in time and swell with how full the music is (e.energyAt).
   Big capitals always. Each word is drawn once into small fixed pictures (a soft shade, a soft light at a quarter
   size, and its face); every frame only places them, so the soft light costs almost nothing on the processor. */
const WGOLD = '#F3D27A', WIVORY = '#F7F2E8', WWARM = '#FFE0A0';
const WFONT = {
  majesty: fs => `600 ${fs}px ${NSERIF},"Sitka Banner",Cambria,serif`,
  cond: w => fs => `${w} condensed ${fs}px ${NSANS},Bahnschrift,"Segoe UI",sans-serif`,
};
const W_SEG = new Intl.Segmenter('en', { granularity: 'grapheme' });
const wGraphemes = s => Array.from(W_SEG.segment(s), x => x.segment);
function wMeasure(e, text, font, trackPx = 0) { const p = e.probe; p.font = font; p.letterSpacing = `${trackPx}px`; return p.measureText(text); }
function wFit(e, lines, fontFn, maxW, maxH, lead, maxFs, track = 0) {
  const widest = Math.max(...lines.map(l => wMeasure(e, l, fontFn(100), 100 * track).width)) / 100;
  return Math.max(24, Math.floor(Math.min(maxFs, maxW / widest, maxH / (lines.length * lead))));
}
function wSprite(e, text, font, trackPx, fs, kind, color) {
  if (!e.wspr) e.wspr = new Map();
  const key = `${kind}|${color}|${font}|${trackPx}|${text}`;
  let s = e.wspr.get(key);
  if (s) return s;
  const q = kind === 'face' ? 1 : 0.25, m = wMeasure(e, text, font, trackPx);
  const asc = Math.max(m.actualBoundingBoxAscent, fs * 0.8), desc = Math.max(m.actualBoundingBoxDescent, fs * 0.3);
  const pad = kind === 'glow' ? fs * 0.45 : kind === 'shade' ? fs * 0.3 : 6;
  const c = new OffscreenCanvas(Math.ceil((m.width + pad * 2) * q) + 2, Math.ceil((asc + desc + pad * 2) * q) + 2), g = c.getContext('2d');
  g.scale(q, q); g.font = font; g.letterSpacing = `${trackPx}px`; g.textBaseline = 'alphabetic';
  if (kind === 'face') { g.fillStyle = color; g.fillText(text, pad, pad + asc); }
  else {
    const OFF = 30000;   // only the shadow lands here: the letters are drawn far to the left
    g.shadowColor = color; g.shadowBlur = fs * q * (kind === 'glow' ? 0.28 : 0.12);
    g.shadowOffsetX = OFF * q; g.shadowOffsetY = kind === 'shade' ? fs * q * 0.035 : 0;
    g.fillStyle = '#000'; g.fillText(text, pad - OFF, pad + asc);
  }
  s = { c: c.transferToImageBitmap(), ox: pad, oy: pad + asc, q };
  if (e.wspr.size > 500) e.wspr.clear();
  e.wspr.set(key, s);
  return s;
}
function wPut(g, s, x, y, a) {
  if (a <= 0.004) return;
  const old = g.globalAlpha;
  g.globalAlpha = old * Math.min(1, a);
  if (s.q === 1) g.drawImage(s.c, x - s.ox, y - s.oy);
  else g.drawImage(s.c, x - s.ox, y - s.oy, s.c.width / s.q, s.c.height / s.q);
  g.globalAlpha = old;
}
/* One run of text with its baseline starting at (x, y): shade, soft light (0..1), face, and a second face faded in on top. */
function wRun(e, g, text, font, trackPx, fs, x, y, fill, glow, light, alpha, fill2 = null, mixT = 0) {
  if (alpha <= 0.004) return;
  wPut(g, wSprite(e, text, font, trackPx, fs, 'shade', 'rgba(0,0,12,0.7)'), x, y, alpha);
  if (glow && light > 0.01) wPut(g, wSprite(e, text, font, trackPx, fs, 'glow', glow), x, y, alpha * light);
  wPut(g, wSprite(e, text, font, trackPx, fs, 'face', fill), x, y, alpha);
  if (fill2 && mixT > 0.01) wPut(g, wSprite(e, text, font, trackPx, fs, 'face', fill2), x, y, alpha * mixT);
}
function wLayout(e, lines, font, fs, track, lead, R, align = 'center', margin = 0) {
  const tp = fs * track, sp = wMeasure(e, ' ', font, tp).width, out = [];
  lines.forEach((ln, li) => {
    const ws = ln.split(/\s+/).filter(Boolean), wd = ws.map(w => wMeasure(e, w, font, tp).width);
    const total = wd.reduce((a, b) => a + b, 0) + sp * (ws.length - 1);
    let x = align === 'left' ? R.x + margin : align === 'right' ? R.x + R.w - margin - total : R.x + (R.w - total) / 2;
    const base = R.y + R.h / 2 + (li - (lines.length - 1) / 2) * fs * lead + fs * CAP / 2;
    ws.forEach((w, i) => { out.push({ w, x, base, wd: wd[i], li, k: out.length, name: e.want(w) === 'accent' }); x += wd[i] + sp; });
  });
  return out;
}
function wLetters(e, lines, font, fs, trackPx, lead, R) {
  const sp = wMeasure(e, ' ', font).width, out = [];
  lines.forEach((ln, li) => {
    const items = [];
    ln.split(/\s+/).filter(Boolean).forEach((w, wi) => wGraphemes(w).forEach(g => items.push({ g, gw: wMeasure(e, g, font).width, name: e.want(w) === 'accent', wi })));
    const gap = i => i ? (items[i].wi !== items[i - 1].wi ? sp + trackPx : trackPx) : 0;
    const total = items.reduce((s, it, i) => s + it.gw + gap(i), 0);
    let x = R.x + (R.w - total) / 2;
    const base = R.y + R.h / 2 + (li - (lines.length - 1) / 2) * fs * lead + fs * CAP / 2;
    items.forEach((it, i) => { x += gap(i); it.x = x; it.base = base; x += it.gw; out.push(it); });
  });
  return out;
}
function wAbout(g, cx, cy, s, fn) { g.save(); g.translate(cx, cy); g.scale(s, s); g.translate(-cx, -cy); fn(); g.restore(); }
/* The moment: seconds into the slide (sT), the arrival clock (eT, three times faster: the words are readable within about
   half a second, while the slow life of the look, its drift, zoom and glow, keeps real time), how full the music is
   (0..1), and a slow breath (0..1). */
const W_ARRIVE = 3;
function wMoment(e, sc, now) {
  const heard = e.energyAt(now), sT = Math.max(0, (now - sc.at) / 1000);
  return { lines: sc.lines, sT, eT: sT * W_ARRIVE, t: now / 1000, br: 0.5 - 0.5 * Math.cos(now / 1000 * 2 * Math.PI / 4.8),
    e: heard ?? (sc.name === 'cry' ? 0.85 : 0.45) };
}
const wFade = S => smooth(S.eT / 1.4);
const wArea = (e, sc) => ({ x: -e.W / 2, y: -sc.zone.h / 2, w: e.W, h: sc.zone.h });

const WORSHIP = {
  /* MAJESTY: big serif capitals fill the wall, like words carved in stone; the wall slowly comes closer, with a warm breathing light. */
  majesty: {
    draw(e, g, sc, now) {
      const S = wMoment(e, sc, now), R = wArea(e, sc), tr = 0.06, lead = 1.06;
      const fs = wFit(e, S.lines, WFONT.majesty, R.w * 0.92, R.h * 0.9, lead, e.H * 0.44, tr), font = WFONT.majesty(fs), tp = +(fs * tr).toFixed(1);
      const words = wLayout(e, S.lines, font, fs, tr, lead, R);
      const zoom = 1 + 0.055 * smooth(S.sT / 15) + 0.01 * S.br, light = 0.25 + 0.3 * S.br + 0.45 * S.e, a = wFade(S);
      wAbout(g, 0, 0, zoom, () => { for (const o of words) wRun(e, g, o.w, font, tp, fs, o.x, o.base + (1 - smooth(S.eT / 1.6)) * 18, o.name ? WGOLD : WIVORY, 'rgb(255,222,160)', light, a); });
    },
  },
  /* HORIZON: the first half stands huge at the top left, the answer huge at the bottom right; they drift apart while light passes. */
  horizon: {
    draw(e, g, sc, now) {
      const S = wMoment(e, sc, now), R = wArea(e, sc), all = S.lines.join(' ').split(/\s+/);
      let A, B;
      const comma = S.lines[0].search(/[,;:!?](\s|$)/);
      if (S.lines.length >= 2) { A = S.lines[0]; B = S.lines.slice(1).join(' '); }
      else if (comma > 0 && comma < S.lines[0].length - 1) { A = S.lines[0].slice(0, comma + 1); B = S.lines[0].slice(comma + 1).trim(); }
      else { const h = Math.ceil(all.length / 2); A = all.slice(0, h).join(' '); B = all.slice(h).join(' '); }
      if (!B) return WORSHIP.majesty.draw(e, g, sc, now);
      const tr = 0.035, f = WFONT.cond(300);
      const fsA = wFit(e, [A], f, R.w * 0.8, R.h * 0.5, 1, e.H * 0.73, tr), fsB = wFit(e, [B], f, R.w * 0.8, R.h * 0.5, 1, e.H * 0.73, tr);
      const drift = e.W * 0.018 * smooth(S.sT / 15), m = e.W * 0.035, beam = lerp(-0.7, 0.7, frac(S.t / 9)) * e.W, a = wFade(S);
      const enter = 1 - outCubic(S.eT / 2.2);
      const part = (text, fs, align, dx, top, inX) => {
        const font = f(fs), tp = +(fs * tr).toFixed(1), mm = wMeasure(e, text, font, tp);
        const up = Math.max(mm.actualBoundingBoxAscent, fs * 0.72), down = mm.actualBoundingBoxDescent;
        const baseY = top ? R.y + R.h * 0.03 + up : R.y + R.h * 0.97 - down;
        for (const o of wLayout(e, [text], font, fs, tr, 1, { x: R.x, y: 0, w: R.w, h: 0 }, align, m)) {
          const near = smooth(1 - Math.abs(beam - (o.x + o.wd / 2)) / 700);
          wRun(e, g, o.w, font, tp, fs, o.x + dx + inX, baseY, o.name ? WGOLD : WIVORY, 'rgb(255,214,150)', 0.2 + 0.6 * near + 0.3 * S.e, a, o.name ? null : '#FFFFFF', near);
        }
      };
      part(A, fsA, 'left', drift, true, -enter * e.W * 0.04);
      part(B, fsB, 'right', -drift, false, enter * e.W * 0.04);
    },
  },
  /* ONE WORD: one word at a time fills the whole wall and slowly gives way to the next, like meditating on each word. */
  word: {
    draw(e, g, sc, now) {
      const S = wMoment(e, sc, now), R = wArea(e, sc);
      if (!sc.tokens) {   // little words join the next one, so each moment carries meaning
        const raw = S.lines.join(' ').split(/\s+/).filter(Boolean);
        sc.tokens = [];
        for (let i = 0; i < raw.length; i++) {
          if (wGraphemes(raw[i].replace(/[^\p{L}]/gu, '')).length <= 2 && i + 1 < raw.length) { sc.tokens.push(raw[i] + ' ' + raw[i + 1]); i++; }
          else sc.tokens.push(raw[i]);
        }
      }
      const T = sc.tokens, D = 2.6, cycle = T.length * D + 2 * D, tt = S.sT % cycle;
      const idx = Math.min(T.length - 1, Math.floor(tt / D)), u = (tt - idx * D) / D, last = idx === T.length - 1;
      const text = T[idx].replace(/[,;:!?.]+$/g, ''), tr = 0.03, f = WFONT.cond(500);
      // as big as the wall allows, measured with its accents and dots (Ú, Ẹ, Ị), so no mark is ever cut off
      const mm = wMeasure(e, text, f(100), 100 * tr), up = Math.max(mm.actualBoundingBoxAscent, 72) / 100, down = Math.max(mm.actualBoundingBoxDescent, 0) / 100;
      const fs = Math.floor(Math.min(R.w * 0.9 / (mm.width / 100), R.h * 0.92 / (up + down), e.H * 1.3)), font = f(fs), tp = +(fs * tr).toFixed(1);
      const w = wMeasure(e, text, font, tp).width, name = text.split(' ').some(x => e.want(x) === 'accent');
      const first = S.sT < D, inA = first ? smooth(S.sT / 1) : smooth((u - 0.08) * D / 0.6);
      const outA = last ? (tt > cycle - 0.7 ? smooth((cycle - tt) / 0.7) : 1) : smooth((1 - u) * D / 0.45);
      const baseY = R.y + (R.h - (up + down) * fs) / 2 + up * fs;
      wAbout(g, 0, 0, 0.97 + 0.03 * smooth(u), () => wRun(e, g, text, font, tp, fs, -w / 2, baseY, name ? WGOLD : WIVORY,
        name ? 'rgb(243,200,110)' : 'rgb(210,220,255)', 0.35 + 0.4 * S.e + 0.15 * S.br, inA * outA));
    },
  },
  /* RISING: like prayer going up to God; big lines rise slowly from below, one after another, and float. */
  rising: {
    draw(e, g, sc, now) {
      const S = wMoment(e, sc, now), R = wArea(e, sc), tr = 0.03, lead = 1.08, f = WFONT.cond(500);
      const fs = wFit(e, S.lines, f, R.w * 0.9, R.h * 0.84, lead, e.H * 0.5, tr), font = f(fs), tp = +(fs * tr).toFixed(1);
      for (const o of wLayout(e, S.lines, font, fs, tr, lead, R)) {
        const st = S.eT - o.li * 1.3;
        if (st <= 0) continue;
        const dy = (1 - outCubic(st / 2.6)) * R.h * 0.55 + Math.sin(S.t * 0.4 + o.li) * R.h * 0.015;
        wRun(e, g, o.w, font, tp, fs, o.x, o.base + dy, o.name ? WGOLD : WIVORY, 'rgb(225,225,255)', 0.3 + 0.4 * S.e, smooth(st / 1.4));
      }
    },
  },
  /* STACK: the line shines big in the middle while faint copies fill the wall above and below, drifting upward behind it. */
  stack: {
    draw(e, g, sc, now) {
      const S = wMoment(e, sc, now), R = wArea(e, sc), text = S.lines.join('   '), tr = 0.04, f = WFONT.cond(600);
      const fs = wFit(e, [text], f, R.w * 0.92, R.h * 0.4, 1, e.H * 0.4, tr), font = f(fs), tp = +(fs * tr).toFixed(1);
      const w = wMeasure(e, text, font, tp).width, x = -w / 2, pitch = fs * 0.98, a = wFade(S), shift = frac(S.t / 7) * pitch;
      g.save(); g.beginPath(); g.rect(R.x, R.y, R.w, R.h); g.clip();
      for (let k = -3; k <= 3; k++) {
        const y = fs * CAP / 2 + k * pitch - shift, d = Math.abs(y - fs * CAP / 2) / pitch;
        if (d >= 0.6) wPut(g, wSprite(e, text, font, tp, fs, 'face', '#BFD0F0'), x, y, a * 0.2 * clamp(1.6 - d * 0.45));
      }
      g.restore();
      for (const o of wLayout(e, [text], font, fs, tr, 1, R)) wRun(e, g, o.w, font, tp, fs, o.x, o.base, o.name ? WGOLD : WIVORY, 'rgb(210,225,255)', 0.3 + 0.45 * S.e + 0.15 * S.br, a);
    },
  },
  /* HOLY NAME: the name of God fills the whole wall behind in soft gold, breathing slowly; the line stands big in front. */
  holy: {
    draw(e, g, sc, now) {
      const S = wMoment(e, sc, now), R = wArea(e, sc), all = S.lines.join(' ').split(/\s+/).map(w => w.replace(/[,;:!?.]+$/g, ''));
      const key = all.find(w => e.want(w) === 'accent') || all.filter(w => !LEAN.has(bare(w))).sort((p, q) => q.length - p.length)[0] || all[0];
      const f = WFONT.cond(700), gfs = wFit(e, [key], f, e.W * 1.02, R.h * 1.25 / CAP, 1, e.H * 1.6, 0.02), gfont = f(gfs), gtp = +(gfs * 0.02).toFixed(1);
      const gw = wMeasure(e, key, gfont, gtp).width, a = smooth(S.sT / 2);
      g.save(); g.beginPath(); g.rect(R.x, R.y, R.w, R.h); g.clip();
      wAbout(g, 0, 0, 1 + 0.03 * S.br + 0.04 * smooth(S.sT / 15), () =>
        wPut(g, wSprite(e, key, gfont, gtp, gfs, 'face', '#E9C46A'), -gw / 2 + Math.sin(S.t * 0.12) * e.W * 0.012, gfs * CAP / 2, a * (0.2 + 0.1 * S.e)));
      g.restore();
      const tr = 0.04, lead = 1.08, ff = WFONT.cond(600), fs = wFit(e, S.lines, ff, R.w * 0.8, R.h * 0.62, lead, e.H * 0.34, tr), font = ff(fs), tp = +(fs * tr).toFixed(1);
      for (const o of wLayout(e, S.lines, font, fs, tr, lead, R)) wRun(e, g, o.w, font, tp, fs, o.x, o.base, o.name ? WGOLD : '#FFFFFF', 'rgb(255,214,150)', 0.25 + 0.4 * S.e, wFade(S));
    },
  },
  /* CRY-OUT: when the church and band rise up, huge capitals open wide, grow and turn warm gold with the swell. */
  cry: {
    draw(e, g, sc, now) {
      const S = wMoment(e, sc, now), R = wArea(e, sc), lead = 1.06;
      const fs = wFit(e, S.lines, WFONT.majesty, R.w * 0.9, R.h * 0.9, lead, e.H * 0.44, 0.16), font = WFONT.majesty(fs);
      const L = wLetters(e, S.lines, font, fs, fs * (0.03 + 0.13 * S.e), lead, R);
      const s = 0.95 + 0.07 * S.e + 0.015 * S.br, a = wFade(S);
      if (S.e > 0.6) {   // at the strongest moments, a faint wave of the words spreads outward
        const p = frac(S.t / 4), es = 1 + 0.18 * outCubic(p);
        wAbout(g, 0, 0, s * es, () => { for (const it of L) wPut(g, wSprite(e, it.g, font, 0, fs, 'face', '#FFD98A'), it.x, it.base, a * (1 - p) * 0.14 * smooth((S.e - 0.6) / 0.2)); });
      }
      wAbout(g, 0, 0, s, () => { for (const it of L) wRun(e, g, it.g, font, 0, fs, it.x, it.base, it.name ? WGOLD : '#FFFFFF', 'rgb(255,196,110)', 0.35 + 0.65 * S.e, a, it.name ? null : WWARM, S.e); });
    },
  },
};
/* How long a slide takes to leave: worship fades out slowly. */
const exitOf = sc => sc && sc.worship ? W_EXIT : sc && sc.st === 'mix' ? 110 : EXIT;
/* How long the leaving slide is drawn: its worship transition, or the plain exit. */
const prevDur = p => p.morph || p.end || (p.tk && WT[p.tk] ? WT[p.tk].dur : exitOf(p.scene));
/* ---------- worship transitions (3.10) ---------- */
/* How one worship slide gives way to the next. Crisp moves only (no blur, no glow in Worship). Each one:
   dur = how long the change takes (ms); gap = how long the new slide waits before it starts arriving;
   out / in = the clip, move and fade of the leaving and the arriving slide at q (0..1 through the change), set on g
   before the slide is drawn (in wall pixels); line = a thin gold line some of them draw on top.
   The quiet ones play between slides of the same part of the song, the big ones when the song moves to another part
   (Verse to Chorus...). The choice comes from the slide itself, so every strip of the wall picks the same one. */
const WT_QUIET = ['continuity', 'dissolve', 'rise', 'drift', 'zoom'];
const WT_BIG = [];   // 3.12: the gold curtain, wipe, split, iris, page turn, slats and cascade are gone (too loud for worship)
/* move and scale about the centre of the zone */
function wtAbout(g, z, sx, sy, dx = 0, dy = 0) { g.translate(z.cx + dx, z.cy + dy); g.scale(sx, sy); g.translate(-z.cx, -z.cy); }
const WT = {
  /* CONTINUITY (3.12, Auto): the old words melt away where they stand while the new ones arrive in the same place,
     with no gap and no movement of their own, so the church hardly notices the change. A new part of the song is
     marked by the background (Resolume moves to the part's own loop), never by a wipe across the words. */
  continuity: { dur: 480, gap: 0,
    out(e, g, q) { g.globalAlpha *= 1 - smooth(q); } },
  /* DISSOLVE: the old words fade and settle back a touch; the new ones arrive in their own look (as before 3.10) */
  dissolve: { dur: W_EXIT, gap: W_GAP,
    out(e, g, q, z) { g.globalAlpha *= 1 - smooth(q); const s = 1 - 0.07 * q; wtAbout(g, z, s, s, 0, -e.H * 0.025 * outCubic(q)); } },
  /* RISE: the old words lift away upward, the new ones rise in from below */
  rise: { dur: 520, gap: 150,
    out(e, g, q, z) { g.globalAlpha *= 1 - smooth(q * 1.2); wtAbout(g, z, 1, 1, 0, -e.H * 0.12 * outCubic(q)); },
    in(e, g, q, z) { g.globalAlpha *= smooth(q * 1.5); wtAbout(g, z, 1, 1, 0, e.H * 0.08 * (1 - outCubic(q))); } },
  /* DRIFT: the old words move off to the left, the new ones come in gently from the right */
  drift: { dur: 600, gap: 60,
    out(e, g, q, z) { g.globalAlpha *= 1 - smooth(q * 1.3); wtAbout(g, z, 1, 1, -e.W * 0.07 * smooth(q)); },
    in(e, g, q, z) { g.globalAlpha *= smooth(q * 1.4); wtAbout(g, z, 1, 1, e.W * 0.05 * (1 - outCubic(q))); } },
  /* ZOOM THROUGH: the old words grow past you and fade, the new ones settle from a little smaller */
  zoom: { dur: 480, gap: 80,
    out(e, g, q, z) { g.globalAlpha *= 1 - smooth(q * 1.25); const s = 1 + 0.22 * outCubic(q); wtAbout(g, z, s, s); },
    in(e, g, q, z) { const s = 0.9 + 0.1 * outCubic(q); wtAbout(g, z, s, s); } },
};
/* Which change: the one picked on the page, or Auto (quiet within a part, big at a new part, never the same twice in a row). */
function wtPick(c, prevSc, slide, seed) {
  const want = c.wTrans || 'auto', from = prevSc && prevSc.src;
  if (want === 'simple') return 'dissolve';
  if (WT[want]) return want;
  if (from && clean(from.text || '') === clean(slide.text || '')) return 'dissolve';   // the same words shown again
  return 'continuity';
}
/* Letters as windows (cfg.holes): the looks with a picture inside the letters show Resolume's own background through
   them instead, and lay a dark veil over the rest of the wall so the letters carry the light. How dark, per look: */
const VEIL = { window: 0.85, giantname: 0.6, callresp: 0.65, dropmix: 0.7, namewall: 0.65, glowwin: 0.7, holymix: 0.55 };
// Worship, letters only (cfg.wDark): the whole wall goes dark for every worship slide, so only the letters hold the
// background; a trace of it (7%) still shows, so the wall never looks switched off, and the level never jumps.
const LETTERS_ONLY = 0.93;
const worshipy = sc => !!(sc && (sc.worship || (sc.slide && sc.slide.mode === 'worship')));
const HOLY_VEIL = 0.9;
const veilOf = (sc, c) => (!sc || sc.shownBig === false ? 0 : sc.name === 'holyname' ? HOLY_VEIL : c.wDark !== false && worshipy(sc) ? LETTERS_ONLY : c.holes ? VEIL[sc.lineMode ? sc.lineMode.look : sc.name] || 0 : 0);

/* When the chosen pattern cannot take a slide, the closest one that can. */
const NEAR = { shout: ['stomp', 'drum'], echo: ['answer', 'drum'], wave: ['flip', 'drum'], clap: ['drum'], answer: ['drum'], stomp: ['drum'],
  slam: ['drum'], jump: ['wave', 'drum'], giant: ['drum'], stadium: ['echo', 'drum'], drop: ['stomp', 'drum'] };

/* ---------- version 3.4: the Mix ----------
   Every look is a recipe: a font voice, what fills the letters (white, outline, gold, the song's picture, or cut out of a bar),
   how the words stack (big words big, small words stacked small beside them, every row the same width), and how they move.
   The rules that keep it professional: one special treatment per slide, at most two fonts, the letters hold still
   between hits, and the app keeps one look per part of the song. */

/* What fills the letters: pictures made from the church's own background loops, or painted, and the colours that go with each. */
const THEMES = {
  adire:  { name: 'Adire blue',   bar: '#16308C', hi: '#A9C8FF' },
  akwete: { name: 'Akwete wine',  bar: '#7A0D2E', hi: '#FFB3C4' },
  gele:   { name: 'Gele green',   bar: '#0D6338', hi: '#A6F5CB' },
  gangan: { name: 'Gangan amber', bar: '#8A4208', hi: '#FFD596' },
  nebula: { name: 'Nebula',       bar: '#40209A', hi: '#D3C4FF' },
  glory:  { name: 'Glory gold',   bar: '#8A5E00', hi: '#FFEBB0' },
  fire:   { name: 'Fire',         bar: '#981E08', hi: '#FFC79A' },
  ocean:  { name: 'Ocean',        bar: '#075766', hi: '#B0F4F8' },
};
/* 3.15: the picture the app made by itself from the loop playing in Resolume (any loop, looppics.py): it comes with the
   settings as loopPic {key, bar, hi} and is served as /tex-<key>.jpg. Never picked for a song (loop: true). */
function learnLoopPic(c) {
  const p = c && c.loopPic;
  if (p && p.key && !THEMES[p.key]) THEMES[p.key] = { name: 'Picture of the loop', bar: p.bar, hi: p.hi, loop: true };
  if (c && THEMES[c.loopTheme] && typeof c.loopBusy === 'number') TEXBUSY[c.loopTheme] = c.loopBusy;
}
/* 3.18: how busy each loop's pattern is (0 calm .. about 0.7 for the lace), measured by the app. On a busy loop the
   picture inside the letters is calmer and lighter and the letters get a deeper shadow, or they hide in the pattern. */
const TEXBUSY = {};
const busyK = k => clamp(((TEXBUSY[k] || 0) - 0.25) / 0.35);   // 0 up to 0.25, all of it from 0.6
const DEEP = 0.35;                                              // from here (busy about 0.37) the deeper shadow
const PIC_FADE = 1400;   // ms: the letters' picture changes with Resolume's 1.5 s crossfade to the next loop
const mixHex = (a, b, u) => '#' + [1, 3, 5].map(i => Math.round(lerp(parseInt(a.slice(i, i + 2), 16), parseInt(b.slice(i, i + 2), 16), u)).toString(16).padStart(2, '0')).join('');
/* A busy loop's picture made calmer for inside the letters, once per picture: a touch of blur and a wash of its own
   light colour, so the letters read as bright shapes on the busy wall and still show the pattern. */
function softPic(b, soft, hi) {
  const c = new OffscreenCanvas(b.width, b.height), g = c.getContext('2d');
  g.filter = `blur(${(0.7 * soft).toFixed(2)}px)`; g.drawImage(b, 0, 0); g.filter = 'none';
  g.globalAlpha = 0.45 * soft; g.fillStyle = hi; g.fillRect(0, 0, b.width, b.height);
  b.close();
  return c.transferToImageBitmap();
}
/* The pictures, loaded once by each drawing worker. Until one arrives, its letters are filled with its light colour. */
const TEXIMG = {};
function texImage(k) {
  if (!THEMES[k]) return null;
  const got = TEXIMG[k];
  if (got !== undefined) return got || null;
  TEXIMG[k] = null;
  if (typeof fetch !== 'function' || typeof createImageBitmap !== 'function') return null;
  fetch(`/tex-${k}.jpg`).then(r => (r.ok ? r.blob() : Promise.reject(new Error(String(r.status))))).then(b => createImageBitmap(b))
    .then(bm => { TEXIMG[k] = bm; }, () => { TEXIMG[k] = false; setTimeout(() => { delete TEXIMG[k]; }, 5000); });
  return null;
}

/* Font voices: heavy (Segoe UI Black), tall (Bahnschrift Condensed), fast (Segoe UI Black Italic), royal (Cambria).
   A font name may carry extra letter spacing after an @, e.g. "black@0.08", used to make stacked words the same width. */
FONTS.blackit = fs => `italic 900 ${fs}px "Segoe UI Black","Segoe UI",sans-serif`;
TRACK.blackit = 0.006;
FONT_CHOICES.splice(3, 0, { key: 'blackit', name: 'Segoe UI Black Italic', css: 'italic 900 17px "Segoe UI Black"' });
STYLES.mix = { name: 'Mix', big: 'black', body: 'black', pad: 0.46 };
EFFORT.mix = 1.7;
/* The room around a Mix picture of a word: shadows need some, bars more, a plain letter shape (italic overhang only) very little.
   Smaller pictures are quicker to draw every frame. */
const mixPad = role => role === 'mask' ? 0.14 : role === 'blur' ? 0.2 : role.startsWith('bar') || role === 'underb' ? 0.46 : 0.32;
const famBase = f => String(f || 'big').split('@')[0];
const famTrack = f => (TRACK[famBase(f)] || 0) + (+String(f).split('@')[1] || 0);

/* Small words that stack small beside the big ones, in English, Yoruba, Igbo, Pidgin and Hausa (compared without marks). */
const SMALLW = new Set(('OF THE A AN MY YOUR HIS HER OUR THY TO IN ON AT BY FOR AND OR AS IS ARE AM BE IT SO ME US WE HE I ' +
  'NI TI SI FUN MI RE WA O KO MO SE LO ATI TO ' +
  'NA NKE M GI ANYI BU KA YA DI NWE ' +
  'DEY WEY DON GO NO ' +
  'DA TA NE CE GA KE SU MU').split(' ').filter(Boolean));
const isSmallW = t => SMALLW.has(bare(t));
/* 3.12.1: these short words carry the meaning ("wanna BE like You", "I AM"), so a lockup never sets them small. */
const KEEPW = new Set(['BE', 'IS', 'ARE', 'AM']);

/* POSTER STACK. Rows of words, every row the same width like a poster; a row's height follows from its width.
   Small words stack in pairs (or sit small at the top) beside the big ones, and a pair is spaced out to the same width.
   Marks above and below (À, Ẹ, Ọ, Ṣ) get their own room, so rows never touch them.
   toks: [{ t, i, stop, want }]; o: { fam, zw, zh, maxRows, minRows, breaks, fixed, hint, lead, stack }.
   Returns { words: [{ t, i, k, x, y, fs, w, fam, row, small }], rows, h, w, fs, count }, centred on (0, 0). */
function lockup(e, toks, o) {
  const fam = o.fam, n = toks.length, lead = o.lead ?? 0.16, maxRows = Math.max(1, o.maxRows || 3);
  if (!n) return null;
  const key = ['lock', fam, toks.map(t => t.t).join(' '), String(o.breaks || []), String(o.fixed || ''), maxRows, o.minRows || 1,
    o.zw | 0, o.zh | 0, o.stack !== false, lead, o.hint || 0].join('|');
  const got = e.layouts.get(key);
  if (got) return got;
  const capR = e.measure('H', fam).asc, sp = e.space(fam) / capR;
  const ms = toks.map(t => e.measure(t.t, fam));
  const small = toks.map(t => o.stack !== false && n >= 3 && isSmallW(t.t) && !KEEPW.has(bare(t.t)));
  const GS = 0.13;
  const unitsOf = (a, b) => {
    let items = [];
    for (let k = a; k < b;) {
      if (small[k]) {
        const grp = [k];
        if (k + 1 < b && small[k + 1]) grp.push(k + 1);
        // a lone one-letter word (I, A, O) set small looks like a stray mark: it stays full size
        if (grp.length === 1 && wGraphemes(toks[k].t).length < 2) { items.push({ big: k }); k++; continue; }
        items.push({ stack: grp }); k += grp.length;
      }
      else { items.push({ big: k }); k++; }
    }
    if (!items.some(it => it.big !== undefined)) { items = []; for (let k = a; k < b; k++) items.push({ big: k }); }
    let w = 0, up = 1, down = 0;
    items.forEach((it, j) => {
      if (it.big !== undefined) {
        const m = ms[it.big]; it.w = m.w / capR; up = Math.max(up, m.asc / capR); down = Math.max(down, m.desc / capR);
      } else {
        const k = it.stack.length, top = ms[it.stack[0]], bot = ms[it.stack[k - 1]];
        let sg = 0.17, hs = k === 1 ? 0.52 : (1 - sg) / 2;
        if (k === 2) for (let pass = 0; pass < 2; pass++) {   // room between the pair for a dot below and a mark above
          const need = (top.desc + Math.max(0, bot.asc - capR)) / capR * hs + 0.05;
          sg = Math.max(0.17, need); hs = (1 - sg) / 2;
        }
        it.hs = hs; it.sg = sg;
        it.w = Math.max(...it.stack.map(i => ms[i].w / capR * hs));
        up = Math.max(up, 1 - hs + top.asc / capR * hs);
        down = Math.max(down, bot.desc / capR * hs - (k === 1 ? 1 - hs : 0));
      }
      w += it.w;
      if (j < items.length - 1) w += it.big !== undefined && items[j + 1].big !== undefined ? sp : GS;
    });
    return { a, b, items, w, up, down };
  };
  const must = new Set((o.breaks || []).filter(b => b > 0 && b < n));
  const fixedMask = o.fixed ? o.fixed.filter(b => b > 0 && b < n).reduce((m, b) => m | (1 << (b - 1)), 0) : null;
  const masks = fixedMask !== null ? [fixedMask] : n > 13 ? [[...must].reduce((m, b) => m | (1 << (b - 1)), 0)]
    : Array.from({ length: 1 << (n - 1) }, (_, i) => i);
  let best = null;
  for (const mask of masks) {
    if (fixedMask === null && n <= 13) { let ok = true; for (const b of must) if (!((mask >> (b - 1)) & 1)) { ok = false; break; } if (!ok) continue; }
    const starts = [0];
    for (let i = 1; i < n; i++) if ((mask >> (i - 1)) & 1) starts.push(i);
    const R = starts.length;
    if (fixedMask === null && n <= 13 && (R > maxRows || R < Math.min(o.minRows || 1, n))) continue;
    const rows = starts.map((a, r) => unitsOf(a, r + 1 < R ? starts[r + 1] : n));
    let H = rows.map(r => o.zw / r.w);
    const lo = Math.min(...H);
    H = H.map(h => Math.min(h, lo * 2.2));
    const tall = H.reduce((s, h, i) => s + h * (rows[i].up + rows[i].down), 0) + H.slice(1).reduce((s, h, i) => s + lead * Math.min(h, H[i]), 0);
    const k = Math.min(1, o.zh / tall);
    H = H.map(h => h * k);
    const mn = Math.min(...H), mx = Math.max(...H), mean = H.reduce((a, b) => a + b, 0) / R;
    let score = (0.55 * mn + 0.45 * mean) * Math.pow(mn / mx, 0.3);
    for (let i = 0; i < n - 1; i++) {
      const broken = (mask >> i) & 1;
      if (o.hint === i + 1) { if (!broken && maxRows > 1) score *= 0.7; }
      else if (broken && !must.has(i + 1)) { if (!toks[i].stop) score *= 0.95; if (LEAN.has(bare(toks[i].t)) || small[i]) score *= 0.72; }
      else if (!broken && toks[i].stop && i > 0 && i < n - 2 && maxRows > 1) score *= 0.92;
    }
    for (const r of rows) if (r.b - r.a === 1 && n > 2 && (small[r.a] || LEAN.has(bare(toks[r.a].t)))) score *= 0.6;
    if (rows.some(r => r.items.some(it => it.stack))) score *= 1.04;
    if (!best || score > best.score) best = { score, rows, H };
  }
  if (!best) return null;
  const out = { words: [], rows: [], count: n, fam };
  let y = 0, wmax = 0;
  best.rows.forEach((r, ri) => {
    const Hc = best.H[ri], base = y + r.up * Hc, rw = r.w * Hc;
    let x = -rw / 2;
    r.items.forEach((it, j) => {
      if (it.big !== undefined) {
        const i = it.big, fs = Hc / capR, w = ms[i].w * fs;
        out.words.push({ ...toks[i], k: i, x: x + w / 2, y: base - CAP * fs / 2, fs, sy: 1, w, fam, row: ri });
      } else {
        const hs = it.hs * Hc, sw = it.w * Hc;
        it.stack.forEach((i, q) => {
          const fs = hs / capR, nat = ms[i].w * fs, gc = wGraphemes(toks[i].t).length;
          let f2 = fam, w = nat;
          if (gc > 2 && nat < sw * 0.995 && nat >= sw * 0.8) {
            const tr = Math.min(0.2, Math.round(((sw / fs - ms[i].w) / (gc - 1)) * 200) / 200);
            if (tr > 0) { f2 = fam + '@' + tr; w = e.measure(toks[i].t, f2).w * fs; }
          }
          const bl = base - Hc + hs + q * (hs + it.sg * Hc);
          out.words.push({ ...toks[i], k: i, x: x + w / 2, y: bl - CAP * fs / 2, fs, sy: 1, w, fam: f2, row: ri, small: true });
        });
      }
      const nx = r.items[j + 1];
      x += it.w * Hc + (nx ? (it.big !== undefined && nx.big !== undefined ? sp : GS) * Hc : 0);
    });
    out.rows.push({ y: base - Hc / 2, top: y, h: (r.up + r.down) * Hc, w: rw, fs: Hc / capR, cap: Hc, first: r.a, last: r.b });
    wmax = Math.max(wmax, rw);
    y += (r.up + r.down) * Hc + (ri < best.rows.length - 1 ? lead * Math.min(Hc, best.H[ri + 1]) : 0);
  });
  for (const w of out.words) w.y -= y / 2;
  for (const r of out.rows) { r.y -= y / 2; r.top -= y / 2; }
  out.h = y; out.w = wmax; out.rowsN = out.rows.length;
  out.fs = out.rows.reduce((a, r) => a + r.fs, 0) / out.rows.length;
  e.layouts.set(key, out);
  return out;
}

const mixToks = (e, sc) => sc.p.words.map((t, i) => ({ t, i, stop: !!sc.p.stop[i], want: e.want(t) }));
/* One special treatment per slide: the names of God in it (at most two), otherwise its strongest word. */
function withHero(e, sc, l) {
  if (!l) return null;
  let hero = l.words.filter(w => w.want === 'accent' && !w.small).slice(0, 2).map(w => w.k);
  if (!hero.length) {
    const h = e.heroIndex(sc.p), w = l.words.find(x => x.i === h && !x.small) || l.words.filter(x => !x.small).sort((a, b) => b.w - a.w)[0];
    if (w) hero = [w.k];
  }
  return { ...l, words: l.words.map(w => ({ ...w, hero: hero.includes(w.k) })) };
}
function mixLayout(e, sc, fam, zwK, zhK, extra = {}) {
  const z = sc.zone;
  return withHero(e, sc, lockup(e, mixToks(e, sc), { fam, zw: z.zw * zwK, zh: z.zh * zhK, maxRows: e.wide ? 3 : 4, breaks: sc.p.breaks, hint: sc.p.hint, lead: 0.16, ...extra }));
}
/* When each word of a build appears: the first at once, then one on each beat (half beats for longer lines). */
function mixTimes(e, sc, n, per) {
  per = per || (n <= 4 ? 1 : 0.5);
  while (per * e.beatMs > 450) per /= 2;   // slow songs: words land on half beats, so a line never crawls in
  const b1 = Math.ceil(e.beatAt(sc.at) + 0.35), t = [];
  for (let i = 0; i < n; i++) t.push(i === 0 ? sc.at : e.timeOfBeat(b1 + (i - 1) * per));
  return t;
}
const splitAt = (e, p) => p.hint || e.middleStop(p) || Math.ceil(p.n / 2);
/* The key words of a slide, for the name wall and the giant word: a praise name (with the word after it, as in Jehovah Nissi),
   otherwise the last short phrase (as in "my maker", "Ebube Dike"), otherwise its strongest word. */
function keyPhrase(e, p) {
  const W = p.words, n = p.n, groups = [];
  let a = 0;
  for (let i = 0; i < n; i++) if (p.stop[i] || p.breaks.includes(i + 1) || i === n - 1) { groups.push([a, i + 1]); a = i + 1; }
  const weak = w => isSmallW(w) || LEAN.has(bare(w)) || SMALL.test(bare(w));
  const strip = ([i, j]) => { while (i < j && weak(W[i])) i++; while (j > i && weak(W[j - 1])) j--; return [i, j]; };
  const gs = groups.map(strip).filter(([i, j]) => j > i);
  for (const [i, j] of gs.slice().reverse()) {
    const k = W.slice(i, j).findIndex(w => e.names.has(bare(w)));
    if (k < 0) continue;
    let s = i + k, t = s + 1;
    const mixed = /\p{Ll}/u.test(p.orig.join(' ')), proper = x => mixed && /^\p{Lu}/u.test(p.orig[x] || '') && !weak(W[x]);
    while (t < j && t - s < 3 && proper(t)) t++;
    while (s > i && s - 1 >= i && t - s < 3 && proper(s - 1) && s - 1 > 0 && !p.stop[s - 2]) s--;
    return W.slice(s, t);
  }
  const short = gs.filter(([i, j]) => j - i <= 3);
  if (short.length) { const [i, j] = short[short.length - 1]; return W.slice(i, j); }
  const h = e.heroIndex(p);
  return h >= 0 ? [W[h]] : null;
}
/* A point deep inside the thickest stroke of a word, for flying into its letter at the drop. */
function focusPoint(e, w) {
  const fs = 120, fam = w.fam, m = e.measure(w.t, fam), pad = 6;
  const cw = Math.ceil(m.w * fs) + pad * 2, ch = Math.ceil((m.asc + m.desc) * fs) + pad * 2;
  const c = new OffscreenCanvas(cw, ch), g = c.getContext('2d', { willReadFrequently: true });
  e.setFont(g, fam, fs); g.fillStyle = '#FFFFFF'; g.textBaseline = 'alphabetic'; g.fillText(w.t, pad, pad + m.asc * fs);
  const px = g.getImageData(0, 0, cw, ch).data, D = new Float32Array(cw * ch);
  for (let i = 0; i < cw * ch; i++) D[i] = px[i * 4 + 3] > 127 ? 1e6 : 0;
  for (let y = 1; y < ch; y++) for (let x = 1; x < cw - 1; x++) {
    const i = y * cw + x;
    if (D[i]) D[i] = Math.min(D[i], D[i - 1] + 1, D[i - cw] + 1, D[i - cw - 1] + 1.41, D[i - cw + 1] + 1.41);
  }
  let best = 0, bx = cw / 2, by = ch / 2;
  for (let y = ch - 2; y >= 0; y--) for (let x = cw - 2; x >= 1; x--) {
    const i = y * cw + x;
    if (D[i]) D[i] = Math.min(D[i], D[i + 1] + 1, D[i + cw] + 1, D[i + cw + 1] + 1.41, D[i + cw - 1] + 1.41);
    if (D[i] > best) { best = D[i]; bx = x; by = y; }
  }
  const k = w.fs / fs;
  return { x: w.x - w.w / 2 + (bx - pad) * k, y: w.y + CAP * w.fs / 2 + (by - pad - m.asc * fs) * k };
}
const mixWho = w => (w.hero ? 'tex' : 'main');
/* 3.12: a colour made darker (k < 1). */
const dimHex = (hex, k) => '#' + [1, 3, 5].map(i => Math.round(parseInt(hex.slice(i, i + 2), 16) * k).toString(16).padStart(2, '0')).join('');
/* The letters of a Mix layout, each placed where it stands in its word (for the looks whose letters move on their own). */
function mixLetters(e, l) {
  if (l.letters) return l.letters;
  const g = e.probe, seg = new Intl.Segmenter('en', { granularity: 'grapheme' });
  l.letters = [];
  let k = 0;
  for (const w of l.words) {
    e.setFont(g, w.fam, w.fs);
    let pre = '';
    for (const { segment } of seg.segment(w.t)) {
      const x0 = g.measureText(pre).width;
      pre += segment;
      const x1 = g.measureText(pre).width;
      l.letters.push({ t: segment, x: w.x - w.w / 2 + (x0 + x1) / 2, y: w.y, fs: w.fs, sy: 1, fam: w.fam, hero: w.hero, i: w.i, k: k++, w: x1 - x0 });
    }
  }
  return l.letters;
}
/* NAME LOCKUP layout (3.12), used by the Praise and the Worship lockup. fam: the name's voice; small: the other words'. */
function nameLockup(e, sc, fam, small) {
  const p = sc.p, z = sc.zone, keys = keyPhrase(e, p);
  if (!keys || keys.length > 3 || p.n > 12) return null;
  const W = p.words, kn = keys.length;
  let at = -1;
  for (let i = W.length - kn; i >= 0 && at < 0; i--) if (keys.every((x, j) => W[i + j] === x)) at = i;
  if (at < 0) return null;
  const toks = mixToks(e, sc), before = toks.slice(0, at), after = toks.slice(at + kn);
  if (!before.length && !after.length) return null;        // only the name: that is a name moment
  const nt = keys.join(' '), nm = e.measure(nt, fam), F = 100, capH = CAP * F;
  const side = list => {
    if (!list.length) return null;
    // two rows (three for a long run) in a narrow block about as tall as the name's capitals: the lockup stays
    // compact, so the name itself can be big
    const two = list.length >= 2;
    const l = lockup(e, list, { fam: small, zw: capH * (two ? 2.6 : 6), zh: capH * 1.02, maxRows: list.length >= 5 ? 3 : 2, minRows: two ? 2 : 1, lead: 0.12, stack: list.length >= 3 });
    if (!l) return null;
    // the small words stay small beside the name: a row at most about half its height
    const big = Math.max(...l.rows.map(r => r.cap)), k = Math.min(1, capH * 0.5 / big);
    const r0 = l.rows[0], rN = l.rows[l.rows.length - 1];
    return { l, k, top: (r0.y - r0.cap / 2) * k, base: (rN.y + rN.cap / 2) * k, w: l.w * k };
  };
  const B = side(before), A = side(after);
  if ((before.length && !B) || (after.length && !A)) return null;
  const gap = capH * 0.2, nw = nm.w * F, total = (B ? B.w + gap : 0) + nw + (A ? gap + A.w : 0);
  const k = Math.min(z.zw * 0.94 / total, z.zh * 0.84 / ((nm.asc + nm.desc) * F));
  if (!(k > 0)) return null;
  let x = -total / 2;
  const words = [];
  const place = (S, top) => {
    const dy = top ? -capH / 2 - S.top : capH / 2 - S.base, cx = x + S.w / 2;
    for (const w of S.l.words) words.push({ ...w, x: cx + w.x * S.k, y: w.y * S.k + dy, fs: w.fs * S.k, w: w.w * S.k, side: true });
    x += S.w + gap;
  };
  if (B) place(B, true);
  words.push({ t: nt, i: at, k: at, x: x + nw / 2, y: 0, fs: F, w: nw, fam, sy: 1, hero: true, name: true, want: 'accent', row: 0 });
  x += nw + gap;
  if (A) place(A, false);
  const out = words.map(w => ({ ...w, x: w.x * k, y: w.y * k, fs: w.fs * k, w: w.w * k }));
  if (Math.min(...out.filter(w => w.side).map(w => w.fs)) < e.H * 0.05) return null;
  return { words: out, count: p.n, fs: F * k, w: total * k, h: (nm.asc + nm.desc) * F * k, rowsN: 1 };
}
/* The smart change (3.12): the looks it works with (each word its own piece, nothing drawn around them), how words are
   compared (no marks, numbers kept), and the words that count as numbers, which roll like a counter. */
const MORPH_LOOKS = new Set(['window', 'party', 'karaoke', 'breath', 'risefocus', 'depth', 'bow', 'lift', 'engraved', 'glowwin']);
const mkey = w => w.normalize('NFD').replace(/[\u0300-\u036F]/g, '').toUpperCase().replace(/[^A-Z0-9]/g, '');
const NUMBER_WORDS = new Set('ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE FIRST SECOND THIRD'.split(' '));
const isNumberWord = k => /^[0-9]+$/.test(k) || NUMBER_WORDS.has(k);
/* A NAME MOMENT (3.12.2): a line that is only the name of Jesus, sung once or again and again ("Jesus", "Jesus, Jesus",
   "Jesu", "Jesus Christ"). Returns the name as first written and how many times it is sung, or null. Any other word on
   the line (even "Oh") and every other name keep the song's own look. The app finds it the same way (name_moment). */
const JESUS = new Set(['JESUS', 'JESU', 'YESU', 'JISOS', 'JIZOS', 'YESHUA', 'CHRIST']);
function nameMoment(e, p) {
  if (!p || !p.n || p.n > 12) return null;
  const idx = p.words.map((w, i) => i);
  const core = p.words.map(w => bare(w));
  if (!core.every(w => JESUS.has(w)) || core.every(w => w === 'CHRIST')) return null;
  for (let L = 1; L <= Math.min(3, core.length); L++) {
    if (core.length % L) continue;
    let ok = true;
    for (let i = L; i < core.length && ok; i++) ok = core[i] === core[i % L];
    if (ok) return { words: idx.slice(0, L).map(i => p.words[i]), reps: core.length / L };
  }
  return null;
}
const pairs = (list, ...roles) => list.flatMap(w => roles.flat().map(r => [w, typeof r === 'function' ? r(w) : r]).filter(([, r]) => r)).flatMap(([w, r]) => r === 'tex' ? [[w, 'under'], [w, 'mask']] : [[w, r]]);

const MIX_MOVES = {
  /* WINDOW: the Worthy look. Heavy capitals stacked like a poster with the song's picture moving inside every letter;
     the line builds one word per beat and then holds completely still. Only the picture moves (and brightens on the beat). */
  window: {
    lo: 0, hi: 4, fam: 'black', fits: (e, p) => p.n <= 12,
    layout: (e, sc) => mixLayout(e, sc, 'black', 0.94, 0.95),
    mixJobs: (e, sc, l) => pairs(l.words, 'tex'),
    draw(e, g, sc, l, now) {
      const T = mixTimes(e, sc, l.count);
      for (const w of l.words) {
        const ms = now - T[w.i];
        if (ms < 0) continue;
        e.word(g, sc, w, 'tex', { x: w.x, y: w.y, s: 1.05 - 0.05 * outCubic(ms / 180), a: clamp(ms / 60) }, null, null);
      }
    },
  },

  /* BLOCK PARTY: tall party capitals; each word slams in on its beat, then the block punches on every kick,
     shakes a little and flashes on the "1". The name of God (or the strongest word) carries the picture inside. */
  party: {
    lo: 2, hi: 4, fam: 'big', fits: () => true,
    layout: (e, sc) => mixLayout(e, sc, 'big', 0.95, 0.96),
    mixJobs: (e, sc, l) => pairs(l.words, mixWho, 'main', 'sheen'),
    draw(e, g, sc, l, now) {
      const f0 = e.fx(sc, now), T = mixTimes(e, sc, l.count), settledAt = t => clamp((t - T[T.length - 1] - 250) / 300);
      const tf = (w, t) => {
        const ms = t - T[w.i];
        if (ms < 0) return null;
        const f = e.fx(sc, t), st = settledAt(t), k = clamp(ms / 220);
        const kick = 1 + 0.035 * f.amp * f.hb * st * (mod(f.ib, 4) === 0 ? 1.3 : 0.8), sh = st * hit(f.d, 7, 0.02) * f.amp;
        return { x: w.x * kick + Math.sin(t * 0.09) * l.fs * 0.012 * sh, y: w.y * kick + Math.cos(t * 0.11) * l.fs * 0.01 * sh,
          s: lerp(1.5, 1, outBack(k, 1.6)) * kick, rot: (w.i % 2 ? -1 : 1) * 0.05 * (1 - outCubic(k)), a: clamp(ms / 40) };
      };
      for (const w of l.words) {   // a faint copy bursts outward as each word lands
        const ms = now - T[w.i];
        if (ms > 0 && ms < 300) { const q = ms / 300; e.word(g, sc, w, 'main', { x: w.x, y: w.y, s: 1 + 0.22 * outCubic(q), a: 0.18 * (1 - q) }, null, f0); }
      }
      for (const w of l.words) e.word(g, sc, w, mixWho(w), tf(w, now), tf(w, now - BLUR), f0);
      e.flush(g);
      const fl = settledAt(now) * hit(f0.d, 6, 0.02) * 0.32 * clamp(f0.amp - 0.3);
      if (fl > 0.01) for (const w of l.words) { const a = tf(w, now); if (a) e.put(g, e.spr(sc.st, w.fam, 'sheen', w.t, w.fs, 1), a, fl); }
    },
  },

  /* SPEED: slanted heavy capitals; each row flies in from alternate sides with speed trails and lands on the beat,
     then nudges forward on every beat with a faint trail behind it. */
  speed: {
    lo: 2, hi: 4, fam: 'blackit', fits: (e, p) => p.chars <= 64,
    layout: (e, sc) => mixLayout(e, sc, 'blackit', 0.92, 0.92, { stack: false }),
    mixJobs: (e, sc, l) => pairs(l.words, mixWho, 'line'),
    draw(e, g, sc, l, now) {
      const f0 = e.fx(sc, now), b1 = Math.ceil(e.beatAt(sc.at) + 0.35), per = l.rowsN > 2 ? 0.5 : 1;
      const landT = r => (r === 0 ? sc.at : e.timeOfBeat(b1 + (r - 1) * per));
      const tf = (w, t) => {
        const ms = t - landT(w.row);
        if (ms < 0) return null;
        const f = e.fx(sc, t), dir = w.row % 2 ? 1 : -1, k = clamp(ms / 280);
        const nudge = dir * w.fs * 0.014 * f.amp * f.hb * clamp((ms - 320) / 200);
        return { x: w.x + dir * e.W * 0.75 * (1 - outExpo(k)) + nudge, y: w.y, s: 1, skew: -dir * 0.28 * (1 - outCubic(k)), a: clamp(ms / 50) };
      };
      for (const w of l.words) {
        const a = tf(w, now);
        if (!a) continue;
        const ms = now - landT(w.row), dir = w.row % 2 ? 1 : -1, fly = 1 - clamp(ms / 420);
        // trails while it flies in; afterwards one faint trail just after each beat
        if (fly > 0) for (let j = 1; j <= 3; j++) e.word(g, sc, w, 'line', { ...a, x: a.x - dir * w.fs * 0.45 * j * (0.4 + fly), a: fly * 0.45 / j }, null, f0);
        else {
          const beat = 0.3 * hit(f0.ph, 5) * clamp((ms - 450) / 300) * clamp(f0.amp - 0.3);
          if (beat > 0.04) e.word(g, sc, w, 'line', { ...a, x: a.x - dir * w.fs * 0.14, a: beat }, null, f0);
        }
      }
      for (const w of l.words) e.word(g, sc, w, mixWho(w), tf(w, now), tf(w, now - BLUR), f0);
    },
  },

  /* KARAOKE: the whole line is there at once as clean outlines, to read; each word fills from the left on its beat. */
  karaoke: {
    lo: 0, hi: 3, fam: 'big', fits: (e, p) => p.n <= 10,
    layout: (e, sc) => mixLayout(e, sc, 'big', 0.94, 0.94),
    mixJobs: (e, sc, l) => pairs(l.words, 'outline', mixWho),
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), T = mixTimes(e, sc, l.count), wipe = Math.min(320, e.beatMs * 0.45), enter = smooth((now - sc.at) / 160);
      const all = clamp((now - T[T.length - 1] - wipe) / 200), s = 1 + 0.015 * f.amp * hit(f.d, 3.5) * all;
      for (const w of l.words) {
        const u = clamp((now - T[w.i] - (w.i ? 0 : 140)) / wipe), base = { x: w.x * s, y: w.y * s, s, a: enter };
        if (u < 1) e.word(g, sc, w, 'outline', base, null, f);
        if (u > 0) e.word(g, sc, w, mixWho(w), { ...base, cut: outCubic(u) }, null, f);
      }
    },
  },

  /* CALL & ANSWER: the leader's words small and clean on one side; the church's answer huge, full of the picture,
     slamming in on the next strong beat, then punching on the beat. */
  callresp: {
    lo: 1, hi: 4, fam: 'black', fits: (e, p) => p.n >= 3 && (p.breaks.length >= 1 || p.n >= 4),
    layout(e, sc) {
      const p = sc.p, z = sc.zone, at = splitAt(e, p), toks = mixToks(e, sc), A = toks.slice(0, at), B = toks.slice(at);
      if (!A.length || !B.length) return null;
      const wide = e.wide;
      const la = lockup(e, A, { fam: 'display', zw: z.zw * (wide ? 0.3 : 0.8), zh: z.zh * (wide ? 0.46 : 0.28), maxRows: 3, lead: 0.24, stack: false });
      const lb = lockup(e, B, { fam: 'black', zw: z.zw * (wide ? 0.6 : 0.94), zh: z.zh * (wide ? 0.96 : 0.62), maxRows: 3, lead: 0.16 });
      if (!la || !lb) return null;
      const words = [];
      if (wide) {
        const gap = z.zw * 0.035, total = la.w + gap + lb.w, ax = -total / 2 + la.w / 2, bx = total / 2 - lb.w / 2;
        la.words.forEach(w => words.push({ ...w, x: w.x + ax, part: 0 }));
        lb.words.forEach(w => words.push({ ...w, x: w.x + bx, part: 1, hero: true }));
      } else {
        const gap = z.zh * 0.04, total = la.h + gap + lb.h;
        la.words.forEach(w => words.push({ ...w, y: w.y - total / 2 + la.h / 2, part: 0 }));
        lb.words.forEach(w => words.push({ ...w, y: w.y + total / 2 - lb.h / 2, part: 1, hero: true }));
      }
      return { words, count: p.n, fs: lb.fs, h: Math.max(la.h, lb.h), w: la.w + lb.w, rowsN: la.rowsN + lb.rowsN };
    },
    mixJobs: (e, sc, l) => pairs(l.words, w => (w.part ? 'tex' : 'main'), w => (w.part ? 'sheen' : null)),
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), land = Math.ceil((e.beatAt(sc.at) + 1) / 2) * 2, tLand = e.timeOfBeat(land);
      for (const w of l.words) if (!w.part) {
        const ms = now - sc.at - w.row * 70;
        if (ms < 0) continue;
        e.word(g, sc, w, 'main', { x: w.x - l.fs * 0.3 * (1 - outCubic(ms / 380)), y: w.y, s: 1, a: smooth(ms / 200) }, null, f);
      }
      if (now < tLand) return;
      const d = (now - tLand) / e.beatMs, punch = 1 + 0.04 * f.amp * f.hb * clamp(d - 0.6);
      const s = (d < 0.35 ? lerp(1.6, 1, outBack(d / 0.35, 1.8)) : 1) * punch;
      for (const w of l.words) if (w.part) e.word(g, sc, w, 'tex', { x: w.x, y: w.y, s, a: clamp(d * 10) }, null, f);
      e.flush(g);
      const fl = d < 0.6 ? 0.55 * (1 - d / 0.6) : 0;
      if (fl > 0.01) for (const w of l.words) if (w.part) e.put(g, e.spr(sc.st, w.fam, 'sheen', w.t, w.fs, 1), { x: w.x, y: w.y, s }, fl);
    },
  },

  /* NAME LOCKUP (3.12): the line as one typographic block, in reading order. The name of God (or the key words) is the
     biggest piece, full of the picture; the words before it stand stacked on its left with the tops of their capitals
     level with the name's, the words after it on its right sitting on the name's baseline. Nothing stands behind
     anything. The words cut on as they are sung (one a beat), the name lands with a short flash, then all holds still. */
  giantname: {
    lo: 0, hi: 4, fam: 'poster', fits: (e, p) => p.n >= 2 && p.n <= 12,
    layout: (e, sc) => nameLockup(e, sc, 'poster', 'big'),
    mixJobs: (e, sc, l) => pairs(l.words, w => (w.name ? 'tex' : 'main'), w => (w.name ? 'sheen' : null)),
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), T = mixTimes(e, sc, l.count), N = l.words.find(w => w.name);
      for (const w of l.words) {
        const ms = now - T[Math.min(w.i, T.length - 1)];
        if (ms < 0) continue;
        if (w.name) {
          const s = (1.05 - 0.05 * outExpo(clamp(ms / 170))) * (1 + 0.012 * f.amp * f.hd * clamp((ms - 450) / 300));
          e.word(g, sc, w, 'tex', { x: w.x, y: w.y, s, a: clamp(ms / 35) }, null, f);
        } else e.word(g, sc, w, 'main', { x: w.x, y: w.y, s: 1, a: clamp(ms / 35) }, null, f);
      }
      e.flush(g);
      const nm = N ? now - T[Math.min(N.i, T.length - 1)] : -1;
      if (nm >= 0 && nm < 500) e.put(g, e.spr(sc.st, N.fam, 'sheen', N.t, N.fs, 1), { x: N.x, y: N.y, s: 1.05 - 0.05 * outExpo(clamp(nm / 170)) }, 0.5 * Math.exp(-nm / 110));
    },
  },

  /* STENCIL (3.12): one clean slab, straight edges, with the words cut out of it, so Resolume's background shows through
     the letters. It opens like a shutter from its middle line; then every two bars (every bar at the peak) it turns
     inside out on the "1": the slab goes and the letters stand solid, then back. Never brighter than about 80%, so the
     wall does not dazzle the church. */
  cutbar: {
    lo: 2, hi: 4, fam: 'poster', fits: (e, p) => p.n <= 8,
    layout(e, sc) {
      const l = mixLayout(e, sc, 'poster', 0.84, 0.7, { stack: false, lead: 0.12 });
      if (!l) return null;
      const pad = Math.min(...l.rows.map(r => r.cap)) * 0.4;
      return { ...l, slab: { w: l.w + pad * 2.6, h: l.h + pad * 1.7 } };
    },
    mixJobs: (e, sc, l) => pairs(l.words, 'mask', 'main'),
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), S = l.slab, col = dimHex(e.liveHi(sc), 0.8);
      const open = outExpo(clamp((now - sc.at) / 220));
      const every = sc.level >= 3 ? 1 : 2, b0 = Math.floor(e.beatAt(sc.at) / 4) * 4;
      const u = Math.max(0, (f.beat - b0) / (4 * every)), seg = Math.floor(u), into = (u - seg) * 4 * every * e.beatMs;
      const neg = k => k > 0 && k % 2 === 1;                    // inside out on every other stretch
      const x = clamp(into / 70), was = neg(seg - 1), is = neg(seg);
      const solidA = seg > 0 && was !== is ? (is ? x : 1 - x) : is ? 1 : 0;
      if (solidA < 1) {
        g.save();
        g.globalAlpha *= 1 - solidA;
        g.fillStyle = col;
        g.fillRect(-S.w / 2, -S.h / 2 * open, S.w, S.h * open);
        g.globalCompositeOperation = 'destination-out';
        for (const w of l.words) e.put(g, e.spr(sc.st, w.fam, 'mask', w.t, w.fs, 1), { x: w.x, y: w.y, s: 1 }, open);
        g.restore();
      }
      if (solidA > 0) for (const w of l.words) e.word(g, sc, w, 'main', { x: w.x, y: w.y, s: 1, a: solidA }, null, f);
    },
  },

  /* THE DROP (mix): the line charges up small in outline for a bar and goes quiet; on the "1" it explodes in full of the
     picture with a white flash; a bar later the wall flies into a letter until the picture fills the whole wall,
     holds for two beats, and the line builds back word by word. */
  dropmix: {
    lo: 3, hi: 4, fam: 'black', fits: (e, p) => p.n <= 9,
    layout(e, sc) {
      const l = mixLayout(e, sc, 'black', 0.94, 0.95);
      if (!l) return null;
      const w = l.words.find(x => x.hero) || l.words[0];
      return { ...l, focus: focusPoint(e, w) };
    },
    mixJobs: (e, sc, l) => pairs(l.words, 'outline', 'tex', 'sheen'),
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), bDrop = Math.ceil(e.beatAt(sc.at) / 4) * 4 + 4, tDrop = e.timeOfBeat(bDrop);
      if (now < tDrop) {
        const c = clamp((now - sc.at) / (tDrop - sc.at)), hush = clamp((tDrop - now - 0.25 * e.beatMs) / (0.25 * e.beatMs)), r = rng((now / 40) | 0);
        const s = lerp(0.42, 0.6, c * c) * (1 + 0.06 * f.hb * c), jit = c * c * l.fs * 0.03;
        for (const w of l.words) e.word(g, sc, w, 'outline', { x: w.x * s + (r() - 0.5) * jit, y: w.y * s + (r() - 0.5) * jit, s, a: (0.5 + 0.5 * c) * hush }, null, f);
        return;
      }
      const d = (now - tDrop) / e.beatMs, P = l.focus;
      if (d < 4) {
        const s = d < 0.4 ? lerp(2.3, 1, outExpo(d / 0.4)) : 1 + 0.045 * f.amp * f.hb;
        for (const w of l.words) e.word(g, sc, w, 'tex', { x: w.x * s, y: w.y * s, s, a: clamp(d * 8) }, null, f);
        e.flush(g);
        if (d < 0.6) for (const w of l.words) e.put(g, e.spr(sc.st, w.fam, 'sheen', w.t, w.fs, 1), { x: w.x * s, y: w.y * s, s }, 0.85 * (1 - d / 0.6));
        return;
      }
      if (d < 5) {   // into the letter
        const z = Math.pow(45, smooth(d - 4));
        g.save(); g.translate(P.x, P.y); g.scale(z, z); g.translate(-P.x, -P.y);
        for (const w of l.words) e.word(g, sc, w, 'tex', { x: w.x, y: w.y, s: 1, a: 1 }, null, f);
        g.restore();
        if (z > 16) e.texRect(g, -e.W, -e.H, e.W * 2, e.H * 2, smooth((z - 16) / 12), sc.theme);
        return;
      }
      const back = e.timeOfBeat(bDrop + 7);
      if (now < back) { e.texRect(g, -e.W, -e.H, e.W * 2, e.H * 2, 1 - smooth((now - back + e.beatMs * 0.5) / (e.beatMs * 0.5)), sc.theme); return; }
      const T = mixTimes(e, { ...sc, at: back }, l.count);
      for (const w of l.words) {
        const ms = now - T[w.i];
        if (ms >= 0) e.word(g, sc, w, 'tex', { x: w.x, y: w.y, s: 1.05 - 0.05 * outCubic(ms / 180), a: clamp(ms / 60) }, null, f);
      }
    },
  },

  /* SLICE: for the very top of the party. Words slam in; then on the 1 and the 3 they glitch: cut into strips that jump
     sideways for a moment, with a flash and a ghost outline. */
  slice: {
    lo: 4, hi: 4, fam: 'black', fits: (e, p) => p.n <= 6,
    layout: (e, sc) => mixLayout(e, sc, 'black', 0.94, 0.95),
    mixJobs: (e, sc, l) => pairs(l.words, mixWho, 'line', 'sheen'),
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), T = mixTimes(e, sc, l.count), settled = clamp((now - T[T.length - 1] - 300) / 200);
      const q = f.ph / 0.55, on = settled > 0 && mod(f.ib, 2) === 0 && q < 1;
      const r = rng(sc.seed ^ Math.imul(f.ib | 0, 2654435761)), cuts = on ? Array.from({ length: 7 }, () => (r() - 0.5) * 2) : null;
      for (const w of l.words) {
        const ms = now - T[w.i];
        if (ms < 0) continue;
        const k = clamp(ms / 220), s = lerp(1.6, 1, outBack(k, 2)) * (1 + 0.04 * f.amp * f.hb * settled);
        const T0 = { x: w.x * s, y: w.y * s, s, rot: (w.i % 2 ? -1 : 1) * 0.06 * (1 - outCubic(k)), a: clamp(ms / 40) };
        if (on) {
          const amt = w.fs * 0.16 * (1 - q);
          e.word(g, sc, w, 'line', { ...T0, x: T0.x + amt * 0.6, a: 0.5 * (1 - q) }, null, f);
          e.word(g, sc, w, mixWho(w), { ...T0, slices: cuts.map(c => c * amt) }, null, f);
        } else e.word(g, sc, w, mixWho(w), T0, null, f);
      }
      e.flush(g);
      if (on && q < 0.4) for (const w of l.words) e.put(g, e.spr(sc.st, w.fam, 'sheen', w.t, w.fs, 1), { x: w.x, y: w.y, s: 1 }, 0.4 * (1 - q / 0.4));
    },
  },

  /* SHOUT (3.12, from the old Classic favourite): a short cry fills the wall in the poster voice and its letters dance:
     they pop up one after another, hop on the beat, and an outline ripples out every other beat. The name carries the picture. */
  shout: {
    lo: 2, hi: 4, fam: 'poster', fits: (e, p) => p.n <= 3 && p.chars <= 18,
    layout: (e, sc) => mixLayout(e, sc, 'poster', 0.93, 0.8, { stack: false, maxRows: sc.p.chars > 12 ? 3 : 2, lead: 0.1 }),
    mixJobs: (e, sc, l) => pairs(mixLetters(e, l), mixWho, 'line'),
    draw(e, g, sc, l, now) {
      const L = mixLetters(e, l), f = e.fx(sc, now), stagger = Math.min(0.11, 0.9 / L.length);
      const settledAt = t => clamp(((t - sc.at) / e.beatMs - L.length * stagger - 0.3) / 0.4);
      const settled = settledAt(now);
      if (sc.level >= 2 && settled > 0 && mod(f.ib, 2) === 0 && f.ph < 0.75) {
        const room = Math.max(0.03, (e.W * 0.97) / Math.max(1, l.w) - 1);
        const q = f.ph / 0.75, grow = 1 + Math.min(0.16 * f.amp, room) * outExpo(q), a = 0.6 * (1 - q) * settled * smooth(q / 0.08);
        for (const c of L) e.word(g, sc, c, 'line', { x: c.x * grow, y: c.y * grow, s: grow, a }, null, f);
      }
      const tf = (c, t) => {
        const f = e.fx(sc, t), ms = (f.tb - c.k * stagger) * e.beatMs;
        if (ms < 0) return null;
        const st = settledAt(t), four = mod(f.ib, 4) === 3, b = outBack(clamp(ms / 260), 2.0);
        const hop = (four ? arc(clamp((f.ph - c.k / L.length * 0.55) / 0.45)) : mod(c.k + f.ib, 2) === 0 ? arc(clamp(f.ph * 1.5)) : 0) * st;
        const punch = 1 + 0.045 * f.amp * (mod(f.ib, 2) === 0 ? 1 : 0.5) * f.hb * st;
        return { x: c.x * punch, y: (c.y + c.fs * 0.55 * (1 - b) - hop * c.fs * 0.075 * f.amp) * punch, s: (0.35 + 0.65 * b) * punch,
          rot: four ? 0 : (c.k % 2 ? 1 : -1) * 0.045 * f.amp * hop, sx: 1 - hop * 0.04 * f.amp, sy: 1 + hop * 0.08 * f.amp, a: clamp(ms / 50) };
      };
      for (const c of L) e.word(g, sc, c, mixWho(c), tf(c, now), tf(c, now - BLUR), f);
    },
  },

  /* NAME CHANT (3.12, Praise): a line that is only a name ("Jesus, Jesus, Jesus") shows the name once, edge to edge, like
     a stadium chant. It lands on the beat with a flash, and each time it is sung again it stamps again on the beat, its
     fill turning from the picture to white and back. Never more than one flash a beat. Chosen by the words, never by turns. */
  chant: {
    lo: 0, hi: 4, fam: 'poster', fits: () => false,
    layout(e, sc) {
      const t = sc.p.words.join(' '), z = sc.zone, m = e.measure(t, 'poster');
      const fs = Math.min(z.zh * 0.92 / (m.asc + m.desc), z.zw * 0.96 / m.w);
      return { words: [{ t, i: 0, k: 0, x: 0, y: 0, fs, w: m.w * fs, fam: 'poster', sy: 1, hero: true, row: 0 }], count: 1, fs, w: m.w * fs, h: (m.asc + m.desc) * fs, rowsN: 1 };
    },
    mixJobs: (e, sc, l) => pairs(l.words, 'tex', 'main', 'sheen'),
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), w = l.words[0], reps = Math.max(1, (sc.moment && sc.moment.reps) || 1);
      const secs = w.t.split(' ').reduce((a, x) => a + sylOf(x), 0) / 2.2 + 0.15;
      const per = Math.max(1, Math.round(secs * 1000 / e.beatMs)), b1 = Math.ceil(e.beatAt(sc.at) - 0.15);
      let r = -1;
      for (let i = 0; i < reps; i++) if (now >= e.timeOfBeat(b1 + i * per)) r = i;
      if (r < 0) return;                                        // waiting for the beat (less than one)
      const d = now - e.timeOfBeat(b1 + r * per), last = r === reps - 1;
      const s = lerp(1.1, 1, outExpo(clamp(d / 150))) * (1 + (last ? 0.02 * f.amp * f.hb * clamp((d - 350) / 300) : 0));
      e.word(g, sc, w, r % 2 ? 'main' : 'tex', { x: 0, y: 0, s, a: 1 }, null, f);
      e.flush(g);
      const fl = 0.55 * Math.exp(-d / 90);
      if (fl > 0.02) e.put(g, e.spr(sc.st, w.fam, 'sheen', w.t, w.fs, 1), { x: 0, y: 0, s }, fl);
    },
  },
};
for (const [k, v] of Object.entries(MIX_MOVES)) MOVES[k] = { ...v, mix: true };
/* The order the engine tries them in when the app sends no look (the test box, the demo without a song). */
const MIX_ORDER = ['giantname', 'window', 'party', 'cutbar', 'karaoke', 'callresp'];
Object.assign(NEAR, { window: ['party'], party: ['window'], speed: ['party'], karaoke: ['window'], callresp: ['party'],
  giantname: ['window'], cutbar: ['party'], dropmix: ['party'], slice: ['party'], shout: ['party'], chant: ['window'] });

/* Longer slides (more than 12 words) in the Mix. */
/* Where the rows of a poster start: each line of the slide, and a line longer than max letters split in two where the
   singer breathes (a comma, never after a small word), again and again until every row fits. */
function posterStarts(p, max) {
  const starts = [];
  const split = (i, j) => {
    const chars = p.words.slice(i, j).join(' ').length;
    if (chars <= max || j - i < 2) { starts.push(i); return; }
    let at = -1, off = 99;
    for (let k = i + 1; k < j; k++) { const d = Math.abs(p.words.slice(i, k).join(' ').length - chars / 2) - (p.stop[k - 1] ? 6 : 0) + (LEAN.has(bare(p.words[k - 1])) ? 5 : 0); if (d < off) { off = d; at = k; } }
    split(i, at); split(at, j);
  };
  for (const [i, j] of p.ranges) split(i, j);
  return starts;
}
Object.assign(LAYOUTS, {
  /* NAME WALL: the whole lyric as a big poster across almost all of the wall (every row the same width, its key words
     in gold), landing a row per beat, so the words to sing are always the biggest thing; beside it the key words stand
     on their side like the spine of a book, as tall as the wall and full of the picture, with a gold rule between.
     Sideways words read as art, never as the line to sing. */
  namewall: {
    mix: true, fam: 'black',
    layout(e, sc) {
      const p = sc.p, z = sc.zone, keys = keyPhrase(e, p);
      if (!keys) return null;
      const name = keys.join(' ').toLocaleUpperCase('en'), keyset = new Set(keys.map(bare));
      if (name.length > 22) return null;
      // the spine: the key words on their side, as tall as the wall allows
      const m = e.measure(name, 'black'), sfs = Math.min(z.zh * 0.9 / m.w, z.zw * 0.11 / (m.asc + m.desc));
      if (sfs < e.H * 0.06) return null;   // too long to stand on its side: the plain poster instead
      const sw = (m.asc + m.desc) * sfs, gap = z.zw * 0.035, pw = z.zw - sw - gap * 2, ph = z.zh * 0.94;
      // the lyric: of the row lengths that give six rows or fewer, the one with the biggest letters
      let body = null, best = 0, seen = '';
      for (let rc = 14; rc <= 46; rc += 2) {
        const starts = posterStarts(p, rc), sig = starts.join(',');
        if (starts.length > 6 || sig === seen) continue;
        seen = sig;
        const bl = lockup(e, mixToks(e, sc), { fam: 'big', zw: pw, zh: ph, fixed: starts.slice(1), maxRows: 6, lead: 0.16 });
        const fs = bl ? Math.min(...bl.rows.map(r => r.fs)) : 0;
        if (fs > best) { best = fs; body = bl; }
      }
      if (!body || best < e.H * 0.06) return null;
      // spine, rule and poster as one group in the middle of the wall
      const x0 = -(sw + gap + body.w) / 2;
      const spine = { t: name, fs: sfs, fam: 'black', x: x0 + sw / 2, y: 0, w: m.w * sfs, sy: 1, hero: true, i: 0, k: 0, len: m.w * sfs };
      const bx = x0 + sw + gap + body.w / 2;
      const bodyWords = body.words.map(w => ({ ...w, i: 100 + w.i, x: w.x + bx, key: keyset.has(bare(w.t)) }));
      const rule = { x: x0 + sw + gap / 2, len: Math.max(body.h, spine.len) * 0.9 };
      return { words: [spine], spine, body: bodyWords, rule, count: 1, bodyRows: body.rows.length, rows: body.rows, fs: body.fs, w: body.w, h: body.h };
    },
    mixJobs: (e, sc, l) => pairs([l.spine], 'tex').concat(pairs(l.body, w => (w.key ? 'gold' : 'main'))),
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), S = l.spine;
      // the spine rises up beside the lyric a moment after it, full of the picture, and then drifts very slowly
      const ms = now - sc.at - 250;
      if (ms > 0) {
        const rise = (1 - outCubic(ms / 700)) * S.len * 0.2 + Math.sin(now / 1000 * 0.25) * S.fs * 0.05;
        e.word(g, sc, S, 'tex', { x: S.x, y: rise, rot: -Math.PI / 2, s: 1 + 0.01 * f.amp * f.hb, a: smooth(ms / 400) * 0.92 }, null, null);
      }
      e.flush(g);
      // the gold rule grows from its middle
      const r = l.rule, grow = outCubic((now - sc.at - 120) / 420);
      if (grow > 0) {
        const len = r.len * grow, th = Math.max(3, e.H * 0.006), gr = g.createLinearGradient(0, -len / 2, 0, len / 2);
        gr.addColorStop(0, 'rgba(245,194,43,0)'); gr.addColorStop(0.5, 'rgba(245,194,43,0.95)'); gr.addColorStop(1, 'rgba(245,194,43,0)');
        g.save(); g.fillStyle = gr; g.fillRect(r.x - th / 2, -len / 2, th, len); g.restore();
      }
      // the lyric first: its first row at once, then a row on each beat, sliding in from the spine's side
      const b1 = Math.ceil(e.beatAt(sc.at) + 0.35), per = l.bodyRows > 4 ? 0.5 : 1;
      for (const w of l.body) {
        const t0 = w.row === 0 ? sc.at : e.timeOfBeat(b1 + (w.row - 1) * per), m = now - t0;
        if (m < 0) continue;
        const slide = (1 - spring(m / (e.beatMs * 0.8), 0.45)) * w.fs * -0.3;
        e.word(g, sc, w, w.key ? 'gold' : 'main', { x: w.x + slide, y: w.y, s: 1, a: clamp(m / 70) }, null, f);
      }
    },
  },
  /* POSTER: a longer slide as a big poster, a row per line (long lines split at a breath), each row the same width;
     the rows land one per beat and the key word carries the picture. */
  posterlong: {
    mix: true, fam: 'black',
    layout(e, sc) {
      const p = sc.p, z = sc.zone;
      if (p.n > 30) return null;
      const starts = posterStarts(p, 26);
      if (starts.length > 6) return null;
      const l = withHero(e, sc, lockup(e, mixToks(e, sc), { fam: 'black', zw: z.zw * 0.92, zh: z.zh * 0.97, fixed: starts.slice(1), maxRows: 6, lead: 0.12 }));
      if (!l || Math.min(...l.rows.map(r => r.fs)) < e.H * 0.075) return null;
      return l;
    },
    mixJobs: (e, sc, l) => pairs(l.words, mixWho),
    draw(e, g, sc, l, now) {
      const f = e.fx(sc, now), b1 = Math.ceil(e.beatAt(sc.at) + 0.35), last = e.timeOfBeat(b1 + l.rowsN - 2);
      const s = 1 + 0.02 * f.amp * f.hb * clamp((now - last - 300) / 300);
      for (const w of l.words) {
        const t0 = w.row === 0 ? sc.at : e.timeOfBeat(b1 + w.row - 1), m = now - t0;
        if (m < 0) continue;
        e.word(g, sc, w, mixWho(w), { x: w.x * s, y: (w.y + l.fs * 0.3 * (1 - spring(m / (e.beatMs * 0.7), 0.4))) * s, s, a: clamp(m / 60) }, null, f);
      }
    },
  },
});

/* Worship in the Mix: slow, big capitals; the picture inside breathes, nothing hits. */
function mixWorshipLayout(e, sc, fam, extra = {}) {
  const o = { fam, zw: sc.zone.zw * 0.9, zh: sc.zone.zh * 0.9, maxRows: e.wide ? 3 : 4, breaks: sc.p.breaks, hint: sc.p.hint, lead: 0.16, ...extra };
  if (sc.p.n <= 13) return withHero(e, sc, lockup(e, mixToks(e, sc), o));
  // a longer slide: trying every way to break its rows would take too long, so they are cut where the singer breathes,
  // and of the ways that give four rows or fewer, the one with the biggest letters is used (never one small row)
  let best = null, bestFs = 0, seen = '';
  for (let rc = 14; rc <= 46; rc += 2) {
    const st = posterStarts(sc.p, rc), sig = st.join(',');
    if (st.length > Math.max(o.maxRows, 4) || sig === seen) continue;
    seen = sig;
    const l = lockup(e, mixToks(e, sc), { ...o, fixed: st.slice(1), maxRows: 6 });
    const fs = l ? Math.min(...l.rows.map(r => r.fs)) : 0;
    if (fs > bestFs) { bestFs = fs; best = l; }
  }
  return withHero(e, sc, best);
}
const WMIX = {
  /* GLOW WINDOW: every letter full of a warm moving picture; the words come in one after another, softly, and the block breathes. */
  glowwin: {
    layout: (e, sc) => mixWorshipLayout(e, sc, 'black'),
    mixJobs: (e, sc, l) => pairs(l.words, 'tex'),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now), b = 1 + 0.012 * S.br;
      for (const w of l.words) {
        const st = S.eT - w.i * 0.25;
        if (st <= 0) continue;
        const s = b * (1.03 - 0.03 * outCubic(st / 1.4));
        e.word(g, sc, w, 'tex', { x: w.x * s, y: (w.y + (1 - outCubic(st / 1.4)) * w.fs * 0.1) * s, s, a: smooth(st / 0.9) }, null, null);
      }
    },
  },
  /* MAJESTY GOLD: royal serif capitals, widely spaced, in satin gold; a soft light passes through every few seconds
     and the wall comes slowly closer. */
  majgold: {
    layout: (e, sc) => mixWorshipLayout(e, sc, 'serif@0.05', { stack: false, lead: 0.24 }),
    mixJobs: (e, sc, l) => pairs(l.words, 'gold', 'sheen'),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now), z = 1 + 0.04 * smooth(S.sT / 15) + 0.006 * S.br, v = frac(S.t / 7) / 0.28;
      const sweep = v < 1 ? lerp(-e.W * 0.6, e.W * 0.6, smooth(v)) : null;
      for (const w of l.words) {
        const st = S.eT - w.row * 0.6;
        if (st <= 0) continue;
        const T = { x: w.x * z, y: (w.y + (1 - outCubic(st / 1.6)) * w.fs * 0.15) * z, s: z, a: smooth(st / 1.2) };
        e.word(g, sc, w, 'gold', T, null, null);
        if (sweep !== null) e.sweep(g, sc, w, T, sweep, 0.5 * arc(v));
      }
    },
  },
  /* RISING: each row rises from below into its place, crisp, like prayer going up, and floats very gently. */
  risefocus: {
    layout: (e, sc) => mixWorshipLayout(e, sc, 'big'),
    mixJobs: (e, sc, l) => pairs(l.words, mixWho),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now);
      for (const w of l.words) {
        const st = S.eT - w.row * 0.6;
        if (st <= 0) continue;
        const T = { x: w.x, y: w.y + (1 - outCubic(st / 2.2)) * sc.zone.h * 0.18 + Math.sin(S.t * 0.4 + w.row) * w.fs * 0.015, s: 1, a: smooth(st / 1) };
        e.word(g, sc, w, mixWho(w), T, null, null);
      }
    },
  },
  /* NAME LOCKUP (Worship, 3.12): the same block as the Praise lockup, the name in the display serif and full of the
     picture, the other words in white beside it. The words come softly in reading order, the name last, then the wall
     comes very slowly closer. */
  holymix: {
    layout: (e, sc) => nameLockup(e, sc, 'serif@0.03', 'big'),
    mixJobs: (e, sc, l) => pairs(l.words, w => (w.name || wOnly(e) ? 'tex' : 'main')),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now), z = 1 + 0.02 * smooth(S.sT / 15), order = l.words.slice().sort((a, b) => a.i - b.i);
      order.forEach((w, n) => {
        const st = S.eT - n * 0.35 - (w.name ? 0.3 : 0);
        if (st <= 0) return;
        e.word(g, sc, w, w.name || wOnly(e) ? 'tex' : 'main', { x: w.x * z, y: (w.y + (1 - outCubic(st / 1.6)) * w.fs * 0.06) * z, s: z, a: smooth(st / 0.9) }, null, null);
      });
    },
  },
};
/* A word or a short phrase sung again and again at the start or the end of a slide ("Ah ah ah", "Holy, holy, holy",
   "Yes Lord, yes Lord"): [from, to) of its words, or null. Words that merely come back inside a sentence ("my hope...
   my light, my song") do not count. The server finds it the same way (repeat_run). */
function repeatRun(B) {
  const n = B.length, same = (i, j, L) => { for (let q = 0; q < L; q++) if (B[i + q] !== B[j + q]) return false; return true; };
  let best = null;
  for (let L = 1; L <= 3; L++) {
    let k = 1;
    while ((k + 1) * L <= n && same(0, k * L, L)) k++;
    if (k >= 2 && (!best || k * L > best[1] - best[0])) best = [0, k * L];
    k = 1;
    while ((k + 1) * L <= n && same(n - L, n - (k + 1) * L, L)) k++;
    if (k >= 2 && (!best || k * L > best[1] - best[0])) best = [n - k * L, n];
  }
  return best;
}
/* Worship looks of 3.7. Calm, big capitals: every word is readable within about half a second ("fast in", the arrival
   clock S.eT), and the look lives slowly after that ("slow life", real time S.sT). With Worship letters only, every one
   carries the picture inside its letters. */
const wOnly = e => e.cfg.dimWall !== false && e.cfg.wDark !== false;
const wFill = (e, w) => (wOnly(e) ? 'tex' : w.hero ? 'gold' : 'main');
const wWho = e => w => wFill(e, w);
const wSeed = (sc, i) => frac(Math.sin((i + 1) * 12.9898 + (sc.seed % 1000) * 78.233) * 43758.5453);
Object.assign(WMIX, {
  /* BREATH: the whole line is there softly at once; each word lights up as it is sung, at a calm singing pace,
     and the line glows when its last word has been sung. */
  breath: {
    layout: (e, sc) => mixWorshipLayout(e, sc, 'big'),
    mixJobs: (e, sc, l) => pairs(l.words, 'main', wWho(e)),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now);
      if (!sc.sungAt) {   // when each word is sung: 1.7 syllables a second from the start of the slide
        let t = 0.15;
        sc.sungAt = new Map();
        for (const w of l.words.slice().sort((a, b) => a.k - b.k)) { sc.sungAt.set(w.k, t); t += Math.max(1, sylOf(w.t)) / 1.7; }
        sc.sungEnd = t;
      }
      const ready = smooth(S.eT / 1.2), done = smooth((S.sT - sc.sungEnd) / 0.8);
      for (const w of l.words) {
        const at = sc.sungAt.get(w.k), lit = smooth((S.sT - at) / 0.45);
        const T = { x: w.x, y: w.y + (1 - outCubic((S.sT - at) / 0.9)) * w.fs * 0.035, s: 1 + 0.012 * done * S.br, a: 1 };
        if (lit < 1) e.word(g, sc, w, 'main', { ...T, a: ready * 0.45 * (1 - lit) }, null, null);
        if (lit > 0) e.word(g, sc, w, wFill(e, w), { ...T, a: ready * lit }, null, null);
      }
    },
  },
  /* DAWN: a band of light crosses the line and leaves every word lit from behind with a warm glow; a soft light
     passes again every nine seconds. */
  dawn: {
    layout: (e, sc) => mixWorshipLayout(e, sc, 'display'),
    mixJobs: (e, sc, l) => pairs(l.words, wWho(e), 'sheen'),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now), x0 = -l.w / 2 - e.W * 0.06, x1 = l.w / 2 + e.W * 0.06;
      const sx = lerp(x0, x1, smooth(S.eT / 2.4)), z = 1 + 0.03 * smooth(S.sT / 15);
      const again = frac((S.sT - 1.5) / 9), sx2 = S.sT > 1.5 && again < 0.3 ? lerp(x0, x1, smooth(again / 0.3)) : null;
      const Ts = [];
      for (const w of l.words) {
        const passed = smooth((sx - (w.x - w.w / 2)) / Math.max(1, w.w * 0.8));
        const T = { x: w.x * z, y: w.y * z, s: z, a: passed };
        e.word(g, sc, w, wFill(e, w), T, null, null);
        Ts.push([w, T]);
      }
      e.flush(g);
      for (const [w, T] of Ts) {
        e.sweep(g, sc, w, T, sx, 0.4 * (1 - smooth(S.eT / 2.4)));
        if (sx2 !== null) e.sweep(g, sc, w, T, sx2, 0.3 * arc(again / 0.3));
      }
    },
  },
  /* BOW: the words come down softly into place, row after row, like bowing; then the line sinks very slowly. */
  bow: {
    layout: (e, sc) => mixWorshipLayout(e, sc, 'serif@0.04', { lead: 0.22 }),
    mixJobs: (e, sc, l) => pairs(l.words, wWho(e)),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now), sink = 0.025 * smooth(S.sT / 16);
      for (const w of l.words) {
        const st = S.eT - w.row * 0.45, drop = (1 - outCubic(st / 2.2)) * w.fs * 0.45;
        if (st <= 0) continue;
        const s = 1.03 - 0.03 * outCubic(st / 2.2);
        e.word(g, sc, w, wFill(e, w), { x: w.x * s, y: (w.y - drop + sink * w.fs * 2) * s, s, a: smooth(st / 1.1) }, null, null);
      }
    },
  },
  /* LIFT: every word rises from below on its own, like lanterns let go, and keeps floating gently upward. */
  lift: {
    layout: (e, sc) => mixWorshipLayout(e, sc, 'big'),
    mixJobs: (e, sc, l) => pairs(l.words, wWho(e)),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now), drift = 0.04 * smooth(S.sT / 16);
      for (const w of l.words) {
        const st = S.eT - w.k * 0.18;
        if (st <= 0) continue;
        const rise = (1 - outCubic(st / 2.4)) * w.fs * 0.6, bob = Math.sin(S.t * 0.6 + w.k * 1.7) * w.fs * 0.012;
        const T = { x: w.x, y: w.y + rise + bob - drift * w.fs, s: 1, a: smooth(st / 1.1) };
        e.word(g, sc, w, wFill(e, w), T, null, null);
      }
    },
  },
  /* DEPTH: the name of God (or the strongest word) is there at once, a little closer; the rest of the line comes forward
     a moment later, and the two drift apart very slowly, like a camera moving. Crisp, no blur. */
  depth: {
    layout: (e, sc) => mixWorshipLayout(e, sc, 'black'),
    mixJobs: (e, sc, l) => pairs(l.words, wWho(e)),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now), sway = Math.sin(S.t * 0.13) * e.W * 0.006, near = 1 + 0.03 * smooth(S.sT / 12), far = 1 - 0.012 * smooth(S.sT / 12);
      for (const w of l.words) {
        if (w.hero) {
          const s = near * (1.04 - 0.04 * outCubic(S.eT / 1.5));
          e.word(g, sc, w, wFill(e, w), { x: w.x * s + sway, y: w.y * s, s, a: smooth(S.eT / 1) }, null, null);
          continue;
        }
        const st = S.eT - 0.6, s = far * (0.96 + 0.04 * outCubic(st / 1.6));
        if (st > 0) e.word(g, sc, w, wFill(e, w), { x: w.x * s - sway * 0.4, y: w.y * s, s, a: smooth(st / 1) }, null, null);
      }
    },
  },
  /* GLORY: a thin gold line above and below the words draws out from the middle, and the words are written in from
     left to right, row after row, crisp; then the wall comes very slowly closer. */
  cloud: {
    layout: (e, sc) => mixWorshipLayout(e, sc, 'display'),
    mixJobs: (e, sc, l) => pairs(l.words, wWho(e)),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now), z = 1 + 0.03 * smooth(S.sT / 15);
      // the gold lines
      const grow = outCubic(S.eT / 1.6), half = (l.w / 2 + l.fs * 0.5) * grow * z, th = Math.max(3, e.H * 0.005);
      if (half > 1) {
        const gr = g.createLinearGradient(-half, 0, half, 0);
        gr.addColorStop(0, 'rgba(245,194,43,0)'); gr.addColorStop(0.5, 'rgba(245,194,43,0.95)'); gr.addColorStop(1, 'rgba(245,194,43,0)');
        g.save(); g.fillStyle = gr;
        for (const y of [-l.h / 2 - l.fs * 0.3, l.h / 2 + l.fs * 0.25]) g.fillRect(-half, y * z - th / 2, half * 2, th);
        g.restore();
      }
      // the words, written in left to right: each row is uncovered across its width
      const rows = l.rows || [];
      for (const w of l.words) {
        const r = rows[w.row] || { w: l.w }, st = S.eT - 0.3 - w.row * 0.55;
        if (st <= 0) continue;
        const left = -r.w / 2, edge = left + r.w * outCubic(st / 1.3), cut = clamp((edge - (w.x - w.w / 2)) / Math.max(1, w.w));
        if (cut <= 0) continue;
        e.word(g, sc, w, wFill(e, w), { x: w.x * z, y: w.y * z, s: z, a: 1, cut: cut < 1 ? cut : undefined }, null, null);
      }
    },
  },
  /* ENGRAVED: hymn-like ivory capitals carved like stone, the names in gold; the wall comes slowly closer and a
     soft light passes over the name now and then. */
  engraved: {
    layout: (e, sc) => mixWorshipLayout(e, sc, 'serif@0.06', { stack: false, lead: 0.24 }),
    mixJobs: (e, sc, l) => pairs(l.words, w => (wOnly(e) ? 'tex' : w.hero ? 'gold' : 'engrave'), w => (w.hero ? 'sheen' : null)),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now), z = 1 + 0.035 * smooth(S.sT / 18), v = frac((S.sT - 2) / 11) / 0.25;
      const sx = S.sT > 2 && v < 1 ? lerp(-e.W * 0.6, e.W * 0.6, smooth(v)) : null, Ts = [];
      for (const w of l.words) {
        const st = S.eT - w.row * 0.4;
        if (st <= 0) continue;
        const T = { x: w.x * z, y: (w.y + (1 - outCubic(st / 1.6)) * w.fs * 0.08) * z, s: z, a: smooth(st / 1.1) };
        e.word(g, sc, w, wOnly(e) ? 'tex' : w.hero ? 'gold' : 'engrave', T, null, null);
        if (w.hero) Ts.push([w, T]);
      }
      e.flush(g);
      if (sx !== null) for (const [w, T] of Ts) e.sweep(g, sc, w, T, sx, 0.5 * arc(v));
    },
  },
  /* ANSWER ROW: like a church answering. A word or short phrase sung again and again at the start or the end of the
     slide ("Ah ah ah", "Hallelujah, hallelujah", "Holy, holy, holy") stands in its own gold row and stamps in one after
     another, like voices answering; the rest of the slide stands big and clear in the other row. The words keep their
     order: the row sung first stands first. A slide without such a repeat is shown whole, in order. */
  echo: {
    layout(e, sc) {
      const z = sc.zone, toks = mixToks(e, sc), run = repeatRun(toks.map(t => bare(t.t)));
      if (!run || run[1] - run[0] >= toks.length) {
        const l = mixWorshipLayout(e, sc, 'big');
        return l && { ...l, words: l.words.map(w => ({ ...w, tier: 'call' })), ansN: 0 };
      }
      const ans = toks.slice(run[0], run[1]), call = toks.slice(0, run[0]).concat(toks.slice(run[1]));
      const first = run[0] === 0;   // the row sung first stands first
      const A = lockup(e, ans.map((t, k) => ({ ...t, i: k })), { fam: 'big@0.06', zw: z.zw * 0.8, zh: z.zh * 0.3, maxRows: 2, lead: 0.12, stack: false });
      const C = withHero(e, sc, lockup(e, call.map((t, k) => ({ ...t, i: k })), { fam: 'big', zw: z.zw * 0.9, zh: z.zh * 0.55, maxRows: 2, lead: 0.12 }));
      if (!A || !C) return null;
      const gap = z.zh * 0.07, total = A.h + C.h + gap, top = -total / 2;
      const ay = first ? top + A.h / 2 : top + C.h + gap + A.h / 2, cy = first ? top + A.h + gap + C.h / 2 : top + C.h / 2;
      const words = C.words.map(w => ({ ...w, y: w.y + cy, tier: 'call' })).concat(A.words.map((w, k) => ({ ...w, y: w.y + ay, tier: 'ans', n: k })));
      return { words, count: toks.length, ansN: A.words.length, first, h: total, w: Math.max(A.w, C.w), fs: C.fs };
    },
    mixJobs: (e, sc, l) => pairs(l.words, w => (w.tier === 'ans' ? 'gold' : wFill(e, w))),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now), pace = 0.42;   // seconds between the answers, about the pace they are sung
      // the call: big and clear at once (after the answers when the answers come first)
      const callAt = l.first ? l.ansN * pace * 0.6 : 0;
      for (const w of l.words) {
        if (w.tier !== 'call') continue;
        const st = S.sT - callAt;
        if (st > 0) e.word(g, sc, w, wFill(e, w), { x: w.x, y: w.y + (1 - outCubic(st * 3 / 1.4)) * w.fs * 0.06, s: 1, a: smooth(st * 3 / 1.1) }, null, null);
      }
      e.flush(g);
      // the answers stamp in one by one, then breathe together very slightly
      const ansAt = l.first ? 0.05 : 0.35;
      for (const w of l.words) {
        if (w.tier !== 'ans') continue;
        const st = S.sT - ansAt - w.n * pace;
        if (st <= 0) continue;
        const s = (1.18 - 0.18 * outCubic(st / 0.22)) * (1 + 0.012 * S.br * smooth(S.sT - ansAt - l.ansN * pace));
        e.word(g, sc, w, 'gold', { x: w.x * 1, y: w.y, s, a: clamp(st / 0.08) }, null, null);
      }
    },
  },
});
Object.assign(WMIX, {
  /* HOLY NAME (3.12, Worship): a line that is only a name ("Jesus, Jesus") is a holy moment. The wall goes almost
     black in deep night blue; the name stands once, large, in the display serif, white, with a crisp light edge (no
     fog). When the app says so (at most once a part of the song, once a minute), one thin bolt of lightning strikes far
     behind it and the letters catch its light, then a second, smaller flicker. Each time the name is sung again, the
     light passes through it once more. */
  holyname: {
    layout(e, sc) {
      const t = sc.p.words.join(' '), z = sc.zone, m = e.measure(t, 'holy');
      const fs = Math.min(z.zh * 0.74 / (m.asc + m.desc), z.zw * 0.86 / m.w);
      return { words: [{ t, i: 0, k: 0, x: 0, y: 0, fs, w: m.w * fs, fam: 'holy', sy: 1, hero: true, row: 0 }], count: 1, fs, w: m.w * fs, h: (m.asc + m.desc) * fs };
    },
    mixJobs: (e, sc, l) => pairs(l.words, 'holy', 'sheen'),
    draw(e, g, sc, now) {
      const l = sc.layout || (sc.layout = this.layout(e, sc));
      if (!l) return;
      const S = wMoment(e, sc, now), w = l.words[0], M = sc.moment || { reps: 1 };
      const per = Math.max(0.9, w.t.split(' ').reduce((a, x) => a + sylOf(x), 0) / 1.7 + 0.3);
      let flash = 0, pulse = 0, far = 0;
      for (let r = 1; r < M.reps; r++) {                      // sung again: the light passes through once more
        const t = S.sT - r * per;
        if (t >= 0 && t < 1.2) { flash = Math.max(flash, 0.3 * Math.exp(-t * 4)); pulse = Math.max(pulse, 0.012 * Math.exp(-t * 3)); }
      }
      if (M.storm) {                                          // the strike, then a smaller flicker (two flashes in 0.4 s)
        for (const [at, k] of [[0.6, 0.85], [1.0, 0.45]]) {
          const t = S.sT - at;
          if (t >= 0 && t < 0.9) flash = Math.max(flash, k * Math.exp(-t * 7));
          if (t >= 0 && t < 0.2) { g.save(); g.translate(-sc.zone.cx, -sc.zone.cy); e.bolt(g, sc.seed + at * 1000, k * (1 - t / 0.2), false); g.restore(); }
        }
      } else {                                                // 3.12.3: the name again later in the song: thunder far away,
        for (const [at, k] of [[2.0, 0.6], [2.25, 0.3]]) {    // no bolt, only the clouds lit twice once the wall is dark, and the name catching it
          const t = S.sT - at;
          if (t >= 0 && t < 0.6) { const v = k * Math.exp(-t * 8); far = Math.max(far, v); flash = Math.max(flash, 0.35 * v); }
        }
        if (far > 0.01) { g.save(); g.translate(-sc.zone.cx, -sc.zone.cy); e.skyGlow(g, sc.seed, far); g.restore(); }
      }
      // 3.15.1: while the name is held, the light far away comes back now and then, softly: every 7 to 11 s (never on
      // a set count, like a real storm far off), from either side of the sky, about half as bright as the first, and
      // the name catches only a little of it
      for (let i = 0, at = (M.storm ? 1.6 : 2.85) + 5.5; at <= S.sT && i < 60; i++) {
        const t = S.sT - at;
        if (t < 0.85) {
          let v = 0;
          for (const [d, k] of [[0, 0.3], [0.24, 0.14]]) { const u = t - d; if (u >= 0 && u < 0.6) v = Math.max(v, k * Math.exp(-u * 8)); }
          if (v > 0.01) { g.save(); g.translate(-sc.zone.cx, -sc.zone.cy); e.skyGlow(g, sc.seed + 1 + i * 7919, v); g.restore(); flash = Math.max(flash, 0.25 * v); }
        }
        const h = Math.sin((sc.seed + i * 31.7) * 12.9898) * 43758.5453;
        at += 7 + 4 * (h - Math.floor(h));
      }
      const s = (1.03 - 0.03 * outCubic(S.sT / 1.8)) * (1 + 0.02 * smooth(S.sT / 14)) * (1 + pulse);
      // with the thunder: the wall goes dark, the name glimmers in it, and on the strike (0.6 s) it stands full white;
      // without, it fades up
      const a = M.storm ? (S.sT < 0.6 ? 0.22 * smooth((S.sT - 0.25) / 0.35) : 1) : smooth(S.sT / 0.9);
      e.word(g, sc, w, 'holy', { x: 0, y: 0, s, a }, null, null);
      e.flush(g);
      if (flash > 0.01) e.put(g, e.spr(sc.st, w.fam, 'sheen', w.t, w.fs, 1), { x: 0, y: 0, s }, flash * (M.storm ? 1 : a));
    },
  },
});
for (const [k, v] of Object.entries(WMIX)) WORSHIP[k] = { ...v, mix: true };
const MIX_NAMES = new Set([...Object.keys(MIX_MOVES), 'namewall', 'posterlong', ...Object.keys(WMIX)]);


/* ---------- engine ---------- */

class Engine {
  constructor(width, height) {
    this.cfg = { bpm: 120, anchor: 0, feel: 'straight', energy: 'auto', pattern: 'auto', layout: 'auto', style: 'auto', font: 'auto',
      big: true, top: true, palette: 'gold', topSize: 68, bigScale: 1, width, height, names: [], family: 'mix', theme: 'auto' };
    this.pal = PALETTES.gold;
    this.names = new Set();
    this.probe = new OffscreenCanvas(8, 8).getContext('2d');
    this.sprites = new Map();
    this.layouts = new Map();
    this.mcache = new Map();
    this.tiles = null;
    this.scene = null;
    this.prev = null;
    this.slide = null;
    this.slideId = null;
    this.text = null;
    this.top = null;
    this.topPrev = null;
    this.jobs = null;
    this.setSize(width, height);
    loadFonts();
  }

  setSize(w, h) {
    this.W = w; this.H = h;
    this.k = Math.min(w / 1920, h / 1080);
    this.sprites.clear(); this.layouts.clear();
    this.topDirty = true; this.restart = true; this.jobs = null;
  }

  setConfig(cfg) {
    const old = this.cfg;
    this.cfg = { ...old, ...cfg };
    const c = this.cfg;
    learnLoopPic(c);
    this.names = new Set((c.names || []).map(bare));
    if (c.width !== this.W || c.height !== this.H) this.setSize(c.width, c.height);
    if (c.palette !== old.palette || String(c.names) !== String(old.names)) { this.sprites.clear(); this.tiles = null; }
    if (['palette', 'bigScale', 'topSize', 'top', 'style', 'font', 'pattern', 'layout', 'energy', 'family', 'theme'].some(k => c[k] !== old[k]) || String(c.names) !== String(old.names)) {
      this.layouts.clear(); this.topDirty = true; this.restart = true; this.jobs = null;
    }
    this.pal = PALETTES[c.palette] || PALETTES.gold;
  }

  /* 3.12: what shows for the slide up now. The slide may say (Worship: verses on the top line, choruses big), otherwise
     the Big lyrics and Top line switches do. */
  get bigOn() { const s = this.slide && this.slide.shows; return s ? !!s.big : !!this.cfg.big; }
  get topOn() { const s = this.slide && this.slide.shows; return s ? !!s.top : !!this.cfg.top; }

  setSlide(slide, now) {
    if (!slide || slide.id === this.slideId) return;
    const wasTop = this.topOn, wasBig = this.bigOn;
    this.slideId = slide.id;
    this.slide = slide;
    const text = clean(slide.text);
    if (text !== this.text) {
      // the old top line fades: slowly at the end of a section (like the end of a film), a little slower when the big
      // lyrics take over from it, otherwise at once
      const dur = slide.end ? 1800 : wasTop && !this.topOn ? 380 : 150;
      this.topPrev = this.top && this.top.sp ? { sp: this.top.sp, at: now, dur, show: wasTop } : null;
      // when the top line takes over from the big lyrics, it waits a moment for them to go
      this.top = text ? { text, at: now, sp: null, wait: wasBig && !this.bigOn ? 220 : 0 } : null;
      this.text = text;
    }
    this.begin(now);
  }

  begin(now) {
    const v0 = this.veilAt(now), old = this.scene;
    // 3.12 smart change: the next slide says nearly the same thing ("NUMBER 1" -> "NUMBER 2"): the words both share stay
    // where they are, and only the difference leaves and arrives
    const mo = this.morphFor(old, this.slide, now);
    if (mo) {
      old.only = mo.oldKs; old.outAt = now; old.outDur = mo.dur; old.roll = mo.roll;
      this.prev = { scene: old, at: now, tk: null, morph: mo.dur + 60 };
      this.scene = mo.sc;
      this.jobs = null;
      this.vfrom = { v: v0, at: now, span: 400 };
      return;
    }
    // worship to worship: one of the worship transitions (WT); a worship slide that is cleared simply dissolves
    const s = this.slide, ws = !!(old && worshipy(old)), tk = ws && s && s.mode === 'worship' && clean(s.text || '')
      ? wtPick(this.cfg, old, s, hash((s.id | 0) + '|' + clean(s.text || ''))) : null;
    // only a slide that was showing big leaves as big lyrics; the end of a section fades it out slowly, like a film ending
    if (old && old.shownBig !== false) this.prev = s && s.end ? { scene: old, at: now, tk: null, end: 2200 } : { scene: old, at: now, tk: tk || (ws ? 'dissolve' : null) };
    else if (old) this.prev = null;
    const leaving = this.prev && now - this.prev.at < prevDur(this.prev);
    // worship slides take their time: the old one fades longer, and the new one waits for it
    const gap = tk ? WT[tk].gap : this.prev && (this.prev.scene.worship || (this.slide && this.slide.mode === 'worship')) ? W_GAP
      : this.prev && this.prev.scene.st === 'mix' ? 50 : ENTER_GAP;
    this.scene = this.slide ? this.plan(this.slide, leaving ? now + gap : now) : null;
    if (this.scene) {
      this.scene.src = s; this.scene.tk = tk; this.scene.shownBig = this.bigOn;
      this.scene.tin = tk && WT[tk].in ? { at: now, dur: WT[tk].dur } : null;
    }
    this.jobs = null;
    // the veil glides from where it is now to what the new slide wants: quickly in Praise, slowly in Worship, and
    // slower still when worship lyrics are cleared and the wall lights up again
    const hn = this.scene && this.scene.name === 'holyname';
    this.vfrom = { v: v0, at: now, span: hn ? (this.scene.moment && this.scene.moment.storm ? 600 : 1200) : worshipy(this.scene) ? 1200 : worshipy(old) ? 2200 : 260 };
  }

  /* 3.12 SMART CHANGE. When the new slide shares its start or its end with the one up now, and only a few words differ
     ("Number 1" -> "Number 2", "Na you be my Jehovah" -> "Na you be my Provider", "Holy" -> "Holy, holy"), it keeps the
     same look and the same clock, the shared words glide to their new places (they hardly move), the old words that
     differ leave and the new ones arrive: numbers roll like a counter, other words stamp in (Praise) or melt in
     (Worship). Returns the new scene with its plan, or null for an ordinary change. */
  morphFor(old, s, now) {
    if (!old || !s || s.end || !s.text || old.lineMode || !old.layout || !old.p || old.shownBig === false) return null;
    if (!MORPH_LOOKS.has(old.name) || worshipy(old) !== (s.mode === 'worship') || (old.src && old.src.song) !== s.song) return null;
    if ((s.look || '') !== (old.look || '')) return null;     // the app asked for another look (a new part): an ordinary change
    const pn = slideOf(clean(s.text));
    if (!pn || s.lines || pn.n > 12 || old.p.n > 12 || pn.tier !== 'big' && !worshipy(old)) return null;
    // the words both slides share, in order (the longest common run of words, gaps allowed): "You are holy, you are
    // holy" to "You are worthy, you are worthy" keeps four words and changes two
    const A = old.p.words.map(mkey), B = pn.words.map(mkey), nA = A.length, nB = B.length;
    const L = Array.from({ length: nA + 1 }, () => new Array(nB + 1).fill(0));
    for (let i = nA - 1; i >= 0; i--) for (let j = nB - 1; j >= 0; j--) L[i][j] = A[i] === B[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    const oldOf = new Map(), keptOld = new Set();
    for (let i = 0, j = 0; i < nA && j < nB;) {
      if (A[i] === B[j]) { oldOf.set(j, i); keptOld.add(i); i++; j++; } else if (L[i + 1][j] >= L[i][j + 1]) i++; else j++;
    }
    const shared = oldOf.size, cutA = nA - shared, cutB = nB - shared;
    if (!shared || (!cutA && !cutB) || cutA > 3 || cutB > 3) return null;
    const changed = A.filter((_, i) => !keptOld.has(i)).concat(B.filter((_, j) => !oldOf.has(j))), roll = changed.length > 0 && changed.every(isNumberWord);
    if (!roll && shared < 0.4 * Math.max(A.length, B.length)) return null;
    if (nameMoment(this, pn)) return null;                    // a name moment has its own look
    const sc = this.plan({ ...s, look: old.name, lines: null }, now);
    if (!sc || sc.name !== old.name || sc.lineMode) return null;
    sc.layout = sc.worship ? WORSHIP[sc.name].layout(this, sc) : this.look(sc).layout(this, sc);
    if (!sc.layout || !sc.layout.words.every(w => w.k !== undefined)) return null;
    const oldAt = new Map(old.layout.words.map(w => [w.k, w])), map = new Map(), fresh = new Set();
    for (const w of sc.layout.words) {
      const o = oldOf.has(w.k) ? oldAt.get(oldOf.get(w.k)) : null;
      if (!o) { fresh.add(w.k); continue; }
      const r = o.fs / w.fs;
      if (r < 0.6 || r > 1.6) return null;                    // the shared words would change too much: an ordinary change
      map.set(w.k, { ox: o.x, oy: o.y, r });
    }
    const oldKs = new Set(old.layout.words.filter(w => !keptOld.has(w.k)).map(w => w.k));
    const ws = !!sc.worship, dur = ws ? 700 : 260;
    sc.at = old.at; sc.src = s; sc.tk = null; sc.tin = null; sc.shownBig = this.bigOn;
    sc.morph = { at: now, dur, map, fresh, roll, ws, delay: ws ? 150 : 50 };
    // the new words' pictures are made now, so no shared word ever blinks while its new picture is drawn
    for (const j of this.jobsFor(sc)) this.spr(...j, Infinity);
    return { sc, oldKs, dur, roll };
  }

  /* What a slide will look like: its look, energy and style. Nothing here depends on earlier slides. */
  plan(slide, at) {
    const p = slideOf(clean(slide.text || ''));
    if (!p) return null;
    const c = this.cfg;
    const level = clamp(c.energy !== 'auto' ? +c.energy : Number.isFinite(slide.level) ? slide.level : this.autoLevel(), 0, 4);
    const st = c.style !== 'auto' && STYLES[c.style] ? c.style : STYLES[slide.style] ? slide.style : 'bold';
    const sc = { p, level, st, at, id: slide.id | 0, seed: hash((slide.id | 0) + '|' + p.words.join(' ')), zone: this.zone, layout: null };
    sc.look = slide.look || '';   // the look the app chose for this slide, from the song, the section and the music
    // the picture inside the letters: chosen here, or by the app for the song and the part of it
    // 3.14.2: while a loop with its own picture plays (Gangan, or one the app made), its colours go with it too, not only the picture
    sc.theme = THEMES[c.loopTheme] ? c.loopTheme : THEMES[c.theme] ? c.theme : THEMES[slide.theme] ? slide.theme : 'nebula';
    // a long slide, line by line: one line big at a time (on the bar in Praise, slowly in Worship); the full slide stays small on top
    const lm = slide.lines;
    if (lm && +lm.every > 0 && p.ranges.length >= 2) {
      sc.lineMode = { every: +lm.every, unit: lm.unit === 'sec' ? 'sec' : 'bars', look: lm.look || '' };
      sc.lineTexts = p.ranges.map(([i, j]) => p.orig.slice(i, j).join(' '));
      sc.lineStarts = lineStarts(sc.lineTexts, sc.lineMode.unit, +lm.total || +lm.every * sc.lineTexts.length, slide.mode === 'worship');
      sc.slide = slide;
      sc.name = 'lines';
      sc.fam = 'big'; sc.text = p.words;
      return sc;
    }
    // 3.12: a line that is only a name of God gets its own moment (the name once): Holy in Worship, the Chant in Praise
    const nm = (slide.mode === 'worship' ? c.wlook : c.pattern) === 'auto' ? nameMoment(this, p) : null;
    if (nm) {
      sc.p = slideOf(nm.words.join(' '));
      sc.moment = { reps: nm.reps, storm: !!(slide.moment && slide.moment.storm) };
      sc.text = sc.p.words; sc.st = 'mix';
      if (slide.mode === 'worship') { sc.worship = true; sc.name = 'holyname'; sc.fam = 'holy'; sc.lines = [sc.p.words.join(' ')]; }
      else { sc.name = 'chant'; sc.fam = 'poster'; }
      return sc;
    }
    if (slide.mode === 'worship') {
      // Worship has its own looks: slow, big capitals that swell with the music instead of hitting beats
      sc.worship = true;
      sc.name = WORSHIP[c.wlook] ? c.wlook : WORSHIP[sc.look] ? sc.look : c.family === 'mix' ? 'glowwin' : 'majesty';
      sc.lines = p.ranges.map(([i, j]) => p.orig.slice(i, j).join(' ').toLocaleUpperCase('en'));
      sc.fam = 'big'; sc.text = p.words;
      if (WORSHIP[sc.name].mix) sc.st = 'mix';
      return sc;
    }
    sc.fam = this.famFor(st, p.tier === 'long' ? 'body' : 'big');
    // the big lyrics are always in capitals, long slides too
    sc.text = p.tier === 'long' ? p.orig.map(w => w.toLocaleUpperCase('en')) : p.words;
    if (p.tier !== 'big' && (c.family === 'mix' || MIX_NAMES.has(sc.look) || MIX_NAMES.has(c.layout))) sc.st = 'mix';
    sc.name = this.director(sc);
    if (MIX_NAMES.has(sc.name)) { sc.st = 'mix'; sc.fam = this.look(sc).fam || 'black'; }
    return sc;
  }

  /* The chosen font, or the style's own. */
  famFor(st, kind) { const f = this.cfg.font; return f && f !== 'auto' && FONTS[f] ? f : (STYLES[st] || STYLES.bold)[kind]; }

  autoLevel() { const b = this.cfg.bpm; return b < 88 ? 0 : b < 108 ? 1 : b < 124 ? 2 : 3; }

  /* Chooses the pattern or layout. Consecutive slides take turns, so the wall keeps changing. */
  director(sc) {
    const p = sc.p, c = this.cfg, turn = sc.id + (sc.seed % 5);
    if (p.tier === 'big') {
      if (c.pattern !== 'auto' && MOVES[c.pattern]) for (const n of [c.pattern, ...(NEAR[c.pattern] || [])]) if (MOVES[n].fits(this, p)) return n;
      if (MOVES[sc.look] && MOVES[sc.look].fits(this, p)) return sc.look;
      if (c.family === 'mix') {
        const list = MIX_ORDER.filter(n => sc.level >= MOVES[n].lo && sc.level <= MOVES[n].hi && MOVES[n].fits(this, p));
        return list.length ? list[mod(turn, list.length)] : 'window';
      }
      let list = ORDER.filter(n => sc.level >= MOVES[n].lo && sc.level <= MOVES[n].hi && MOVES[n].fits(this, p));
      if (list.includes('shout')) list = list.concat('shout');
      if (!list.length) list = [sc.level === 0 ? 'rise' : 'drum'];
      return list[mod(turn, list.length)];
    }
    const order = ['columns', 'ribbons', 'hero'], start = mod(turn, 3);
    const first = c.layout !== 'auto' && LAYOUTS[c.layout] ? [c.layout] : LAYOUTS[sc.look] ? [sc.look] : [];
    const tries = first.concat(c.family === 'mix' || sc.st === 'mix' ? ['posterlong', 'namewall', 'build', 'hero'] : order.slice(start).concat(order.slice(0, start)));
    for (const n of tries) {
      const l = LAYOUTS[n].layout(this, sc);
      if (l) { sc.layout = l; return n; }
    }
    sc.layout = LAYOUTS.plain.layout(this, sc);
    return 'plain';
  }

  get wide() { return this.W / this.H > 2.2; }

  /* ----- the music, as heard by the app (music.py), about four times a second ----- */
  setMusic(m) {
    if (!m || (this.mus && m.t === this.mus.t)) return;
    // glide from where we are to the new value, so the swell never steps (every drawing worker does the same)
    const from = m.t ? this.energyAt(m.t) : null;
    // total silence means no input is connected: the looks then behave as when the app is not listening
    this.mus = { on: !!(m.ok && m.on && !m.silent), from: from ?? (m.energy || 0), to: m.energy || 0, t: m.t || 0, quiet: !!m.quiet };
    // the band (heard by scenes.py): its scene, where in the bar the drummer plays, and its big moments
    const was = this.band;
    this.band = m.scene ? { scene: m.scene, family: m.family || '', since: m.sceneSince || 0, pattern: m.pattern || {},
      moments: m.moments || [], hat: (m.rates && m.rates.hat) || 0,
      was: was && was.scene !== m.scene ? was.scene : was ? was.was : '' } : null;
  }

  /* The band moves the words: how much bigger, and how far, right now. Nothing moves when the app is not hearing the
     band or "Effects follow the band" is off. Praise hits ON the predicted beat where the drummer plays (the pattern
     learned from the last bars), so it is never late; the drop and the slam react to what was heard. Worship only
     grows slowly with the swell: nothing fast, no glow. Every drawing worker gets the same answer for the same time. */
  bandMove(now, sc) {
    const B = this.band, none = { s: 1, dx: 0, dy: 0 };
    if (!B || !this.mus || !this.mus.on || this.cfg.rsFx === false || !sc) return none;
    const since = now - B.since;
    if (sc.worship) {
      const f = this.energyAt(now) ?? 0.5;
      const size = name => ({ Swell: 1 + 0.04 * f, 'Cry-out': 1.05 }[name] || 1);
      return { s: lerp(size(B.was), size(B.scene), smooth(since / 1500)), dx: 0, dy: 0 };
    }
    const gain = { Jubilation: 1.4, Peak: 1.2, Build: 1.1, Groove: 1, Breakdown: 0.2, Stop: 0 }[B.scene] ?? 1;
    const e8 = this.beatAt(now) * 2, cur = mod(Math.floor(e8), 8), ph = frac(e8);
    const env = Math.exp(-(ph * this.beatMs / 2) / 90);   // up on the hit, gone in about a tenth of a second
    const P = B.pattern || {};
    let kick = (P.kick || [])[cur] || 0;
    if (cur % 2 && kick < 0.75) kick = 0;                   // off-beat kicks only when they are really there
    const snare = (P.snare || [])[cur] || 0;
    const C = PRAISE_CALM;
    let s = 1 + 0.022 * C * kick * env * gain, dy = 0;
    const side = mod(Math.floor(e8 / 2), 2) ? 1 : -1;
    const dx = snare > 0.35 && B.scene !== 'Breakdown' && B.scene !== 'Stop'
      ? side * 0.006 * C * this.W * ((snare - 0.35) / 0.65) * env * gain : 0;
    if (B.scene === 'Build') { const p = clamp(since / 8000); s *= 1 + 0.06 * C * p; dy = -0.012 * C * this.H * p; }
    if (B.scene === 'Breakdown') s *= lerp(1, 0.97, smooth(since / 800));
    for (const [ms, kind] of B.moments) {
      const t = now - ms;
      if (kind === 'drop' && t >= 0 && t < 400) {            // the slam: in big, then settle, with a quick shake
        s *= 1 + 0.16 * C * (1 - outCubic(t / 400));
        if (t < 160) dy += Math.sin(t / 18) * 0.005 * C * this.H * (1 - t / 160);
      }
    }
    return { s, dx, dy };
  }

  /* Lightning drawn behind the words: on a crash or a drop in Praise, and the three distant flickers of a Worship
     storm, at the same moments as Resolume's. White strokes, no blur (in Worship thin, with no soft edge). */
  drawBolts(g, now) {
    const B = this.band;
    if (!B || !this.mus || !this.mus.on || this.cfg.rsFx === false) return;
    for (const [ms, kind] of B.moments) {
      const at = kind === 'lightning' ? [[0, 1]] : kind === 'thunder' ? [[700, 0.8], [950, 0.55], [3200, 0.9]] : [];
      for (let k = 0; k < at.length; k++) {
        const t = now - ms - at[k][0];
        if (t >= 0 && t <= 180) this.bolt(g, ms * 7 + k * 101, at[k][1] * (1 - t / 180), kind === 'thunder');
      }
    }
  }
  /* 3.12.3: lightning far away (Holy name sung again later in the song): no bolt, only the clouds near one top corner of
     the wall lit for a moment. a: 0..1. */
  skyGlow(g, seed, a) {
    const W = this.W, H = this.H, left = Math.abs(Math.floor(seed)) % 2 === 0, x = W * (left ? 0.12 : 0.88), y = H * 0.12;
    const gr = g.createRadialGradient(x, y, 0, x, y, W * 0.5);
    gr.addColorStop(0, `rgba(190,210,255,${(0.45 * a).toFixed(3)})`);
    gr.addColorStop(0.45, `rgba(120,150,230,${(0.16 * a).toFixed(3)})`);
    gr.addColorStop(1, 'rgba(60,80,160,0)');
    g.save(); g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore();
  }
  bolt(g, seed, a, far) {
    let r = Math.abs(Math.floor(seed)) % 233280;
    const rnd = () => (r = (r * 9301 + 49297) % 233280) / 233280;
    const W = this.W, H = this.H, k = this.k || 1, len = H * (far ? 0.5 + 0.25 * rnd() : 0.75 + 0.25 * rnd());
    // beside the words, where it can be seen (the words fill the middle): the left or the right edge of the wall
    const side = rnd() < 0.5, pts = [[W * (side ? 0.03 + 0.1 * rnd() : 0.87 + 0.1 * rnd()), 0]];
    for (let i = 1; i <= 11; i++) pts.push([pts[i - 1][0] + (rnd() - 0.5) * W * (far ? 0.025 : 0.04), len * i / 11]);
    g.save();
    g.lineJoin = 'round'; g.lineCap = 'round'; g.strokeStyle = '#FFFFFF';
    const path = () => { g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); };
    if (!far) { g.globalAlpha = 0.25 * a; g.lineWidth = 30 * k; path(); }   // a soft edge in Praise only
    g.globalAlpha = a; g.lineWidth = (far ? 4 : 10) * k; path();
    const j = 3 + Math.floor(rnd() * 5);                      // one branch
    let [x, y] = pts[j];
    g.globalAlpha = 0.7 * a; g.lineWidth = (far ? 2.5 : 5) * k;
    g.beginPath(); g.moveTo(x, y);
    for (let i = 0; i < 4; i++) { x += (rnd() - 0.3) * W * 0.03; y += len * 0.07; g.lineTo(x, y); }
    g.stroke();
    g.restore();
  }

  /* Hi-hats: a few small sparkles along the top and bottom edges of the words on every sixteenth note while the hats
     are busy (Praise only). Their places come from the time, so every drawing worker draws the same ones. */
  drawSparkles(g, now, box) {
    const B = this.band, sc = this.scene;
    if (!B || !sc || sc.worship || !this.mus || !this.mus.on || this.cfg.rsFx === false) return;
    if (!['Groove', 'Peak', 'Jubilation', 'Build'].includes(B.scene) || B.hat < 1.2) return;
    const z = sc.zone, b = box || { x0: z.cx - z.zw / 2, x1: z.cx + z.zw / 2, y0: z.cy - z.zh / 2, y1: z.cy + z.zh / 2 };
    const s16 = this.beatAt(now) * 4, slot = Math.floor(s16), a = 1 - frac(s16), k = this.k || 1;
    let r = mod(slot * 7919, 233280);
    const rnd = () => (r = (r * 9301 + 49297) % 233280) / 233280;
    g.save();
    if (box) g.setTransform(1, 0, 0, 1, 0, 0);                // the letter box is in this strip's own pixels
    g.fillStyle = '#FFF3D6';
    for (let i = 0, n = Math.min(8, Math.round(B.hat * 1.5)); i < n; i++) {
      const x = lerp(b.x0, b.x1, rnd()), top = rnd() < 0.5, d = rnd() * 18 * k, sz = (2 + 3 * rnd()) * k;
      g.globalAlpha = 0.85 * a;
      g.fillRect(x - sz / 2, (top ? b.y0 - d : b.y1 + d) - sz / 2, sz, sz);
    }
    g.restore();
  }
  /* How full the music is now, 0..1, or null when the app is not listening. */
  energyAt(now) {
    const m = this.mus;
    if (!m || !m.on) return null;
    return lerp(m.from, m.to, clamp((now - m.t) / 300));
  }

  /* ----- clock ----- */
  beatAt(now) { return (now - this.cfg.anchor) * this.cfg.bpm / 60000; }
  timeOfBeat(b) { return this.cfg.anchor + b * 60000 / this.cfg.bpm; }
  get beatMs() { return 60000 / this.cfg.bpm; }
  fx(sc, t) {
    const beat = this.beatAt(t), ib = Math.floor(beat), ph = beat - ib, d = mod(beat, 4);
    return { t, tb: (t - sc.at) / this.beatMs, beat, ib, ph, d, amp: AMP[sc.level] * (worshipy(sc) ? 1 : PRAISE_CALM), level: sc.level, hb: hit(ph, 5), hd: hit(d, 3.2) };
  }
  /* How much a half of the line leads (0..1). The lead changes every two beats with a short cross-fade. */
  lead(group, f) {
    const win = f.beat / 2, x = smooth(frac(win) / 0.14);
    return group === mod(Math.floor(win), 2) ? x : 1 - x;
  }

  get zone() {
    const k = this.k;
    let top = 56 * k;
    if (this.topOn && this.top) {
      if (!this.top.sp) this.top.sp = this.topSprite(this.top.text);
      top = (40 + 26) * k + this.top.sp.h;
    }
    const bottom = this.H - 52 * k, bs = this.cfg.bigScale, h = bottom - top;
    return { cx: this.W / 2, cy: (top + bottom) / 2, w: this.W * 0.92, h, zw: this.W * 0.92 * bs, zh: h * Math.min(1, bs) };
  }

  want(w) { return this.names.has(bare(w)) ? 'accent' : 'main'; }
  role(st, want) { return want; }
  /* The colour of the lines, diamonds and curls around the words. */
  ornColor(sc) {
    const p = this.pal, a = p.accent, white = a === '#FFFFFF';
    return { gold: '#E9C46A', royal: '#E2C27A', glow: white ? '#FFE2AA' : a, signboard: p.deep, sticker: '#FFFFFF', hollow: '#FFFFFF',
      ankara: white ? '#E9C46A' : a }[sc.st] || a;
  }

  /* ----- measuring and sprites ----- */
  setFont(g, fam, fs) {
    g.font = (FONTS[famBase(fam)] || FONTS.big)(fs);
    if ('letterSpacing' in g) g.letterSpacing = (famTrack(fam) * fs).toFixed(1) + 'px';
  }
  measure(t, fam = 'big') {
    const key = fam + '|' + t;
    let m = this.mcache.get(key);
    if (m) return m;
    const g = this.probe;
    this.setFont(g, fam, 200);
    const r = g.measureText(t);
    // spaced-out words: the spacing after the last letter is not part of the word
    m = { w: (r.width - (String(fam).includes('@') ? famTrack(fam) * 200 : 0)) / 200, asc: Math.max(CAP, r.actualBoundingBoxAscent / 200), desc: Math.max(0, r.actualBoundingBoxDescent / 200) };
    if (this.mcache.size > 5000) this.mcache.clear();
    this.mcache.set(key, m);
    return m;
  }
  space(fam) { return this.measure('N N', fam).w - this.measure('NN', fam).w; }
  tile(acc) {
    if (!this.tiles) this.tiles = {};
    const k = acc ? 'a' : 'm';
    if (!this.tiles[k]) this.tiles[k] = ankaraTile(acc ? [this.pal.accent, '#FFFFFF', '#C8102E', '#1B1B2B'] : ['#FFFFFF', this.pal.accent, '#C8102E', '#138A4B']);
    return this.tiles[k];
  }
  /* The wax print inside Ankara letters: faint cream on ordinary words, the highlight colour, red and ink on names. */
  weave(acc) {
    if (!this.tiles) this.tiles = {};
    const k = acc ? 'wa' : 'wm', a = this.pal.accent === '#FFFFFF' ? '#E9C46A' : this.pal.accent;
    if (!this.tiles[k]) this.tiles[k] = acc ? ankaraTile([a, '#FFFFFF', '#C8102E', '#1B1B2B']) : ankaraTile(['#FFFFFF', '#F1E2C2', '#E2CB98', '#FAF3E4']);
    return this.tiles[k];
  }
  tilePattern(g, acc, size) {
    const pat = g.createPattern(this.tile(acc), 'repeat');
    pat.setTransform(new DOMMatrix([size / 64, 0, 0, size / 64, 0, 0]));
    return pat;
  }
  stripes(g) {
    if (!this.stripeTile) this.stripeTile = stripeTile();
    return g.createPattern(this.stripeTile, 'repeat');
  }

  spr(st, fam, role, t, fs, sy = 1, share = PER_FRAME) {
    fs = Math.max(6, Math.round(fs));
    const key = st + '|' + fam + '|' + role + '|' + fs + '|' + sy.toFixed(2) + '|' + t;
    let s = this.sprites.get(key);
    if (s) return s;
    const m = this.measure(t, fam), pad = Math.ceil(fs * (st === 'mix' ? mixPad(role) : (STYLES[st] || STYLES.bold).pad)) + 2;
    const cost = (m.w * fs + pad * 2) * ((m.asc + m.desc) * fs * sy + pad * 2) * (EFFORT[st] || 1);
    if (this.spent > 0 && this.spent + cost > share) return null;   // finish it next frame instead of holding this one up
    this.spent += cost;
    if (this.sprites.size > 700) { let k = 0; for (const old of this.sprites.keys()) { this.sprites.delete(old); if (++k >= 250) break; } }
    const c = new OffscreenCanvas(Math.ceil(m.w * fs) + pad * 2, Math.ceil((m.asc + m.desc) * fs * sy) + pad * 2);
    const g = c.getContext('2d');
    this.setFont(g, fam, fs);
    g.lineJoin = 'round'; g.miterLimit = 2; g.textBaseline = 'alphabetic';
    const x = pad, y = pad + m.asc * fs * sy;
    paint(this, g, c, st, role, t, fs, x, y, sy, fam, m);
    s = { c: c.transferToImageBitmap(), ax: pad + m.w * fs / 2, ay: y - CAP * fs * sy / 2, w: m.w * fs };
    this.sprites.set(key, s);
    return s;
  }

  /* ----- drawing ----- */
  put(g, sp, T, mul = 1, into = false) {
    const a = (T.a ?? 1) * mul;
    if (!sp || a <= 0.003) return;
    g.save();
    g.globalAlpha *= Math.min(1, a);
    g.translate(T.x, T.y);
    if (T.rot) g.rotate(T.rot);
    if (T.skew) g.transform(1, 0, T.skew, 1, 0, 0);
    const s = T.s ?? 1;
    g.scale(s * (T.sx ?? 1), s * (T.sy ?? 1));
    if (into) {   // a word filled with the picture: its shape goes into the picture layer, painted at the end of the frame
      const L = this.layer(g), m = g.getTransform();
      L.setTransform(m.a / 2, m.b / 2, m.c / 2, m.d / 2, m.e / 2, m.f / 2); L.globalAlpha = g.globalAlpha;
      this.blit(L, sp, T);
      const c = sp.c, cw = T.cut != null && T.cut < 1 ? Math.max(1, sp.ax - sp.w / 2 + T.cut * sp.w) : c.width, sx = T.slices ? Math.max(...T.slices.map(Math.abs)) : 0;
      this.grow(m, [[-sp.ax - sx, -sp.ay], [-sp.ax + cw + sx, -sp.ay], [-sp.ax - sx, -sp.ay + c.height], [-sp.ax + cw + sx, -sp.ay + c.height]]);
    } else this.blit(g, sp, T);
    g.restore();
  }
  /* Draws a sprite at the current place: whole, only its left part (T.cut, 0..1 of the word), or cut into strips (T.slices). */
  blit(g, sp, T) {
    const c = sp.c, x = -sp.ax, y = -sp.ay;
    if (T.cut != null && T.cut < 1) {
      const cw = Math.max(1, Math.min(c.width, sp.ax - sp.w / 2 + T.cut * sp.w));
      g.drawImage(c, 0, 0, cw, c.height, x, y, cw, c.height);
    } else if (T.slices) {
      const k = T.slices.length, bh = c.height / k;
      for (let i = 0; i < k; i++) g.drawImage(c, 0, i * bh, c.width, bh, x + T.slices[i], y + i * bh, c.width, bh);
    } else g.drawImage(c, x, y);
  }
  /* The picture layer: half the size of the canvas being drawn (the picture itself is already enlarged about twice, so it
     loses nothing, and the light rim under each word hides the softer edge), filled with the picture where words were put.
     Drawn on the processor like the strip itself: a graphics-card layer would have to be read back every frame. */
  layer(g) {
    const cv = g.canvas, w = Math.ceil(cv.width / 2), h = Math.ceil(cv.height / 2);
    if (!this.tl || this.tl.width !== w || this.tl.height !== h) {
      this.tl = new OffscreenCanvas(w, h); this.tg = this.tl.getContext('2d', { willReadFrequently: true }); this.tbox = null;
    }
    return this.tg;
  }
  /* Widens the box (in canvas pixels) that the layer has shapes in. */
  grow(m, pts) {
    for (const [px, py] of pts) {
      const X = m.a * px + m.c * py + m.e, Y = m.b * px + m.d * py + m.f, b = this.tbox;
      if (!b) this.tbox = { x0: X, y0: Y, x1: X, y1: Y };
      else { b.x0 = Math.min(b.x0, X); b.y0 = Math.min(b.y0, Y); b.x1 = Math.max(b.x1, X); b.y1 = Math.max(b.y1, Y); }
    }
  }
  /* A rectangle of pure picture (the wall at the drop), in the current drawing place. */
  texRect(g, x, y, w, h, a = 1, theme) {
    if (a <= 0.003) return;
    const L = this.layer(g), m = g.getTransform();
    L.setTransform(m.a / 2, m.b / 2, m.c / 2, m.d / 2, m.e / 2, m.f / 2); L.globalAlpha = Math.min(1, a) * g.globalAlpha; L.fillStyle = '#FFFFFF'; L.fillRect(x, y, w, h);
    this.grow(m, [[x, y], [x + w, y], [x, y + h], [x + w, y + h]]);
    if (theme) this.ttheme = theme;
  }
  /* Where the picture sits at this moment: a little larger than the wall, drifting slowly, on whole pixels. */
  texPlace(img, now) {
    const t = now / 1000, W = this.W, H = this.H, k = Math.max(W / img.width, H / img.height) * 1.22;
    const dw = Math.round(img.width * k), dh = Math.round(img.height * k);
    return { k, dw, dh, x: Math.round((W - dw) / 2 + (dw - W) / 2 * 0.85 * Math.sin(t * 0.11)), y: Math.round((H - dh) / 2 + (dh - H) / 2 * 0.85 * Math.sin(t * 0.083 + 1.3)) };
  }
  /* The picture made once at the layer's scale (half the wall's), so each frame only copies pixels instead of resizing it. */
  texReady(k, img) {
    const soft = busyK(k), c = this.tscale || (this.tscale = new Map()), P = this.texPlace(img, 0), hw = Math.round(P.dw / 2), hh = Math.round(P.dh / 2);
    const key = `${k}|${hw}x${hh}|${soft.toFixed(2)}`;
    const got = c.get(key);
    if (got) return got === 'wait' ? null : got;
    c.set(key, 'wait');
    createImageBitmap(img, { resizeWidth: hw, resizeHeight: hh, resizeQuality: 'medium' }).then(b => (soft > 0.02 && THEMES[k] ? softPic(b, soft, THEMES[k].hi) : b)).then(b => {
      c.set(key, b);
      for (const [kk, v] of c) if (c.size > 3 && kk !== key && v !== 'wait') { v.close(); c.delete(kk); }
    }, () => c.delete(key));
    return null;
  }
  /* 3.18: the picture inside the letters follows Resolume's loop. When the loop changes, Resolume crossfades for 1.5 s
     and the letters crossfade from the old loop's picture to the new one over the same time (before, they cut, and for
     a few seconds could even show the old loop's picture over the new loop). Followed every frame, so every strip of
     the wall sees the change on the same frame and they stay alike. want: the loop's picture, or null. */
  picFade(want, now) {
    let p = this.pf;
    if (!p || !want) { p = this.pf = { cur: want, old: null, at: -1e9, u: 1 }; if (want) texImage(want); return p; }
    if (want !== p.cur) {
      // a change in the middle of a fade carries on from whichever picture showed most
      p.old = p.old && p.u < 0.5 ? p.old : p.cur; p.cur = want; p.at = now;
      texImage(want);
    }
    p.u = p.old ? smooth((now - p.at) / PIC_FADE) : 1;
    if (p.u >= 1) p.old = null;
    return p;
  }
  /* The light colour of the picture showing now: it glides with the picture when the loop changes. */
  liveHi(sc) {
    const p = this.pf, hi = k => (THEMES[k] || THEMES[sc.theme] || THEMES.adire).hi;
    if (!p || !p.cur) return hi(sc.theme);
    return p.old ? mixHex(hi(p.old), hi(p.cur), p.u) : hi(p.cur);
  }
  /* How much of the deeper shadow the picture words have now (busy loops; it glides with the picture too). */
  deepAt() {
    const p = this.pf, d = k => (busyK(k) >= DEEP ? 1 : 0);
    if (this.cfg.holes || !p || !p.cur) return 0;
    return p.old ? lerp(d(p.old), d(p.cur), p.u) : d(p.cur);
  }
  /* One picture into the shapes in the layer (with the layer's current blending); false if it has not loaded yet. */
  texPaint(L, k, x0, y0, w, h, now) {
    const img = texImage(k);
    if (!img) return false;
    const P = this.texPlace(img, now), off = this.offset || 0, big = this.texReady(k, img);
    const tx = Math.round(P.x / 2), ty = Math.round((P.y - off) / 2);
    if (big) { L.imageSmoothingEnabled = false; L.drawImage(big, x0 - tx, y0 - ty, w, h, x0, y0, w, h); L.imageSmoothingEnabled = true; }
    else L.drawImage(img, (2 * x0 - P.x) / P.k, (2 * y0 + off - P.y) / P.k, 2 * w / P.k, 2 * h / P.k, x0, y0, w, h);
    return true;
  }
  /* Paints the picture into the shapes put in the layer, then lays the result on the canvas. Looks call it between
     layers (a picture word behind white words); the frame calls it once more at the end. */
  flush(g) {
    const b = this.tbox;
    if (!b || !this.tg) return;
    this.tbox = null;
    // the box in layer pixels (half size)
    const cv = this.tl, x0 = Math.max(0, Math.floor(b.x0 / 2) - 1), y0 = Math.max(0, Math.floor(b.y0 / 2) - 1);
    const x1 = Math.min(cv.width, Math.ceil(b.x1 / 2) + 1), y1 = Math.min(cv.height, Math.ceil(b.y1 / 2) + 1), w = x1 - x0, h = y1 - y0;
    const L = this.tg;
    L.setTransform(1, 0, 0, 1, 0, 0);
    if (w <= 0 || h <= 0) { L.clearRect(0, 0, cv.width, cv.height); return; }
    const theme = this.ttheme || 'nebula', now = this.texAt || 0;
    // the picture brightens with the beat in Praise and breathes in Worship
    const sc = this.scene;
    let lift = 0;
    if (sc && sc.worship) lift = 0;   // Worship: the picture stays clean (a breathing white haze read as glow)
    else if (sc) { const f = this.fx(sc, now); lift = 0.16 * f.hb * clamp(f.amp - 0.2) * (mod(f.ib, 4) === 0 ? 1.4 : 1); }
    if (this.cfg.holes) {
      // letters as windows: the shapes are cut out of everything drawn so far (the veil laid first under the frame, and
      // the shade under each word), so Resolume's background shows through them, with a touch of white on the beat
      g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.imageSmoothingEnabled = true;
      g.globalCompositeOperation = 'destination-out';
      g.drawImage(this.tl, x0, y0, w, h, x0 * 2, y0 * 2, w * 2, h * 2);
      if (lift > 0.025) { g.globalCompositeOperation = 'source-over'; g.globalAlpha = Math.min(0.5, lift); g.drawImage(this.tl, x0, y0, w, h, x0 * 2, y0 * 2, w * 2, h * 2); }
      g.restore();
      L.clearRect(x0, y0, w, h);
      return;
    }
    const F = this.pf && this.pf.cur ? this.pf : null, pic = F ? F.cur : THEMES[this.cfg.loopTheme] ? this.cfg.loopTheme : theme;
    L.globalAlpha = 1; L.globalCompositeOperation = 'source-in';
    // the loop's old picture first, the new one over it as it fades in (3.18); a picture not loaded yet: its light colour
    const under = F && F.old ? (this.texPaint(L, F.old, x0, y0, w, h, now) || (L.fillStyle = (THEMES[F.old] || THEMES[pic]).hi, L.fillRect(x0, y0, w, h), true)) : false;
    if (under) { L.globalCompositeOperation = 'source-atop'; L.globalAlpha = F.u; }
    if (!this.texPaint(L, pic, x0, y0, w, h, now)) { L.fillStyle = THEMES[pic].hi; L.fillRect(x0, y0, w, h); }
    L.globalAlpha = 1;
    if (lift > 0.025) { L.globalCompositeOperation = 'source-atop'; L.globalAlpha = Math.min(0.5, lift); L.fillStyle = '#FFFFFF'; L.fillRect(x0, y0, w, h); }
    L.globalCompositeOperation = 'source-over'; L.globalAlpha = 1;
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.imageSmoothingEnabled = true;
    g.drawImage(this.tl, x0, y0, w, h, x0 * 2, y0 * 2, w * 2, h * 2);
    g.restore();
    L.clearRect(x0, y0, w, h);
  }
  /* Letters as windows: how dark the veil over the rest of the wall is at this moment. It glides between slides, so
     the wall never flickers, and it is laid first, under the whole frame; the letters are then cut out of it. */
  veilAt(now) {
    const c = this.cfg;
    if (c.dimWall === false || !c.big) return 0;
    const want = veilOf(this.scene, c), from = this.vfrom;
    return from ? lerp(from.v, want, smooth((now - from.at) / from.span)) : want;
  }
  /* A soft band of light passing across a word (Majesty gold). */
  sweep(g, sc, w, T, sx, a) {
    if (a <= 0.01) return;
    const half = (w.w || 0) / 2 * (T.s ?? 1), hw = w.fs * 0.34;
    if (Math.abs(sx - T.x) > half + hw * 2) return;
    const top = T.y - w.fs * 1.2, bot = T.y + w.fs * 1.2, sk = w.fs * 0.35;
    g.save(); g.beginPath(); g.moveTo(sx - hw + sk, top); g.lineTo(sx + hw + sk, top); g.lineTo(sx + hw - sk, bot); g.lineTo(sx - hw - sk, bot); g.closePath(); g.clip();
    this.put(g, this.spr(sc.st, w.fam || sc.fam, 'sheen', w.t, w.fs, w.sy || 1), T, a);
    g.restore();
  }
  /* Fast moves get a little motion blur, like a camera, so they look smooth on the wall instead of stepping. */
  moving(g, sp, a, b, mul = 1, into = false) {
    if (!sp) return;
    if (!b || !(b.a > 0)) return this.put(g, sp, a, mul, into);
    const r = sp.w * 0.5 + 1;
    const d = Math.hypot(a.x - b.x, a.y - b.y) + Math.abs((a.s ?? 1) - (b.s ?? 1)) * r + Math.abs((a.rot || 0) - (b.rot || 0)) * r;
    if (d < 2.5 || this.ghosts > 40) return this.put(g, sp, a, mul, into);
    // a faint trail along the path it just travelled, then the word itself, always solid
    const k = Math.min(4, Math.ceil(d / 5)), one = key => key === 's' || key === 'sx' || key === 'sy' || key === 'a' ? 1 : 0;
    this.ghosts += k;
    for (let i = 0; i < k; i++) {
      const u = (i + 0.5) / (k + 0.5), T = {};
      for (const key of ['x', 'y', 's', 'rot', 'sx', 'sy', 'skew', 'a']) T[key] = lerp(b[key] ?? one(key), a[key] ?? one(key), u);
      this.put(g, sp, T, mul * 0.32 * clamp((d - 2.5) / 6) * (i + 1) / k, into);
    }
    this.put(g, sp, a, mul, into);
  }
  /* One word or letter, with its style's extras: Hollow letters fill on the beat, Gold ones catch a passing light. */
  word(g, sc, it, want, a, b, f, mul = 1) {
    if (!a || !(a.a > 0)) return;
    if (sc.only || sc.morph) {   // 3.12 smart change (see morphFor)
      const key = it.k ?? it.i, now = this.texAt;
      if (sc.only) {             // the slide that is leaving: only its words that differ, rolling or fading away
        if (!sc.only.has(key)) return;
        const q = clamp((now - sc.outAt) / sc.outDur);
        if (q >= 1) return;
        a = { ...a, y: a.y - it.fs * (sc.roll ? 0.6 : 0.12) * outCubic(q), a: a.a * (1 - smooth(q * 1.25)) }; b = null;
      } else {
        const M = sc.morph, u = (now - M.at) / M.dur;
        if (u < 1) {
          const m = M.map.get(key);
          if (m) {
            const v = M.ws ? smooth(u) : outExpo(u);
            a = { ...a, x: a.x + (m.ox - it.x) * (1 - v), y: a.y + (m.oy - it.y) * (1 - v), s: (a.s ?? 1) * lerp(m.r, 1, v) }; b = null;
          } else if (M.fresh.has(key)) {
            const v = clamp((now - M.at - M.delay) / (M.dur - M.delay)), e2 = M.ws ? smooth(v) : outExpo(v);
            if (v <= 0) return;
            a = { ...a, y: a.y + it.fs * (M.roll ? 0.6 : M.ws ? 0.1 : 0) * (1 - e2), s: (a.s ?? 1) * (M.roll || M.ws ? 1 : lerp(1.14, 1, e2)), a: a.a * (M.ws ? e2 : clamp(v * 4)) }; b = null;
          }
        }
      }
    }
    const fam = it.fam || sc.fam, sy = it.sy || 1;
    if (want === 'tex') {   // filled with the song's picture: the shade and rim now, the picture at the end of the frame
      const deep = this.deepAt(), m = this.spr(sc.st, fam, 'mask', it.t, it.fs, sy);
      const ub = deep > 0.003 ? this.spr(sc.st, fam, 'underb', it.t, it.fs, sy) : null;
      const u = !ub || deep < 0.997 ? this.spr(sc.st, fam, this.cfg.holes ? 'underw' : 'under', it.t, it.fs, sy) : null;
      this.ttheme = sc.theme || this.ttheme;
      if (u) this.moving(g, u, a, b, mul * (ub ? 1 - deep : 1));
      if (ub) this.moving(g, ub, a, b, mul * deep);
      if (m) this.moving(g, m, a, b, mul, true);
      return;
    }
    this.moving(g, this.spr(sc.st, fam, this.role(sc.st, want, it.k ?? it.i), it.t, it.fs, sy), a, b, mul);
    if (sc.st === 'hollow' && want === 'main') {
      // never fully empty: an empty Ṣ, Ẹ, Ọ or Ị dot looked like a broken-letter box
      const fill = lerp(1, 0.34 + 0.6 * hit(f.d, 2.6), clamp((f.tb - 1) / 1.5));
      this.put(g, this.spr(sc.st, fam, 'fill', it.t, it.fs, sy), a, fill * mul);
    }
    if (sc.st === 'gold' && want !== 'line' && f.tb > 2) {
      const s16 = mod(f.beat, 16);
      if (s16 < 1.2) {
        const v = s16 / 1.2, sx = lerp(-this.W * 0.55, this.W * 0.55, smooth(v)), hw = it.fs * 0.32, half = (it.w || 0) / 2 * (a.s ?? 1);
        if (Math.abs(sx - a.x) < half + hw * 2) {
          const top = a.y - it.fs, bot = a.y + it.fs, sk = it.fs * 0.35;
          g.save(); g.beginPath(); g.moveTo(sx - hw + sk, top); g.lineTo(sx + hw + sk, top); g.lineTo(sx + hw - sk, bot); g.lineTo(sx - hw - sk, bot); g.closePath(); g.clip();
          this.put(g, this.spr(sc.st, fam, 'sheen', it.t, it.fs, sy), a, 0.42 * arc(v) * mul);
          g.restore();
        }
      }
    }
  }
  impact(g, sc, x, y, w, fs, q) {
    const a = (1 - q) * (1 - q) * 0.9;
    g.save(); g.globalAlpha *= a; g.strokeStyle = this.ornColor(sc); g.lineWidth = Math.max(2, fs * 0.032); g.lineCap = 'round';
    for (const side of [-1, 1]) for (let j = -1; j <= 1; j++) {
      const x0 = x + side * (w / 2 + fs * (0.06 + 0.3 * q)), y0 = y + j * fs * 0.26, len = fs * 0.2 * (1 - q * 0.6);
      g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0 + side * len, y0 + j * len * 0.35); g.stroke();
    }
    g.restore();
  }
  divider(g, sc, l, now, f) {
    const m = now - sc.at, v = outCubic((m - 250) / 450);
    if (v <= 0) return;
    const h = (l.h || l.fs * 2) * 0.5 * v, col = this.ornColor(sc), lw = Math.max(2, l.fs * 0.03);
    ORN.line(g, 0, 0, 0, -h, col, lw, 1, f.hd); ORN.line(g, 0, 0, 0, h, col, lw, 1, f.hd);
    ORN.diamond(g, 0, 0, l.fs * 0.12 * (1 + 0.3 * f.amp * f.hd) * spring((m - 350) / 400, 0.6), col);
  }
  /* Celebration: a few sparks fly off the words on the first beat of each bar. */
  sparks(g, sc, l, now) {
    const f = this.fx(sc, now), bar = Math.floor(f.beat / 4) * 4, cols = [this.pal.accent, '#FFFFFF', '#FF5A5A', '#3DDC84', '#2EC4FF'];
    let w = 0;
    for (const it of l.words || []) w = Math.max(w, Math.abs((it.dx || 0) + it.x) + it.w / 2);
    const hgt = l.h || l.fs * 2;
    g.save();
    for (const b of [bar, bar - 4]) {
      const age = f.beat - b;
      if (age < 0 || age > 1.6 || this.timeOfBeat(b) < sc.at + this.beatMs) continue;
      const r = rng(sc.seed ^ Math.imul(b | 0, 2654435761)), q = age / 1.6, secs = age * this.beatMs / 1000;
      for (let i = 0; i < 18; i++) {
        const side = r() < 0.5 ? -1 : 1, x0 = side * w * (0.6 + 0.4 * r()), y0 = (r() - 0.5) * hgt;
        const ang = (side < 0 ? Math.PI : 0) + (r() - 0.5) * 1.6, sp = this.H * (0.5 + 0.7 * r());
        const x = x0 + Math.cos(ang) * sp * secs, y = y0 + Math.sin(ang) * sp * secs + 0.7 * this.H * secs * secs;
        const size = l.fs * (0.05 + 0.05 * r()), col = cols[Math.floor(r() * cols.length)], rot = r() * 6 + secs * 8;
        g.globalAlpha = (1 - q) * (1 - q) * smooth(age / 0.05);
        g.fillStyle = col;
        g.save(); g.translate(x, y); g.rotate(rot); g.fillRect(-size / 2, -size / 4, size, size / 2); g.restore();
      }
    }
    g.restore();
  }

  /* ----- layouts ----- */
  /* Finds the row breaks that give the biggest letters, then fits every row to the same width so the
     phrase locks together as one block. A slide line always starts a new row. */
  layoutRows(sc, { maxRows, minRows = 1, zw, zh, stretch = 1.22 }, p = sc.p) {
    const fam = sc.fam, breaks = p.breaks || [];
    maxRows = Math.max(maxRows, breaks.length + 1);
    const look = STYLES[sc.st] || STYLES.bold, gap = look.gap || 0.17, up = look.card ? cardUp : a => a, down = look.card ? cardDown : d => d;
    const key = ['rows', fam, gap, !!look.card, p.words.join(' '), p.hint, String(breaks), maxRows, minRows, zw | 0, zh | 0, stretch].join('|');
    const got = this.layouts.get(key);
    if (got) return got;
    const n = p.words.length, ms = p.words.map(t => this.measure(t, fam));
    const space = this.space(fam);
    let best = null;
    const lineMask = breaks.reduce((m, b) => m | (1 << (b - 1)), 0);
    for (let mask = n > 14 ? lineMask : 0; mask < (n > 14 ? lineMask + 1 : 1 << (n - 1)); mask++) {
      if ((mask & lineMask) !== lineMask) continue;
      const rows = [[0]];
      for (let i = 1; i < n; i++) (mask >> (i - 1)) & 1 ? rows.push([i]) : rows[rows.length - 1].push(i);
      const R = rows.length;
      if ((R > maxRows || R < Math.min(minRows, n)) && n <= 14) continue;
      const ws = rows.map(r => r.reduce((a, i) => a + ms[i].w, 0) + space * (r.length - 1));
      const asc = rows.map(r => up(Math.max(...r.map(i => ms[i].asc)))), desc = rows.map(r => down(Math.max(...r.map(i => ms[i].desc))));
      let fs = ws.map(w => zw / w);
      const low = Math.min(...fs);
      fs = fs.map(f => Math.min(f, low * 1.5));
      const gaps = fs.slice(1).reduce((a, f, i) => a + (f + fs[i]) / 2 * gap, 0);
      const h = fs.reduce((a, f, i) => a + f * (asc[i] + desc[i]), 0) + gaps;
      const scale = Math.min(1, zh / h), sy = clamp(zh / (h * scale), 1, stretch);
      fs = fs.map(f => f * scale);
      const mean = fs.reduce((a, f) => a + f, 0) / R;
      let score = (0.6 * Math.min(...fs) + 0.4 * mean) * Math.sqrt(sy) * Math.pow(Math.min(...fs) / Math.max(...fs), 0.2);
      for (let i = 0; i < n - 1; i++) {
        const broken = (mask >> i) & 1;
        if (p.hint === i + 1) { if (!broken && maxRows > 1) score *= 0.6; }
        else if (p.stop[i] && !broken && maxRows > 1 && i > 0 && i < n - 2 && !p.stop[i - 1]) score *= 0.84;
        else if (broken && !p.stop[i] && !(lineMask >> i & 1)) {
          score *= 0.97;
          if (ms[i + 1].w < 0.75 && i + 2 === n) score *= 0.9;
          if (LEAN.has(bare(p.words[i]))) score *= 0.85;
        }
      }
      for (const r of rows) if (r.length === 1 && n > 2 && (LEAN.has(bare(p.words[r[0]])) || SMALL.test(bare(p.words[r[0]])))) score *= 0.75;
      if (!best || score > best.score) best = { score, fs, rows, ws, asc, desc, sy };
    }
    const { sy } = best, out = { rows: [], words: [], count: n, sy };
    let y = 0;
    best.rows.forEach((r, ri) => {
      const fs = Math.floor(best.fs[ri]);
      y += best.asc[ri] * fs * sy;
      const row = { fs, y: y - CAP * fs * sy / 2, w: best.ws[ri] * fs, first: r[0], words: [] };
      let x = -row.w / 2;
      for (const i of r) {
        const w = ms[i].w * fs;
        row.words.push({ i, t: p.words[i], x: x + w / 2, w, want: this.want(p.words[i]) });
        x += w + space * fs;
      }
      out.rows.push(row);
      y += best.desc[ri] * fs * sy + (ri < best.rows.length - 1 ? gap * (fs + best.fs[ri + 1]) / 2 * sy : 0);
    });
    out.h = y;
    for (const row of out.rows) row.y -= y / 2;
    out.fs = out.rows.reduce((a, r) => a + r.fs, 0) / out.rows.length;
    const half = p.hint || this.middleStop(p);
    out.rows.forEach((row, ri) => {
      row.group = half && out.rows.some(r => r.first === half) ? +(row.first >= half) : +(ri >= out.rows.length / 2);
      for (const w of row.words) out.words.push({ ...w, y: row.y, fs: row.fs, sy, group: row.group, row: ri });
    });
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
  layoutSides(sc, zw, zh) {
    const p = sc.p, n = p.n, ms = p.words.map(t => this.measure(t, sc.fam).w);
    let at = p.hint || this.middleStop(p);
    if (!at) {
      let off = Infinity;
      for (let i = 1; i < n; i++) {
        const d = Math.abs(ms.slice(0, i).reduce((a, b) => a + b, 0) - ms.slice(i).reduce((a, b) => a + b, 0));
        if (d < off) { off = d; at = i; }
      }
    }
    const key = ['sides', sc.fam, sc.st, p.words.join(' '), at, String(p.breaks), zw | 0, zh | 0].join('|');
    const got = this.layouts.get(key);
    if (got) return got;
    const out = { rows: [], words: [], count: n, sides: true, h: 0 };
    for (const g of [0, 1]) {
      const a = g ? at : 0, b = g ? n : at;
      const sub = { words: p.words.slice(a, b), stop: p.stop.slice(a, b), hint: 0, breaks: p.breaks.filter(x => x > a && x < b).map(x => x - a) };
      const l = this.layoutRows(sc, { maxRows: 3, zw: zw * 0.465, zh: zh * 0.9, stretch: 1.4 }, sub);
      const dx = (g ? 1 : -1) * zw * 0.257;
      for (const row of l.rows) out.rows.push({ ...row, group: g, dx, sy: l.sy });
      for (const w of l.words) out.words.push({ ...w, i: w.i + a, group: g, dx, sy: l.sy });
      out.h = Math.max(out.h, l.h);
    }
    out.fs = out.rows.reduce((a, r) => a + r.fs, 0) / out.rows.length;
    out.sy = out.rows[0].sy;
    this.layouts.set(key, out);
    return out;
  }

  letters(sc, l) {
    if (l.letters) return l.letters;
    const g = this.probe, seg = new Intl.Segmenter('en', { granularity: 'grapheme' });
    l.letters = [];
    let k = 0;
    for (const w of l.words) {
      this.setFont(g, sc.fam, w.fs);
      let pre = '';
      for (const { segment } of seg.segment(w.t)) {
        const x0 = g.measureText(pre).width;
        pre += segment;
        const x1 = g.measureText(pre).width;
        l.letters.push({ t: segment, x: (w.dx || 0) + w.x - w.w / 2 + (x0 + x1) / 2, y: w.y, fs: w.fs, sy: w.sy, want: w.want, i: w.i, k: k++, group: w.group, w: x1 - x0 });
      }
    }
    return l.letters;
  }

  /* Word widths of a longer slide, in the font it will be drawn in. */
  metrics(sc) {
    if (sc.ms) return;
    sc.ms = sc.text.map(t => this.measure(t, sc.fam).w);
    sc.sp = this.space(sc.fam);
    sc.memo = new Map();
  }
  wid(sc, i, j) { let a = sc.sp * (j - i - 1); for (let k = i; k < j; k++) a += sc.ms[k]; return a; }
  /* The most even way to cut words i..j into r rows, preferring the places where the singer breathes. */
  cut(sc, i, j, r) {
    if (r <= 1 || j - i <= 1) return { raw: this.wid(sc, i, j), mult: 1, rows: [[i, j]] };
    const key = i + ',' + j + ',' + r, got = sc.memo.get(key);
    if (got) return got;
    let best = null;
    for (let k = i + 1; k <= j - (r - 1); k++) {
      const b = bare(sc.p.words[k - 1]);
      let at = sc.p.stop[k - 1] ? 0.85 : LEAN.has(b) ? 1.3 : 1;
      if (k - i === 1 && (LEAN.has(b) || SMALL.test(b))) at *= 1.4;
      const rest = this.cut(sc, k, j, r - 1), raw = Math.max(this.wid(sc, i, k), rest.raw), cost = raw * at * rest.mult;
      if (!best || cost < best.cost) best = { raw, mult: at * rest.mult, cost, rows: [[i, k], ...rest.rows] };
    }
    sc.memo.set(key, best);
    return best;
  }
  /* Fits groups of slide lines (each line starts a new row) at one even size. A line only wraps at a
     breath when keeping it whole would make the letters too small. */
  fitLines(sc, groups, maxW, maxH, lh, cap, target, least) {
    const lines = groups.flat(), count = lines.map(() => 1);
    const build = () => { let k = 0; return groups.map(gr => gr.flatMap(([i, j]) => this.cut(sc, i, j, count[k++]).rows)); };
    const fit = rs => Math.min(cap, maxW / Math.max(...rs.flat().map(([i, j]) => this.wid(sc, i, j))), maxH / (Math.max(...rs.map(r => r.length)) * lh));
    let rows = build(), fs = fit(rows);
    while (fs < target) {
      let better = null;
      lines.forEach(([i, j], L) => {
        if (count[L] >= j - i) return;
        count[L]++;
        const r2 = build(), f2 = fit(r2);
        count[L]--;
        if (!better || f2 > better.fs) better = { L, rows: r2, fs: f2 };
      });
      if (!better || better.fs <= fs) break;
      count[better.L]++; rows = better.rows; fs = better.fs;
    }
    return fs >= least ? { fs: Math.floor(fs), rows } : null;
  }
  placeRows(sc, rows, fs, lh, align, x0) {
    const out = [], R = rows.length;
    rows.forEach(([i, j], r) => {
      const rw = this.wid(sc, i, j) * fs, y = (r - (R - 1) / 2) * fs * lh;
      let x = align === 'center' ? -rw / 2 : align === 'right' ? x0 - rw : x0;
      for (let k = i; k < j; k++) {
        const w = sc.ms[k] * fs;
        out.push({ i: k, t: sc.text[k], x: x + w / 2, y, w, fs, sy: 1, row: r, want: this.want(sc.p.words[k]) === 'accent' ? 'bodyAccent' : 'body' });
        x += w + sc.sp * fs;
      }
    });
    return out;
  }
  heroIndex(p) {
    let best = -1, score = 0;
    const ends = new Set(p.ranges.map(([, j]) => j - 1));
    p.words.forEach((w, i) => {
      const b = bare(w);
      if (b.length < 3 || LEAN.has(b) || SMALL.test(b)) return;
      const s = b.length + (this.names.has(b) ? 20 : 0) + (p.stop[i] || ends.has(i) ? 6 : 0);
      if (s > score) { score = s; best = i; }
    });
    return best;
  }

  /* ----- normal lyrics, top centre ----- */
  topSprite(text) {
    const size = this.cfg.topSize * this.k * (this.wide ? 1.25 : 1), maxW = this.W * 0.86, { ink } = this.pal;
    const p = this.probe;
    p.letterSpacing = '0px';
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
    const pad = Math.ceil(fs * 0.4), lh = fs * 1.22, w = Math.max(...rows.map(r => p.measureText(r).width));
    const c = new OffscreenCanvas(Math.ceil(w) + pad * 2, Math.ceil(rows.length * lh) + pad * 2);
    const g = c.getContext('2d');
    g.font = p.font; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round';
    const OFF = 30000;
    rows.forEach((r, i) => {
      const y = pad + lh * i + fs * 0.98;
      for (const [a, blur, dy] of [[0.55, 0.3, 0.06], [0.7, 0.08, 0.025]]) {
        g.save(); g.shadowColor = `rgba(${rgb(ink)},${a})`; g.shadowBlur = fs * blur; g.shadowOffsetX = OFF; g.shadowOffsetY = fs * dy;
        g.fillStyle = '#000'; g.fillText(r, c.width / 2 - OFF, y); g.restore();
      }
      g.fillStyle = '#FFFFFF'; g.fillText(r, c.width / 2, y);
    });
    return { c, pad, h: rows.length * lh };
  }

  drawTop(g, now) {
    const on = this.topOn;
    if (!on && !(this.topPrev && this.topPrev.show)) return;
    const y = 40 * this.k;
    if (this.topDirty) { if (this.top) this.top.sp = null; this.topPrev = null; this.topDirty = false; }
    // the old line goes first and the new one follows, so the two never sit on top of each other
    if (this.topPrev && this.topPrev.sp) {
      const a = this.topPrev.show === false ? 0 : 1 - smooth((now - this.topPrev.at) / (this.topPrev.dur || 150));
      if (a > 0) { g.globalAlpha = a; g.drawImage(this.topPrev.sp.c, (this.W - this.topPrev.sp.c.width) / 2, y - this.topPrev.sp.pad); }
      else this.topPrev = null;
    }
    if (this.top && on) {
      if (!this.top.sp) this.top.sp = this.topSprite(this.top.text);
      g.globalAlpha = smooth((now - this.top.at - (this.topPrev ? 130 : 0) - (this.top.wait || 0)) / 240);
      g.drawImage(this.top.sp.c, (this.W - this.top.sp.c.width) / 2, y - this.top.sp.pad);
    }
    g.globalAlpha = 1;
  }

  /* ----- frame ----- */
  look(sc) { return MOVES[sc.name] || LAYOUTS[sc.name]; }

  /* Line by line: when line k takes over (sc.lineStarts, by syllables). In Worship each line comes W_LEAD early,
     because people read a little ahead. Past the end (only when starting again by itself) the lines go round. */
  lineStart(sc, k) {
    const L = sc.lineMode, S = sc.lineStarts, n = S.length - 1;
    if (k <= 0) return sc.at;
    const off = k <= n ? S[k] : Math.floor(k / n) * S[n] + S[k % n], lead = worshipy(sc) ? W_LEAD : 0;
    if (L.unit === 'sec') return sc.at + off * 1000 - lead;
    const b0 = Math.round(this.beatAt(sc.at) / 4) * 4;   // the "1" nearest to when the slide came up
    return this.timeOfBeat(b0 + 4 * off) - lead;
  }
  /* Which line is up. After the last one the slide holds (linesEnd "hold": the whole slide together, "last": the last
     line stays) until ProPresenter sends a slide, or the same slide again; "loop" starts the lines again by itself. */
  lineAt(sc, now) {
    const L = sc.lineMode, S = sc.lineStarts, n = S.length - 1, end = this.cfg.linesEnd || 'hold', lead = worshipy(sc) ? W_LEAD : 0;
    let e;
    if (L.unit === 'sec') e = (now - sc.at + lead) / 1000;
    else { const b0 = Math.round(this.beatAt(sc.at) / 4) * 4; e = (this.beatAt(now + lead) - b0) / 4; }
    if (!(e > 0)) return 0;
    const find = x => { let k = 0; while (k + 1 < n && S[k + 1] <= x + 1e-9) k++; return k; };
    if (e < S[n]) return find(e);
    if (end === 'loop') { const q = Math.floor(e / S[n]); return q * n + find(e - q * S[n]); }
    return end === 'last' ? n - 1 : n;
  }
  /* The scene of one line: planned like a short slide of its own, in the look the app chose for the lines. */
  lineScene(sc, k) {
    if (!sc.subs) sc.subs = new Map();
    let sub = sc.subs.get(k);
    if (sub === undefined) {
      const s = sc.slide, n = sc.lineTexts.length, whole = k === n && (this.cfg.linesEnd || 'hold') === 'hold';
      // the hold: the whole slide in the look the app chose for the slide itself
      const text = whole ? s.text : sc.lineTexts[k % n], look = whole ? s.look || '' : sc.lineMode.look;
      sub = this.plan({ ...s, id: (s.id | 0) * 64 + (k % 64), text, lines: null, look }, this.lineStart(sc, k) + (k ? (worshipy(sc) ? W_GAP : ENTER_GAP) : 0));
      if (sub) sub.zone = sc.zone;
      sc.subs.set(k, sub);
      for (const old of [...sc.subs.keys()]) if (old < k - 2) sc.subs.delete(old);
    }
    return sub;
  }

  drawScene(g, sc, now) {
    if (sc.lineMode) {
      const k = this.lineAt(sc, now), t0 = this.lineStart(sc, k), sub = this.lineScene(sc, k);
      if (k > 0) {   // the line before leaves first, then the new one comes in: they never pile up
        const q = (now - t0) / (worshipy(sc) ? W_EXIT : EXIT), pv = q < 1 ? this.lineScene(sc, k - 1) : null;
        if (pv) {
          const z = sc.zone, s = 1 - 0.07 * q;
          g.save(); g.globalAlpha *= 1 - smooth(q);
          g.translate(z.cx, z.cy); g.scale(s, s); g.translate(-z.cx, -z.cy);
          this.drawScene(g, pv, t0);
          g.restore();
        }
      }
      if (sub) this.drawScene(g, sub, now);
      return;
    }
    if (sc.worship) {
      const Wl = WORSHIP[sc.name];
      if (Wl.mix && !sc.layout && !(sc.layout = Wl.layout(this, sc))) {
        sc.name = sc.name !== 'risefocus' && (sc.layout = WORSHIP.risefocus.layout(this, sc)) ? 'risefocus' : 'majesty';
        if (sc.name === 'majesty') sc.layout = null;
      }
      g.save(); g.translate(sc.zone.cx, sc.zone.cy);
      WORSHIP[sc.name].draw(this, g, sc, now);
      g.restore();
      return;
    }
    let L = this.look(sc);
    if (!sc.layout) sc.layout = L.layout(this, sc);
    if (!sc.layout && sc.name === 'namewall') { sc.name = 'posterlong'; L = LAYOUTS.posterlong; sc.layout = L.layout(this, sc); }
    if (!sc.layout && L.mix && sc.name !== 'window') { sc.name = 'window'; L = MOVES.window; sc.layout = L.layout(this, sc); }
    if (!sc.layout) return;
    g.save();
    g.translate(sc.zone.cx, sc.zone.cy);
    L.draw(this, g, sc, sc.layout, now);
    if (sc.level >= 4 && MOVES[sc.name] && !MOVES[sc.name].mix) this.sparks(g, sc, sc.layout, now);
    g.restore();
  }

  render(g, now) {
    g.setTransform(1, 0, 0, 1, 0, -(this.offset || 0));
    g.globalAlpha = 1;
    g.clearRect(0, 0, this.W, this.H);
    this.ghosts = 0;
    this.spent = 0;
    this.tbox = null; this.texAt = now;   // the layer is left empty by every flush, so it needs no clearing here
    this.picFade(!this.cfg.holes && THEMES[this.cfg.loopTheme] ? this.cfg.loopTheme : null, now);
    if (this.restart) { this.restart = false; if (this.slide) this.begin(now); }
    const veil = this.veilAt(now);
    if (veil > 0.003) { g.fillStyle = this.scene && this.scene.name === 'holyname' ? `rgba(3,8,26,${veil.toFixed(3)})` : `rgba(0,0,0,${veil.toFixed(3)})`; g.fillRect(0, 0, this.W, this.H); }
    const bigNow = this.bigOn;
    if (bigNow || this.prev) {
      if (this.prev && this.prev.morph) {
        if (now - this.prev.at < this.prev.morph) {
          g.save(); this.drawScene(g, this.prev.scene, now); this.flush(g); g.restore();
        } else { this.prev.scene.only = null; this.prev = null; }
      } else if (this.prev && this.prev.tk && WT[this.prev.tk]) {
        const P = this.prev, T = WT[P.tk], q = (now - P.at) / T.dur;
        if (q < 1) {
          for (const half of T.two ? [0, 1] : [null]) {
            if (T.gone && T.gone(q)) break;   // faded out: not drawn any more
            g.save(); T.out(this, g, q, P.scene.zone, half);
            this.drawScene(g, P.scene, P.at);
            this.flush(g);   // the letters' layer is painted inside this clip, apart from the arriving slide's
            g.restore();
          }
        } else this.prev = null;
      } else if (this.prev) {
        const end = this.prev.end, q = (now - this.prev.at) / (end || exitOf(this.prev.scene)), z = this.prev.scene.zone;
        if (q < 1) {
          g.save();
          g.globalAlpha = 1 - smooth(q);
          // the end of a section: the words come very slowly closer as they fade, like the last shot of a film
          const cutAway = !end && this.prev.scene.st === 'mix' && !this.prev.scene.worship, s = end ? 1 + 0.035 * smooth(q) : cutAway ? 1 : 1 - 0.07 * q;
          g.translate(z.cx, z.cy - (cutAway || end ? 0 : this.H * 0.025 * outCubic(q))); g.scale(s, s); g.translate(-z.cx, -z.cy);
          this.drawScene(g, this.prev.scene, this.prev.at);
          g.restore();
        } else this.prev = null;
      }
      if (bigNow) this.drawBolts(g, now);                       // behind the words
      if (this.scene && bigNow) {
        const tin = this.scene.tin, T = tin && now < tin.at + tin.dur ? WT[this.scene.tk] : null, tq = T ? (now - tin.at) / tin.dur : 1;
        if (T) { g.save(); T.in(this, g, tq, this.scene.zone); }
        const mv = this.bandMove(now, this.scene);
        if (mv.s !== 1 || mv.dx || mv.dy) {
          const z = this.scene.zone;
          g.save(); g.translate(z.cx + mv.dx, z.cy + mv.dy); g.scale(mv.s, mv.s); g.translate(-z.cx, -z.cy);
          this.drawScene(g, this.scene, now);
          g.restore();
        } else this.drawScene(g, this.scene, now);
        if (T) { this.flush(g); g.restore(); if (T.line) T.line(this, g, tq, this.scene.zone); }
      }
      const box = this.tbox ? { ...this.tbox } : null;
      this.flush(g);
      this.drawSparkles(g, now, box);
    }
    this.drawTop(g, now);
    if (!this.later) this.warm();   // the drawing workers prepare pictures after the frame has gone, so it is never held up
  }

  /* Prepares the pictures of the words ahead of time, including the next ProPresenter slide,
     so a slide change never has to stop and draw them. */
  jobsFor(sc) {
    if (sc.lineMode) return [];
    if (sc.worship) {
      const W = WORSHIP[sc.name];
      if (!W || !W.mix) return [];
      if (!sc.layout) sc.layout = W.layout(this, sc);
      return sc.layout ? W.mixJobs(this, sc, sc.layout).map(([it, role]) => [sc.st, it.fam || sc.fam, role === 'under' ? this.underRole() : role, it.t, it.fs, it.sy || 1]) : [];
    }
    const L = this.look(sc);
    if (L && L.mix) {
      if (!sc.layout) sc.layout = L.layout(this, sc);
      return sc.layout ? L.mixJobs(this, sc, sc.layout).map(([it, role]) => [sc.st, it.fam || sc.fam, role === 'under' ? this.underRole() : role, it.t, it.fs, it.sy || 1]) : [];
    }
    if (!sc.layout) sc.layout = L.layout(this, sc);
    const l = sc.layout, jobs = [];
    if (!l) return jobs;
    const add = (it, want) => jobs.push([sc.st, it.fam || sc.fam, this.role(sc.st, want, it.k ?? it.i), it.t, it.fs, it.sy || 1]);
    const items = sc.name === 'shout' || sc.name === 'wave' ? this.letters(sc, l) : l.words;
    for (const it of items) {
      add(it, it.want);
      if (sc.name === 'answer' || sc.name === 'flip') add(it, it.want === 'accent' ? 'main' : 'accent');
      if (sc.name === 'echo' || sc.name === 'shout') add(it, 'line');
      if (sc.st === 'hollow' && MOVES[sc.name] && it.want === 'main') add(it, 'fill');
      if (sc.st === 'gold') add(it, 'sheen');
    }
    if (l.hero) { add(l.hero, 'accent'); if (sc.st === 'gold') add(l.hero, 'sheen'); }
    if (L.jobs) for (const it of L.jobs(this, sc, l)) add(it, it.want);   // big pictures a pattern needs beyond its words
    return jobs;
  }

  warm() {
    if (!this.cfg.big) return;
    if (!this.jobs) {
      this.jobs = this.scene && this.bigOn ? this.jobsFor(this.scene) : [];
      if (this.slide && this.slide.next) {
        const sc = this.plan({ ...this.slide, id: (this.slide.id | 0) + 1, text: this.slide.next }, 0);
        if (sc) this.jobs.push(...this.jobsFor(sc));
      }
      // the song's pictures, so the next part of the song never waits for one
      if (!this.cfg.holes) for (const k of [this.cfg.loopTheme, (this.scene && this.scene.theme), ...((this.slide && this.slide.themes) || [])]) if (THEMES[k]) texImage(k);
    }
    if (!this.cfg.holes && this.pf && this.pf.cur) {   // 3.18: the loop's picture made at the wall's scale (and calmer if busy) before a word needs it
      const img = texImage(this.pf.cur);
      if (img) this.texReady(this.pf.cur, img);
    }
    while (this.jobs.length && this.spent < WARM_PER_FRAME) {
      if (!this.spr(...this.jobs[0], WARM_PER_FRAME)) break;
      this.jobs.shift();
    }
  }

  /* The shade made ready under picture words: a window letter's glow, the deeper shadow on a busy loop (3.18), or the usual. */
  underRole() { return this.cfg.holes ? 'underw' : this.pf && this.pf.cur && busyK(this.pf.cur) >= DEEP ? 'underb' : 'under'; }

  /* True while something is on screen and every frame matters. */
  get busy() { return !!(this.prev || this.topPrev || this.top || (this.scene && this.bigOn) || (this.vfrom && this.vfrom.v > 0.003 && Date.now() < this.vfrom.at + 2400)); }
}

/* What the control page shows about a slide: its length group, look, style and energy. */
function describe(slide, cfg) {
  const e = new Engine(cfg.width || 1920, cfg.height || 1080);
  e.setConfig(cfg);
  const sc = e.plan(slide, 0);
  return sc ? { tier: sc.p.tier, look: sc.name, style: sc.st, font: sc.fam, level: sc.level, words: sc.p.n, worship: !!sc.worship || slide.mode === 'worship', theme: sc.theme,
    fits: sc.p.tier === 'big' && !sc.worship ? Object.keys(MOVES).filter(n => MOVES[n].fits(e, sc.p)) : [] } : null;
}

globalThis.PraiseEngine = { Engine, loadFonts, learnLoopPic, PALETTES, STYLES, FONT_CHOICES, ORDER, LAYOUTS: Object.keys(LAYOUTS), WORSHIP: Object.keys(WORSHIP), clean, slideOf, describe,
  THEMES, MIX: [...MIX_NAMES], MIX_MOVES: Object.keys(MIX_MOVES), sylOf, lineStarts, WT: Object.keys(WT), WT_QUIET, WT_BIG };
})();
