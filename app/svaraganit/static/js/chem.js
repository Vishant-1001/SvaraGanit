/* Chemical equations: read, count atoms, and check a choice of numbers. Fixed rules only. Mirrors svaraganit/chemistry.py. */
import { Frac, MathError } from './kernel.js';

const ELEMENTS = new Set("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og".split(' '));
export const MAX = 99;
const bad = (code, detail = '') => new MathError(code, code, detail), gcd = (a, b) => (b ? gcd(b, a % b) : a);

export function atoms(formula) {
  const stack = [new Map()]; let i = 0;
  while (i < formula.length) {
    const re = /\(|\)([0-9]*)|([A-Z][a-z]?)([0-9]*)/y; re.lastIndex = i; const m = re.exec(formula);
    if (!m) throw bad('CHEM_SYNTAX', formula);
    i = re.lastIndex;
    if (m[0] === '(') { stack.push(new Map()); continue; }
    const count = m[2] === undefined ? m[1] : m[3], n = count ? Number(count) : 1; let part;
    if (!(n >= 1 && n <= 999)) throw bad('CHEM_SYNTAX', formula);
    if (m[2]) { if (!ELEMENTS.has(m[2])) throw bad('CHEM_ELEMENT', m[2]); part = new Map([[m[2], 1]]); } else { if (stack.length < 2 || !stack.at(-1).size) throw bad('CHEM_SYNTAX', formula); part = stack.pop(); }
    for (const [e, k] of part) stack.at(-1).set(e, (stack.at(-1).get(e) || 0) + k * n);
  }
  if (stack.length !== 1 || !stack[0].size) throw bad('CHEM_SYNTAX', formula);
  return stack[0];
}

/* A reaction without its numbers. The numbers are the learner's work. */
export class Reaction {
  constructor(text) {
    if (text.length > 200) throw bad('TOO_LARGE');
    const s = text.replace(/[₀-₉]/g, c => c.charCodeAt(0) - 0x2080).replace(/\((?:s|l|g|aq)\)/g, '').split(/-+>|=+>|→|⟶|⇌|=/);
    if (s.length !== 2) throw bad('CHEM_ARROW');
    [this.left, this.right] = s.map(x => x.split('+').map(y => y.trim().replace(/^[0-9]+\s*/, '')));
    this.species = [...this.left, ...this.right];
    if (this.species.some(x => !x)) throw bad('CHEM_EMPTY');
    if (this.species.length > 8) throw bad('TOO_LARGE');
    this.counts = this.species.map(atoms);
    this.elements = [...new Set(this.counts.flatMap(c => [...c.keys()]))];
    this.answer = this.solve();
  }
  solve() {
    const n = this.species.length, k = this.left.length, pivots = [], zero = Frac.of(0), one = Frac.of(1); let r = 0;
    const rows = this.elements.map(e => this.counts.map((c, i) => Frac.of((c.get(e) || 0) * (i < k ? 1 : -1))));
    for (let col = 0; col < n; col++) {
      const p = rows.findIndex((x, i) => i >= r && !x[col].zero); if (p < 0) continue;
      [rows[r], rows[p]] = [rows[p], rows[r]]; const lead = rows[r][col]; rows[r] = rows[r].map(x => x.div(lead));
      rows.forEach((row, i) => { if (i !== r && !row[col].zero) { const f = row[col]; rows[i] = row.map((a, j) => a.sub(f.mul(rows[r][j]))); } });
      pivots.push(col); r++;
    }
    const free = [...Array(n).keys()].filter(c => !pivots.includes(c));
    if (free.length === 1) {
      const v = Array(n).fill(zero); v[free[0]] = one; pivots.forEach((c, i) => { v[c] = rows[i][free[0]].neg(); });
      if (v.every(x => x.cmp(zero) > 0)) {
        const scale = v.reduce((a, x) => a * x.d / gcdB(a, x.d), 1n), whole = v.map(x => x.n * (scale / x.d)), g = whole.reduce(gcdB), out = whole.map(x => Number(x / g));
        if (Math.max(...out) <= MAX) return out;
      }
    }
    throw bad('CHEM_NOT_BALANCEABLE');
  }
  totals(ns) { const k = this.left.length, sum = (e, on) => this.counts.reduce((a, c, i) => a + (on(i) ? ns[i] * (c.get(e) || 0) : 0), 0); return this.elements.map(e => [e, sum(e, i => i < k), sum(e, i => i >= k)]); }
  state(ns) {
    if (ns.length !== this.species.length || !ns.every(x => Number.isInteger(x) && x >= 1 && x <= MAX)) throw bad('CHEM_NUMBER');
    if (this.totals(ns).some(([, a, b]) => a !== b)) return 'unbalanced';
    return ns.reduce(gcd) === 1 ? 'balanced' : 'not_lowest';
  }
  text(ns = this.species.map(() => 1)) { const p = this.species.map((s, i) => (ns[i] === 1 ? '' : ns[i]) + s), k = this.left.length; return `${p.slice(0, k).join(' + ')} -> ${p.slice(k).join(' + ')}`; }
}
const gcdB = (a, b) => (b ? gcdB(b, a % b) : a);
