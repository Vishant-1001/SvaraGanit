// Reads [{fn, args}] from stdin and prints the kernel's results, so Python can compare them with its own.
import fs from 'node:fs';
import * as K from '../../svaraganit/static/js/kernel.js';
const data = p => JSON.parse(fs.readFileSync(new URL(`../../svaraganit/static/data/${p}.json`, import.meta.url), 'utf8'));
K.init(data('lexicon'), data('braille'));
const P = (t, s) => K.parse(t, s);
const F = {
  parse: (t, s) => K.unparse(P(t, s)),
  tree: (t, s) => P(t, s),
  speak: (t, s, l, f) => K.verbalize(P(t, s), l, f),
  mathml: (t, s) => K.toMathML(P(t, s)),
  diff: (a, b, s, l) => K.stepDiff(P(a, s), P(b, s), l),
  apply: (t, i, s, g, simp) => K.unparse(K.applyIntent(P(t, s), i, s, g, simp)),
  verify: (a, b, s, g, r) => { const v = K.verifyStep(P(a, s), P(b, s), g, (r || []).map(x => P(x, s))); return [v.valid, v.code]; },
  next: (t, s, g) => K.nextStepCode(P(t, s), g),
  utter: (u, s, l) => { const i = K.normalizeUtterance(u, s, l); return [i.action, i.operand_expr, i.target_symbol, i.readback_text]; },
  words: l => Array.from({ length: 10000 }, (_, n) => K.numberToWords(n, l)),
  unwords: l => Array.from({ length: 10000 }, (_, n) => { const w = K.numberToWords(n, l).toLowerCase().split(' '), r = K.parseNumber(w, 0); return !!r && r[1] === w.length && r[0].d === 1n && r[0].n === BigInt(n); }).indexOf(false),
  sha: t => K.sha256(t),
  bharati: t => K.bharati(t), nemeth: (t, s) => K.nemeth(P(t, s)), brf: t => K.toBrf(t),
  syl: (t, l) => K.estimateSyllables(t, l),
  cell: (t, r, c, l) => K.cellSpeech(t, r, c, l),
  tableop: (t, o, r) => { const x = K.tableOperation(t, o, r); return [x.setup, x.relation ?? null]; },
  session: (pack, id, mode, times, ops) => { let i = 0; const s = new K.Session({ pack, mode, session_id: id, now: () => times[i++] }); for (const [k, v] of ops) k === 'undo' ? s.undo() : s.commit(v); if (!s.verifyChain()) throw new Error('chain'); return s.steps.map(x => [x.kind, x.raw_expression, x.sha256_chain_hash, x.valid, x.committed_at]); },
};
const jobs = JSON.parse(fs.readFileSync(0, 'utf8'));
console.log(JSON.stringify(jobs.map(({ fn, args }) => { try { return { ok: F[fn](...args) }; } catch (e) { return { err: e.code || String(e) }; } })));
