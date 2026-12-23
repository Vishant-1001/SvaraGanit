/* Pieces used by more than one screen: maths with speech, figure description, table explorer, step ledger. */
import * as K from './kernel.js';
import { h, t, mathEl, announce, errorText } from './ui.js';

/* Exactly one of the two representations reaches a screen reader: our spoken text, or the raw MathML. */
export const maths = (ast, lang, raw = false) => [mathEl(K.toMathML(ast), !raw), !raw && h('span', { class: 'sr', lang }, K.verbalize(ast, lang))];
export const nice = s => s.replaceAll('_', ' ');
export const tierChip = part => part && h('p', {}, h('span', { class: `chip ${part.verification_tier === 'TIER_1_VERIFIED' ? 'ok' : part.verification_tier === 'TIER_3_ABSTAINED' ? 'bad' : 'warn'}` }, t(`tier_${part.verification_tier}`)), part.human_confirmed && [' ', h('span', { class: 'chip ok' }, t('teacher_ok'))]);

const ISSUE = [[/^LABEL|LABELS_DIS|UNKNOWN_LABEL/, 'LABELS'], [/MISMATCH:|DISAGREE|VIOLATION|VALUE_NOT_STATED|NON_POSITIVE/, 'MISMATCH'], [/^(LOW_CONTRAST|NO_INK|UNEXPLAINED|UNSUPPORTED_STROKES|EXTRA_LINES|UNRECOGNISED)/, 'UNREADABLE'],
  [/^(OPEN_TERMINAL|OUTLINE|NO_BATTERY|NO_COMPONENTS|NOT_SERIES|NOT_A_TRIANGLE)/, 'NOT_COMPLETE'], [/^GENAI_/, 'AI_FAILED']];
const KNOWN = ['HEADERS_INFERRED', 'MISSING_VALUES', 'RAGGED_ROWS', 'DUPLICATE_HEADERS', 'BLANK_HEADERS', 'AMBIGUOUS_UNITS', 'TOTAL_MISMATCH', 'NON_NUMERIC_VALUES', 'MULTIPLE_TABLES_FIRST_USED', 'CROSSING_WITHOUT_DOT', 'NO_EQUATION_FOUND', 'AI_DRAFTED_EQUATION'];
export function issueList(codes) {
  const keys = [...new Set(codes.map(c => { const b = c.split(':')[0]; return KNOWN.includes(b) ? b : (ISSUE.find(([re]) => re.test(c)) || [0, 'OTHER'])[1]; }))];
  return keys.length > 0 && h('ul', {}, keys.map(k => h('li', {}, t(`iss_${k}`))));
}

export function figure(pack) {
  const s = pack.scene;
  if (!s) return null;
  const src = pack.diagram_img || (pack.diagram_svg && `data:image/svg+xml;charset=utf-8,${encodeURIComponent(pack.diagram_svg)}`);
  const name = n => s.nodes.find(x => x.id === n)?.label || n;
  const val = e => e.numeric_value === null || e.numeric_value === undefined ? '' : `, ${e.numeric_value} ${{ ohm: 'Ω', V: 'V' }[e.unit] || ''}`.trimEnd();
  const item = e => t(`fig_${e.kind}`, { name: nice(e.symbol || ''), val: val(e), u: name(e.u), v: name(e.v) });
  const corners = s.nodes.filter(n => n.kind === 'vertex').sort((a, b) => a.label < b.label ? -1 : 1)
    .map(n => t('fig_vertex', { name: n.label, val: pack.prose_givens[`angle_${n.label}`] ? `, ${pack.prose_givens[`angle_${n.label}`]}°` : '' }));
  return h('section', {}, h('h3', {}, t('figure')), src && h('img', { class: 'figure', src, alt: `${t('figure')}. ${t('fig_parts')}: ${s.edges.length + corners.length}` }), tierChip(s), issueList(s.discordance_reasons),
    h('details', { open: !src }, h('summary', {}, t('fig_parts')), h('ul', {}, corners.map(c => h('li', {}, c)), s.edges.map(e => h('li', {}, item(e))))));
}

