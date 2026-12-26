/* The same balance, for a chemical equation: one pan for each side, weighed element by element. */
import * as K from './kernel.js';
import * as db from './store.js';
import { Reaction, MAX } from './chem.js';
import { h, t, announce, field, errorText } from './ui.js';
import { play, tilt, stop, beam } from './balance.js';
import { bridge } from './handin.js';
import { toneBox } from './shared.js';

const SAMPLES = ['H2 + O2 -> H2O', 'N2 + H2 -> NH3', 'CH4 + O2 -> CO2 + H2O', 'Fe + O2 -> Fe2O3', 'Al + HCl -> AlCl3 + H2', 'Ca(OH)2 + HCl -> CaCl2 + H2O'];
const V = lang => K.lexicon().vocab[lang];
/* "CO" is read as two letters, "Co" as one word, so the two never sound alike. */
export const sayFormula = (f, lang) => (f.match(/[A-Z][a-z]?|\d+|[()]/g) || []).map(x => (x === '(' ? V(lang).grp_open : x === ')' ? V(lang).grp_close : x)).join(' ');
export function sayReaction(r, ns, lang) {
  const p = r.species.map((f, i) => (ns[i] > 1 ? `${ns[i]} ${V(lang).mul} ` : '') + sayFormula(f, lang)), k = r.left.length, plus = ` ${V(lang).add} `;
  return `${p.slice(0, k).join(plus)}, ${t('chem_gives')} ${p.slice(k).join(plus)}`;
}
const subs = f => f.split(/(\d+)/).filter(Boolean).map(x => (/\d/.test(x) ? h('sub', {}, x) : x));
export const showReaction = (r, ns, lang) => [h('span', { class: 'm chem', 'aria-hidden': 'true' }, r.species.flatMap((f, i) => [i === r.left.length ? ' → ' : i ? ' + ' : '', ns[i] > 1 ? `${ns[i]} ` : '', ...subs(f)])), h('span', { class: 'sr', lang }, sayReaction(r, ns, lang))];

export async function newReaction(ctx, text, extra = {}) {
  const r = new Reaction(text), id = `c-${db.token().slice(0, 20)}`, title = r.text();
  await db.saveSession({ key: `${ctx.profile.id}/${id}`, profile: ctx.profile.id, sync: 'pending', kind: 'reaction', ...extra, data: { session_id: id, status: 'open', mode: 'guided_practice', reaction: title, pack: { title, locale: ctx.lang, domain: 'reaction' }, steps: [{ step_index: 0, numbers: r.species.map(() => 1), committed_at: new Date().toISOString() }] } });
  ctx.go(`balance/${id}`);
}

