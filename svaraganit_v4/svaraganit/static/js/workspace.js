/* The derivation workspace: explorer on one side, ledger and actions on the other. */
import * as K from './kernel.js';
import * as db from './store.js';
import * as net from './net.js';
import { h, t, announce, quiet, radio, picked, field, errorText, earcon, mathEl } from './ui.js';
import { maths, nice, figure, tableTool, ledger, tierChip, issueList } from './shared.js';

const TAG = { en: 'en-IN', hi: 'hi-IN', ta: 'ta-IN' };
export async function newSession(ctx, pack, mode, stage) {
  const id = `s-${db.token().slice(0, 20)}`, s = new K.Session({ pack, mode, stage, session_id: id });
  const key = `${ctx.profile.id}/${id}`;
  await db.saveSession({ key, profile: ctx.profile.id, sync: 'pending', data: s.toJSON() });
  net.syncSession(key);
  ctx.go(`work/${id}`);
}

export async function workspace(ctx, id) {
  const key = `${ctx.profile.id}/${id}`, rec = await db.session(key), lang = ctx.lang;
  if (!rec) return null;
  if (rec.data.status !== 'open') { ctx.go(`review/${id}`, true); return 'moved'; }
  const s = K.Session.from(rec.data); s.lang = lang;
  const pack = s.pack, allowed = pack.allowed_symbols, givens = pack.prose_givens || {};
  let saved = s.steps.length, raw = false, branch = s.current.assumed_branch_tag, opener = null, hintLevel = 0, recog = null;
  const openNodes = new Set(['root']);
  const $ = { explore: h('div', {}), ledger: h('div', {}), next: h('div', {}), panel: h('div', { id: 'panel' }), sync: h('p', { class: 'help' }), hint: h('div', {}) };

  /* ---- saving: the screen changes at once, the write follows in order. A line written in another tab is never overwritten. */
  let queue = Promise.resolve();
  function persist() {
    const from = saved, data = s.toJSON(), copy = { ...data, steps: [...data.steps] }; saved = copy.steps.length;
    return (queue = queue.then(async () => {
      if (!await db.saveSessionIf({ ...rec, sync: 'pending', data: copy }, from)) throw new K.MathError('changed in another tab', 'TAB');
      net.syncSession(key).then(async () => { const r = await db.session(key); if (r) $.sync.textContent = t(`sync_${r.sync}`); });
    }));
  }
  const lost = async e => { await ctx.render(); announce(errorText(e)); };

  /* ---- explorer */
  function branchName(parent, i) {
    const v = K.lexicon().vocab[lang], n = { eq: ['left', 'right'], div: ['numerator', 'denominator'], pow: ['base', 'exponent'] }[parent.kind];
    return n ? v[n[i]] : parent.kind === 'neg' ? v.neg : `${v.term} ${i + 1}`;
  }
  const spokenPlain = n => K.verbalize(n, lang);
  function treeItem(n, parent, i) {
    const text = `${branchName(parent, i)}: ${spokenPlain(n)}`;
    if (!n.children.length) return h('li', {}, h('span', { class: 'leaf' }, text));
    const isOpen = openNodes.has(n.node_id), kids = h('ul', { hidden: !isOpen }, n.children.map((c, j) => treeItem(c, n, j)));
    const b = h('button', { type: 'button', 'aria-expanded': String(isOpen), 'data-node': n.node_id, onclick: () => { const o = kids.hidden; kids.hidden = !o; b.setAttribute('aria-expanded', String(o)); if (o) openNodes.add(n.node_id); else openNodes.delete(n.node_id); } }, text);
    return h('li', {}, b, kids);
  }
  function drawExplore() {
    const ast = s.ast(s.current);
    $.explore.replaceChildren(h('p', {}, maths(ast, lang, raw)), raw ? h('p', { class: 'help' }, t('raw_note')) : h('ul', { class: 'tree' }, ast.children.map((c, i) => treeItem(c, ast, i))));
  }
  const rawBtn = h('button', { type: 'button', 'aria-pressed': 'false', onclick: () => { raw = !raw; rawBtn.setAttribute('aria-pressed', String(raw)); drawExplore(); drawLedger(); announce(t(raw ? 'raw_note' : 'raw_off_note')); } }, t('raw_on'));

  /* ---- ledger and guidance */
  const drawLedger = () => $.ledger.replaceChildren(ledger(s, lang, { raw }));
  function drawNext() {
    const bits = [];
    if (s.solved()) bits.push(h('p', { class: 'note' }, h('strong', {}, t('solved', { x: spokenPlain(s.ast(s.current)) })), ' ', pack.transfer && t('solved_next')),
      h('div', { class: 'row' }, pack.transfer && h('button', { type: 'button', class: 'primary', onclick: () => ctx.startTransfer(pack) }, t('transfer')), pack.worked_example && s.stage === 2 && h('button', { type: 'button', onclick: () => newSession(ctx, pack, 'guided_practice', 3) }, t('indep'))));
    else if (!s.locked && s.stage === 2 && s.current.valid !== false) bits.push(h('p', { class: 'note' }, h('strong', {}, t('next_move'), ': '), K.templateHint(s.hintCode(), lang, 1)));
    $.next.replaceChildren(...bits);
  }
  const redraw = () => { drawExplore(); drawLedger(); drawNext(); hintLevel = 0; $.hint.replaceChildren(); undo.disabled = s.active().length < 2; };

  /* ---- panels */
  function close(back = true) { $.panel.replaceChildren(); if (back && opener) opener.focus(); }
  function open(from, title, ...kids) {
    opener = from; const p = h('section', { class: 'panel', 'aria-labelledby': 'panel-h', onkeydown: e => { if (e.key === 'Escape') { e.preventDefault(); close(); announce(t('cancelled')); } } }, h('h3', { id: 'panel-h' }, title), kids);
    $.panel.replaceChildren(p); return p;
  }
  function fail(panel, e, input) {
    const msg = errorText(e); panel.querySelector('.error')?.remove();
    const p = h('p', { class: 'error', id: 'panel-err' }, msg); panel.querySelector('h3').after(p);
    if (input) { input.setAttribute('aria-invalid', 'true'); input.setAttribute('aria-describedby', [`${input.id}-h`, 'panel-err'].filter(x => document.getElementById(x)).join(' ')); input.focus(); }
    announce(msg);
  }
  const intent = (action, operand_expr = null, target_symbol = null) => ({ action, operand_expr, target_symbol, readback_text: action === 'COMMIT_EXPRESSION' ? '' : K.readback(action, operand_expr || target_symbol, lang) });
  const cancelBtn = () => h('button', { type: 'button', onclick: () => { close(); announce(t('cancelled')); } }, t('cancel'));

  function preview(from, it, heard = null) {
    const r = s.preview(it), live = it.provenance === 'live_genai';
    const go = h('button', { type: 'button', class: 'primary', 'aria-describedby': 'pv', onclick: () => commit(r.expr, live ? 'live_genai' : 'deterministic') }, t('commit'));
    open(from, t('preview_h'), h('div', { id: 'pv' }, heard && h('p', {}, t('heard', { x: heard })), it.readback_text && h('p', {}, it.readback_text), live && h('p', { class: 'chip warn' }, `[LIVE-GENAI] ${t('imp_live')}`), h('p', {}, h('span', { class: 'sr' }, t('new_line', { x: r.spoken })), mathEl(K.toMathML(r.ast)))),
      h('div', { class: 'row' }, go, h('button', { type: 'button', onclick: () => typePanel(from, r.expr) }, t('tile_type')), cancelBtn()));
    go.focus();
  }
  function commit(expr, prov) {
    try {
      if (s.needsBranch() && !branch) { close(false); ctx.root.querySelector('input[name="reading"]')?.focus(); announce(errorText({ code: 'NEEDS_BRANCH' })); return; }
      const r = s.commit(expr, s.needsBranch() ? branch : null, prov); persist().catch(lost);
      close(false); redraw(); (opener?.isConnected ? opener : typeBtn).focus();
      const n = r.step_index, x = r.diff;
      announce(r.valid === null ? t('added_plain', { n, x }) : r.valid ? `${t('added_ok', { n, x })}${s.solved() ? ` ${t('solved', { x: '' })}` : ''}` : t('added_bad', { n, hint: K.templateHint(r.code, lang, 1) }));
    } catch (e) { announce(errorText(e)); }
  }
  function opPanel(from, ops) {
    const input = h('input', { type: 'text', class: 'maths', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false' });
    const f = h('form', { onsubmit: e => { e.preventDefault(); try { preview(from, intent(picked(f, 'op'), input.value.trim())); } catch (x) { fail(p, x, input); } } },
      radio('op', t('op_which'), ops.map(([a, k]) => [a, t(k)]), ops[0][0]), field('operand', t('operand'), input, t('operand_help')), h('div', { class: 'row' }, h('button', { class: 'primary' }, t('preview')), cancelBtn()));
    const p = open(from, from.dataset.title, f); f.querySelector('input').focus();
  }
  function substPanel(from) {
    const here = K.symbolsIn(s.ast(s.current)).filter(x => Object.hasOwn(givens, x));
    if (!here.length) { announce(errorText({ code: 'NO_GIVENS' })); return; }
    if (here.length === 1) { preview(from, intent('SUBSTITUTE_GIVEN', null, here[0])); return; }
    const f = h('form', { onsubmit: e => { e.preventDefault(); const v = picked(f, 'sub'); try { preview(from, intent('SUBSTITUTE_GIVEN', null, v === '*' ? null : v)); } catch (x) { fail(p, x); } } },
      radio('sub', t('subst_which'), [['*', t('subst_all')], ...here.map(x => [x, `${nice(x)} = ${givens[x]}`])], '*'), h('div', { class: 'row' }, h('button', { class: 'primary' }, t('preview')), cancelBtn()));
    const p = open(from, t('tile_subst'), f); f.querySelector('input').focus();
  }
  function typePanel(from, text = s.current.raw_expression) {
    const input = h('input', { type: 'text', class: 'maths', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false', value: text });
    const put = x => { const a = input.selectionStart, b = input.selectionEnd; input.setRangeText(x, x ? a : Math.max(0, a === b ? a - 1 : a), b, 'end'); announce(nice(x) || t('pad_del')); };
    const f = h('form', { onsubmit: e => { e.preventDefault(); try { preview(from, intent('COMMIT_EXPRESSION', input.value)); } catch (x) { fail(p, x, input); } } }, field('line', t('type_label'), input, t('type_help')),
      h('div', { class: 'pad', role: 'group', 'aria-label': t('pad') }, [...allowed, '+', '-', '*', '/', '^', '(', ')', '='].map(x => h('button', { type: 'button', onclick: () => put(x) }, nice(x))), h('button', { type: 'button', onclick: () => put('') }, t('pad_del'))),
      h('div', { class: 'row' }, h('button', { class: 'primary' }, t('preview')), cancelBtn()));
    const p = open(from, t('tile_type'), f); input.focus(); input.select();
  }
  const act = {
    addsub: b => opPanel(b, [['ADD_BOTH_SIDES', 'do_add'], ['SUB_BOTH_SIDES', 'do_sub']]), muldiv: b => opPanel(b, [['MUL_BOTH_SIDES', 'do_mul'], ['DIV_BOTH_SIDES', 'do_div']]),
    invert: b => preview(b, intent('INVERT_BOTH_SIDES')), subst: substPanel };
  const run = (b, fn) => { try { fn(b); } catch (e) { announce(errorText(e)); } };

  const bar = document.getElementById('tiles').content.firstElementChild.cloneNode(true); bar.setAttribute('aria-label', t('tiles_label'));
  bar.querySelectorAll('button').forEach((b, i) => { b.dataset.title = t(`tile_${b.dataset.act}`); b.append(b.dataset.title, h('kbd', { 'aria-hidden': 'true' }, `Alt ${i + 1}`)); b.onclick = () => run(b, act[b.dataset.act]); });
  const typeBtn = h('button', { type: 'button', 'aria-keyshortcuts': 'Alt+5', onclick: () => run(typeBtn, b => typePanel(b)) }, t('tile_type'), h('kbd', { 'aria-hidden': 'true' }, '\u00a0Alt 5'));

  /* ---- voice: silence gate, 880 Hz tone, then listen. A web page cannot know whether a screen reader is still talking. */
  const Rec = window.SpeechRecognition || window.webkitSpeechRecognition;
  async function listen() {
    if (!Rec) { announce(t('speak_none')); return; }
    if (recog) { recog.abort(); return; }
    const r = recog = new Rec(); let got = false, err = null;
    r.lang = TAG[lang]; r.maxAlternatives = 1; r.interimResults = false;
    r.onresult = async e => { got = true; await understand(e.results[0][0].transcript); };
    r.onerror = e => { err = e.error; };
    r.onend = () => { recog = null; speakBtn.textContent = t('speak'); if (!got && err !== 'aborted') announce(t(err === 'not-allowed' || err === 'service-not-allowed' ? 'speak_denied' : 'speak_fail')); };
    speakBtn.textContent = t('listening'); quiet();
    try { await new Promise(x => setTimeout(x, 200)); await earcon(); if (recog === r) r.start(); } catch { err = 'start'; r.onend(); }
  }
  async function understand(text) {
    let it;
    try { it = K.normalizeUtterance(text, allowed, lang); } catch (e) {
      if (s.locked || !net.state.genai || !net.state.reachable) { announce(`${t('heard', { x: text })}. ${errorText(e)}`); return; }
      try { it = await net.api('POST', '/intent', { utterance: text.slice(0, 400), locale: lang, current_expression: s.current.raw_expression, allowed_symbols: allowed, known_symbols: Object.keys(givens) }); } catch { announce(`${t('heard', { x: text })}. ${errorText(e)}`); return; }
    }
    try { preview(speakBtn, it, text); } catch (e) { announce(`${t('heard', { x: text })}. ${errorText(e)}`); }
  }
  const speakBtn = h('button', { type: 'button', 'aria-keyshortcuts': 'Alt+6', 'aria-describedby': 'speak-note', onclick: listen }, t('speak'));

  /* ---- hint, undo, finish */
  function hint() {
    hintLevel = Math.min(hintLevel + 1, 2); let text; try { text = s.hint(hintLevel); } catch (e) { announce(errorText(e)); return; }
    $.hint.replaceChildren(h('p', { class: 'note' }, h('strong', {}, t('hint'), ': '), text), hintLevel < 2 && h('button', { type: 'button', onclick: () => { hint(); hintBtn.focus(); } }, t('hint_more'))); announce(text);
  }
  const hintBtn = !s.locked && h('button', { type: 'button', 'aria-keyshortcuts': 'Alt+7', onclick: () => { hintLevel = 0; hint(); } }, t('hint'));
  const undo = h('button', { type: 'button', onclick: () => { try { s.undo(); persist().catch(lost); close(false); redraw(); if (undo.disabled) typeBtn.focus(); announce(t('undone', { x: spokenPlain(s.ast(s.current)) })); } catch (e) { announce(errorText(e)); } } }, t('undo'));
  const finish = h('button', { type: 'button', onclick: () => {
    const yes = h('button', { type: 'button', class: 'primary', 'aria-describedby': 'fin-q', onclick: async () => { try { yes.disabled = true; s.finish(); await persist(); await ctx.refreshLock(); ctx.go(`review/${id}`); announce(t('finished')); } catch (e) { lost(e); } } }, t('finish_yes'));
    open(finish, t('finish'), h('p', { id: 'fin-q' }, t('finish_q')), h('div', { class: 'row' }, yes, cancelBtn())); yes.focus();
  } }, t('finish'));

  /* ---- a figure that can be read two ways */
  const readings = pack.scene?.readings?.length ? pack.scene.readings : ['as_stated'];
  const readingBox = h('div', {});
  function drawReading() {
    readingBox.replaceChildren(...(s.needsBranch() ? [radio('reading', t('reading'), readings.map(x => [x, t(`br_${x}`)]), branch, t('reading_need')),
      !s.locked && h('button', { type: 'button', onclick: async () => { pack.scene.human_confirmed = true; await persist().catch(lost); drawReading(); announce(t('teacher_ok')); typeBtn.focus(); } }, t('teacher_btn'))].filter(Boolean) : []));
    readingBox.querySelectorAll('input').forEach(i => { i.onchange = () => { branch = i.value; }; });
  }
  drawReading();

  const known = Object.entries(givens);
  const left = h('section', { 'aria-labelledby': 'prob-h' },
    h('div', { class: 'sheet' }, h('h2', { id: 'prob-h' }, t('problem')), h('p', { lang: pack.locale }, pack.problem_statement || pack.title), known.length > 0 && [h('h3', {}, t('known')), h('ul', {}, known.map(([k, v]) => h('li', {}, `${nice(k)} = ${v}`)))], figure(pack), readingBox),
    pack.data_table && h('div', { class: 'sheet' }, h('h2', {}, t('table_h')), tierChip(pack.data_table), issueList(pack.data_table.issues), tableTool(pack.data_table, lang, pack.target_symbol || allowed[0], s.locked ? null : x => typePanel(typeBtn, x), t('table_use'))));
  const right = h('section', { 'aria-labelledby': 'led-h' }, h('h2', { id: 'led-h' }, t('ledger')), $.ledger, $.next, h('h2', {}, t('next_line')), bar,
    h('div', { class: 'row' }, typeBtn, s.mode !== 'exam_slate' && speakBtn, hintBtn, undo, finish), s.mode !== 'exam_slate' && h('p', { class: 'help', id: 'speak-note' }, Rec ? t('speak_note') : t('speak_none')), $.hint, $.panel, $.sync, h('div', { class: 'sheet' }, h('h2', {}, t('explore')), $.explore, rawBtn));
  $.sync.textContent = t(`sync_${rec.sync}`);
  redraw();
  const el = h('div', {}, h('h1', { tabindex: -1, lang: pack.locale }, pack.title), s.locked ? h('p', { class: 'banner' }, t(s.mode === 'exam_slate' ? 'exam_banner' : 'transfer_banner')) : h('p', { class: 'help' }, t(s.stage === 3 ? 'indep' : 'guided')), s.mode === 'exam_slate' && h('p', { class: 'help' }, t('exam_note')), h('div', { class: 'work' }, left, right));
  const tiles = [...bar.querySelectorAll('button'), typeBtn, s.mode !== 'exam_slate' && speakBtn, hintBtn];
  return { el, title: pack.title, keys: n => { const b = tiles[n - 1]; if (b) b.click(); return !!b; }, leave: () => recog?.abort() };
}
