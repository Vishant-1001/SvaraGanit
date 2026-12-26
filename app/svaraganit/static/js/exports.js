/* The page a learner hands to a teacher, made on the device. */
import * as K from './kernel.js';
import { t, download } from './ui.js';

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const title = s => t(`mode_${s.mode}`);
export function teacherHtml(s, lang) {
  const live = new Set(s.active().map(x => x.step_index));
  const rows = s.steps.map(x => {
    const w = x.kind === 'withdraw', st = w || (!live.has(x.step_index)) ? t('st_gone') : x.step_index === 0 ? t('st_given') : x.valid === null || x.valid === undefined ? t('st_none') : t(x.valid ? 'st_ok' : 'st_bad');
    return `<tr><th scope="row">${x.step_index}</th><td>${w ? '' : K.toMathML(s.ast(x))}</td><td><code>${esc(x.raw_expression)}</code></td><td>${esc(st)}</td></tr>`;
  }).join('');
  return `<!DOCTYPE html><html lang="${lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>${esc(s.pack.title)}</title><style>body{font:16px/1.5 system-ui,sans-serif;margin:2rem;color:#111;background:#fff}table{border-collapse:collapse;width:100%}th,td{border:1px solid #444;padding:.5rem;text-align:start;vertical-align:top}math{font-size:1.25em}code{overflow-wrap:anywhere}@media print{body{margin:0}tr{break-inside:avoid}}</style></head><body><main><h1>${esc(s.pack.title)}</h1><p><strong>${esc(title(s))}</strong></p><p>${esc(s.pack.problem_statement)}</p><table><caption>${esc(t('ledger'))}</caption><tbody>${rows}</tbody></table></main></body></html>`;
}
export const saveTeacherPage = (s, lang) => download('maths-working.html', teacherHtml(s, lang), 'text/html');
