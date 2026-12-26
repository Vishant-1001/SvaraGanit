/* Every screen except the workspace. Each function returns {el, title} or null when the thing is gone. */
import * as K from './kernel.js';
import * as db from './store.js';
import * as net from './net.js';
import { h, t, announce, radio, picked, field, errorText } from './ui.js';
import { maths, ledger, readOnly } from './shared.js';
import { newSession } from './workspace.js';
import { saveTeacherPage } from './exports.js';
import { bridge, pullComments } from './handin.js';
import { slipsIn, toSend } from './shared.js';

const h1 = x => h('h1', { tabindex: -1 }, x);
const LANGS = [['en', 'English', 'en'], ['hi', 'हिन्दी', 'hi'], ['ta', 'தமிழ்', 'ta']];
const THEMES = () => [['light', t('theme_light')], ['yellow', t('theme_yellow')], ['white', t('theme_white')]], SIZES = () => [['1', t('size_1')], ['1.25', t('size_2')], ['1.6', t('size_3')]], AUDIO = () => [['native', t('audio_native')], ['self', t('audio_self')]];
const who = p => p.name || t(p.guest ? 'guest' : 'set_profile');
export const itemPack = (p, which) => { const i = p[which]; return { schema_version: '5.0.0', pack_id: i.item_id, title: p.title, problem_statement: i.problem_statement, domain: 'algebra', locale: p.locale, allowed_symbols: i.allowed_symbols, prose_givens: i.prose_givens || {}, initial_expression: i.initial_expression, initial_ast: K.parse(i.initial_expression, i.allowed_symbols), relations: i.relations || [], source_note: p.source_note || '' }; };

/* ---- onboarding */
export async function onboarding(ctx) {
  const d = ctx.draft, el = h('div', {}, h1(t('start_h')), h('p', {}, t('start_p')));
  const f = h('form', { class: 'sheet', onsubmit: async e => {
    e.preventDefault();
    const p = { id: db.token().slice(0, 16), token: db.token(), sync: false, rate: 1, ...d, guest: picked(f, 'who') === 'guest', name: f.querySelector('#pname').value.trim().slice(0, 40) };
    await db.saveProfile(p); await ctx.useProfile(p); ctx.go(ctx.next || 'home'); ctx.next = null;
  } },
  radio('lang', t('lang'), LANGS, d.lang), radio('who', t('who'), [['own', t('who_own')], ['guest', t('who_guest')]], 'own', t('who_help')), field('pname', t('name'), h('input', { type: 'text', autocomplete: 'off', maxlength: 40 })),
  radio('audio', t('audio'), AUDIO(), d.audio), radio('theme', t('theme'), THEMES(), d.theme), radio('size', t('size'), SIZES(), d.size), h('button', { class: 'primary' }, t('start_go')));
  f.addEventListener('change', async e => { const k = e.target.name; if (['lang', 'audio', 'theme', 'size'].includes(k)) { d[k] = e.target.value; await ctx.apply(d); if (k === 'lang') { await ctx.render(); document.querySelector('input[name="lang"]:checked')?.focus(); } } });
  el.append(f, keyHelp()); return { el, title: t('start_h') };
}

