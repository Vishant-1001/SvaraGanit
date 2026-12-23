/* SvaraGanit offline kernel. Mirrors ast_engine, speech, verification, session, tables and braille in Python.
   tests/integration/test_kernel_parity.py runs both on the same inputs. Exact BigInt arithmetic, no eval. */

let LEX = null, BR = null;
export function init(lexicon, braille) {
  LEX = lexicon; BR = braille;
  buildSpeechIndex();
}
export const lexicon = () => LEX;

export class MathError extends Error {
  constructor(message, code = 'SYNTAX', detail = '') { super(message); this.code = code; this.detail = detail; }
}

/* ---------------------------------------------------------------- exact fractions */
const bgcd = (a, b) => { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) [a, b] = [b, a % b]; return a; };
export class Frac {
  constructor(n, d = 1n) {
    if (d === 0n) throw new MathError('Division by zero is not defined.', 'DIVIDE_BY_ZERO');
    if (d < 0n) { n = -n; d = -d; }
    const g = bgcd(n, d) || 1n;
    this.n = n / g; this.d = d / g;
  }
  static of(v) {
    if (v instanceof Frac) return v;
    if (typeof v === 'bigint') return new Frac(v);
    let s = String(v).trim();
    if (s.includes('/')) { const [a, b] = s.split('/'); return Frac.of(a).div(Frac.of(b)); }
    const m = /^([-+]?)(\d*)(?:\.(\d*))?(?:e([-+]?\d+))?$/i.exec(s);
    if (!m || !(m[2] || m[3])) throw new MathError(`Not a number: ${s}`);
    let n = BigInt((m[2] || '0') + (m[3] || '')), d = 10n ** BigInt((m[3] || '').length);
    if (m[4]) { const e = Number(m[4]); if (e >= 0) n *= 10n ** BigInt(e); else d *= 10n ** BigInt(-e); }
    return new Frac(m[1] === '-' ? -n : n, d);
  }
  add(o) { return new Frac(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { return this.add(o.neg()); }
  mul(o) { return new Frac(this.n * o.n, this.d * o.d); }
  div(o) { return new Frac(this.n * o.d, this.d * o.n); }
  neg() { return new Frac(-this.n, this.d); }
  abs() { return this.n < 0n ? this.neg() : this; }
  eq(o) { return this.n === o.n && this.d === o.d; }
  cmp(o) { const x = this.n * o.d - o.n * this.d; return x < 0n ? -1 : x > 0n ? 1 : 0; }
  get zero() { return this.n === 0n; }
  pow(k) { let r = ONE; const b = k < 0 ? ONE.div(this) : this; for (let i = 0; i < Math.abs(k); i++) r = r.mul(b); return r; }
}
const ZERO = new Frac(0n), ONE = new Frac(1n);

export function formatNumber(f, preferDecimal = false) {
  f = Frac.of(f);
  if (f.d === 1n) return String(f.n);
  if (preferDecimal) {
    let d = f.d;
    while (d % 2n === 0n) d /= 2n;
    while (d % 5n === 0n) d /= 5n;
    if (d === 1n) {
      let a = f.abs(), k = 0;
      while (a.d !== 1n) { a = a.mul(new Frac(10n)); k++; }
      const s = String(a.n).padStart(k + 1, '0');
      return (f.n < 0n ? '-' : '') + s.slice(0, -k) + '.' + s.slice(-k);
    }
  }
  return `${f.n}/${f.d}`;
}

/* ---------------------------------------------------------------- text helpers */
const DIGITS = '०१२३४५६७८९௦௧௨௩௪௫௬௭௮௯';
export function cleanText(t) {
  return t.normalize('NFC').replace(/[०-९௦-௯]/g, c => String(DIGITS.indexOf(c) % 10)).replace(/[\u200b-\u200d\ufeff]/g, '');
}
export function numberToWords(n, lang) {
  if (!(n >= 0 && n <= 9999)) throw new RangeError('0..9999');
  const c = LEX.numbers.canonical[lang];
  if (n === 0) return c.u[0];
  const p = [], th = Math.floor(n / 1000), rest = n % 1000, hu = Math.floor(rest / 100);
  let r = rest % 100;
  if (lang === 'ta') {
    if (th) p.push(c.th[th * 1000][rest ? 1 : 0]);
    if (hu) p.push(c.h[hu * 100][r ? 1 : 0]);
    if (r >= 20) { p.push(c.t[r - r % 10][r % 10 ? 1 : 0]); r %= 10; }
    if (r) p.push(c.u[r]);
    return p.join(' ');
  }
  if (th) p.push(c.u[th], c.th);
  if (hu) p.push(c.u[hu], c.h);
  if (lang === 'en' && r >= 20) { p.push(c.t[r - r % 10]); r %= 10; }
  if (r) p.push(c.u[r]);
  return p.join(' ');
}
function wordSyllables(w) {
  const c0 = w[0], deva = c0 >= '\u0900' && c0 <= '\u097f', tam = c0 >= '\u0b80' && c0 <= '\u0bff';
  if (deva || tam) {
    let n = 0, open = false;
    for (const ch of w) {
      if (ch === '\u094d' || ch === '\u0bcd') { n--; open = false; }
      else if (/\p{Lo}/u.test(ch)) { n++; open = (ch >= '\u0915' && ch <= '\u0939') || (ch >= '\u0b95' && ch <= '\u0bb9'); }
      else if (ch !== '\u093c') open = false;
    }
    if (deva && open && n > 1) n--;
    return Math.max(1, n);
  }
  if ((w.length <= 2 || w.toUpperCase() === w) && !['is', 'to', 'of', 'in', 'by'].includes(w)) return w.length; // letters are read one by one
  w = w.toLowerCase().replace(/nine(?=t)/g, 'nin');
  return Math.max(1, (w.match(/[aeiouy]+/g) || []).length - (/[^aeiouyl]e$|[^aeiouylcsxz]es$|[^aeiouytdr]ed$|[aeiouy]red$/.test(w) ? 1 : 0));
}
export function estimateSyllables(text, lang) {
  text = cleanText(text);
  let total = 0;
  for (const tok of text.match(/[0-9]+|[A-Za-z]+|[\u0900-\u097f]+|[\u0b80-\u0bff]+/g) || []) {
    if (/^[0-9]+$/.test(tok)) {
      const words = Number(tok) <= 9999 ? numberToWords(Number(tok), lang) : [...tok].map(d => numberToWords(Number(d), lang)).join(' ');
      for (const w of words.split(' ')) total += wordSyllables(w);
    } else total += wordSyllables(tok);
  }
  return total;
}

/* ---------------------------------------------------------------- SvaraAST */
const LIM = { len: 256, nodes: 160, depth: 24, digits: 12, exp: 10 };
export const N = (kind, value = null, ...children) => ({ node_id: '', kind, value, children, chunk_label: null });
const isOp = (t, v) => t[0] === 'op' && t[1] === v;

export function num(f, dec = false) {
  f = Frac.of(f);
  if (f.n < 0n) return N('neg', null, num(f.neg(), dec));
  const t = formatNumber(f, dec);
  if (t.includes('/')) { const [p, q] = t.split('/'); return N('div', null, N('num', p), N('num', q)); }
  return N('num', t);
}

class Parser {
  constructor(text, allowed) {
    this.allowed = allowed ? new Set(allowed) : null;
    this.toks = []; this.i = 0; this.depth = 0; this.count = 0;
    const re = /\s*(?:(\d+(?:\.\d+)?|\.\d+)|([A-Za-z](?:[A-Za-z0-9]|_(?=[A-Za-z0-9]))*)|(\*\*|[-+*/^()=]))/y;
    let pos = 0;
    while (pos < text.length && text.slice(pos).trim()) {
      re.lastIndex = pos;
      const m = re.exec(text);
      if (!m) { const bad = [...text.slice(pos).trim()][0]; throw new MathError(`Unsupported character '${bad}'.`, 'BAD_CHARACTER', bad); }
      pos = re.lastIndex;
      if (m[1]) {
        if (m[1].length > LIM.digits) throw new MathError('Number is too long.', 'TOO_LARGE');
        this.toks.push(['num', m[1][0] === '.' ? '0' + m[1] : m[1]]);
      } else if (m[2]) this.symbols(m[2]);
      else this.toks.push(['op', m[3] === '**' ? '^' : m[3]]);
    }
  }
  symbols(name) {
    if (!this.allowed || this.allowed.has(name)) { this.toks.push(['sym', name]); return; }
    if (/^[A-Za-z]+$/.test(name) && [...name].every(c => this.allowed.has(c))) { for (const c of name) this.toks.push(['sym', c]); return; }
    throw new MathError(`Symbol '${name}' is not in the problem's symbol table.`, 'UNKNOWN_SYMBOL', name);
  }
  peek() { return this.toks[this.i] || ['end', '']; }
  take(op) { if (isOp(this.peek(), op)) { this.i++; return true; } return false; }
  make(kind, value = null, ...ch) { if (++this.count > LIM.nodes) throw new MathError('Expression has too many parts.', 'TOO_LARGE'); return N(kind, value, ...ch); }
  expr() {
    if (++this.depth > LIM.depth) throw new MathError('Expression is nested too deeply.', 'TOO_LARGE');
    const terms = [this.term()];
    for (;;) {
      if (this.take('+')) { const t = this.term(); if (t.kind === 'neg') t.value = 'paren'; terms.push(t); }
      else if (this.take('-')) terms.push(this.make('neg', null, this.term()));
      else break;
    }
    this.depth--;
    return terms.length === 1 ? terms[0] : this.make('add', null, ...terms);
  }
  term() {
    if (this.take('-')) return this.make('neg', null, this.term());
    if (this.take('+')) return this.term();
    let node = this.power(), fresh = false;
    for (;;) {
      const t = this.peek(), prev = this.toks[this.i - 1];
      const juxta = t[0] === 'num' && prev && (prev[0] !== 'op' || prev[1] === ')');
      if (this.take('*') || t[0] === 'sym' || isOp(t, '(') || juxta) {
        if (t[0] === 'num') throw new MathError('Two numbers are next to each other without an operation.', 'ADJACENT_NUMBERS');
        const right = this.unary();
        if (fresh && node.kind === 'mul') node.children.push(right);
        else { node = this.make('mul', null, node, right); fresh = true; }
      } else if (this.take('/')) { node = this.make('div', null, node, this.unary()); fresh = false; }
      else return node;
    }
  }
  unary() { return this.take('-') ? this.make('neg', null, this.unary()) : this.power(); }
  power() {
    const base = this.atom();
    if (!this.take('^')) return base;
    const exp = this.unary(), e = constValue(exp);
    if (!e || e.d !== 1n || e.abs().n > BigInt(LIM.exp)) throw new MathError(`Powers must be whole numbers up to ${LIM.exp}.`, 'BAD_EXPONENT');
    return this.make('pow', null, base, exp);
  }
  atom() {
    const [k, v] = this.peek();
    if (k === 'num' || k === 'sym') { this.i++; return this.make(k, v); }
    if (this.take('(')) { const x = this.expr(); if (!this.take(')')) throw new MathError('A bracket is not closed.', 'BRACKET'); return x; }
    if (k === 'end') throw new MathError('The expression is incomplete.', 'INCOMPLETE');
    throw new MathError(`Unexpected '${v}'.`, 'UNEXPECTED', v);
  }
}

const leaves = n => n.children.length ? n.children.reduce((a, c) => a + leaves(c), 0) : 1;
const CHILD = { eq: ['lhs', 'rhs'], div: ['num', 'den'], pow: ['base', 'exp'] };
export function finish(node, path = 'root', depth = 0) {
  node.node_id = path; node.chunk_label = null;
  if (depth >= 1 && node.kind !== 'eq' && leaves(node) >= 3) {
    const key = node.kind === 'div' ? 'chunk_frac' : 'chunk_group';
    node.chunk_label = { en: LEX.vocab.en[key], hi: LEX.vocab.hi[key], ta: LEX.vocab.ta[key] };
  }
  const names = CHILD[node.kind];
  node.children.forEach((c, i) => finish(c, `${path}.${names ? names[i] : i}`, depth + 1));
  return node;
}
const UOPS = { '×': '*', '⋅': '*', '·': '*', '÷': '/', '−': '-', '–': '-', '²': '^2', '³': '^3', '[': '(', ']': ')', '{': '(', '}': ')' };
export function parse(text, allowed = null) {
  let t = cleanText(String(text)).trim().replace(/[×⋅·÷−–²³[\]{}]/g, c => UOPS[c]);
  if (!t || t.length > LIM.len) throw new MathError(`Expression must have 1 to ${LIM.len} characters.`, t ? 'TOO_LARGE' : 'INCOMPLETE');
  const p = new Parser(t, allowed);
  let node = p.expr();
  if (p.take('=')) node = p.make('eq', null, node, p.expr());
  if (p.peek()[0] !== 'end') throw new MathError(`Unexpected '${p.peek()[1]}'.`, 'UNEXPECTED', p.peek()[1]);
  return finish(node);
}

export function needsGroup(parent, child, idx) {
  const k = child.kind;
  if (parent === 'add') return k === 'add' || (k === 'neg' && child.value === 'paren');
  if (parent === 'neg') return k === 'add' || k === 'neg';
  if (parent === 'mul') return k === 'add' || k === 'neg' || k === 'mul' || (k === 'div' && idx > 0);
  if (parent === 'pow') return k !== 'num' && k !== 'sym';
  return false;
}
const wrap = (s, yes) => yes ? `(${s})` : s;
export function unparse(n) {
  const c = n.children;
  switch (n.kind) {
    case 'num': case 'sym': return n.value;
    case 'eq': return `${unparse(c[0])} = ${unparse(c[1])}`;
    case 'neg': return '-' + wrap(unparse(c[0]), needsGroup('neg', c[0], 0));
    case 'add': return c.slice(1).reduce((out, t, i) => t.kind === 'neg' && t.value !== 'paren'
      ? `${out} - ${wrap(unparse(t.children[0]), needsGroup('neg', t.children[0], 0))}`
      : `${out} + ${wrap(unparse(t), needsGroup('add', t, i + 1))}`, wrap(unparse(c[0]), c[0].kind === 'add'));
    case 'mul': return c.map((t, i) => wrap(unparse(t), needsGroup('mul', t, i))).join('*');
    case 'div': return `${wrap(unparse(c[0]), ['add', 'neg'].includes(c[0].kind))}/${wrap(unparse(c[1]), ['add', 'neg', 'mul', 'div'].includes(c[1].kind))}`;
    case 'pow': return `${wrap(unparse(c[0]), needsGroup('pow', c[0], 0))}^${wrap(unparse(c[1]), c[1].kind !== 'num')}`;
  }
  throw new MathError(`Unknown node ${n.kind}`);
}
export function symbolsIn(node, out = []) {
  if (node.kind === 'sym' && !out.includes(node.value)) out.push(node.value);
  node.children.forEach(c => symbolsIn(c, out));
  return out;
}
export function constValue(n) {
  const c = n.children;
  if (n.kind === 'num') return Frac.of(n.value);
  if (n.kind === 'sym' || n.kind === 'eq') return null;
  const v = c.map(constValue);
  if (v.some(x => x === null)) return null;
  if (n.kind === 'neg') return v[0].neg();
  if (n.kind === 'add') return v.reduce((a, b) => a.add(b), ZERO);
  if (n.kind === 'mul') return v.reduce((a, b) => a.mul(b), ONE);
  if (n.kind === 'div') return v[0].div(v[1]);
  if (v[1].d !== 1n || v[1].abs().n > BigInt(LIM.exp)) return null;
  return v[0].pow(Number(v[1].n));
}
export function substitute(node, values, used = null) {
  if (node.kind === 'sym' && Object.hasOwn(values, node.value)) {
    if (used && !used.includes(node.value)) used.push(node.value);
    return num(Frac.of(values[node.value]), true);
  }
  return N(node.kind, node.value, ...node.children.map(c => substitute(c, values, used)));
}

/* ---------------------------------------------------------------- structural actions */
function toTerm(n) {
  const c = n.children;
  if (n.kind === 'num') return [Frac.of(n.value), [], []];
  if (n.kind === 'neg') { const [f, a, b] = toTerm(c[0]); return [f.neg(), a, b]; }
  if (n.kind === 'mul') return c.map(toTerm).reduce(([f, a, b], [g, x, y]) => [f.mul(g), a.concat(x), b.concat(y)], [ONE, [], []]);
  if (n.kind === 'div') { const [f, a, b] = toTerm(c[0]), [g, x, y] = toTerm(c[1]); return [f.div(g), a.concat(y), b.concat(x)]; }
  return [ONE, [n], []];
}
function cancel([f, a, b]) {
  a = [...a]; b = [...b];
  for (const x of [...a]) { const i = b.findIndex(y => unparse(y) === unparse(x)); if (i >= 0) { a.splice(a.indexOf(x), 1); b.splice(i, 1); } }
  return [f, a, b];
}
const keyOf = t => t[1].map(unparse).sort().join('*') + '/' + t[2].map(unparse).sort().join('*');
function fromTerm([f, a, b], dec) {
  if (f.zero) return num(ZERO);
  const [p, q = '1'] = formatNumber(f.abs(), dec).split('/');
  const top = (p !== '1' || !a.length ? [N('num', p)] : []).concat(a), bot = (q !== '1' ? [N('num', q)] : []).concat(b);
  let node = top.length === 1 ? top[0] : N('mul', null, ...top);
  if (bot.length) node = N('div', null, node, bot.length === 1 ? bot[0] : N('mul', null, ...bot));
  return f.n < 0n ? N('neg', null, node) : node;
}
const addends = n => n.kind === 'add' ? n.children.flatMap(addends) : [n];
function join(nodes) {
  const flat = nodes.flatMap(addends).filter(x => !(x.kind === 'num' && Frac.of(x.value).zero));
  return !flat.length ? num(ZERO) : flat.length === 1 ? flat[0] : N('add', null, ...flat);
}
const hasDecimal = n => (n.kind === 'num' && n.value.includes('.')) || n.children.some(hasDecimal);
function sideAdd(side, op, sign, dec) {
  const terms = addends(side);
  for (const o of addends(op)) {
    const [f, a, b] = cancel(toTerm(o)), ot = [sign < 0 ? f.neg() : f, a, b];
    const i = terms.findIndex(t => keyOf(cancel(toTerm(t))) === keyOf(ot));
    if (i >= 0) { const tt = cancel(toTerm(terms[i])); terms[i] = fromTerm([tt[0].add(ot[0]), tt[1], tt[2]], dec); }
    else terms.push(fromTerm(ot, dec));
  }
  return join(terms);
}
function sideScale(side, op, divide, dec) {
  let [f, a, b] = toTerm(op);
  if (divide) [f, a, b] = [ONE.div(f), b, a];
  return join(addends(side).map(t => { const [g, c, d] = toTerm(t); return fromTerm(cancel([f.mul(g), c.concat(a), d.concat(b)]), dec); }));
}
function invert(side) {
  const v = constValue(side);
  if (v && v.zero) throw new MathError('Zero has no reciprocal, so this side cannot be inverted.', 'DIVIDE_BY_ZERO');
  if (side.kind === 'neg') return N('neg', null, invert(side.children[0]));
  if (side.kind === 'div') { const [t, b] = side.children; return t.kind === 'num' && Frac.of(t.value).eq(ONE) ? b : N('div', null, b, t); }
  return N('div', null, N('num', '1'), side);
}
export function applyIntent(current, intent, allowed, givens = {}, simplify = true) {
  const act = intent.action, reparse = n => parse(unparse(n), allowed);
  if (act === 'COMMIT_EXPRESSION') {
    if (!intent.operand_expr) throw new MathError('Type or speak an expression first.', 'INCOMPLETE');
    return parse(intent.operand_expr, allowed);
  }
  if (current.kind !== 'eq') throw new MathError('This action needs an equation with an equals sign.', 'NEEDS_EQUATION');
  const [lhs, rhs] = current.children;
  if (act === 'INVERT_BOTH_SIDES') return reparse(N('eq', null, invert(lhs), invert(rhs)));
  if (act === 'SUBSTITUTE_GIVEN') {
    let known = { ...givens };
    if (!Object.keys(known).length) throw new MathError('This problem has no known values to substitute.', 'NO_GIVENS');
    const t = intent.target_symbol;
    if (t && t.toUpperCase() !== 'ALL') {
      if (!Object.hasOwn(known, t)) throw new MathError(`No value is given for ${t}.`, 'NO_GIVENS', t);
      known = { [t]: known[t] };
    }
    const used = [], out = substitute(current, known, used);
    if (!used.length) throw new MathError('None of the known symbols appear in this line.', 'NO_GIVENS');
    return reparse(out);
  }
  if (!intent.operand_expr) throw new MathError('Enter the number or term to use on both sides.', 'NEEDS_OPERAND');
  const op = parse(intent.operand_expr, allowed);
  if (op.kind === 'eq') throw new MathError('The operand must not contain an equals sign.', 'NEEDS_OPERAND');
  const scale = act === 'MUL_BOTH_SIDES' || act === 'DIV_BOTH_SIDES';
  if (scale && toRat(op).n.size === 0) throw new MathError(act === 'DIV_BOTH_SIDES' ? 'Dividing by zero is not defined.' : 'Multiplying both sides by zero destroys the equation.', 'DIVIDE_BY_ZERO');
  if (!simplify) {
    const lit = side => {
      if (act === 'ADD_BOTH_SIDES') { const e = structuredClone(op); if (e.kind === 'neg') e.value = 'paren'; return N('add', null, ...(side.kind === 'add' ? side.children : [side]), e); }
      if (act === 'SUB_BOTH_SIDES') return N('add', null, ...(side.kind === 'add' ? side.children : [side]), N('neg', null, op));
      if (act === 'MUL_BOTH_SIDES') return N('mul', null, ...(side.kind === 'mul' ? side.children : [side]), op);
      return N('div', null, side, op);
    };
    return reparse(N('eq', null, lit(lhs), lit(rhs)));
  }
  const dec = hasDecimal(current) || hasDecimal(op);
  if (scale) { const d = act === 'DIV_BOTH_SIDES'; return reparse(N('eq', null, sideScale(lhs, op, d, dec), sideScale(rhs, op, d, dec))); }
  if (act !== 'ADD_BOTH_SIDES' && act !== 'SUB_BOTH_SIDES') throw new MathError(`Unsupported action ${act}.`);
  const s = act === 'ADD_BOTH_SIDES' ? 1 : -1;
  return reparse(N('eq', null, sideAdd(lhs, op, s, dec), sideAdd(rhs, op, s, dec)));
}

/* ---------------------------------------------------------------- speech output, MathML, step difference */
export function verbalize(node, lang = 'hi', fold = false, depth = 0) {
  const v = LEX.vocab[lang], c = node.children;
  if (fold && depth >= 1 && node.chunk_label) return `[${node.chunk_label[lang]}]`;
  const say = (n, g = false) => { const s = verbalize(n, lang, fold, depth + 1); return g && !s.startsWith('[') ? `${v.grp_open} ${s}, ${v.grp_close}` : s; };
  switch (node.kind) {
    case 'num': return node.value;
    case 'sym': { const [b, ...r] = node.value.split('_'); return `${b === 'angle' ? v.angle : b} ${r.join('_')}`.trim(); }
    case 'neg': return `${v.neg} ${say(c[0], needsGroup('neg', c[0], 0))}`;
    case 'pow': {
      const b = say(c[0], needsGroup('pow', c[0], 0));
      if (c[1].kind === 'num') return c[1].value === '2' ? `${b} ${v.sq}` : `${b} ${v.pow} ${say(c[1])}`;
      return `${b} ${v.pow_start} ${say(c[1])}, ${v.grp_close}`;
    }
    case 'div': return c.every(x => x.kind === 'num' || x.kind === 'sym') ? `${say(c[0])} ${v.div_simple} ${say(c[1])}` : `${v.frac_start}, ${say(c[0])}; ${v.frac_over}, ${say(c[1])}; ${v.frac_end}`;
    case 'mul': return c.map((x, i) => say(x, needsGroup('mul', x, i))).join(` ${v.mul} `);
    case 'add': return c.slice(1).reduce((o, x, i) => x.kind === 'neg' && x.value !== 'paren'
      ? `${o}, ${v.sub} ${say(x.children[0], needsGroup('neg', x.children[0], 0))}` : `${o}, ${v.add} ${say(x, needsGroup('add', x, i + 1))}`, say(c[0], c[0].kind === 'add'));
    case 'eq': return `${say(c[0])} — ${v.eq} — ${say(c[1])}`;
  }
  return '';
}
export function toMathML(node) {
  const fence = (s, y) => y ? `<mrow><mo>(</mo>${s}<mo>)</mo></mrow>` : s;
  const m = n => {
    const c = n.children;
    switch (n.kind) {
      case 'num': return `<mn>${n.value}</mn>`;
      case 'sym': {
        const [b, ...r] = n.value.split('_'), sub = r.join('_');
        if (b === 'angle' && sub) return `<mrow><mo>&#x2220;</mo><mi>${sub}</mi></mrow>`;
        if (!sub) return `<mi>${b}</mi>`;
        const t = /^\d+$/.test(sub) ? 'mn' : 'mi';
        return `<msub><mi>${b}</mi><${t}>${sub}</${t}></msub>`;
      }
      case 'neg': return `<mrow><mo>-</mo>${fence(m(c[0]), needsGroup('neg', c[0], 0))}</mrow>`;
      case 'div': return `<mfrac>${m(c[0])}${m(c[1])}</mfrac>`;
      case 'pow': return `<msup>${fence(m(c[0]), needsGroup('pow', c[0], 0))}${m(c[1])}</msup>`;
      case 'mul': return `<mrow>${c.map((x, i) => fence(m(x), needsGroup('mul', x, i) && x.kind !== 'div')).join('<mo>&#x22C5;</mo>')}</mrow>`;
      case 'add': return `<mrow>${c.slice(1).reduce((o, x, i) => x.kind === 'neg' && x.value !== 'paren'
        ? `${o}<mo>-</mo>${fence(m(x.children[0]), needsGroup('neg', x.children[0], 0))}` : `${o}<mo>+</mo>${fence(m(x), needsGroup('add', x, i + 1))}`, fence(m(c[0]), c[0].kind === 'add'))}</mrow>`;
    }
    return `<mrow>${m(c[0])}<mo>=</mo>${m(c[1])}</mrow>`;
  };
  return `<math xmlns="http://www.w3.org/1998/Math/MathML">${m(node)}</math>`;
}
export function lowestChanged(prev, next) {
  const path = [];
  while (prev.kind === next.kind && prev.children.length && prev.children.length === next.children.length) {
    const ch = next.children.map((b, i) => unparse(prev.children[i]) !== unparse(b) ? i : -1).filter(i => i >= 0);
    if (ch.length !== 1) break;
    const i = ch[0], names = { eq: ['left', 'right'], div: ['numerator', 'denominator'], pow: ['base', 'exponent'] }[next.kind];
    path.push(names ? names[i] : next.kind === 'neg' ? '' : `term ${i + 1}`);
    prev = prev.children[i]; next = next.children[i];
  }
  return [next, path.filter(Boolean)];
}
const occurrences = (n, s) => (unparse(n) === s) + n.children.reduce((k, c) => k + occurrences(c, s), 0);
/* The [symbol, number] pairs when `next` is `prev` with symbols replaced by numbers and nothing else changed. */
function valuesPutIn(prev, next) {
  const seen = new Map(), kept = new Set();
  const walk = (a, b) => {
    if (unparse(a) === unparse(b)) { symbolsIn(a).forEach(s => kept.add(s)); return true; }
    if (a.kind === 'sym' && (b.kind === 'num' || (b.kind === 'neg' && b.children[0].kind === 'num'))) { const k = unparse(a); if (!seen.has(k)) seen.set(k, [a, b]); return unparse(seen.get(k)[1]) === unparse(b); }
    return a.kind === b.kind && a.children.length > 0 && a.children.length === b.children.length && a.children.every((x, i) => walk(x, b.children[i]));
  };
  return walk(prev, next) && ![...seen.keys()].some(k => kept.has(k)) ? [...seen.values()] : [];
}
/* The term added to or taken from the end of both sides, when that is the whole change. */
function sameMove(prev, next) {
  const tails = [];
  for (const [i, a] of prev.children.entries()) {
    const b = next.children[i], old = a.kind === 'add' ? a.children : [a];
    if (b?.kind !== 'add' || b.children.length !== old.length + 1 || !old.every((x, j) => unparse(x) === unparse(b.children[j]))) return null;
    tails.push(b.children.at(-1));
  }
  return tails.length === 2 && unparse(tails[0]) === unparse(tails[1]) ? tails[0] : null;
}
/* Shorter wordings that still state the whole change. Used only when the usual wording is over the budget. */
function shortDescriptions(prev, next, lang) {
  const v = LEX.vocab[lang], say = n => verbalize(n, lang, false), out = [], pairs = valuesPutIn(prev, next), move = sameMove(prev, next);
  if (pairs.length) out.push(pairs.map(([a, b]) => `${say(a)} ${v.is} ${say(b)}`).join(', '));
  if (move) { const minus = move.kind === 'neg' && move.value !== 'paren'; out.push(`${v.both} ${v[minus ? 'sub' : 'add']} ${say(minus ? move.children[0] : move)}`); }
  let old = prev, now = next;
  while (old.kind === now.kind && old.children.length && old.children.length === now.children.length) {
    const ch = old.children.map((a, i) => unparse(a) !== unparse(now.children[i]) ? i : -1).filter(i => i >= 0);
    if (ch.length !== 1) break;
    [old, now] = [old.children[ch[0]], now.children[ch[0]]];
  }
  if (old !== prev && occurrences(prev, unparse(old)) === 1) out.push(`${say(old)} ${v.changed_to} ${say(now)}`);
  return out;
}
export function stepDiff(prev, next, lang = 'hi', max = 16) {
  const v = LEX.vocab[lang], syl = s => estimateSyllables(s, lang);
  if (unparse(prev) === unparse(next)) return [v.step_recorded, syl(v.step_recorded)];
  const [target, path] = lowestChanged(prev, next);
  const phrase = (t, p, fold) => {
    const where = p.map(x => x.startsWith('term') ? `${v.term} ${x.split(' ')[1]}` : v[x]).join(', '), body = verbalize(t, lang, fold);
    return where ? `${where} ${v.changed_to}: ${body}` : body;
  };
  const opts = [phrase(target, path, false)];
  if (path.length > 1) opts.push(phrase(next.children[path[0] === 'left' ? 0 : 1], path.slice(0, 1), false));
  opts.push(verbalize(next, lang, false));
  let best = opts.reduce((a, b) => syl(b) < syl(a) ? b : a);
  if (syl(best) > max) best = [best, ...shortDescriptions(prev, next, lang)].reduce((a, b) => syl(b) < syl(a) ? b : a);
  if (syl(best) > max) {
    const f = target.chunk_label && !path.length ? verbalize(target, lang, true) : phrase(target, path, true);
    if (syl(f) < syl(best)) best = f;
  }
  return [best, syl(best)];
}

/* ---------------------------------------------------------------- polynomials and rational functions
   Poly: Map from monomial key "x:2,y:1" ('' for constants) to Frac, without zero entries. */
const pConst = f => f.zero ? new Map() : new Map([['', f]]);
const P1 = pConst(ONE);
function pAdd(a, b, k = ONE) {
  const r = new Map(a);
  for (const [m, c] of b) { const v = (r.get(m) || ZERO).add(c.mul(k)); if (v.zero) r.delete(m); else r.set(m, v); }
  return r;
}
const mono = key => new Map(key ? key.split(',').map(x => { const i = x.lastIndexOf(':'); return [x.slice(0, i), Number(x.slice(i + 1))]; }) : []);
const monoKey = m => [...m].filter(([, e]) => e).sort((a, b) => a[0] < b[0] ? -1 : 1).map(([s, e]) => `${s}:${e}`).join(',');
function monoMul(a, b, sign = 1) { const m = mono(a); for (const [s, e] of mono(b)) m.set(s, (m.get(s) || 0) + sign * e); return m; }
function pMul(a, b) {
  let r = new Map();
  for (const [m, c] of a) for (const [n, d] of b) {
    const k = m && n ? monoKey(monoMul(m, n)) : m || n, v = (r.get(k) || ZERO).add(c.mul(d));
    if (v.zero) r.delete(k); else r.set(k, v);
  }
  if (r.size > 3000) throw new MathError('Expression has too many parts.', 'TOO_LARGE');
  return r;
}
const pVars = p => [...new Set([...p.keys()].flatMap(k => [...mono(k).keys()]))].sort();
function lead(p, vars) {
  let best = null, bk = null;
  for (const k of p.keys()) { const m = mono(k), e = vars.map(v => m.get(v) || 0); if (!best || e.some((x, i) => x > best[i] && e.slice(0, i).every((y, j) => y === best[j]))) { best = e; bk = k; } }
  return bk;
}
function pDivRem(a, b) { // lexicographic long division
  const vars = [...new Set([...pVars(a), ...pVars(b)])].sort(), lb = lead(b, vars), cb = b.get(lb);
  let q = new Map(), r = new Map(a), rem = new Map(), guard = 0;
  while (r.size && guard++ < 4000) {
    const lr = lead(r, vars), m = monoMul(lr, lb, -1);
    if ([...m.values()].some(e => e < 0)) { const t = new Map([[lr, r.get(lr)]]); rem = pAdd(rem, t); r = pAdd(r, t, ONE.neg()); continue; }
    const t = new Map([[monoKey(m), r.get(lr).div(cb)]]);
    q = pAdd(q, t); r = pAdd(r, pMul(t, b), ONE.neg());
  }
  return [q, rem];
}
function pGcd1(a, b) { while (b.size) { const r = pDivRem(a, b)[1]; a = b; b = r.size ? pMul(r, pConst(ONE.div(r.get(lead(r, pVars(r)))))) : r; } return a; }

export function toRat(n) {
  const c = n.children;
  switch (n.kind) {
    case 'num': return { n: pConst(Frac.of(n.value)), d: P1 };
    case 'sym': return { n: new Map([[`${n.value}:1`, ONE]]), d: P1 };
    case 'neg': { const a = toRat(c[0]); return { n: pMul(a.n, pConst(ONE.neg())), d: a.d }; }
    case 'add': return c.map(toRat).reduce(rAdd);
    case 'mul': return c.map(toRat).reduce(rMul);
    case 'div': return rDiv(toRat(c[0]), toRat(c[1]));
    case 'eq': return rSub(toRat(c[0]), toRat(c[1]));
    case 'pow': {
      const e = Number(constValue(c[1]).n); let b = toRat(c[0]), r = { n: P1, d: P1 };
      if (e < 0) b = rDiv({ n: P1, d: P1 }, b);
      for (let i = 0; i < Math.abs(e); i++) r = rMul(r, b);
      return r;
    }
  }
  throw new MathError(`Unknown node ${n.kind}`);
}
const pSame = (a, b) => a.size === b.size && [...a].every(([k, v]) => b.has(k) && b.get(k).eq(v));
const rAdd = (a, b) => pSame(a.d, b.d) ? { n: pAdd(a.n, b.n), d: a.d } : { n: pAdd(pMul(a.n, b.d), pMul(b.n, a.d)), d: pMul(a.d, b.d) };
const rNeg = a => ({ n: pMul(a.n, pConst(ONE.neg())), d: a.d });
const rSub = (a, b) => rAdd(a, rNeg(b));
const rMul = (a, b) => ({ n: pMul(a.n, b.n), d: pMul(a.d, b.d) });
function rDiv(a, b) { if (!b.n.size) throw new MathError('Division by zero is not defined.', 'DIVIDE_BY_ZERO'); return { n: pMul(a.n, b.d), d: pMul(a.d, b.n) }; }
const rConst = f => ({ n: pConst(Frac.of(f)), d: P1 });
const rSame = (a, b) => rSub(a, b).n.size === 0;

function denominators(n) {
  const out = n.kind === 'div' ? [n.children[1]] : [];
  if (n.kind === 'pow') { const e = constValue(n.children[1]); if (e && e.n < 0n) out.push(n.children[0]); }
  return out.concat(...n.children.map(denominators));
}
function reduceNum(r, dens = []) {
  if (!r.n.size) return r.n;
  const vars = [...new Set([...pVars(r.n), ...pVars(r.d)])];
  if (!pVars(r.d).length) return r.n;
  if (vars.length === 1) { const g = pGcd1(r.n, r.d); return pVars(g).length ? pDivRem(r.n, g)[0] : r.n; }
  let { n, d } = r;
  for (const f of [...dens, r.d]) for (let i = 0; i < 12 && pVars(f).length; i++) {
    const [qn, rn] = pDivRem(n, f), [qd, rd] = pDivRem(d, f);
    if (rn.size || rd.size) break;
    n = qn; d = qd;
  }
  // cancel single-variable factors shared by every term
  for (const v of vars) while ([...n.keys()].every(k => mono(k).has(v)) && [...d.keys()].every(k => mono(k).has(v))) { const f = new Map([[`${v}:1`, ONE]]); n = pDivRem(n, f)[0]; d = pDivRem(d, f)[0]; }
  return n;
}
const numerator = eq => reduceNum(toRat(eq), denominators(eq).map(d => toRat(d).n));
function proportional(a, b) {
  if (!a.size || !b.size) return a.size === b.size;
  if (a.size !== b.size) return false;
  let k = null;
  for (const [m, c] of a) { const o = b.get(m); if (!o) return false; const q = c.div(o); if (k && !k.eq(q)) return false; k = q; }
  return true;
}

/* ---------------------------------------------------------------- verification and diagnosis */
export function equivalent(a, b, values = {}) {
  if (a.kind !== 'eq' || b.kind !== 'eq') return false;
  return proportional(numerator(substitute(a, values)), numerator(substitute(b, values)));
}
const reciprocalOf = s => { if (s.kind !== 'div') return null; const v = constValue(s.children[0]); return v && v.eq(ONE) ? s.children[1] : null; };
const swap = (n, old, neu) => n === old ? neu : N(n.kind, n.value, ...n.children.map(c => swap(c, old, neu)));
const walk = n => [n, ...n.children.flatMap(walk)];

export function diagnose(prev, next, values = {}) {
  const ns = substitute(next, values), nl = toRat(ns.children[0]), nr = toRat(ns.children[1]), learner = numerator(ns);
  for (const s of symbolsIn(prev).filter(x => Object.hasOwn(values, x))) for (const o of Object.keys(values)) {
    if (o === s || Frac.of(values[o]).eq(Frac.of(values[s]))) continue;
    for (const wrong of [{ ...values, [s]: values[o] }, { ...values, [s]: values[o], [o]: values[s] }]) {
      let cand; try { cand = numerator(substitute(prev, wrong)); } catch { continue; }
      if (cand.size && proportional(cand, learner) && !proportional(cand, numerator(substitute(prev, values)))) return 'WRONG_GIVEN_SUBSTITUTION';
    }
  }
  const p = substitute(prev, values), sum = xs => xs.map(toRat).reduce(rAdd);
  for (const flip of [false, true]) {
    const [L, R] = flip ? [p.children[1], p.children[0]] : p.children, [l, r] = flip ? [nr, nl] : [nl, nr];
    const rL = toRat(L), rR = toRat(R), rec = reciprocalOf(L);
    if (rec) {
      const parts = addends(R).map(reciprocalOf);
      if (parts.length >= 2 && parts.every(Boolean) && rSame(toRat(rec), l) && rSame(r, sum(parts))) return 'PARALLEL_SERIES_CONFUSION';
      if (rSame(toRat(rec), l) && rSame(rR, r) && !rSame(rR, rConst(1))) return 'RECIPROCAL_INVERSION_OMITTED';
    }
    let terms = addends(R);
    if (terms.length >= 2 && terms.every(t => t.kind === 'div') && rSame(rL, l)) {
      const tops = sum(terms.map(t => t.children[0])), bots = sum(terms.map(t => t.children[1])), prod = terms.map(t => toRat(t.children[1])).reduce(rMul);
      for (const [a, b] of [[tops, bots], [rConst(1), bots], [tops, prod]]) { if (b.n.size && rSame(r, rDiv(a, b)) && !rSame(rR, r)) return 'FRACTION_DENOMINATOR_ADD_ERROR'; }
    }
    terms = addends(L);
    if (terms.length >= 2) for (const t of terms) { const e = toRat(t); if (e.n.size && rSame(l, rSub(rL, e)) && rSame(r, rAdd(rR, e))) return 'SIGN_FLIP_ERROR'; }
    for (const m of walk(L)) {
      if (m.kind !== 'mul') continue;
      for (const [gi, g] of m.children.entries()) {
        if (g.kind !== 'add') continue;
        const rest = m.children.filter((_, j) => j !== gi), factor = rest.length === 1 ? rest[0] : N('mul', null, ...rest);
        for (let k = 0; k < g.children.length; k++) {
          const cand = toRat(swap(L, m, N('add', null, ...g.children.map((t, j) => j === k ? N('mul', null, factor, t) : t))));
          if (rSame(cand, l) && rSame(rR, r) && !rSame(rL, l)) return 'DISTRIBUTIVE_EXPANSION_INCOMPLETE';
        }
      }
    }
    if (terms.length >= 2) for (const t of terms) {
      const e = toRat(t);
      if (e.n.size !== 1 || (!pVars(e.n).length && !pVars(e.d).length)) continue;
      let k = [...e.n.values()][0]; if (e.d.size === 1) k = k.div([...e.d.values()][0]);
      if (k.abs().eq(ONE)) continue;
      const inv = rConst(ONE.div(k));
      if (rSame(l, rAdd(rSub(rL, e), rMul(e, inv))) && rSame(r, rMul(rR, inv))) return 'DIVISION_ONE_TERM_ONLY';
    }
  }
  for (const side of p.children) for (const d of walk(side)) {
    if (d.kind !== 'div' || d.children[0].kind !== 'add' || d.children[0].children.length !== 2 || d.children[0].children[1].kind !== 'neg') continue;
    const a = d.children[0].children[0], b = d.children[0].children[1].children[0], den = toRat(d.children[1]);
    const other = rSame(den, toRat(b)) ? a : rSame(den, toRat(a)) ? b : null;
    if (!other || rSame(toRat(a), toRat(b)) || !toRat(other).n.size) continue;
    if (proportional(numerator(swap(p, d, N('div', null, d.children[0], other))), learner)) return 'PERCENT_BASE_REVERSAL_DI';
  }
  if (ns.children[0].kind === 'sym') {
    const v = constValue(ns.children[1]);
    if (v) for (const d of denominators(p)) { let r; try { r = toRat(substitute(d, { [ns.children[0].value]: v })); } catch { continue; } if (!r.n.size) return 'DOMAIN_RESTRICTION_VIOLATED'; }
  }
  return 'GENERAL_NON_EQUIVALENT_STEP';
}
export function verifyStep(prev, next, values = {}, relations = []) {
  if (next.kind !== 'eq') throw new MathError('A derivation line needs an equals sign.', 'NEEDS_EQUATION');
  const trivial = numerator(next).size === 0, has = Object.keys(values).length > 0;
  if (prev.kind === 'eq') {
    if (equivalent(prev, next)) return { valid: true, code: null, basis: 'equivalent' };
    if (has && !trivial && equivalent(prev, next, values)) return { valid: true, code: null, basis: 'substitution' };
  }
  if (!trivial) for (const r of relations) if (equivalent(r, next) || (has && equivalent(r, next, values))) return { valid: true, code: null, basis: 'relation' };
  if (prev.kind !== 'eq') return { valid: false, code: 'GENERAL_NON_EQUIVALENT_STEP', basis: '' };
  return { valid: false, code: diagnose(prev, next, values), basis: '' };
}
export function solvedValue(eq) {
  if (eq.kind !== 'eq') return null;
  for (const [s, v] of [[0, 1], [1, 0]]) {
    const side = eq.children[s], val = eq.children[v], core = val.kind === 'neg' ? val.children[0] : val;
    if (side.kind === 'sym' && (core.kind === 'num' || (core.kind === 'div' && core.children.every(c => c.kind === 'num')))) return [side.value, constValue(val)];
  }
  return null;
}
export function nextStepCode(eq, values = {}) {
  if (eq.kind !== 'eq') return 'NEXT_GENERAL';
  if (solvedValue(eq)) return 'NEXT_DONE';
  const syms = symbolsIn(eq), unk = syms.filter(s => !Object.hasOwn(values, s));
  if (syms.length !== unk.length) return 'NEXT_SUBSTITUTE';
  for (const s of eq.children) if (s.kind !== 'num' && s.kind !== 'neg' && constValue(s) && !(s.kind === 'div' && s.children.every(c => c.kind === 'num'))) return 'NEXT_SIMPLIFY';
  const holder = eq.children.find(s => symbolsIn(s).some(x => unk.includes(x)));
  if (!holder) return 'NEXT_GENERAL';
  if (holder.kind === 'div' && symbolsIn(holder.children[1]).some(x => unk.includes(x))) return 'NEXT_INVERT';
  if (holder.kind === 'add') return 'NEXT_REMOVE_TERM';
  if (walk(holder).some(n => n.kind === 'mul' && n.children.some(c => c.kind === 'add'))) return 'NEXT_EXPAND_BRACKET';
  return holder.kind === 'mul' || holder.kind === 'div' ? 'NEXT_DIVIDE_COEFFICIENT' : 'NEXT_GENERAL';
}
export function templateHint(code, lang, level = 1) {
  const rows = (LEX.hints[code] || LEX.hints.GENERAL_NON_EQUIVALENT_STEP)[lang];
  return rows[Math.min(Math.max(level, 1), rows.length) - 1];
}

/* ---------------------------------------------------------------- spoken input */
let PHR, CMD, LET, FIL, AUX;
const LEXER = /[0-9]+(?:,[0-9]{2,3})*(?:\.[0-9]+)?|[A-Za-z]+(?:_[A-Za-z0-9]+)+|[A-Za-z]+[0-9]+|[A-Za-z]+|[\u0900-\u0963\u0971-\u097f]+|[\u0b80-\u0be5]+|\*\*|[-+*/^()=×÷−%]/g;
function buildSpeechIndex() {
  const idx = t => Object.entries(t).flatMap(([tok, ps]) => ps.map(p => [p.toLowerCase().split(/\s+/), tok])).sort((a, b) => b[0].length - a[0].length);
  PHR = idx(LEX.phrases); CMD = idx(LEX.commands);
  LET = new Map(Object.entries(LEX.letters).flatMap(([s, ws]) => ws.map(w => [w.toLowerCase(), s])));
  FIL = new Set(LEX.fillers.map(w => w.toLowerCase())); AUX = new Set(LEX.auxiliary.map(w => w.toLowerCase()));
}
export function tokenize(text) {
  text = cleanText(text).replace(/(?<=[A-Za-z])-(?=[A-Za-z])/g, ' ');
  const rest = text.replace(LEXER, '').replace(/[\s,;:!?.'"\u0964\u0965[\]—–]+/g, '');
  if (rest) throw new MathError(`Unrecognised character '${rest[0]}'.`, 'BAD_CHARACTER', rest[0]);
  return text.match(LEXER) || [];
}
const matchAt = (w, i, idx) => { for (const [p, tok] of idx) if (p.every((x, k) => w[i + k] === x)) return [tok, p.length]; return null; };
const inWords = w => Object.hasOwn(LEX.numbers.words, w) ? LEX.numbers.words[w] : null;
function numberWord(w) {
  if (w === undefined) return null;
  if (/^[0-9]/.test(w)) return ['n', Frac.of(w.replaceAll(',', ''))];
  let hit = inWords(w);
  if (!hit && /(?:ால்|ை|ைக்)$/.test(w)) { const st = w.replace(/(ால்|ைக்|ை)$/, ''); hit = inWords(st + 'ு') || inWords(st); }
  return hit ? [hit[0], Frac.of(hit[1])] : null;
}
export function parseNumber(w, i) {
  const start = i; let th = null, hu = null, lo = null, loTen = false, prefix = false;
  const F = v => Frac.of(v), gt0lt = (f, m) => f.n > 0n && f.cmp(F(m)) < 0;
  const special = k => { const m = matchAt(w, k, PHR); return m && (['sava', 'sadhe', 'paune', '.'].includes(m[0]) || m[0].startsWith('mix:')) ? m : null; };
  while (i < w.length) {
    const sp = special(i);
    if (sp && sp[0] !== '.' && !lo && !th && !hu) {
      if (sp[0].startsWith('mix:')) { lo = F(sp[0].slice(4)); i += sp[1]; continue; }
      const nx = numberWord(w[i + sp[1]]), delta = { sava: '1/4', sadhe: '1/2', paune: '-1/4' }[sp[0]];
      if (nx && 'un'.includes(nx[0])) { lo = nx[1].add(delta[0] === '-' ? F('1/4').neg() : F(delta)); i += sp[1] + 1; }
      else if (sp[0] === 'sava') { lo = F('5/4'); i += sp[1]; }
      else break;
      prefix = true; continue;
    }
    const nw = numberWord(w[i]);
    if (!nw) { if (w[i] === 'and' && i > start && ['hundred', 'thousand'].includes(w[i - 1]) && numberWord(w[i + 1])) { i++; continue; } break; }
    const [cls, val] = nw;
    if (cls === 'n') { if (i !== start) break; lo = val; loTen = false; if (w[i].includes('.')) { i++; break; } }
    else if (cls === 'u' || cls === 't') {
      if (!lo) { lo = val; loTen = cls === 't'; }
      else if (loTen && cls === 'u' && gt0lt(val, 10)) { lo = lo.add(val); loTen = false; }
      else break;
    } else if (cls === 'h') { if (hu || (lo && !gt0lt(lo, 100))) break; hu = (lo || ONE).mul(F(100)); lo = null; loTen = false; }
    else if (cls === 'th') { const c = (hu || ZERO).add(lo || ZERO); if (th || c.cmp(F(99)) > 0) break; th = (c.zero ? ONE : c).mul(F(1000)); hu = lo = null; loTen = false; }
    else if (cls === 'H') { if (hu || lo) break; hu = val; }
    else { if (th || hu || lo) break; th = val; }
    i++;
  }
  if (!th && !hu && !lo) return null;
  let total = (th || ZERO).add(hu || ZERO).add(lo || ZERO);
  const mixed = { 'a half': '1/2', 'one half': '1/2', 'a quarter': '1/4', 'one quarter': '1/4', 'three quarters': '3/4' }[w.slice(i + 1, i + 3).join(' ')];
  if (w[i] === 'and' && mixed && total.d === 1n) return [total.add(F(mixed)), i + 3];
  const dot = i < w.length ? special(i) : null;
  if (dot && dot[0] === '.' && total.d === 1n && !prefix) {
    let j = i + dot[1], digits = '';
    while (j < w.length) {
      const nw = numberWord(w[j]);
      if (!nw || !'utn'.includes(nw[0]) || nw[1].d !== 1n) break;
      const nx = numberWord(w[j + 1]);
      if (nw[0] === 't' && nx && nx[0] === 'u' && gt0lt(nx[1], 10)) { digits += String(nw[1].n + nx[1].n); j++; }
      else digits += nw[0] === 'n' ? w[j] : String(nw[1].n);
      j++;
    }
    if (digits) { total = F(`${total.n}.${digits}`); i = j; }
  }
  return [total, i];
}
function matchSymbol(raw, i, allowed) {
  const letter = w => LET.get(w.toLowerCase()) || w, w = raw[i]; let best = null;
  for (const sym of allowed) {
    const k = sym.indexOf('_'), base = k < 0 ? sym : sym.slice(0, k), sub = k < 0 ? '' : sym.slice(k + 1); let cand = null;
    if (w === sym) return [sym, 1];
    if (w.toLowerCase() === sym.toLowerCase() || (sub && w.toLowerCase() === (base + sub).toLowerCase())) cand = [sym, 1];
    else if (sub && i + 1 < raw.length && letter(w).toLowerCase() === base.toLowerCase()) {
      if (/^\d+$/.test(sub)) {
        const nx = parseNumber(raw.map(x => x.toLowerCase()), i + 1), one = numberWord(raw[i + 1].toLowerCase()), want = Frac.of(sub);
        if (nx && nx[0].eq(want)) cand = [sym, nx[1] - i]; else if (one && one[1].eq(want)) cand = [sym, 2];
      } else if (letter(raw[i + 1]).toLowerCase() === sub.toLowerCase()) cand = [sym, 2];
    } else if (!sub && letter(w) === sym) cand = [sym, 1];
    if (cand && (!best || cand[1] > best[1])) best = cand;
  }
  return best;
}
function toExpression(raw, allowed) {
  const w = raw.map(x => x.toLowerCase()), out = []; let i = 0;
  while (i < w.length) {
    const m = matchAt(w, i, PHR), s = matchSymbol(raw, i, allowed);
    if (s && !(m && m[1] > s[1])) { out.push(['sym', s[0]]); i += s[1]; continue; }
    if (w[i].endsWith('ில்') && inWords(w[i].slice(0, -3) + 'ு')) {
      const top = parseNumber(w, i + 1);
      if (top) { out.push(['num', formatNumber(top[0])], ['op', '/'], ['num', formatNumber(Frac.of(inWords(w[i].slice(0, -3) + 'ு')[1]))]); i = top[1]; continue; }
    }
    const n = parseNumber(w, i);
    if (n) {
      if (out.length && out.at(-1)[0] === 'num') throw new MathError('Two numbers were heard without an operation between them.', 'ADJACENT_NUMBERS');
      out.push(['num', formatNumber(n[0], true)]); i = n[1]; continue;
    }
    if (m) {
      if (m[0].startsWith('frac:')) { const [p, q] = m[0].slice(5).split('/'); if (!(out.length && out.at(-1)[0] === 'num')) out.push(['num', p]); out.push(['op', '/'], ['num', q]); }
      else if (m[0] === '.') throw new MathError('A decimal point was heard without digits.', 'INCOMPLETE');
      else if (['sava', 'sadhe', 'paune'].includes(m[0]) || m[0].startsWith('mix:')) throw new MathError(`Could not understand '${raw[i]}'.`, 'NOT_UNDERSTOOD', raw[i]);
      else out.push(['op', m[0]]);
      i += m[1]; continue;
    }
    if (FIL.has(w[i])) { i++; continue; }
    if (/^(\*\*|[-+*/^()=×÷−])$/.test(raw[i])) { out.push(['op', raw[i]]); i++; continue; }
    throw new MathError(`Unrecognised word '${raw[i]}'.`, /^[A-Za-z][_A-Za-z0-9]*$/.test(raw[i]) && raw[i].length <= 4 ? 'UNKNOWN_SYMBOL' : 'NOT_UNDERSTOOD', raw[i]);
  }
  return out.map(t => t[1]).join(' ');
}
export const spokenExpression = (u, allowed) => unparse(parse(toExpression(tokenize(u), allowed), allowed));
export function readback(action, operand, lang) { const rb = LEX.readback[lang]; return rb[action].replace('{op}', () => (operand || rb.all).replaceAll('_', ' ')); }
export function normalizeUtterance(u, allowed, lang = 'en') {
  if (!u || !u.trim()) throw new MathError('Nothing was heard.', 'INCOMPLETE');
  if (u.length > 400) throw new MathError('The utterance is too long.', 'TOO_LARGE');
  const raw = tokenize(u), w = raw.map(x => x.toLowerCase());
  if (!w.length) throw new MathError('Nothing was heard.', 'INCOMPLETE');
  const hits = []; for (let i = 0; i < w.length;) { const m = matchAt(w, i, CMD); if (m) { hits.push([m[0], i, m[1]]); i += m[1]; } else i++; }
  const has = n => hits.some(h => h[0] === n), hasEq = w.some((x, k) => x === '=' || (x !== 'is' && (matchAt(w, k, PHR) || [])[0] === '='));
  const mk = (action, operand_expr, target_symbol = null) => ({ action, operand_expr, target_symbol, readback_text: readback(action, operand_expr || target_symbol, lang), confidence: 1, provenance: 'deterministic_grammar' });
  if (has('INVERT_BOTH_SIDES') && !hasEq) return mk('INVERT_BOTH_SIDES', null);
  if (has('SUBSTITUTE_GIVEN') && !hasEq) {
    const h = hits.find(x => x[0] === 'SUBSTITUTE_GIVEN'), rest = raw.filter((_, k) => k < h[1] || k >= h[1] + h[2]); let t = null;
    for (let k = 0; k < rest.length && !t; k++) { const s = matchSymbol(rest, k, allowed); if (s) t = s[0]; }
    return mk('SUBSTITUTE_GIVEN', null, t);
  }
  if (has('both') && !hasEq) {
    const verbs = hits.filter(h => h[0].endsWith('_BOTH_SIDES'));
    if (!verbs.length) throw new MathError('Say whether to add, subtract, multiply or divide.', 'NEEDS_OPERATION');
    const verb = /^[a-z]/.test(w[verbs[0][1]]) && verbs[0][1] <= 1 ? verbs[0] : verbs.at(-1), drop = new Set();
    for (const h of [verb, ...hits.filter(x => x[0] === 'both')]) for (let k = 0; k < h[2]; k++) drop.add(h[1] + k);
    if (AUX.has(w[verb[1] + verb[2]])) drop.add(verb[1] + verb[2]);
    const words = raw.filter((x, k) => !drop.has(k) && !['by', 'ஆல்', 'से'].includes(x.toLowerCase()));
    if (!words.some(x => !FIL.has(x.toLowerCase()))) throw new MathError('Say which number or term to use on both sides.', 'NEEDS_OPERAND');
    return mk(verb[0], spokenExpression(words.join(' '), allowed));
  }
  return mk('COMMIT_EXPRESSION', spokenExpression(u, allowed));
}

/* ---------------------------------------------------------------- SHA-256 (works without a secure context) */
const K = new Uint32Array(64), H0 = new Uint32Array(8);
{ let c = 0; for (let n = 2; c < 64; n++) { let prime = true; for (let d = 2; d * d <= n; d++) if (n % d === 0) { prime = false; break; } if (prime) { if (c < 8) H0[c] = (Math.sqrt(n) % 1) * 2 ** 32; K[c++] = (Math.cbrt(n) % 1) * 2 ** 32; } } }
export function sha256(text) {
  const b = new TextEncoder().encode(text), L = ((b.length + 9 + 63) >> 6) << 6, buf = new Uint8Array(L), dv = new DataView(buf.buffer), h = Uint32Array.from(H0), w = new Uint32Array(64);
  buf.set(b); buf[b.length] = 0x80; dv.setUint32(L - 8, Math.floor(b.length / 2 ** 29)); dv.setUint32(L - 4, b.length << 3);
  const R = (x, n) => (x >>> n) | (x << (32 - n));
  for (let o = 0; o < L; o += 64) {
    for (let i = 0; i < 16; i++) w[i] = dv.getUint32(o + i * 4);
    for (let i = 16; i < 64; i++) { const x = w[i - 15], y = w[i - 2]; w[i] = w[i - 16] + (R(x, 7) ^ R(x, 18) ^ (x >>> 3)) + w[i - 7] + (R(y, 17) ^ R(y, 19) ^ (y >>> 10)); }
    let [a, bb, c, d, e, f, g, hh] = h;
    for (let i = 0; i < 64; i++) {
      const t1 = (hh + (R(e, 6) ^ R(e, 11) ^ R(e, 25)) + ((e & f) ^ (~e & g)) + K[i] + w[i]) | 0, t2 = ((R(a, 2) ^ R(a, 13) ^ R(a, 22)) + ((a & bb) ^ (a & c) ^ (bb & c))) | 0;
      hh = g; g = f; f = e; e = (d + t1) | 0; d = c; c = bb; bb = a; a = (t1 + t2) | 0;
    }
    [a, bb, c, d, e, f, g, hh].forEach((x, i) => { h[i] += x; });
  }
  return [...h].map(x => x.toString(16).padStart(8, '0')).join('');
}
export function canonicalJson(o) {
  if (Array.isArray(o)) return `[${o.map(canonicalJson).join(',')}]`;
  if (o && typeof o === 'object') return `{${Object.keys(o).sort().map(k => `${JSON.stringify(k)}:${canonicalJson(o[k])}`).join(',')}}`;
  return JSON.stringify(o);
}
export const packDigest = p => sha256(canonicalJson({
  allowed_symbols: p.allowed_symbols, givens: Object.fromEntries(Object.entries(p.prose_givens || {}).map(([k, v]) => [k, formatNumber(Frac.of(v), true)])),
  initial_expression: p.initial_expression, pack_id: p.pack_id, problem_statement: p.problem_statement || '' }));

/* ---------------------------------------------------------------- session ledger */
export const LOCKED = ['exam_slate', 'transfer_check'];
export class LockError extends Error { constructor(m) { super(m); this.code = 'MODE_LOCKED'; } }
export class Session {
  constructor({ pack, mode = 'guided_practice', stage = 2, session_id, steps = null, status = 'open', now = () => new Date().toISOString() }) {
    Object.assign(this, { pack, mode, stage, session_id, status, now, passes: 0 });
    this.packSha = packDigest(pack);
    this.lang = pack.locale;
    this.steps = steps || [];
    if (!this.steps.length) {
      const at = now(), ast = parse(pack.initial_expression, pack.allowed_symbols);
      this.steps.push({ step_index: 0, kind: 'step', raw_expression: pack.initial_expression, diff: verbalize(ast, this.lang, true), valid: this.locked ? null : true, code: null, assumed_branch_tag: null, committed_at: at, sha256_chain_hash: this.hash(0, 'step', pack.initial_expression, null, at, 'GENESIS') });
    }
  }
  get locked() { return LOCKED.includes(this.mode); }
  hash(seq, kind, expr, branch, at, prev) { return sha256(canonicalJson({ branch: branch || '', committed_at: at, expr, kind, mode: this.mode, pack: this.packSha, prev, seq, session: this.session_id, v: 2 })); }
  active() { const o = []; for (const s of this.steps) { if (s.kind === 'withdraw') { if (o.length > 1) o.pop(); } else o.push(s); } return o; }
  get current() { return this.active().at(-1); }
  ast(s) { return parse(s.raw_expression, this.pack.allowed_symbols); }
  reference() { return this.active().findLast(s => s.valid !== false); }
  relations() { return [this.pack.initial_expression, ...(this.pack.relations || [])].flatMap(t => { try { return [parse(t, this.pack.allowed_symbols)]; } catch { return []; } }); }
  needsBranch() { const c = this.pack.scene; return !!c && c.verification_tier === 'TIER_2_DISCLOSED_AMBIGUITY' && !c.human_confirmed; }
  writable() { if (this.status !== 'open') throw new MathError('This session is finished and can no longer be changed.', 'STATE'); }
  preview(intent) {
    this.writable();
    const ast = applyIntent(this.ast(this.current), intent, this.pack.allowed_symbols, this.pack.prose_givens || {}, !this.locked && this.stage !== 3);
    if (ast.kind !== 'eq' && !this.locked) throw new MathError('A derivation line needs an equals sign.', 'NEEDS_EQUATION');
    if (!this.locked) toRat(ast);
    return { expr: unparse(ast), ast, spoken: verbalize(ast, this.lang), readback: intent.readback_text };
  }
  push(kind, expr, branch, extra) {
    if (this.steps.length >= 200) throw new MathError('This session has reached its limit of 200 entries.', 'STATE');
    const i = this.steps.length, at = this.now(), rec = { step_index: i, kind, raw_expression: expr, assumed_branch_tag: branch, committed_at: at, sha256_chain_hash: this.hash(i, kind, expr, branch, at, this.steps.at(-1).sha256_chain_hash), ...extra };
    this.steps.push(rec); return rec;
  }
  commit(expr, branch = null, provenance = 'deterministic') {
    this.writable();
    if (this.needsBranch() && !branch) throw new MathError('Choose how to read the diagram first.', 'NEEDS_BRANCH');
    const ast = parse(expr, this.pack.allowed_symbols), text = unparse(ast), [diff, syllables] = stepDiff(this.ast(this.current), ast, this.lang);
    let v = { valid: null, code: null, basis: null };
    if (!this.locked) { v = verifyStep(this.ast(this.reference()), ast, this.pack.prose_givens || {}, this.relations()); this.passes = v.valid ? this.passes + 1 : 0; }
    return this.push('step', text, branch, { diff, syllables, ...v, provenance: this.locked ? 'exam_slate_locked' : provenance });
  }
  undo() { this.writable(); const a = this.active(); if (a.length < 2) throw new MathError('There is no step to undo.', 'STATE'); return this.push('withdraw', a.at(-1).raw_expression, null, { valid: null, code: null, diff: verbalize(this.ast(a.at(-2)), this.lang, true) }); }
  hintCode() { const c = this.current; return c.valid === false ? c.code || 'GENERAL_NON_EQUIVALENT_STEP' : nextStepCode(this.ast(c), this.pack.prose_givens || {}); }
  hint(level = 1) { if (this.locked) throw new LockError('Hints and checks are locked in this mode.'); return templateHint(this.hintCode(), this.lang, level); }
  finish() { this.writable(); this.status = 'finished'; }
  review() {
    if (this.mode === 'exam_slate' || this.status !== 'finished') throw new LockError('Checking is locked.');
    let ref = this.ast(this.steps[0]);
    return this.active().slice(1).map(s => { const a = this.ast(s); let v; try { v = verifyStep(ref, a, this.pack.prose_givens || {}, this.relations()); } catch (e) { v = { valid: false, code: e.code || 'GENERAL_NON_EQUIVALENT_STEP' }; } if (v.valid) ref = a; return { step_index: s.step_index, valid: v.valid, code: v.code }; });
  }
  solved() { const f = !this.locked && this.current.valid === true && solvedValue(this.ast(this.current)); return !!f && (!this.pack.target_symbol || this.pack.target_symbol === f[0]); }
  verifyChain() {
    let prev = 'GENESIS';
    return this.steps.every((s, i) => { const h = this.hash(i, s.kind, s.raw_expression, s.assumed_branch_tag, s.committed_at, prev); prev = h; return s.step_index === i && s.sha256_chain_hash === h; });
  }
  toJSON() { return { pack: this.pack, mode: this.mode, stage: this.stage, session_id: this.session_id, status: this.status, steps: this.steps, passes: this.passes }; }
  static from(o) { const s = new Session(o); s.passes = o.passes || 0; return s; }
}

/* ---------------------------------------------------------------- tables */
export const cellAt = (t, r, c) => t.cells.find(x => x.row_idx === r && x.col_idx === c);
export function cellSpeech(table, r, c, lang) {
  const t = LEX.table[lang], x = cellAt(table, r, c);
  if (x.missing) return `${t.row} ${x.row_header}, ${t.col} ${x.col_header}: ${t.missing}`;
  let v = x.raw_value;
  if (x.unit && x.unit !== '%' && !v.toLowerCase().includes(x.unit.split(' ').at(-1).toLowerCase())) v += ` ${x.unit}`;
  return `${t.row} ${x.row_header}, ${t.col} ${x.col_header}: ${t.value} ${v}`;
}
export function tableOperation(table, op, refs, sym = 'P') {
  const two = !['sum', 'average'].includes(op), cells = refs.map(([r, c]) => cellAt(table, r, c));
  if (!refs.length || (two && refs.length !== 2) || cells.some(c => !c)) throw new MathError('Choose the cells first.', 'NEEDS_CELLS');
  if (cells.some(c => c.numeric_value === null || c.numeric_value === undefined)) throw new MathError('A chosen cell has no numeric value.', 'MISSING_VALUES');
  if (new Set(cells.map(c => c.unit)).size > 1) throw new MathError('The chosen cells have different units.', 'AMBIGUOUS_UNITS');
  const v = cells.map(c => Frac.of(c.numeric_value)), s = v.map(x => x.n < 0n ? `(${formatNumber(x, true)})` : formatNumber(x, true)), [a, b] = [s[0], s.at(-1)];
  if ((['ratio', 'percent_of'].includes(op) && v[1].zero) || (op === 'percent_change' && v[0].zero)) throw new MathError('The base value is zero, so this is not defined.', 'DIVIDE_BY_ZERO');
  if (op === 'compare') { const k = v[0].cmp(v[1]); return { op, relation: k ? k > 0 ? 'greater' : 'less' : 'equal', cells, setup: null }; }
  const rhs = { sum: s.join(' + '), average: `(${s.join(' + ')})/${s.length}`, difference: `${a} - ${b}`, ratio: `${a}/${b}`, percent_of: `(${a}/${b})*100`, percent_change: `((${b} - ${a})/${a})*100` }[op];
  return { op, cells, setup: `${sym} = ${rhs}` };
}

/* ---------------------------------------------------------------- Braille */
const isCons = c => (c >= '\u0915' && c <= '\u0939') || (c >= '\u0b95' && c <= '\u0bb9'), isVow = c => (c >= '\u0905' && c <= '\u0914') || (c >= '\u0b85' && c <= '\u0b94');
export function bharati(text) {
  const s = cleanText(text), out = []; let i = 0, number = false, inh = false;
  while (i < s.length) {
    const ch = s[i];
    if (/[0-9]/.test(ch)) { out.push((number ? '' : BR.number_sign) + BR.digits[+ch]); number = true; inh = false; i++; continue; }
    if (number && '.,'.includes(ch) && /[0-9]/.test(s[i + 1] || '')) { out.push(ch === '.' ? '⠲' : '⠂'); i++; continue; }
    if (number && /[a-j]/i.test(ch)) out.push(BR.letter_sign);
    number = false;
    if (/\s/.test(ch)) { out.push(ch === '\n' ? '\n' : '⠀'); inh = false; i++; continue; }
    const cj = Object.keys(BR.conjuncts).find(k => s.startsWith(k, i));
    if (cj || isCons(ch)) {
      let cell = cj ? BR.conjuncts[cj] : BR.bharati[ch] || '⠿'; i += cj ? cj.length : 1;
      if (s[i] === '\u093c') { cell = BR.nukta[ch] || cell; i++; }
      if (BR.virama.includes(s[i])) { cell = '⠈' + cell; i++; inh = false; } else inh = true;
      out.push(cell); continue;
    }
    if (inh && isVow(ch)) out.push(BR.bharati['अ']);
    inh = false;
    out.push(/[a-z]/i.test(ch) ? (/[A-Z]/.test(ch) ? BR.capital : '') + BR.latin[ch.toLowerCase().charCodeAt(0) - 97] : BR.bharati[ch] || '⠿'); i++;
  }
  return out.join('');
}
export function nemeth(node) {
  const B = BR.nemeth; let s = '', level = false;
  const put = c => { if (level && c[0] !== '⠀') s += B.base; level = false; s += c; };
  const numb = t => { const st = !s || s.at(-1) === '⠀' || (s.at(-1) === B.minus && (s.length === 1 || s.at(-2) === '⠀')); put((st ? BR.number_sign : '') + [...t].map(c => c === '.' ? B.decimal : BR.nemeth_digits[+c]).join('')); };
  const lets = t => put([...t].map(c => /\d/.test(c) ? BR.nemeth_digits[+c] : (/[A-Z]/.test(c) ? BR.capital : '') + BR.latin[c.toLowerCase().charCodeAt(0) - 97]).join(''));
  const fd = n => Math.max(0, ...n.children.map(fd)) + (n.kind === 'div' ? 1 : 0), grp = (n, y) => { if (y) put(B.open); go(n); if (y) put(B.close); };
  function go(n) {
    const c = n.children;
    switch (n.kind) {
      case 'num': numb(n.value); break;
      case 'sym': { const [b, ...r] = n.value.split('_'), sub = r.join('_'); if (b === 'angle' && sub) { put('⠫⠪⠀'); lets(sub); } else { lets(b); if (/^\d+$/.test(sub)) put([...sub].map(d => BR.nemeth_digits[+d]).join('')); else if (sub) { put(B.sub); lets(sub); level = true; } } break; }
      case 'neg': put(B.minus); grp(c[0], needsGroup('neg', c[0], 0)); break;
      case 'pow': grp(c[0], needsGroup('pow', c[0], 0)); put(B.sup); go(c[1]); level = true; break;
      case 'div': { const p = B.complex.repeat(fd(n) - 1); put(p + B.frac_open); go(c[0]); put(p + B.frac_over); go(c[1]); put(p + B.frac_close); break; }
      case 'mul': c.forEach((x, i) => { if (i) put(B.dot); grp(x, needsGroup('mul', x, i) && x.kind !== 'div'); }); break;
      case 'add': grp(c[0], c[0].kind === 'add'); c.slice(1).forEach((x, i) => { if (x.kind === 'neg' && x.value !== 'paren') { put(B.minus); grp(x.children[0], needsGroup('neg', x.children[0], 0)); } else { put(B.plus); grp(x, needsGroup('add', x, i + 1)); } }); break;
      case 'eq': go(c[0]); put('⠀' + B.equals + '⠀'); go(c[1]);
    }
  }
  go(node); return s;
}
export function toBrf(u, width = 40, page = 25) {
  const lines = [];
  for (const raw of u.split('\n')) {
    let l = [...raw].map(c => { const k = c.codePointAt(0) - 0x2800; return k >= 0 && k < 64 ? BR.brf[k] : ' '; }).join('');
    while (l.length > width) { let cut = l.lastIndexOf(' ', width); if (cut <= 0) cut = width; lines.push(l.slice(0, cut).trimEnd()); l = '  ' + l.slice(cut).trimStart(); }
    lines.push(l.trimEnd());
  }
  return lines.map((x, i) => (i && i % page === 0 ? '\f' : '') + x).join('\r\n') + '\r\n';
}
