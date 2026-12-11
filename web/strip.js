/* Draws one horizontal strip of every frame (straight alpha RGBA) and posts it to the NDI sender. */
importScripts('/engine.js');

const q = new URLSearchParams(location.search), part = +q.get('part'), parts = +q.get('parts'), run = +q.get('run') || 0;
const engine = new PraiseEngine.Engine(1920, 1080);
let canvas, g, top, rows;

function fit() {
  const y0 = Math.floor(engine.H * part / parts), y1 = Math.floor(engine.H * (part + 1) / parts);
  if (canvas && canvas.width === engine.W && top === y0 && rows === y1 - y0) return;
  top = y0; rows = y1 - y0;
  canvas = new OffscreenCanvas(engine.W, rows);
  g = canvas.getContext('2d', { willReadFrequently: true });
  engine.offset = top;
}
fit();
engine.later = true;

/* Cuts the strip down to the box that has lettering in it, so less travels. Around it the strip is all one colour:
   clear, or since 3.13.1 the backdrop colour the strip starts with (the Holy name's navy wall, the dark wall of
   "letters only"); the app paints that colour back around the box, so the picture comes out the same. Before, a
   backdrop made every row count, and the whole wall travelled every frame (about 8 MB), which held the wall to 30-40
   frames a second. Whole rows are kept when the box is nearly as wide as the strip, so the app can take them straight
   into the NDI picture. */
function crop(px, w, h) {
  const bg = px[0];
  let y0 = 0, y1 = h;
  const used = y => { for (let i = y * w, e = i + w; i < e; i++) if (px[i] !== bg) return true; return false; };
  while (y0 < h && !used(y0)) y0++;
  while (y1 > y0 && !used(y1 - 1)) y1--;
  if (y1 === y0) return { bg, x: 0, y: 0, w: 0, h: 0, px: new Uint32Array(0) };
  let x0 = w, x1 = 0;
  for (let y = y0; y < y1; y++) {
    const r = y * w;
    let a = 0; while (a < x0 && px[r + a] === bg) a++;
    if (a < x0) x0 = a;
    let b = w; while (b > x1 && px[r + b - 1] === bg) b--;
    if (b > x1) x1 = b;
  }
  if (x1 - x0 > w * 0.9) return { bg, x: 0, y: y0, w, h: y1 - y0, px: px.subarray(y0 * w, y1 * w) };
  const cw = x1 - x0, ch = y1 - y0, out = new Uint32Array(cw * ch);
  for (let k = 0; k < ch; k++) out.set(px.subarray((y0 + k) * w + x0, (y0 + k) * w + x1), k * cw);
  return { bg, x: x0, y: y0, w: cw, h: ch, px: out };
}

let queue = Promise.resolve();
// 3.12: nothing is measured or drawn before the fonts have arrived, so every strip lays the words out alike; the last
// news from the app waits and is taken in with its own time
let fontsIn = false, waiting = null;
const take = m => { engine.setConfig(m.state.cfg); fit(); engine.setMusic(m.state.music); engine.setSlide(m.state.slide, m.now); };
PraiseEngine.loadFonts().then(() => { fontsIn = true; if (waiting) { take(waiting); waiting = null; } });
onmessage = e => {
  const m = e.data;
  if (m.state) {
    if (!fontsIn) { waiting = m; return; }
    take(m);
    return;
  }
  if (!fontsIn) { postMessage({ busy: true }); return; }
  engine.render(g, m.now);
  const c = crop(new Uint32Array(g.getImageData(0, 0, engine.W, rows).data.buffer), engine.W, rows);
  const url = `/frame?w=${engine.W}&h=${engine.H}&n=${m.n}&parts=${parts}&top=${top}&rows=${rows}&x=${c.x}&y=${c.y}&cw=${c.w}&ch=${c.h}&bg=${c.bg >>> 0}&b=${engine.busy ? 1 : 0}&t=${Math.round(m.now)}&run=${run}`;
  queue = queue.then(() => fetch(url, { method: 'POST', body: c.px }))
    .catch(() => new Promise(r => setTimeout(r, 300)))
    .then(() => postMessage({ busy: engine.busy }));
  engine.warm();
};
