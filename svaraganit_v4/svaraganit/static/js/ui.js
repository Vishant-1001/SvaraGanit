/* Small DOM helpers, translations and the one live region. */
let words = {}, base = {};
export async function loadLocale(lang) {
  const j = l => fetch(`/static/locales/${l}.json`).then(r => r.json());
  base = Object.keys(base).length ? base : await j('en');
  words = lang === 'en' ? base : await j(lang);
  document.documentElement.lang = lang;
}
export function t(key, vars = {}) {
  let s = words[key] ?? base[key];
  if (s === undefined) { console.error(`Missing text: ${key}`); s = key; }
  return s.replace(/\{(\w+)\}/g, (_, k) => vars[k] ?? '');
}
export function h(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k === 'value' || k === 'checked' || k === 'disabled' || k === 'selected') e[k] = v;
    else e.setAttribute(k, v === true ? '' : v);
  }
  e.append(...kids.flat(9).filter(x => x !== null && x !== undefined && x !== false));
  return e;
}
/* MathML comes only from our own serializer, from a validated tree. It is parsed as XML, never as HTML. */
export const mathEl = (xml, hidden = true) => { const m = document.importNode(new DOMParser().parseFromString(xml, 'application/xml').documentElement, true); if (hidden) m.setAttribute('aria-hidden', 'true'); return h('span', { class: 'm' }, m); };

export const audio = { mode: 'native', rate: 1, lang: 'en' };
const TAG = { en: 'en-IN', hi: 'hi-IN', ta: 'ta-IN' };
let last = '', timer;
/* In screen-reader mode speechSynthesis is never touched. In self-voicing mode the live region is switched off, so nothing speaks twice. */
export function announce(msg, lang = audio.lang) {
  if (!msg) return;
  last = msg;
  const live = document.getElementById('live');
  live.setAttribute('aria-live', audio.mode === 'self' ? 'off' : 'polite');
  live.lang = lang; live.textContent = '';
  clearTimeout(timer);
  timer = setTimeout(() => { live.textContent = msg; }, 60);
  if (audio.mode === 'self') { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(msg); u.lang = TAG[lang]; u.rate = audio.rate; speechSynthesis.speak(u); }
}
export const repeat = () => announce(last);
export const quiet = () => { if (audio.mode === 'self') speechSynthesis.cancel(); };

export const radio = (name, legend, options, value, help) => h('fieldset', {}, h('legend', {}, legend), help && h('p', { class: 'help' }, help),
  options.map(([v, label, lang]) => h('label', { class: 'opt', lang }, h('input', { type: 'radio', name, value: v, checked: v === value }), label)));
export const picked = (root, name) => root.querySelector(`input[name="${name}"]:checked`)?.value;
export const field = (id, label, input, help) => { input.id = id; if (help) input.setAttribute('aria-describedby', `${id}-h`); return h('div', { class: 'field' }, h('label', { for: id }, label), help && h('p', { class: 'help', id: `${id}-h` }, help), input); };
export function download(name, data, type) {
  const u = URL.createObjectURL(data instanceof Blob ? data : new Blob([data], { type }));
  h('a', { href: u, download: name }).click(); setTimeout(() => URL.revokeObjectURL(u), 10000);
}
export const errorText = e => { const k = `err_${e.code}`; const s = words[k] ?? base[k]; return s ? s.replace('{detail}', String(e.detail || '').replaceAll('_', ' ')) : t('err_GENERIC'); };

let beepCtx;
export async function earcon() {
  beepCtx ||= new AudioContext(); await beepCtx.resume();
  const o = beepCtx.createOscillator(), g = beepCtx.createGain(), n = beepCtx.currentTime;
  o.frequency.value = 880; g.gain.setValueAtTime(0.0001, n); g.gain.exponentialRampToValueAtTime(0.25, n + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, n + 0.12);
  o.connect(g).connect(beepCtx.destination); o.start(); o.stop(n + 0.13);
  await new Promise(r => { o.onended = r; });
}
