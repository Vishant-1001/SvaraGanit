/* Photograph a printed question. The photo is judged on the device first, then read twice by AI on the server.
   Every place where the readings differ is put to the learner, because a blind learner cannot look at the page to check. */
import * as net from './net.js';
import { h, t, announce, radio, picked, field } from './ui.js';
import { resultView } from './screens.js';

const SEND = 1600, LOOK = 600;

/* Brightness, sharpness and print near the edges, from a greyscale array of 0..255. Pure, so it can be tested without a camera. */
export function judge(g, w, h_) {
  const sorted = Float32Array.from(g).sort(), at = q => sorted[Math.floor(q * (sorted.length - 1))], paper = at(0.9), ink = at(0.0005); // one short line of print covers far less than 1% of a page
  if (paper < 70) return { verdict: 'dark', edges: [] };
  // paper level of each tile, so that a shadow across the page is not taken for print
  const T = 24, tw = Math.ceil(w / T), th = Math.ceil(h_ / T), level = new Float32Array(tw * th);
  for (let y = 0; y < h_; y++) for (let x = 0; x < w; x++) { const k = Math.floor(y / T) * tw + Math.floor(x / T); if (g[y * w + x] > level[k]) level[k] = g[y * w + x]; }
  const darker = (x, y, k) => { const p = level[Math.floor(y / T) * tw + Math.floor(x / T)]; return p > 50 && g[y * w + x] < p * k; };
  let n = 0, faint = 0, steep = 0, grad = 0; const edge = { left: 0, right: 0, top: 0, bottom: 0 }, m = Math.max(3, Math.round(Math.min(w, h_) * 0.008));
  for (let y = 1; y < h_ - 1; y++) for (let x = 1; x < w - 1; x++) {
    const i = y * w + x, d = Math.max(Math.abs(g[i + 1] - g[i - 1]), Math.abs(g[i + w] - g[i - w]));
    if (d > 25) { grad++; if (d > (paper - ink) * 0.45) steep++; }
    if (darker(x, y, 0.88)) faint++;
    if (darker(x, y, 0.65)) { n++; if (x < m) edge.left++; if (x >= w - m) edge.right++; if (y < m) edge.top++; if (y >= h_ - m) edge.bottom++; }
  }
  // heavy blur washes print out to faint smudges: that is a different problem from a page with nothing on it
  if (n < w * h_ * 0.0002 || paper - ink < 35) return { verdict: faint > w * h_ * 0.004 ? 'blur' : 'blank', edges: [] };
  const sharp = steep / Math.max(1, grad);
  return { verdict: sharp < 0.12 ? 'blur' : 'ok', sharp, edges: Object.keys(edge).filter(k => edge[k] > m * 4) };
}

async function load(file) {
  if (file.size > 30_000_000) throw { code: 'BAD_IMAGE' };
  let bmp; try { bmp = await createImageBitmap(file, { imageOrientation: 'from-image' }); } catch { throw { code: 'BAD_IMAGE' }; }
  const draw = (max, type) => { const k = Math.min(1, max / Math.max(bmp.width, bmp.height)), c = document.createElement('canvas'); c.width = Math.max(1, Math.round(bmp.width * k)); c.height = Math.max(1, Math.round(bmp.height * k)); const x = c.getContext('2d', { willReadFrequently: type }); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.imageSmoothingQuality = 'high'; x.drawImage(bmp, 0, 0, c.width, c.height); return [c, x]; };
  const [big] = draw(SEND, false), [c, x] = draw(LOOK, true), px = x.getImageData(0, 0, c.width, c.height).data, g = new Float32Array(c.width * c.height);
  for (let i = 0; i < g.length; i++) g[i] = 0.299 * px[4 * i] + 0.587 * px[4 * i + 1] + 0.114 * px[4 * i + 2];
  return { url: big.toDataURL('image/jpeg', 0.9), ...judge(g, c.width, c.height) }; // redrawn, so location and camera details never leave the device
}

