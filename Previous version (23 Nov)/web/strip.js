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

/* Cuts away the empty margins, so only the lettering travels. */
function crop(px, w, h) {
  let y0 = 0, y1 = h, x0 = w, x1 = 0;
  const used = y => { for (let i = y * w, e = i + w; i < e; i++) if (px[i]) return true; return false; };
  while (y0 < h && !used(y0)) y0++;
  while (y1 > y0 && !used(y1 - 1)) y1--;
  for (let y = y0; y < y1; y++) {
    const o = y * w;
    for (let x = 0; x < x0; x++) if (px[o + x]) { x0 = x; break; }
    for (let x = w - 1; x >= x1; x--) if (px[o + x]) { x1 = x + 1; break; }
  }
  if (y1 === y0) return { x: 0, y: 0, w: 0, h: 0, px: new Uint32Array(0) };
  const cw = x1 - x0, out = new Uint32Array(cw * (y1 - y0));
  for (let y = y0; y < y1; y++) out.set(px.subarray(y * w + x0, y * w + x1), (y - y0) * cw);
  return { x: x0, y: y0, w: cw, h: y1 - y0, px: out };
}

let queue = Promise.resolve();
onmessage = e => {
  const m = e.data;
  if (m.state) {
    engine.setConfig(m.state.cfg);
    fit();
    engine.setSlide(m.state.slide, m.now);
    engine.next(m.state.next, m.now);
    return;
  }
  engine.render(g, m.now);
  const c = crop(new Uint32Array(g.getImageData(0, 0, engine.W, rows).data.buffer), engine.W, rows);
  const url = `/frame?w=${engine.W}&h=${engine.H}&n=${m.n}&parts=${parts}&top=${top}&rows=${rows}&x=${c.x}&y=${c.y}&cw=${c.w}&ch=${c.h}`;
  queue = queue.then(() => fetch(url, { method: 'POST', body: c.px }))
    .catch(() => new Promise(r => setTimeout(r, 300)))
    .then(() => postMessage({ busy: engine.busy }));
};
