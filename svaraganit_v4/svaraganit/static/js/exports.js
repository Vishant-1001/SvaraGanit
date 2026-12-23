/* Files made on the device. Same content and formats as svaraganit/exports.py. */
import * as K from './kernel.js';
import { t, download } from './ui.js';

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const title = s => t(`mode_${s.mode}`);
export function teacherHtml(s, lang) {
  const live = new Set(s.active().map(x => x.step_index)), sc = s.pack.scene;
  const rows = s.steps.map(x => {
    const w = x.kind === 'withdraw', st = w || (!live.has(x.step_index)) ? t('st_gone') : x.step_index === 0 ? t('st_given') : x.valid === null || x.valid === undefined ? t('st_none') : t(x.valid ? 'st_ok' : 'st_bad');
    return `<tr><th scope="row">${x.step_index}</th><td>${w ? '' : K.toMathML(s.ast(x))}</td><td><code>${esc(x.raw_expression)}</code></td><td>${esc(st)}</td><td>${x.assumed_branch_tag ? esc(t(`br_${x.assumed_branch_tag}`)) : ''}</td><td>${esc(x.committed_at)}</td></tr>`;
  }).join('');
  return `<!DOCTYPE html><html lang="${lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>${esc(s.pack.title)}</title><style>body{font:16px/1.5 system-ui,sans-serif;margin:2rem;color:#111;background:#fff}table{border-collapse:collapse;width:100%}th,td{border:1px solid #444;padding:.5rem;text-align:start;vertical-align:top}math{font-size:1.25em}code{overflow-wrap:anywhere}@media print{body{margin:0}tr{break-inside:avoid}}</style></head><body><main><h1>${esc(s.pack.title)}</h1><p><strong>${esc(title(s))}</strong></p><p>${esc(s.pack.problem_statement)}</p>${sc ? `<p>${esc(t(`tier_${sc.verification_tier}`))}${sc.human_confirmed ? `. ${esc(t('teacher_ok'))}` : ''}</p>` : ''}<table><caption>${esc(t('ledger'))}</caption><tbody>${rows}</tbody></table><p>${esc(t(s.verifyChain() ? 'rev_ok' : 'rev_bad'))} ${esc(t('rev_note'))}</p><p>${esc(t('rev_code'))}: <code>${s.steps.at(-1).sha256_chain_hash}</code></p><p>${esc(t('exam_note'))}</p></main></body></html>`;
}
const record = s => ({ format: 'svaraganit-record', version: 2, session_id: s.session_id, pack_id: s.pack.pack_id, pack_sha256: s.packSha, mode: s.mode, status: s.status, chain_valid: s.verifyChain(), note: 'The hash chain shows whether this record was altered after it was written. It does not prove who wrote it. This is not an officially approved examination tool.',
  steps: s.steps.map(x => ({ step_index: x.step_index, kind: x.kind, raw_expression: x.raw_expression, assumed_branch_tag: x.assumed_branch_tag ?? null, committed_at: x.committed_at, is_mathematically_valid: x.valid ?? null, misconception_code: x.code ?? null, sha256_chain_hash: x.sha256_chain_hash, hash_version: 2, provenance: x.provenance || 'deterministic' })) });
const MAKE = {
  'teacher.html': (s, l) => [teacherHtml(s, l), 'text/html'],
  'math.brf': s => [K.toBrf(s.active().map(x => K.nemeth(s.ast(x))).join('\n')), 'application/x-brf'],
  'text.brf': s => [K.toBrf(K.bharati(`${s.pack.title}\n${s.pack.problem_statement || ''}`)), 'application/x-brf'],
  'record.json': s => [JSON.stringify(record(s), null, 2), 'application/json'],
};
export function save(s, kind, lang) { const [d, m] = MAKE[kind](s, lang); download(kind, d, m); }

export async function saveSvara(pack) {
  const { diagram_img, ...p } = pack, gz = new Blob([JSON.stringify(p)]).stream().pipeThrough(new CompressionStream('gzip'));
  download('problem.svara', await new Response(gz).blob());
}
const LIMIT = 2_000_000;
/* A shared file is untrusted: size-limited, every expression re-parsed, only known fields kept. */
export async function readSvara(file) {
  const bad = () => new K.MathError('bad file', 'BAD_PACK');
  try {
    const rd = file.stream().pipeThrough(new DecompressionStream('gzip')).getReader(), parts = []; let n = 0;
    for (;;) { const { done, value } = await rd.read(); if (done) break; n += value.length; if (n > LIMIT) { rd.cancel(); throw bad(); } parts.push(value); }
    const d = JSON.parse(await new Blob(parts).text()), str = (x, m) => { if (typeof x !== 'string' || x.length > m) throw bad(); return x; };
    if (!['hi', 'ta', 'en'].includes(d.locale) || !Array.isArray(d.allowed_symbols) || d.allowed_symbols.length > 40) throw bad();
    const symbols = d.allowed_symbols.map(x => str(x, 32)), item = i => i && { item_id: str(i.item_id, 120), problem_statement: str(i.problem_statement, 8000), allowed_symbols: i.allowed_symbols.map(x => str(x, 32)), initial_expression: K.unparse(K.parse(i.initial_expression, i.allowed_symbols)), prose_givens: nums(i.prose_givens), relations: rel(i.relations, i.allowed_symbols), steps: (i.steps || []).map(x => ({ expression: K.unparse(K.parse(x.expression, i.allowed_symbols)), reason: str(x.reason, 500) })) };
    const nums = g => Object.fromEntries(Object.entries(g || {}).map(([k, v]) => { if (!Number.isFinite(v)) throw bad(); return [str(k, 32), v]; })), rel = (r, a) => (r || []).map(x => { K.parse(x, a); return x; });
    const ast = K.parse(str(d.initial_expression, 256), symbols), table = d.data_table;
    if (ast.kind !== 'eq') throw bad();
    if (table) for (let r = 0; r < table.row_headers.length; r++) for (let c = 0; c < table.column_headers.length; c++) str(K.cellAt(table, r, c).raw_value, 500);
    if (d.scene && !(Array.isArray(d.scene.nodes) && Array.isArray(d.scene.edges) && Array.isArray(d.scene.discordance_reasons || []))) throw bad();
    return { schema_version: '5.0.0', pack_id: str(d.pack_id, 120), title: str(d.title, 300), problem_statement: str(d.problem_statement || '', 8000), domain: ['algebra', 'dc_circuit', 'planar_geometry', 'data_table'].includes(d.domain) ? d.domain : 'algebra', locale: d.locale, allowed_symbols: symbols,
      prose_givens: nums(d.prose_givens), initial_expression: d.initial_expression, initial_ast: ast, scene: d.scene ? { discordance_reasons: [], readings: [], human_confirmed: false, verification_tier: 'TIER_3_ABSTAINED', ...d.scene } : null, data_table: table ? { row_header_names: [], column_paths: [], row_paths: [], issues: [], verification_tier: 'TIER_1_VERIFIED', ...table } : null,
      relations: rel(d.relations, symbols), target_symbol: d.target_symbol ? str(d.target_symbol, 32) : null, source_note: str(d.source_note || '', 500), diagram_svg: d.diagram_svg ? str(d.diagram_svg, 200000) : null, worked_example: item(d.worked_example) || null, transfer: item(d.transfer) || null };
  } catch { throw bad(); }
}
