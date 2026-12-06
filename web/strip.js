/* Draws one horizontal strip of every frame (straight alpha RGBA) and posts it to the NDI sender. */
importScripts('/engine.js');

const q = new URLSearchParams(location.search), part = +q.get('part'), parts = +q.get('parts');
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

/* Cuts away the empty rows above and below, so less travels. Whole rows are kept, so the sender can
   take them straight into the NDI picture in one piece. */
function crop(px, w, h) {
  let y0 = 0, y1 = h;
  const used = y => { for (let i = y * w, e = i + w; i < e; i++) if (px[i]) return true; return false; };
  while (y0 < h && !used(y0)) y0++;
  while (y1 > y0 && !used(y1 - 1)) y1--;
  if (y1 === y0) return { x: 0, y: 0, w: 0, h: 0, px: new Uint32Array(0) };
  return { x: 0, y: y0, w, h: y1 - y0, px: px.subarray(y0 * w, y1 * w) };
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
  const url = `/frame?w=${engine.W}&h=${engine.H}&n=${m.n}&parts=${parts}&top=${top}&rows=${rows}&x=${c.x}&y=${c.y}&cw=${c.w}&ch=${c.h}&b=${engine.busy ? 1 : 0}&t=${Math.round(m.now)}`;
  queue = queue.then(() => fetch(url, { method: 'POST', body: c.px }))
    .catch(() => new Promise(r => setTimeout(r, 300)))
    .then(() => postMessage({ busy: engine.busy }));
  engine.warm();
};
