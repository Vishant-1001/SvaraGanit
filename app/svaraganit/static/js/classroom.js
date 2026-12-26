/* Class screens: entering a code, and the teacher's questions, answers and comments. */
import * as K from './kernel.js';
import * as db from './store.js';
import * as net from './net.js';
import { Reaction } from './chem.js';
import { h, t, announce, radio, picked, field, errorText } from './ui.js';
import { maths } from './shared.js';
import { newSession } from './workspace.js';
import { newReaction, showReaction } from './reaction.js';

const h1 = x => h('h1', { tabindex: -1 }, x), pretty = c => `${c.slice(0, 4)} ${c.slice(4)}`;
const codeText = c => [h('span', { class: 'code', 'aria-hidden': 'true', translate: 'no' }, pretty(c)), h('span', { class: 'sr' }, [...c].join(' '))];
const fail = (el, e, map = {}) => { el.textContent = errorText(map[e.status] ? { code: map[e.status] } : e); el.hidden = false; announce(el.textContent); };
const errBox = () => h('p', { class: 'error', hidden: true });

export async function classroom(ctx) {
  const code = h('input', { type: 'text', class: 'maths', autocomplete: 'off', autocapitalize: 'characters', spellcheck: 'false', maxlength: 12, required: true });
  return { title: t('cls_h'), el: h('div', {}, h1(t('cls_h')),
    h('form', { class: 'sheet', onsubmit: e => { e.preventDefault(); ctx.go(`t/${encodeURIComponent(code.value.replace(/[\s-]/g, '').toUpperCase())}`); } }, h('h2', {}, t('cls_student')), field('code', t('cls_code'), code, t('cls_code_help')), h('button', { class: 'primary' }, t('cls_open'))),
    h('section', { class: 'sheet' }, h('h2', {}, t('cls_teacher')), h('p', {}, t('cls_teacher_p')), h('a', { class: 'btn', href: '#/teach' }, t('tch_h')))) };
}

/* ---- the student opens a question */
export async function task(ctx, raw) {
  const code = raw.replace(/[\s-]/g, '').toUpperCase(), had = (await db.sessions(ctx.profile.id)).find(r => r.task === code);
  const goOn = had && h('a', { class: 'btn primary', href: `#/${had.kind === 'reaction' ? 'balance' : 'work'}/${had.data.session_id}` }, t('continue'));
  let x; try { x = await net.api('GET', `/class/tasks/${encodeURIComponent(code)}`); } catch (e) {
    return { title: t('task_h'), el: h('div', {}, h1(t('task_h')), h('p', { class: 'error' }, errorText(e.status === 404 ? { code: 'NO_TASK' } : e)), h('p', { class: 'row' }, goOn, h('a', { class: 'btn', href: '#/class' }, t('cls_h')))) };
  }
  const chem = x.kind === 'reaction', r = chem && new Reaction(x.task.reaction);
  const start = h('button', { type: 'button', class: 'primary', onclick: async () => { start.disabled = true; if (chem) await newReaction(ctx, x.task.reaction, { task: code }); else await newSession(ctx, x.task, 'guided_practice', 3, { task: code }); } }, t('start'));
  return { title: t('task_h'), el: h('div', {}, h1(t('task_h')), h('section', { class: 'sheet' }, chem ? h('p', {}, showReaction(r, r.species.map(() => 1), ctx.lang)) : [h('p', { lang: x.task.locale }, x.task.problem_statement), h('p', {}, maths(x.task.initial_ast, ctx.lang))], h('p', {}, t('task_p')), goOn || start)) };
}

/* ---- the teacher */
export async function teach(ctx) {
  const q = h('textarea', { maxlength: 2000, required: true }), out = h('div', {}), err = errBox(), list = h('div', {}), go = h('button', { class: 'primary' }, t('tch_make'));
  async function load() {
    try { const mine = await net.api('GET', '/class/tasks'); list.replaceChildren(mine.length ? h('ul', { class: 'list' }, mine.map(x => h('li', {}, h('div', {}, h('h3', {}, x.title), h('p', {}, t('tch_row', { code: pretty(x.code), n: x.handins }))), h('a', { class: 'btn', href: `#/answers/${x.code}` }, t('tch_open'), h('span', { class: 'sr' }, `: ${x.title}`))))) : h('p', {}, t('tch_none'))); }
    catch (e) { list.replaceChildren(h('p', { class: 'error' }, errorText(e))); }
  }
  function ready(code) {
    const link = `${location.origin}/#/t/${code}`, box = h('input', { type: 'text', readonly: true, value: link }), head = h('h2', { tabindex: -1 }, t('tch_ready'));
    const copy = h('button', { type: 'button', onclick: async () => { try { await navigator.clipboard.writeText(link); announce(t('tch_copied')); } catch { box.focus(); box.select(); } } }, t('tch_copy'));
    out.replaceChildren(h('section', { class: 'panel' }, head, h('p', {}, t('tch_give')), h('p', {}, codeText(code)), field('tlink', t('tch_link'), box), ['localhost', '127.0.0.1'].includes(location.hostname) && h('p', { class: 'note' }, t('tch_local')), h('div', { class: 'row' }, copy, h('a', { class: 'btn', href: `#/answers/${code}` }, t('tch_open')))));
    head.focus();
  }
  const f = h('form', { class: 'sheet', onsubmit: async e => {
    e.preventDefault(); err.hidden = true; go.disabled = true;
    try { const r = await net.api('POST', '/class/tasks', { kind: picked(f, 'kind'), question: q.value.trim(), locale: ctx.lang }); q.value = ''; ready(r.code); await load(); } catch (x) { fail(err, x); q.focus(); } finally { go.disabled = false; }
  } }, h('h2', {}, t('tch_new')), err, radio('kind', t('tch_kind'), [['equation', t('tch_eq')], ['reaction', t('tch_chem')]], 'equation'), field('tq', t('imp_prose'), q, t('tch_q_help')), go);
  await load();
  return { title: t('tch_h'), el: h('div', {}, h1(t('tch_h')), h('p', {}, t('cls_teacher_p')), f, out, h('h2', {}, t('tch_mine')), h('p', { class: 'help' }, t('tch_private')), list) };
}