export async function reaction(ctx, id) {
  if (!id) return picker(ctx);
  const rec = await db.session(`${ctx.profile.id}/${id}`), lang = ctx.lang; if (!rec || rec.kind !== 'reaction') return null;
  const d = rec.data, r = new Reaction(d.reaction), last = () => d.steps.at(-1).numbers, F = K.Frac;
  const $ = { now: h('p', {}), beam: h('div', {}), state: h('p', { class: 'state' }), rows: h('tbody', {}), tries: h('ol', { class: 'ledger' }) };
  const words = { balanced: 'chem_balanced', not_lowest: 'chem_not_lowest', unbalanced: 'chem_unbalanced' };
  function draw() {
    const ns = last(), tot = r.totals(ns), worst = tot.map(([, a, b]) => tilt(F.of(a), F.of(b))).reduce((x, y) => (Math.abs(y) > Math.abs(x) ? y : x), 0);
    $.now.replaceChildren(...showReaction(r, ns, lang)); $.beam.replaceChildren(beam(worst)); $.state.textContent = t(words[r.state(ns)]);
    $.rows.replaceChildren(...tot.map(([e, a, b]) => h('tr', {}, h('th', { scope: 'row' }, e), h('td', {}, a), h('td', {}, b), h('td', {}, h('span', { class: `chip ${a === b ? 'ok' : 'bad'}` }, t(a === b ? 'chem_same' : a > b ? 'chem_more_l' : 'chem_more_r'))))));
    const said = new Map((rec.comments || []).map(c => [c.line, c.text]));
    $.tries.replaceChildren(...d.steps.map((s, i) => { const st = r.state(s.numbers); return h('li', { class: i === d.steps.length - 1 ? 'now' : '', 'data-line': i, tabindex: said.has(i) ? -1 : null }, h('span', { class: 'no' }, i), h('div', {}, showReaction(r, s.numbers, lang)), h('span', { class: `chip ${st === 'balanced' ? 'ok' : st === 'unbalanced' ? 'bad' : 'warn'}` }, t(words[st])), said.has(i) && h('p', { class: 'why com' }, t('com_line', { x: said.get(i) }))); }));
  }
  const say = () => { const ns = last(), tot = r.totals(ns), off = tot.filter(([, a, b]) => a !== b); return `${t(words[r.state(ns)])} ${(off.length ? off : tot).map(([e, l, x]) => t('chem_say', { e, l, r: x })).join('. ')}.`; };
  const hear = async () => { if (await play(r.totals(last()).map(([, a, b]) => tilt(F.of(a), F.of(b))), ctx.profile.tones !== false)) announce(say()); };
  const inputs = r.species.map((f, i) => { const x = h('input', { type: 'number', min: 1, max: MAX, step: 1, inputmode: 'numeric', required: true, id: `n${i}`, value: String(last()[i]) }); return [x, h('div', { class: 'num' }, h('label', { for: `n${i}` }, h('span', { 'aria-hidden': 'true' }, subs(f)), h('span', { class: 'sr' }, t('chem_num', { x: sayFormula(f, lang) }))), x)]; });
  const err = h('p', { class: 'error', hidden: true }), k = r.left.length;
  const b = bridge(ctx, rec, { lines: () => d.steps.map(s => ({ numbers: s.numbers, committed_at: s.committed_at })), onComments: draw });
  const f = h('form', { class: 'sheet', novalidate: true, onsubmit: async e => {
    e.preventDefault(); const ns = inputs.map(([x]) => Number(x.value));
    try { r.state(ns); } catch (x) { err.textContent = errorText(x); err.hidden = false; inputs[Math.max(0, ns.findIndex(n => !(Number.isInteger(n) && n >= 1 && n <= MAX)))][0].focus(); announce(err.textContent); return; }
    err.hidden = true;
    if (ns.join() !== last().join() && d.steps.length < 200) {
      const from = d.steps.length; d.steps.push({ step_index: from, numbers: ns, committed_at: new Date().toISOString() }); d.solved = r.state(ns) === 'balanced';
      if (!await db.saveSessionIf(rec, from)) { await ctx.render(); announce(errorText({ code: 'TAB' })); return; }
      draw(); b.changed();
    }
    await hear();
  } }, err, h('div', { class: 'pans' }, [['left', 0, k], ['right', k, 8]].map(([s, a, z]) => h('fieldset', {}, h('legend', {}, V(lang)[s]), inputs.slice(a, z).map(x => x[1])))), h('div', { class: 'row' }, h('button', { class: 'primary' }, t('chem_check')), h('button', { type: 'button', onclick: hear }, t('bal_again'))), toneBox(ctx));
  draw();
  return { title: t('chem_h'), leave: stop, keys: n => { if (n === 8) announce(sayReaction(r, last(), lang)); else if (n === 9) hear(); return n === 8 || n === 9; },
    el: h('div', {}, h('h1', { tabindex: -1 }, t('chem_h')), b.top, h('p', {}, t('chem_p')), h('div', { class: 'sheet' }, h('h2', { id: 'cn-h' }, t('chem_counts')), $.now, $.beam, $.state, h('div', { class: 'scroll', tabindex: 0, role: 'region', 'aria-labelledby': 'cn-h' }, h('table', {}, h('thead', {}, h('tr', {}, ['chem_el', 'chem_l', 'chem_r', 'chem_state'].map(x => h('th', { scope: 'col' }, t(x))))), $.rows))),
      f, h('details', {}, h('summary', {}, t('bal_key')), h('p', {}, t('bal_how'))), h('h2', {}, t('chem_tries')), $.tries, b.send) };
}
function picker(ctx) {
  const x = h('input', { type: 'text', class: 'maths', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false' }), err = h('p', { class: 'error', hidden: true });
  const row = s => { const r = new Reaction(s); return h('li', {}, h('div', {}, showReaction(r, r.species.map(() => 1), ctx.lang)), h('button', { type: 'button', onclick: () => newReaction(ctx, s) }, t('start'), h('span', { class: 'sr' }, `: ${sayReaction(r, r.species.map(() => 1), ctx.lang)}`))); };
  return { title: t('chem_h'), el: h('div', {}, h('h1', { tabindex: -1 }, t('chem_h')), h('p', {}, t('chem_p')), h('h2', {}, t('chem_pick')), h('ul', { class: 'list' }, SAMPLES.map(row)),
    h('form', { class: 'sheet', onsubmit: async e => { e.preventDefault(); try { await newReaction(ctx, x.value.trim()); } catch (z) { err.textContent = errorText(z); err.hidden = false; announce(err.textContent); x.focus(); } } }, err, field('chem', t('chem_own'), x, t('chem_own_help')), h('button', { class: 'primary' }, t('start')))) };
}
