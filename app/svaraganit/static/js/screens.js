/* Every screen except the workspace. Each function returns {el, title} or null when the thing is gone. */
import * as K from './kernel.js';
import * as db from './store.js';
import * as net from './net.js';
import { h, t, announce, radio, picked, field, errorText, download } from './ui.js';
import { maths, figure, tableTool, ledger, tierChip, issueList } from './shared.js';
import { newSession } from './workspace.js';
import { save, saveSvara, readSvara, teacherHtml } from './exports.js';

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
    await db.saveProfile(p); await ctx.useProfile(p); ctx.go('home');
  } },
  radio('lang', t('lang'), LANGS, d.lang), radio('who', t('who'), [['own', t('who_own')], ['guest', t('who_guest')]], 'own', t('who_help')), field('pname', t('name'), h('input', { type: 'text', autocomplete: 'off', maxlength: 40 })),
  radio('audio', t('audio'), AUDIO(), d.audio), radio('theme', t('theme'), THEMES(), d.theme), radio('size', t('size'), SIZES(), d.size), h('button', { class: 'primary' }, t('start_go')));
  f.addEventListener('change', async e => { const k = e.target.name; if (['lang', 'audio', 'theme', 'size'].includes(k)) { d[k] = e.target.value; await ctx.apply(d); if (k === 'lang') { await ctx.render(); document.querySelector('input[name="lang"]:checked')?.focus(); } } });
  el.append(f, keyHelp()); return { el, title: t('start_h') };
}

/* ---- my work */
export async function home(ctx) {
  const all = await db.sessions(ctx.profile.id), row = r => h('li', {}, h('div', {}, h('h3', { lang: r.data.pack.locale }, r.data.pack.title), h('p', {}, `${t(`mode_${r.data.mode}`)}, ${t('lines_n', { n: r.data.steps.length - 1 })}. ${t(`sync_${r.sync}`)}`)),
    h('a', { class: 'btn', href: `#/${r.data.status === 'open' ? 'work' : 'review'}/${r.data.session_id}` }, t(r.data.status === 'open' ? 'continue' : 'open_review'), h('span', { class: 'sr' }, `: ${r.data.pack.title}`)));
  const open = all.filter(r => r.data.status === 'open'), done = all.filter(r => r.data.status !== 'open');
  return { title: t('home_h'), el: h('div', {}, h1(t('home_h')), ctx.profile.name && h('p', {}, t('home_hello', { name: ctx.profile.name })), ctx.update && updateNote(ctx), !all.length && h('p', {}, t('home_empty')),
    h('p', { class: 'row' }, h('a', { class: 'btn primary', href: '#/photo' }, t('photo_h')), h('a', { class: 'btn', href: '#/library' }, t('home_choose'))), open.length > 0 && [h('h2', {}, t('home_open')), h('ul', { class: 'list' }, open.map(row))], done.length > 0 && [h('h2', {}, t('home_done')), h('ul', { class: 'list' }, done.map(row))]) };
}
const updateNote = ctx => h('p', { class: 'note' }, t('set_update'), ' ', h('button', { type: 'button', onclick: () => ctx.update.postMessage('update') }, t('set_update_go')));

