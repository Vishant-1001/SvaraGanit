/* Start-up, routing, shell and the assessment lock. */
import * as K from './kernel.js';
import * as db from './store.js';
import * as net from './net.js';
import { loadLocale, t, h, audio, announce, repeat, errorText } from './ui.js';
import * as S from './screens.js';
import { photo } from './photo.js';
import { workspace, newSession } from './workspace.js';

const view = document.getElementById('view'), nav = document.getElementById('nav');
let loaded = null, shown = null, run = 0;
const json = p => fetch(p).then(r => { if (!r.ok) throw new Error(p); return r.json(); });
const ctx = {
  profile: null, lang: 'en', packs: [], draft: null, lock: null, update: null, root: view,
  go(path, replace = false) { if (replace) history.replaceState(null, '', `#/${path}`); if (replace || location.hash === `#/${path}`) return ctx.render(); location.hash = `/${path}`; },
  render,
  async pack(id) { return ctx.packs.find(p => p.pack_id === id) || (await db.packs(ctx.profile.id)).find(x => x.pack.pack_id === id)?.pack; },
  startTransfer: p => newSession(ctx, S.itemPack(p, 'transfer'), 'transfer_check', 3),
  async apply(p) {
    ctx.lang = p.lang; if (loaded !== p.lang) { await loadLocale(p.lang); loaded = p.lang; }
    Object.assign(audio, { mode: p.audio, rate: Number(p.rate || 1), lang: p.lang }); if (p.audio !== 'self' && 'speechSynthesis' in window) speechSynthesis.cancel();
    document.documentElement.dataset.theme = p.theme; document.documentElement.style.setProperty('--size', p.size);
    net.state.token = p.token || null; net.state.sync = !!p.sync; shell();
  },
  async useProfile(p) { ctx.profile = p; ctx.draft = null; await db.set('current', p.id); await ctx.apply(p); await ctx.refreshLock(); },
  newProfile() { ctx.draft = { lang: ctx.lang, audio: ctx.profile.audio, theme: ctx.profile.theme, size: ctx.profile.size }; ctx.profile = null; shell(); ctx.go('start'); },
  async wipe(p) { await db.set('wipes', [...((await db.get('wipes')) || []), p.token]); await db.wipeProfile(p.id); await db.set('current', null); ctx.newProfile(); net.flushWipes().catch(() => {}); },
  async refreshLock() { ctx.lock = ctx.profile ? (await db.sessions(ctx.profile.id)).find(r => r.data.mode === 'exam_slate' && r.data.status === 'open')?.data.session_id || null : null; shell(); },
  async offlineReady() { return !!(navigator.serviceWorker?.controller && await caches.match('/static/data/packs.json')); },
  netState,
};
function netState() { document.getElementById('net').textContent = t(net.state.reachable ? 'net_online' : 'net_offline'); }
function shell() {
  document.getElementById('skip').textContent = t('skip'); nav.setAttribute('aria-label', t('nav')); nav.hidden = !ctx.profile || !!ctx.lock;
  const here = location.hash.slice(2).split('/')[0] || 'home', of = { practice: 'library', example: 'library', work: 'home', review: 'home', photo: 'home' };
  nav.replaceChildren(...['home', 'library', 'import', 'settings', 'help'].map(r => h('a', { href: `#/${r}`, 'aria-current': (of[here] || here) === r ? 'page' : null }, t(`nav_${r}`)))); netState();
}
const ROUTES = { start: S.onboarding, home: S.home, library: S.library, practice: S.practice, example: S.example, import: S.importer, photo, work: workspace, review: S.review, settings: S.settings, help: S.help };
async function render(first = false) {
  const me = ++run; document.getElementById('live').textContent = '';
  let [name = '', arg = ''] = location.hash.slice(2).split('/'); name ||= 'home';
  if (!ctx.profile) { if (name !== 'start') history.replaceState(null, '', '#/start'); name = 'start'; ctx.draft ||= { lang: 'en', audio: 'native', theme: matchMedia('(prefers-contrast: more)').matches ? 'white' : 'light', size: '1' }; }
  else if (name === 'start') { history.replaceState(null, '', '#/home'); name = 'home'; }
  await (ctx.profile && ctx.refreshLock()); let blocked = false;
  if (ctx.lock && !(name === 'work' && arg === ctx.lock)) { blocked = !first; history.replaceState(null, '', `#/work/${ctx.lock}`); [name, arg] = ['work', ctx.lock]; }
  let out; try { out = await (ROUTES[name] || S.gone)(ctx, decodeURIComponent(arg)); if (out === 'moved') return; out ||= await S.gone(ctx); } catch (e) { console.error(e); out = { title: 'SvaraGanit', el: h('div', {}, h('h1', { tabindex: -1 }, 'SvaraGanit'), h('p', { class: 'error' }, errorText(e))) }; }
  if (me !== run) return;
  shown?.leave?.(); shown = out; view.replaceChildren(out.el); document.title = `${out.title} | SvaraGanit`; shell(); scrollTo(0, 0);
  if (first !== true) view.querySelector('h1')?.focus();
  if (blocked) announce(t('exam_redirect'));
}