export async function photo(ctx) {
  await net.probe(); ctx.netState();
  const head = h('h1', { tabindex: -1 }, t('photo_h')), type = h('a', { class: 'btn', href: '#/import' }, t('photo_type'));
  if (!net.state.genai) return { title: t('photo_h'), el: h('div', {}, head, h('p', { class: 'note' }, t('photo_off')), h('p', { class: 'row' }, type, h('a', { class: 'btn', href: '#/library' }, t('home_choose')))) };
  const state = h('div', {}), out = h('div', {}), { bad, show } = resultView(ctx, out); let turn = 0;
  const input = extra => h('input', { type: 'file', accept: 'image/*', ...extra, onchange: async e => {
    const f = e.target.files[0], me = ++turn; if (!f) return; out.replaceChildren(); state.replaceChildren();
    try { const p = await load(f); if (me === turn) judged(p); } catch (x) { bad(x); }
    e.target.value = ''; // the same photo can be chosen again
  } });
  function judged(p) {
    const ok = p.verdict === 'ok', msg = t(`photo_${p.verdict}`), more = p.edges.length ? t('photo_edge', { side: p.edges.map(x => t(`side_${x}`)).join(', ') }) : '';
    const go = h('button', { type: 'button', class: ok ? 'primary' : '', 'aria-describedby': 'pmsg', onclick: () => read(p, go) }, t(ok ? 'photo_read' : 'photo_anyway'));
    state.replaceChildren(h('div', { class: 'panel' }, h('div', { id: 'pmsg' }, h('p', {}, h('span', { class: `chip ${ok ? 'ok' : 'warn'}` }, msg)), more && h('p', {}, more)), go)); // the check can be wrong, so it advises and never blocks
    go.focus(); announce(`${msg} ${more}`);
  }
  async function read(p, go) {
    const me = turn; go.disabled = true; announce(t('photo_busy')); out.replaceChildren(h('p', {}, t('photo_busy')));
    try { const r = await net.api('POST', '/photo', { image_base64: p.url, locale: ctx.lang, send_to_google: true }); if (me === turn) found(r); } catch (x) { if (me === turn) bad(x); } finally { go.disabled = false; }
  }
  function found(r) {
    const top = h('h2', { tabindex: -1 }, r.questions.length ? t('photo_found', { n: r.questions.length }) : t('photo_none'));
    out.replaceChildren(h('div', {}, top, r.issues.includes('ONE_READING_ONLY') && h('p', { class: 'note' }, t('photo_missed')), r.questions.map(question))); top.focus();
  }
  function question(q, i) {
    const name = `d${i}`, spots = q.segments.map((s, k) => [s, k]).filter(([s]) => s.options.length), err = h('p', { class: 'error', role: 'none', hidden: true, tabindex: -1 }, t('photo_choose'));
    const before = k => { const x = q.segments.slice(0, k).map(s => s.text || (s.options.length ? '…' : '')).join('').trim().split(/\s+/).slice(-4).join(' '); return x || t('photo_start'); };
    const said = h('p', { lang: q.locale, class: 'read' }, q.segments.map(s => s.options.length ? h('mark', {}, ` ${s.options.map(o => o || t('photo_nothing')).join(' / ')} `) : s.text));
    const text = f => q.segments.map((s, k) => { if (!s.options.length) return s.text; const v = s.options[Number(picked(f, `${name}_${k}`))]; return v ? ` ${v} ` : ' '; }).join('').replace(/ +/g, ' ').trim();
    const f = h('form', { onsubmit: async e => {
      e.preventDefault(); if (spots.some(([, k]) => !picked(f, `${name}_${k}`))) { err.hidden = false; err.focus(); return; }
      const go = f.querySelector('button.primary'), body = { problem_text: text(f), locale: q.locale, use_genai: true }; go.disabled = true; announce(t('imp_busy'));
      try { show(await net.api('POST', '/import', body), body); } catch (x) { bad(x); } finally { go.disabled = false; }
    } }, spots.map(([s, k]) => radio(`${name}_${k}`, t('photo_which', { before: before(k) }), s.options.map((o, j) => [String(j), (o || t('photo_nothing')) + (s.votes?.length ? `. ${t('photo_votes', { n: s.votes[j] })}` : '')]), null)), spots.length > 0 && h('p', { class: 'help' }, t('photo_ask')), err, h('button', { class: 'primary' }, t('photo_use')));
    const chip = { agreed: ['ok', 'photo_agreed'], doubts: ['warn', 'photo_doubts'], unclear: ['bad', 'photo_unclear'] }[q.status];
    return h('section', { class: 'sheet' }, h('h3', {}, t('photo_q', { n: q.number || i + 1 })), said, h('p', {}, h('span', { class: `chip ${chip[0]}` }, t(chip[1], { n: q.doubts }))), q.needs_figure && h('p', { class: 'note' }, t('photo_figure')),
      q.status !== 'unclear' && [f, h('p', { class: 'help' }, t('photo_limit'))]);
  }
  return { title: t('photo_h'), el: h('div', {}, head, h('p', {}, t('photo_p')), h('p', {}, t('photo_tips')), h('p', { class: 'note' }, t('photo_privacy')),
    h('div', { class: 'sheet' }, field('pcam', t('photo_take'), input({ capture: 'environment' })), field('pfile', t('photo_file'), input({}))), state, out, h('p', { class: 'row' }, type)) };
}