/* ---- my work */
export async function home(ctx) {
  const all = await db.sessions(ctx.profile.id), row = r => h('li', {}, h('div', {}, h('h3', { lang: r.data.pack.locale }, r.data.pack.title), h('p', {}, `${t(`mode_${r.data.mode}`)}, ${t('lines_n', { n: r.data.steps.length - 1 })}. ${t(`sync_${r.sync}`)}`), r.sent && h('p', {}, t('hand_was')), r.comments?.length > 0 && h('p', { class: 'com' }, t('com_h', { n: r.comments.length }))),
    h('a', { class: 'btn', href: `#/${r.kind === 'reaction' ? 'balance' : goOn(r) ? 'work' : 'review'}/${r.data.session_id}` }, t(goOn(r) ? 'continue' : 'open_review'), h('span', { class: 'sr' }, `: ${r.data.pack.title}`)));
  const old = all.filter(r => readOnly(r.data)), now = all.filter(r => !readOnly(r.data)), over = r => r.data.status !== 'open' || r.data.solved, open = now.filter(r => !over(r)), done = now.filter(over);
  if (all.some(r => r.sent)) pullComments(ctx.profile.id).then(async c => { if (c && /^#\/(home)?$/.test(location.hash)) { await ctx.render(); announce(t('com_h', { n: (await db.sessions(ctx.profile.id)).reduce((n, r) => n + (r.comments?.length || 0), 0) })); } }).catch(() => {});
  return { title: t('home_h'), el: h('div', {}, h1(t('home_h')), ctx.profile.name && h('p', {}, t('home_hello', { name: ctx.profile.name })), ctx.update && updateNote(ctx), !all.length && h('p', {}, t('home_empty')),
    h('p', { class: 'row' }, h('a', { class: 'btn primary', href: '#/photo' }, t('photo_h')), h('a', { class: 'btn', href: '#/import' }, t('photo_type')), h('a', { class: 'btn', href: '#/library' }, t('home_choose')), h('a', { class: 'btn', href: '#/class' }, t('cls_student'))), open.length > 0 && [h('h2', {}, t('home_open')), h('ul', { class: 'list' }, open.map(row))], done.length > 0 && [h('h2', {}, t('home_done')), h('ul', { class: 'list' }, done.map(row))], old.length > 0 && [h('h2', {}, t('home_old')), h('p', {}, t('home_old_p')), h('ul', { class: 'list' }, old.map(row))]) };
}
const goOn = r => r.data.status === 'open' && !readOnly(r.data);
const updateNote = ctx => h('p', { class: 'note' }, t('set_update'), ' ', h('button', { type: 'button', onclick: () => ctx.update.postMessage('update') }, t('set_update_go')));

/* ---- problems */
export async function library(ctx) {
  const own = (await db.packs(ctx.profile.id)).map(x => x.pack), mine = ctx.packs.filter(p => p.locale === ctx.lang), rest = ctx.packs.filter(p => p.locale !== ctx.lang);
  const row = p => h('li', {}, h('div', {}, h('h3', { lang: p.locale }, p.title), h('p', { lang: p.locale }, p.problem_statement.slice(0, 120))), h('a', { class: 'btn', href: `#/practice/${encodeURIComponent(p.pack_id)}` }, t('lib_open'), h('span', { class: 'sr' }, `: ${p.title}`)));
  const list = ps => h('ul', { class: 'list' }, ps.map(row));
  return { title: t('lib_h'), el: h('div', {}, h1(t('lib_h')), h('p', {}, t('lib_p')), own.length > 0 && [h('h2', {}, t('lib_mine')), list(own)], h('section', { class: 'sheet' }, h('h2', {}, t('chem_h')), h('p', {}, t('chem_p')), h('a', { class: 'btn', href: '#/balance' }, t('lib_open'), h('span', { class: 'sr' }, `: ${t('chem_h')}`))), h('h2', {}, t('lib_bundled')), list(mine), h('details', {}, h('summary', {}, t('lib_other')), LANGS.filter(l => l[0] !== ctx.lang).map(([k, name, lang]) => [h('h2', { lang }, name), list(rest.filter(p => p.locale === k))]))) };
}
export async function practice(ctx, id) {
  const p = await ctx.pack(id); if (!p) return null;
  const go = (mode, stage) => () => newSession(ctx, p, mode, stage);
  const card = (k, text, ...btn) => h('li', {}, h('div', {}, h('h3', {}, t(k)), h('p', {}, text)), btn);
  const start = (k, fn) => h('button', { type: 'button', onclick: fn }, t('start'), h('span', { class: 'sr' }, `: ${t(k)}`));
  return { title: p.title, el: h('div', {}, h1(p.title), h('p', { lang: p.locale }, p.problem_statement), h('h2', {}, t('practice_choose')), h('ul', { class: 'list' },
    p.worked_example && card('worked', t('worked_p'), h('a', { class: 'btn', href: `#/example/${encodeURIComponent(id)}` }, t('lib_open'), h('span', { class: 'sr' }, `: ${t('worked')}`))), card('guided', t('guided_p'), start('guided', go('guided_practice', 2))), card('indep', t('indep_p'), start('indep', go('guided_practice', 3))),
    p.transfer && card('transfer', t('transfer_p'), start('transfer', () => ctx.startTransfer(p)))), h('a', { class: 'btn', href: '#/library' }, t('back_lib'))) };
}
export async function example(ctx, id) {
  const p = await ctx.pack(id), w = p?.worked_example; if (!w) return null;
  const list = h('ol', { class: 'ledger' }); let n = 0;
  const line = (expr, reason) => { const ast = K.parse(expr, w.allowed_symbols), li = h('li', { tabindex: -1 }, h('span', { class: 'no' }, n), h('div', {}, maths(ast, ctx.lang)), h('span', {}), reason && h('p', { class: 'why', lang: p.locale }, reason)); list.append(li); n++; return [li, `${K.verbalize(ast, ctx.lang)}. ${reason || ''}`]; };
  line(w.initial_expression);
  const next = h('button', { type: 'button', class: 'primary', onclick: () => { const st = w.steps[n - 1], [, say] = line(st.expression, st.reason); if (n > w.steps.length) { next.hidden = true; after.hidden = false; after.querySelector('button').focus(); announce(`${say} ${t('worked_end')}`); } else announce(say); } }, t('worked_next'));
  const after = h('div', { class: 'row', hidden: true }, h('button', { type: 'button', class: 'primary', onclick: () => newSession(ctx, p, 'guided_practice', 2) }, t('guided')));
  return { title: t('worked'), el: h('div', {}, h1(t('worked')), h('p', { lang: p.locale }, w.problem_statement), list, next, after, h('p', {}, h('a', { class: 'btn', href: `#/practice/${encodeURIComponent(id)}` }, t('back_lib')))) };
}

/* ---- review and export */
export async function review(ctx, id) {
  const r = await db.session(`${ctx.profile.id}/${id}`); if (!r) return null;
  if (goOn(r)) { ctx.go(`work/${id}`, true); return 'moved'; }
  const s = K.Session.from(r.data); s.lang = ctx.lang;
  const box = h('div', {}), draw = () => box.replaceChildren(ledger(s, ctx.lang, { comments: r.comments })), b = bridge(ctx, r, { lines: () => toSend(s), check: () => slipsIn(s, ctx.lang), onComments: draw }), sum = h('p', {});
  draw();
  const check = s.mode === 'transfer_check' && h('button', { type: 'button', class: 'primary', onclick: () => { const v = s.review(); box.replaceChildren(ledger(s, ctx.lang, { verdicts: v })); sum.textContent = t('rev_checked', { ok: v.filter(x => x.valid).length, n: v.length }); announce(sum.textContent); } }, t('rev_check'));
  const page = h('button', { type: 'button', class: 'primary', onclick: () => { saveTeacherPage(s, ctx.lang); announce(t('exp_done', { name: t('exp_teacher') })); } }, t('exp_teacher'));
  return { title: t('rev_h'), el: h('div', {}, h1(t('rev_h')), b.top, h('h2', { lang: s.pack.locale }, s.pack.title), h('p', { lang: s.pack.locale }, s.pack.problem_statement), h('p', {}, h('strong', {}, t(`mode_${s.mode}`)), `. ${t(`sync_${r.sync}`)}`), box, sum, check, b.send,
    h('section', { class: 'sheet noprint' }, h('h2', {}, t('exp_h')), h('p', {}, t('exp_p')), h('div', { class: 'row' }, page, h('button', { type: 'button', onclick: () => window.print() }, t('exp_print')))),
    h('p', { class: 'noprint' }, h('a', { class: 'btn', href: '#/library' }, t('back_lib')))) };
}

/* ---- type a question */
const b64 = f => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = () => no(r.error); r.readAsDataURL(f); });
/* The equation found in a question, and the ways to finish it. Shared by the typing and photo screens. */
export function resultView(ctx, result) {
  const bad = e => { const m = errorText(e); result.replaceChildren(h('p', { class: 'error', tabindex: -1 }, m)); announce(m); };
  async function keep(p) { await db.savePack(ctx.profile.id, p); announce(t('imp_ready')); ctx.go(`practice/${encodeURIComponent(p.pack_id)}`); }
  /* The learner's own first line, or a different one from the text. Refused here if it cannot be finished. */
  function pack(body, line, note = '') {
    const ast = K.parse(line), text = body.problem_text; if (ast.kind !== 'eq') throw { code: 'NEEDS_EQUATION' };
    const syms = K.symbolsIn(ast), givens = {}; for (const m of text.matchAll(/(?<![-+*/^()=\w.−×÷]\s*)([A-Za-z]\w*)\s*=\s*(-?\d+(?:\.\d+)?)(?!\s*[-+*/^\w(])/g)) if (syms.includes(m[1]) && syms.length > 1) givens[m[1]] = Number(m[2]);
    const why = K.scopeIssue([ast], givens); if (why) throw { code: why };
    return { schema_version: '5.0.0', pack_id: `import_${K.sha256(text + line).slice(0, 16)}`, title: text.replace(/\s+/g, ' ').slice(0, 80) || line, problem_statement: text, domain: 'algebra', locale: body.locale, allowed_symbols: syms, prose_givens: givens, initial_expression: K.unparse(ast), initial_ast: ast, relations: [], source_note: note };
  }
  function show(r, body) {
    const live = r.provenance.includes('[LIVE-GENAI]'), head = h('h2', { tabindex: -1 }, t('imp_result')), kids = [head];
    const own = label => { const inp = h('input', { type: 'text', class: 'maths', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false' });
      return h('form', { onsubmit: async e => { e.preventDefault(); try { await keep(pack(body, inp.value.trim())); } catch (x) { bad2(x); } } }, field('wfirst', t(label), inp, t('type_help')), h('button', { class: r.pack ? '' : 'primary' }, t('imp_save'))); };
    const err = h('p', { class: 'error', hidden: true }), bad2 = x => { err.textContent = errorText(x); err.hidden = false; announce(err.textContent); };
    if (r.pack) kids.push(h('p', {}, maths(r.pack.initial_ast, ctx.lang)), live && h('p', {}, h('span', { class: 'chip warn' }, t('imp_live'))), h('button', { type: 'button', class: 'primary', onclick: () => keep(r.pack).catch(bad) }, t('imp_save')), live && h('details', {}, h('summary', {}, t('imp_write')), own('imp_firstline')), err);
    else kids.push(h('p', {}, t('iss_NO_EQUATION_FOUND')), r.issues.some(x => x.startsWith('GENAI_')) && h('p', { class: 'note' }, t('iss_AI_FAILED')), own('imp_firstline'), err);
    result.replaceChildren(h('section', { class: 'sheet' }, kids.filter(Boolean))); head.focus();
  }
  /* Same answer as the server gives, for use without a connection. */
  function local(body) {
    const eqs = K.equationsIn(body.problem_text).flatMap(x => { try { const a = K.parse(x); return a.kind === 'eq' && K.symbolsIn(a).length ? [K.unparse(a)] : []; } catch { return []; } });
    if (!eqs.length) return { pack: null, issues: [], provenance: [] };
    const p = pack(body, eqs[0]), why = K.scopeIssue(eqs.map(x => K.parse(x)), p.prose_givens); if (why) throw { code: why };
    return { pack: p, issues: [], provenance: [] };
  }
  return { bad, show, local };
}
export async function importer(ctx) {
  await net.probe(); ctx.netState();
  const result = h('div', {}), { bad, show, local } = resultView(ctx, result), ai = net.state.genai && h('label', { class: 'opt' }, h('input', { type: 'checkbox', id: 'iai' }), t('imp_ai'));
  const go = h('button', { class: 'primary' }, t('imp_go')), box = h('textarea', { maxlength: 8000 });
  const f = h('form', { class: 'sheet', onsubmit: async e => {
    e.preventDefault(); const text = box.value.trim(); if (!text) { bad({ code: 'EMPTY' }); box.focus(); return; }
    const body = { locale: ctx.lang, problem_text: text, use_genai: !!f.querySelector('#iai')?.checked }; go.disabled = true; announce(t('imp_busy'));
    try { let r; try { r = net.state.reachable ? await net.api('POST', '/import', body) : local(body); } catch (x) { if (x.code !== 'OFFLINE') throw x; r = local(body); } show(r, body); } catch (x) { bad(x); } finally { go.disabled = false; }
  } }, field('iprose', t('imp_prose'), box, t('imp_prose_help')), ai, go);
  return { title: t('imp_h'), el: h('div', {}, h1(t('imp_h')), h('p', {}, t('imp_scope')), f, result) };
}

/* ---- settings */
export async function settings(ctx) {
  const p = ctx.profile, all = await db.profiles(), own = await db.packs(p.id), wipe = h('div', {}), ready = await ctx.offlineReady();
  const f = h('div', { class: 'sheet' }, radio('lang', t('lang'), LANGS, p.lang), radio('audio', t('audio'), AUDIO(), p.audio), h('div', { id: 'voice-note' }, p.audio === 'self' && !speechSynthesis.getVoices().some(v => v.lang.startsWith(p.lang)) && h('p', { class: 'note' }, t('audio_novoice'))),
    field('rate', t('rate'), h('select', {}, [['0.7', '0.7'], ['1', '1'], ['1.4', '1.4'], ['1.8', '1.8']].map(([v, l]) => h('option', { value: v, selected: Number(v) === Number(p.rate) }, l)))), radio('theme', t('theme'), THEMES(), p.theme), radio('size', t('size'), SIZES(), p.size), h('label', { class: 'opt' }, h('input', { type: 'checkbox', id: 'sync', checked: p.sync }), t('set_sync')));
  f.addEventListener('change', async e => { const el = e.target, k = el.name || el.id; p[k] = el.type === 'checkbox' ? el.checked : el.value; await db.saveProfile(p); await ctx.apply(p); if (k === 'lang') { await ctx.render(); document.querySelector('input[name="lang"]:checked')?.focus(); } if (k === 'sync' && p.sync) net.probe().then(() => { ctx.netState(); net.syncAll(p.id); }); announce(t('set_saved')); });
  const ask = e => { const from = e.currentTarget, yes = h('button', { type: 'button', class: 'danger', 'aria-describedby': 'wq', onclick: async () => { yes.disabled = true; await ctx.wipe(p); announce(t('set_wiped')); } }, t('set_wipe_yes')); wipe.replaceChildren(h('div', { class: 'panel' }, h('p', { id: 'wq' }, t('set_wipe_q', { name: who(p) })), h('div', { class: 'row' }, yes, h('button', { type: 'button', onclick: () => { wipe.replaceChildren(); from.focus(); } }, t('cancel'))))); yes.focus(); };
  return { title: t('set_h'), el: h('div', {}, h1(t('set_h')), ctx.update && updateNote(ctx), f,
    h('section', { class: 'sheet' }, h('h2', {}, t('set_profile')), h('p', {}, t('set_current', { name: who(p) })), h('div', { class: 'row' }, all.filter(x => x.id !== p.id).map(x => h('button', { type: 'button', onclick: async () => { await ctx.useProfile(x); ctx.go('home'); } }, t('set_switch', { name: who(x) }))), h('button', { type: 'button', onclick: () => ctx.newProfile() }, t('set_new')), h('button', { type: 'button', class: 'danger', onclick: ask }, t('set_wipe'))), wipe),
    h('section', { class: 'sheet' }, h('h2', {}, t('set_offline')), h('p', {}, ready ? t('set_off_ready', { n: ctx.packs.length + own.length }) : t('set_off_not')), own.length > 0 && h('ul', { class: 'list' }, own.map(x => h('li', {}, h('h3', {}, x.pack.title), h('button', { type: 'button', onclick: async () => { await db.removePack(p.id, x.pack.pack_id); await ctx.render(); announce(t('set_removed')); } }, t('set_remove', { name: x.pack.title }))))))) };
}

/* ---- help */
const keyHelp = () => h('section', { class: 'sheet' }, h('h2', {}, t('help_keys')), h('p', {}, t('help_keys_p')), h('table', {}, h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, t('help_key')), h('th', { scope: 'col' }, t('help_does')))),
  h('tbody', {}, [['Alt+1', 'tile_addsub'], ['Alt+2', 'tile_muldiv'], ['Alt+3', 'tile_invert'], ['Alt+4', 'tile_subst'], ['Alt+5', 'tile_type'], ['Alt+6', 'speak'], ['Alt+7', 'hint'], ['Alt+8', 'help_line'], ['Alt+9', 'bal_h'], ['Alt+0', 'help_repeat'], ['Esc', 'help_esc']].map(([k, d]) => h('tr', {}, h('th', { scope: 'row' }, k), h('td', {}, t(d)))))));
export const help = async () => ({ title: t('help_h'), el: h('div', {}, h1(t('help_h')), keyHelp(), ['write', 'voice', 'sr', 'checks'].map(k => h('section', {}, h('h2', {}, t(`help_${k}`)), h('p', {}, t(`help_${k}_p`))))) });
export const gone = async () => ({ title: t('nf_h'), el: h('div', {}, h1(t('nf_h')), h('p', {}, t('nf_p')), h('a', { class: 'btn primary', href: '#/home' }, t('nav_home'))) });