/* ---- problems */
export async function library(ctx) {
  const own = (await db.packs(ctx.profile.id)).map(x => x.pack), lists = h('div', {}), order = p => p.locale === ctx.lang ? 0 : 1;
  const row = p => h('li', {}, h('div', {}, h('h3', { lang: p.locale }, p.title), h('p', {}, `${t(`dom_${p.domain}`)}, ${LANGS.find(l => l[0] === p.locale)[1]}`)), h('a', { class: 'btn', href: `#/practice/${encodeURIComponent(p.pack_id)}` }, t('lib_open'), h('span', { class: 'sr' }, `: ${p.title}`)));
  const sel = h('select', { onchange: () => draw() }, ['all', 'algebra', 'dc_circuit', 'planar_geometry', 'data_table'].map(d => h('option', { value: d }, t(d === 'all' ? 'lib_all' : `dom_${d}`))));
  const draw = () => { const ok = p => sel.value === 'all' || p.domain === sel.value, a = own.filter(ok), b = ctx.packs.filter(ok).sort((x, y) => order(x) - order(y)); lists.replaceChildren(...[a.length && h('h2', {}, t('lib_mine')), a.length && h('ul', { class: 'list' }, a.map(row)), h('h2', {}, t('lib_bundled')), h('ul', { class: 'list' }, b.map(row))].filter(Boolean)); };
  draw(); return { title: t('lib_h'), el: h('div', {}, h1(t('lib_h')), h('p', {}, t('lib_p')), field('topic', t('lib_filter'), sel), lists) };
}
export async function practice(ctx, id) {
  const p = await ctx.pack(id); if (!p) return null;
  const go = (mode, stage) => () => newSession(ctx, p, mode, stage), examBox = h('div', {});
  const card = (k, text, ...btn) => h('li', {}, h('div', {}, h('h3', {}, t(k)), h('p', {}, text)), btn);
  const start = (k, fn) => h('button', { type: 'button', onclick: fn }, t('start'), h('span', { class: 'sr' }, `: ${t(k)}`));
  const askExam = e => { const from = e.currentTarget, yes = h('button', { type: 'button', class: 'primary', 'aria-describedby': 'exq', onclick: async () => { await newSession(ctx, p, 'exam_slate', 3); } }, t('start')); examBox.replaceChildren(h('div', { class: 'panel' }, h('p', { id: 'exq' }, t('exam_confirm')), h('p', {}, t('exam_note')), h('div', { class: 'row' }, yes, h('button', { type: 'button', onclick: () => { examBox.replaceChildren(); from.focus(); } }, t('cancel'))))); yes.focus(); };
  return { title: p.title, el: h('div', {}, h1(p.title), h('p', { lang: p.locale }, p.problem_statement), h('h2', {}, t('practice_choose')), h('ul', { class: 'list' },
    p.worked_example && card('worked', t('worked_p'), h('a', { class: 'btn', href: `#/example/${encodeURIComponent(id)}` }, t('lib_open'), h('span', { class: 'sr' }, `: ${t('worked')}`))), card('guided', t('guided_p'), start('guided', go('guided_practice', 2))), card('indep', t('indep_p'), start('indep', go('guided_practice', 3))),
    p.transfer && card('transfer', t('transfer_p'), start('transfer', () => ctx.startTransfer(p))), card('exam', t('exam_p'), start('exam', askExam))), examBox, h('a', { class: 'btn', href: '#/library' }, t('back_lib'))) };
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
  if (r.data.status === 'open') { ctx.go(`work/${id}`, true); return 'moved'; }
  const s = K.Session.from(r.data); s.lang = ctx.lang;
  const ok = s.verifyChain(), box = h('div', {}, ledger(s, ctx.lang)), sum = h('p', {});
  const check = s.mode === 'transfer_check' && h('button', { type: 'button', class: 'primary', onclick: () => { const v = s.review(); box.replaceChildren(ledger(s, ctx.lang, { verdicts: v })); sum.textContent = t('rev_checked', { ok: v.filter(x => x.valid).length, n: v.length }); announce(sum.textContent); } }, t('rev_check'));
  const out = (kind, label) => h('button', { type: 'button', onclick: () => { save(s, kind, ctx.lang); announce(t('exp_done', { name: t(label) })); } }, t(label));
  const print = h('button', { type: 'button', onclick: () => window.print() }, t('exp_print'));
  return { title: t('rev_h'), el: h('div', {}, h1(t('rev_h')), h('h2', { lang: s.pack.locale }, s.pack.title), h('p', { lang: s.pack.locale }, s.pack.problem_statement), h('p', {}, h('strong', {}, t(`mode_${s.mode}`)), `. ${t(`sync_${r.sync}`)}`), box, sum, check,
    h('section', { class: 'sheet' }, h('p', {}, h('span', { class: `chip ${ok ? 'ok' : 'bad'}` }, t(ok ? 'rev_ok' : 'rev_bad'))), h('p', {}, t('rev_note')), h('p', {}, `${t('rev_code')}: `, h('code', {}, s.steps.at(-1).sha256_chain_hash))),
    h('section', { class: 'sheet noprint' }, h('h2', {}, t('exp_h')), h('p', {}, t('exp_p')), h('div', { class: 'row' }, out('teacher.html', 'exp_teacher'), print, out('math.brf', 'exp_nemeth'), out('text.brf', 'exp_bharati'), out('record.json', 'exp_record'), h('button', { type: 'button', onclick: () => saveSvara(s.pack).then(() => announce(t('exp_done', { name: t('exp_svara') }))) }, t('exp_svara'))), h('p', { class: 'help' }, t('exp_braille_note'))),
    h('p', { class: 'noprint' }, h('a', { class: 'btn', href: '#/library' }, t('back_lib')))) };
}