export async function answers(ctx, code) {
  let x; try { x = await net.api('GET', `/class/tasks/${encodeURIComponent(code)}/work`); } catch (e) { return { title: t('tch_h'), el: h('div', {}, h1(t('tch_h')), h('p', { class: 'error' }, errorText(e.status === 404 ? { code: 'NO_TASK' } : e)), h('a', { class: 'btn', href: '#/teach' }, t('tch_h'))) }; }
  const chem = x.kind === 'reaction', r = chem && new Reaction(x.question), when = s => new Date(s).toLocaleString(ctx.lang === 'en' ? 'en-IN' : `${ctx.lang}-IN`, { dateStyle: 'medium', timeStyle: 'short' });
  /* One comment per line. An empty comment removes it. */
  function comment(work, line) {
    const label = line < 0 ? t('ans_comment_all') : t('ans_comment', { n: line }), box = h('div', { class: 'why noprint' }); let text = work.comments.find(c => c.line === line)?.text || '';
    const show = back => { const b = h('button', { type: 'button', onclick: edit }, label, h('span', { class: 'sr' }, `, ${work.name}`)); box.replaceChildren(...[text && h('p', { class: 'com' }, text), b].filter(Boolean)); if (back) b.focus(); };
    function edit() {
      const i = h('input', { type: 'text', maxlength: 500, value: text }), err = errBox();
      box.replaceChildren(h('form', { onkeydown: e => { if (e.key === 'Escape') { e.preventDefault(); show(true); } }, onsubmit: async e => { e.preventDefault(); try { text = (await net.api('PUT', `/class/work/${work.id}/comment`, { line, text: i.value })).text; show(true); announce(t('ans_saved')); } catch (z) { fail(err, z); } } }, err, field(`c-${work.id}-${line}`, label, i), h('div', { class: 'row' }, h('button', { class: 'primary' }, t('ans_save')), h('button', { type: 'button', onclick: () => show(true) }, t('cancel'))))); i.focus();
    }
    show(); return box;
  }
  function lines(w) {
    if (chem) return w.lines.map(l => h('li', {}, h('span', { class: 'no' }, l.line), h('div', {}, showReaction(r, l.numbers, ctx.lang)), h('span', { class: `chip ${l.state === 'balanced' ? 'ok' : l.state === 'unbalanced' ? 'bad' : 'warn'}` }, t(`chem_${l.state}`)), comment(w, l.line)));
    const P = e => K.parse(e, x.symbols), start = P(w.lines[0].expression), stack = [];
    return w.lines.flatMap(l => {
      if (l.kind === 'withdraw') { stack.pop(); return []; }
      const ref = stack.findLast(s => s.valid !== false), slip = l.valid === false && ref && K.slip(P(ref.expression), l.expression, x.symbols, {}, [start]); stack.push(l);
      const [cls, key] = l.line === 0 ? ['', 'st_given'] : l.valid ? ['ok', 'st_ok'] : ['bad', 'st_bad'];
      return [h('li', { class: l.removed ? 'gone' : '' }, h('span', { class: 'no' }, l.line), h('div', {}, maths(P(l.expression), ctx.lang)), h('span', { class: `chip ${cls}` }, t(key), l.removed && `. ${t('st_gone')}`), slip && h('p', { class: 'why' }, t('ans_slip')), l.valid === false && !slip && l.code && h('p', { class: 'why' }, K.templateHint(l.code, ctx.lang, 1)), comment(w, l.line))];
    });
  }
  const one = (w, i) => h('details', { class: 'sheet', open: i === 0 }, h('summary', {}, `${w.name}: ${t(w.solved ? 'ans_solved' : 'ans_open')}, ${t('lines_n', { n: w.lines.length - 1 })}`), h('p', { class: 'help' }, t('ans_sent', { when: when(w.sent_at) })), h('ol', { class: 'ledger' }, lines(w)), comment(w, -1));
  const err = errBox(), del = h('div', {}), ask = h('button', { type: 'button', class: 'danger', onclick: () => {
    const yes = h('button', { type: 'button', class: 'danger', 'aria-describedby': 'dq', onclick: async () => { try { await net.api('DELETE', `/class/tasks/${x.code}`); ctx.go('teach'); announce(t('tch_deleted')); } catch (z) { fail(err, z); } } }, t('tch_delete_yes'));
    del.replaceChildren(h('div', { class: 'panel' }, h('p', { id: 'dq' }, t('tch_delete_q')), h('div', { class: 'row' }, yes, h('button', { type: 'button', onclick: () => { del.replaceChildren(); ask.focus(); } }, t('cancel'))))); yes.focus();
  } }, t('tch_delete'));
  return { title: x.title, el: h('div', {}, h1(x.title), h('p', {}, t('cls_code'), ': ', codeText(x.code)), h('p', { class: 'row noprint' }, h('button', { type: 'button', onclick: async () => { await ctx.render(); announce(t('ans_n', { n: document.querySelectorAll('details.sheet').length })); } }, t('ans_refresh')), h('a', { class: 'btn', href: '#/teach' }, t('tch_h'))),
    h('h2', {}, t('ans_n', { n: x.work.length })), x.work.length ? x.work.map(one) : h('p', {}, t('ans_none')), h('div', { class: 'noprint' }, err, ask, del)) };
}