/* Self-voicing mode names whatever receives focus. In screen-reader mode this does nothing. */
document.addEventListener('focusin', e => {
  if (audio.mode !== 'self') return;
  const x = e.target, lab = x.getAttribute('aria-label') || [...(x.labels || [])].map(l => l.textContent).join(' ') || x.textContent, d = (x.getAttribute('aria-describedby') || '').split(' ').map(i => i && document.getElementById(i)?.textContent).filter(Boolean).join('. ');
  speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance([lab, x.value && x.matches('input[type=text],select') && x.value, d].filter(Boolean).join('. ').slice(0, 400)); u.lang = { en: 'en-IN', hi: 'hi-IN', ta: 'ta-IN' }[ctx.lang]; u.rate = audio.rate; speechSynthesis.speak(u);
});
document.addEventListener('keydown', e => {
  if (!e.altKey || e.ctrlKey || e.metaKey || !/^Digit[0-7]$/.test(e.code)) return;
  const n = Number(e.code.slice(5)); if (n === 0) { e.preventDefault(); repeat(); } else if (shown?.keys?.(n)) e.preventDefault();
});
addEventListener('hashchange', () => render());
document.getElementById('skip').addEventListener('click', e => { e.preventDefault(); view.focus(); });
async function connect() { await net.probe(); netState(); if (net.state.reachable) { await net.flushWipes().catch(() => {}); if (ctx.profile?.sync) net.syncAll(ctx.profile.id); } }
addEventListener('online', connect); addEventListener('offline', () => { net.state.reachable = false; netState(); });

async function boot() {
  const [lex, br, packs] = await Promise.all(['lexicon', 'braille', 'packs'].map(n => json(`/static/data/${n}.json`)));
  K.init(lex, br); ctx.packs = packs;
  const id = await db.get('current'), p = id && (await db.profiles()).find(x => x.id === id);
  if (p) await ctx.useProfile(p); else await ctx.apply({ lang: 'en', audio: 'native', theme: 'light', size: '1' });
  await render(true); document.documentElement.dataset.ready = 'yes';
  connect();
  if ('serviceWorker' in navigator && isSecureContext) {
    const had = !!navigator.serviceWorker.controller, reg = await navigator.serviceWorker.register('/sw.js'), wait = w => { if (had || reg.active) { ctx.update = w; if (/^#\/(home|settings)?$/.test(location.hash)) render(true); } };
    if (reg.waiting) wait(reg.waiting);
    reg.addEventListener('updatefound', () => { const w = reg.installing; w.addEventListener('statechange', () => { if (w.state === 'installed' && had) wait(w); }); });
    navigator.serviceWorker.addEventListener('controllerchange', () => { if (had) location.reload(); });
  }
}
boot().catch(e => { console.error(e); view.replaceChildren(h('p', { class: 'error' }, 'SvaraGanit could not start. Reload the page.')); });