/* ---- import */
const b64 = f => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = () => no(r.error); r.readAsDataURL(f); });
/* What the server made of a problem, and the ways to finish it. Shared by the import and photo screens. */
export function resultView(ctx, result) {
  const bad = e => { const m = errorText(e); result.replaceChildren(h('p', { class: 'error', tabindex: -1 }, m)); announce(m); };
  const withFirst = (p, line) => { const ast = K.parse(line); if (ast.kind !== 'eq') throw { code: 'NEEDS_EQUATION' }; const text = K.unparse(ast); return { ...p, pack_id: `${p.pack_id}_${K.sha256(text).slice(0, 6)}`, initial_expression: text, initial_ast: ast, allowed_symbols: [...new Set([...K.symbolsIn(ast), ...p.allowed_symbols])] }; };
  async function keep(p) { await db.savePack(ctx.profile.id, p); announce(t('imp_ready')); ctx.go(`practice/${encodeURIComponent(p.pack_id)}`); }
  function show(r, body) {
    const p = r.pack, part = p?.scene || p?.data_table, dress = q => ({ ...q, diagram_svg: body.svg_text || null, ...(body.image_base64 ? { diagram_img: body.image_base64 } : {}) });
    const head = h('h2', { tabindex: -1 }, t('imp_result')), live = r.provenance.includes('[LIVE-GENAI]');
    const retry = async line => { try { const x = await net.api('POST', '/import', { ...body, first_line: line }); if (!x.pack) throw { code: 'NEEDS_EQUATION' }; await keep(dress(x.pack)); } catch (e) { bad(e); } };
    const kids = [head, tierChip(part || { verification_tier: r.tier }), h('p', { class: 'help' }, `${live ? '[LIVE-GENAI]' : '[OFFLINE-DETERMINISTIC]'} ${t(live ? 'imp_live' : 'imp_local')}`), issueList(r.issues)];
    if (r.tier === 'TIER_3_ABSTAINED') kids.push(h('p', {}, t('imp_tier3')));
    else {
      if (p?.scene) kids.push(figure(dress(p)));
      if (r.needs_first_line) {
        if (p?.data_table) kids.push(h('p', {}, t('imp_table_first')), tableTool(p.data_table, ctx.lang, 'P', x => keep(withFirst(p, x)).catch(bad), t('imp_use')));
        const opts = [...r.suggested_lines.map(x => [x, '']), ...r.alternatives.flatMap(a => a.equations.slice(0, 1).map(x => [x, t(`br_${a.tag}`)]))].filter(([x], i, all) => all.findIndex(y => y[0] === x) === i);
        if (opts.length) kids.push(h('h3', {}, t('imp_pick')), h('ul', { class: 'list' }, opts.map(([x, why]) => h('li', {}, h('div', {}, maths(K.parse(x), ctx.lang), why && h('p', {}, why)), h('button', { type: 'button', onclick: () => p ? keep(dress(withFirst(p, x))).catch(bad) : retry(x) }, t('imp_use'))))));
        const inp = h('input', { type: 'text', class: 'maths', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false' });
        kids.push(h('form', { onsubmit: e => { e.preventDefault(); try { K.parse(inp.value); } catch (x) { bad(x); return; } p ? Promise.resolve().then(() => keep(dress(withFirst(p, inp.value)))).catch(bad) : retry(inp.value); } }, field('wfirst', t(opts.length || p?.data_table ? 'imp_write' : 'imp_firstline'), inp, t('type_help')), h('button', { class: 'primary' }, t('imp_save'))));
      } else kids.push(h('h3', {}, t('imp_firstline')), h('p', {}, maths(p.initial_ast, ctx.lang)), h('button', { type: 'button', class: 'primary', onclick: () => keep(dress(p)).catch(bad) }, t('imp_save')));
    }
    result.replaceChildren(h('section', { class: 'sheet' }, kids.filter(Boolean))); head.focus();
  }
  return { bad, keep, show };
}
export async function importer(ctx) {
  await net.probe(); ctx.netState();
  const inputs = h('div', {}), result = h('div', {}), on = net.state.reachable, { bad, keep, show } = resultView(ctx, result);
  const kinds = ['text', 'table', 'image', 'svg', 'html', 'svara'], usable = k => on || k === 'text' || k === 'svara';
  const pickKind = radio('kind', t('imp_what'), kinds.map(k => [k, t(`imp_${k}`)]), 'text'); pickKind.querySelectorAll('input').forEach(i => { i.disabled = !usable(i.value); });
  let kind = 'text'; const v = id => f.querySelector(`#${id}`)?.value.trim() || '', file = () => f.querySelector('#ifile')?.files[0];
  const accept = { table: '.csv,.md,.html,.json,.txt', image: 'image/png,image/jpeg', svg: '.svg,image/svg+xml', html: '.html,.htm', svara: '.svara' };
  function draw() {
    const paste = ['table', 'svg', 'html'].includes(kind);
    inputs.replaceChildren(...[kind !== 'svara' && field('ititle', t('imp_title'), h('input', { type: 'text', maxlength: 200 })), kind !== 'svara' && field('iprose', t('imp_prose'), h('textarea', { maxlength: 8000 }), t('imp_prose_help')),
      ['image', 'svg'].includes(kind) && radio('dom', t('imp_domain'), [['dc_circuit', t('dom_dc_circuit')], ['planar_geometry', t('dom_planar_geometry')]], 'dc_circuit'), kind !== 'text' && field('ifile', t('imp_file'), h('input', { type: 'file', accept: accept[kind] })), paste && field('ipaste', t('imp_paste'), h('textarea', { spellcheck: 'false' })),
      ['text', 'html'].includes(kind) && field('ifirst', t('imp_first'), h('input', { type: 'text', class: 'maths', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false' }), t(on ? 'imp_first_help' : 'type_help')), net.state.genai && ['text', 'image'].includes(kind) && h('label', { class: 'opt' }, h('input', { type: 'checkbox', id: 'iai' }), t('imp_ai'))].filter(Boolean));
  }
  async function run(e) {
    e.preventDefault(); go.disabled = true; go.textContent = t('imp_busy'); announce(t('imp_busy'));
    try {
      if (kind === 'svara') { if (!file()) throw { code: 'EMPTY' }; const p = await readSvara(file()); await keep(p); return; }
      if (!net.state.reachable) { await keep(localPack()); return; }
      let text = v('ipaste'); if (['table', 'svg', 'html'].includes(kind) && file()) { if (file().size > 200000) throw { code: 'TOO_LARGE' }; text = await file().text(); }
      const body = { title: v('ititle'), locale: ctx.lang, problem_text: v('iprose'), first_line: v('ifirst') || null, use_genai: !!f.querySelector('#iai')?.checked };
      if (kind === 'table') { if (!text) throw { code: 'EMPTY' }; body.table_text = text; } if (kind === 'html') body.html_text = text || null; if (kind === 'svg') { if (!text) throw { code: 'EMPTY' }; body.svg_text = text; }
      if (kind === 'image') { if (!file()) throw { code: 'EMPTY' }; if (file().size > 4_000_000) throw { code: 'BAD_IMAGE' }; body.image_base64 = await b64(file()); }
      if (['image', 'svg'].includes(kind)) body.domain = picked(f, 'dom');
      show(await net.api('POST', '/import', body), body);
    } catch (x) { bad(x); } finally { go.disabled = false; go.textContent = t('imp_go'); }
  }
  function localPack() {
    const text = v('iprose'), first = v('ifirst') || (text.match(/[^,:;।\n]*=[^,:;।\n]*$/m) || [''])[0].trim(); if (!first) throw { code: text ? 'NEEDS_EQUATION' : 'EMPTY' };
    const ast = K.parse(first); if (ast.kind !== 'eq') throw { code: 'NEEDS_EQUATION' };
    const syms = K.symbolsIn(ast), givens = {}; for (const m of text.matchAll(/([A-Za-z]\w*)\s*=\s*(-?\d+(?:\.\d+)?)(?!\s*[-+*/^\w(])/g)) if (syms.includes(m[1]) && syms.length > 1) givens[m[1]] = Number(m[2]);
    return { schema_version: '5.0.0', pack_id: `import_${K.sha256(text + first).slice(0, 16)}`, title: v('ititle') || text.slice(0, 80) || first, problem_statement: text, domain: 'algebra', locale: ctx.lang, allowed_symbols: syms, prose_givens: givens, initial_expression: K.unparse(ast), initial_ast: ast, relations: [], source_note: '[OFFLINE-DETERMINISTIC]' };
  }
  const go = h('button', { class: 'primary' }, t('imp_go')), f = h('form', { class: 'sheet', onsubmit: run }, pickKind, inputs, go);
  pickKind.addEventListener('change', e => { kind = e.target.value; result.replaceChildren(); draw(); }); draw();
  return { title: t('imp_h'), el: h('div', {}, h1(t('imp_h')), !on && h('p', { class: 'note' }, t('imp_offline')), f, result) };
}

/* ---- settings */
export async function settings(ctx) {
  const p = ctx.profile, all = await db.profiles(), own = await db.packs(p.id), wipe = h('div', {}), ready = await ctx.offlineReady();
  const f = h('div', { class: 'sheet' }, radio('lang', t('lang'), LANGS, p.lang), radio('audio', t('audio'), AUDIO(), p.audio), h('div', { id: 'voice-note' }, p.audio === 'self' && !speechSynthesis.getVoices().some(v => v.lang.startsWith(p.lang)) && h('p', { class: 'note' }, t('audio_novoice'))),
    field('rate', t('rate'), h('select', {}, [['0.7', '0.7'], ['1', '1'], ['1.4', '1.4'], ['1.8', '1.8']].map(([v, l]) => h('option', { value: v, selected: Number(v) === Number(p.rate) }, l)))), radio('theme', t('theme'), THEMES(), p.theme), radio('size', t('size'), SIZES(), p.size), h('label', { class: 'opt' }, h('input', { type: 'checkbox', id: 'sync', checked: p.sync }), t('set_sync')));
  f.addEventListener('change', async e => { const el = e.target, k = el.name || el.id; p[k] = el.type === 'checkbox' ? el.checked : el.value; await db.saveProfile(p); await ctx.apply(p); if (k === 'lang') { await ctx.render(); document.querySelector('input[name="lang"]:checked')?.focus(); } if (k === 'sync' && p.sync) net.probe().then(() => { ctx.netState(); net.syncAll(p.id); }); announce(t('set_saved')); });
  const ask = e => { const from = e.currentTarget, yes = h('button', { type: 'button', class: 'danger', 'aria-describedby': 'wq', onclick: async () => { yes.disabled = true; await ctx.wipe(p); announce(t('set_wiped')); } }, t('set_wipe_yes')); wipe.replaceChildren(h('div', { class: 'panel' }, h('p', { id: 'wq' }, t('set_wipe_q', { name: who(p) })), h('div', { class: 'row' }, yes, h('button', { type: 'button', onclick: () => { wipe.replaceChildren(); from.focus(); } }, t('cancel'))))); yes.focus(); };
  const acr = h('button', { type: 'button', onclick: async () => { try { download('accessibility-report.json', JSON.stringify(await net.api('GET', '/acr'), null, 2), 'application/json'); announce(t('exp_done', { name: t('exp_acr') })); } catch (e) { announce(errorText(e)); } } }, t('exp_acr'));
  return { title: t('set_h'), el: h('div', {}, h1(t('set_h')), ctx.update && updateNote(ctx), f,
    h('section', { class: 'sheet' }, h('h2', {}, t('set_profile')), h('p', {}, t('set_current', { name: who(p) })), h('div', { class: 'row' }, all.filter(x => x.id !== p.id).map(x => h('button', { type: 'button', onclick: async () => { await ctx.useProfile(x); ctx.go('home'); } }, t('set_switch', { name: who(x) }))), h('button', { type: 'button', onclick: () => ctx.newProfile() }, t('set_new')), h('button', { type: 'button', class: 'danger', onclick: ask }, t('set_wipe'))), wipe),
    h('section', { class: 'sheet' }, h('h2', {}, t('set_offline')), h('p', {}, ready ? t('set_off_ready', { n: ctx.packs.length + own.length }) : t('set_off_not')), own.length > 0 && h('ul', { class: 'list' }, own.map(x => h('li', {}, h('h3', {}, x.pack.title), h('button', { type: 'button', onclick: async () => { await db.removePack(p.id, x.pack.pack_id); await ctx.render(); announce(t('set_removed')); } }, t('set_remove', { name: x.pack.title }))))), acr)) };
}

/* ---- help */
const keyHelp = () => h('section', { class: 'sheet' }, h('h2', {}, t('help_keys')), h('p', {}, t('help_keys_p')), h('table', {}, h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, t('help_key')), h('th', { scope: 'col' }, t('help_does')))),
  h('tbody', {}, [['Alt+1', 'tile_addsub'], ['Alt+2', 'tile_muldiv'], ['Alt+3', 'tile_invert'], ['Alt+4', 'tile_subst'], ['Alt+5', 'tile_type'], ['Alt+6', 'speak'], ['Alt+7', 'hint'], ['Alt+0', 'help_repeat'], ['Esc', 'help_esc']].map(([k, d]) => h('tr', {}, h('th', { scope: 'row' }, k), h('td', {}, t(d)))))));
export const help = async () => ({ title: t('help_h'), el: h('div', {}, h1(t('help_h')), keyHelp(), ['write', 'voice', 'sr', 'checks'].map(k => h('section', {}, h('h2', {}, t(`help_${k}`)), h('p', {}, t(`help_${k}_p`))))) });
export const gone = async () => ({ title: t('nf_h'), el: h('div', {}, h1(t('nf_h')), h('p', {}, t('nf_p')), h('a', { class: 'btn primary', href: '#/home' }, t('nav_home'))) });
