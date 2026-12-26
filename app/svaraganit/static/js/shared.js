/* Pieces used by more than one screen: maths with speech, and the list of lines. */
import * as K from './kernel.js';
import * as db from './store.js';
import { h, t, mathEl } from './ui.js';

/* Exactly one of the two representations reaches a screen reader: our spoken text, or the raw MathML. */
export const maths = (ast, lang, raw = false) => [mathEl(K.toMathML(ast), !raw), !raw && h('span', { class: 'sr', lang }, K.verbalize(ast, lang))];
export const nice = s => s.replaceAll('_', ' ');
/* Work from the wider earlier version: circuits, tables and the assessment slate. It can be read and saved, not continued. */
export const readOnly = d => d.mode === 'exam_slate' || !['algebra', 'reaction'].includes(d.pack.domain);
/* Sound can be switched off wherever it is used. The words stay. */
export const toneBox = ctx => h('label', { class: 'opt' }, h('input', { type: 'checkbox', checked: ctx.profile.tones !== false, onchange: async e => { ctx.profile.tones = e.target.checked; await db.saveProfile(ctx.profile); } }), t('bal_tones'));
export function ledger(s, lang, { raw = false, verdicts = null, comments = null } = {}) {
  const said = new Map((comments || []).map(c => [c.line, c.text]));
  const live = new Set(s.active().map(x => x.step_index)), cur = s.current.step_index;
  return h('ol', { class: 'ledger' }, s.steps.filter(x => x.kind === 'step').map(x => {
    const gone = !live.has(x.step_index), v = verdicts ? verdicts.find(y => y.step_index === x.step_index) : x, valid = v ? v.valid : null;
    const [cls, key] = gone ? ['', 'st_gone'] : x.step_index === 0 ? ['', 'st_given'] : valid === true ? ['ok', 'st_ok'] : valid === false ? ['bad', 'st_bad'] : ['', 'st_none'];
    return h('li', { class: gone ? 'gone' : x.step_index === cur ? 'now' : '', 'data-line': x.step_index, tabindex: said.has(x.step_index) ? -1 : null },
      h('span', { class: 'no' }, h('span', { class: 'sr' }, t('line_n', { n: x.step_index }), x.step_index === cur && `, ${t('now_line')}`, ': '), h('span', { 'aria-hidden': 'true' }, x.step_index)),
      h('div', {}, maths(s.ast(x), lang, raw)), h('span', { class: `chip ${cls}` }, t(key)),
      !gone && valid === false && h('p', { class: 'why' }, K.templateHint(v.code || 'GENERAL_NON_EQUIVALENT_STEP', lang, 1)), said.has(x.step_index) && h('p', { class: 'why com' }, t('com_line', { x: said.get(x.step_index) })));
  }));
}
/* What leaves the device when work is handed in. */
export const toSend = s => s.steps.map(({ kind, raw_expression, assumed_branch_tag, committed_at, sha256_chain_hash }) => ({ kind, raw_expression, assumed_branch_tag, committed_at, sha256_chain_hash }));
/* Lines to look at before sending. It says that a line is one key away from working, never which key: finding it is the student's. */
export function slipsIn(s, lang) {
  let ref = s.ast(s.steps[0]); const out = [];
  for (const x of s.active()) {
    if (x.valid === false) out.push(t(K.slip(ref, x.raw_expression, s.pack.allowed_symbols, s.pack.prose_givens || {}, s.relations()) ? 'hand_slip' : 'hand_bad', { n: x.step_index, x: K.verbalize(s.ast(x), lang) })); else ref = s.ast(x);
  }
  return out;
}