/* Native table. Each data cell is one button that names its full header path; arrow keys move, one Tab stop. */
export function tableTool(table, lang, sym, onSetup, useLabel) {
  const picked = [], buttons = [], rows = table.row_headers.length, cols = table.column_headers.length;
  const list = h('p', { class: 'help' }, t('table_none')), out = h('div', {}), depth = Math.max(1, ...table.column_paths.map(p => p.length)), rh = Math.max(1, ...table.row_paths.map(p => p.length));
  const head = Array.from({ length: depth }, (_, d) => {
    const tr = h('tr', {});
    if (d === 0) for (let i = 0; i < rh; i++) { const n = table.row_header_names[i]; tr.append(h(n ? 'th' : 'td', { rowspan: depth, scope: n && 'col' }, n || '')); }
    for (let c = 0; c < cols;) {
      const path = table.column_paths[c] || [table.column_headers[c]]; let span = 1;
      while (d < depth - 1 && c + span < cols && (table.column_paths[c + span] || []).slice(0, d + 1).join('\u0001') === path.slice(0, d + 1).join('\u0001')) span++;
      tr.append(h('th', { scope: span > 1 ? 'colgroup' : 'col', colspan: span > 1 ? span : null }, path[d] ?? path.at(-1))); c += span;
    }
    return tr;
  });
  const focusCell = i => { buttons.forEach((b, j) => { b.tabIndex = j === i ? 0 : -1; }); buttons[i].focus(); };
  const paint = () => {
    buttons.forEach((b, i) => b.setAttribute('aria-pressed', String(picked.includes(i))));
    list.textContent = picked.length ? t('table_sel', { list: picked.map(i => { const c = K.cellAt(table, Math.floor(i / cols), i % cols); return `${c.row_header}, ${c.col_header}: ${c.raw_value}`; }).join('; ') }) : t('table_none');
  };
  const body = Array.from({ length: rows }, (_, r) => h('tr', {}, (table.row_paths[r] || [table.row_headers[r]]).map(x => h('th', { scope: 'row' }, x)), Array.from({ length: cols }, (_, c) => {
    const i = r * cols + c, cell = K.cellAt(table, r, c);
    const b = h('button', { type: 'button', tabindex: i ? -1 : 0, 'aria-pressed': 'false', 'aria-label': K.cellSpeech(table, r, c, lang),
      onclick: () => { const at = picked.indexOf(i); if (at < 0) picked.push(i); else picked.splice(at, 1); paint(); announce(at < 0 ? t('cell_picked', { n: picked.length }) : t('cell_unpicked')); },
      onkeydown: e => { const to = { ArrowRight: c < cols - 1 && i + 1, ArrowLeft: c > 0 && i - 1, ArrowDown: r < rows - 1 && i + cols, ArrowUp: r > 0 && i - cols, Home: r * cols, End: r * cols + cols - 1 }[e.key]; if (to !== undefined) { e.preventDefault(); if (to !== false) focusCell(to); } } }, cell.missing ? '–' : cell.raw_value);
    buttons.push(b); return h('td', {}, b);
  })));
  const sel = h('select', { id: 'table-op' }, ['difference', 'percent_change', 'percent_of', 'ratio', 'sum', 'average', 'compare'].map(o => h('option', { value: o }, t(`op_${o}`))));
  const make = () => {
    let r; try { r = K.tableOperation(table, sel.value, picked.map(i => [Math.floor(i / cols), i % cols]), sym); } catch (e) { out.replaceChildren(h('p', { class: 'error' }, errorText(e))); announce(errorText(e)); return; }
    if (!r.setup) { out.replaceChildren(h('p', {}, t(`cmp_${r.relation}`))); announce(t(`cmp_${r.relation}`)); return; }
    const ast = K.parse(r.setup), use = h('button', { type: 'button', class: 'primary', onclick: () => onSetup(r.setup) }, useLabel);
    out.replaceChildren(h('p', {}, maths(ast, lang)), use); use.focus(); announce(t('setup_is', { x: K.verbalize(ast, lang) }));
  };
  return h('div', {}, onSetup && h('p', {}, t('table_p')), h('p', { class: 'help' }, t('table_help')),
    h('div', { class: 'scroll', role: 'region', 'aria-label': table.title }, h('table', { class: 'data' }, h('caption', {}, table.caption || table.title), h('thead', {}, head), h('tbody', {}, body))), list,
    onSetup && [h('div', { class: 'field' }, h('label', { for: 'table-op' }, t('table_op')), sel), h('div', { class: 'row' }, h('button', { type: 'button', onclick: make }, t('table_make')),
      h('button', { type: 'button', onclick: () => { picked.length = 0; paint(); out.replaceChildren(); announce(t('table_none')); } }, t('table_clear'))), out]);
}

export function ledger(s, lang, { raw = false, verdicts = null } = {}) {
  const live = new Set(s.active().map(x => x.step_index)), cur = s.current.step_index;
  return h('ol', { class: 'ledger' }, s.steps.filter(x => x.kind === 'step').map(x => {
    const gone = !live.has(x.step_index), v = verdicts ? verdicts.find(y => y.step_index === x.step_index) : x, valid = v ? v.valid : null;
    const [cls, key] = gone ? ['', 'st_gone'] : x.step_index === 0 ? ['', 'st_given'] : valid === true ? ['ok', 'st_ok'] : valid === false ? ['bad', 'st_bad'] : ['', 'st_none'];
    return h('li', { class: gone ? 'gone' : x.step_index === cur ? 'now' : '', 'data-line': x.step_index },
      h('span', { class: 'no' }, h('span', { class: 'sr' }, t('line_n', { n: x.step_index }), x.step_index === cur && `, ${t('now_line')}`, ': '), h('span', { 'aria-hidden': 'true' }, x.step_index)),
      h('div', {}, maths(s.ast(x), lang, raw)), h('span', { class: `chip ${cls}` }, t(key)),
      x.assumed_branch_tag && h('p', { class: 'why help' }, t(`br_${x.assumed_branch_tag}`)),
      !gone && valid === false && h('p', { class: 'why' }, K.templateHint(v.code || 'GENERAL_NON_EQUIVALENT_STEP', lang, 1)));
  }));
}
