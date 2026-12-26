/* The student's half of the bridge: what the teacher said, and sending the work. */
import * as db from './store.js';
import * as net from './net.js';
import { h, t, announce, field, errorText } from './ui.js';

const same = (a = [], b = []) => JSON.stringify(a) === JSON.stringify(b);
/* Bring comments onto this device, so they can be read again without a connection. */
export async function pullComments(profile) {
  const mine = (await db.sessions(profile)).filter(r => r.sent); if (!mine.length) return false;
  const all = await net.api('GET', '/class/comments'); let changed = false;
  for (const r of mine) { const c = all.filter(x => x.session_id === r.data.session_id).map(({ line, text }) => ({ line, text })); if (!same(c, r.comments)) { changed = true; await db.patch(r.key, { comments: c }); } }
  return changed;
}

/* rec: the stored record. lines(): what to send. check(): sentences the student should hear first. onComments(): redraw the list of lines. */
export function bridge(ctx, rec, { lines, check = () => [], onComments }) {
  if (!rec.task) return { top: null, send: null, changed() {} };
  const top = h('div', {}), state = h('p', { class: 'help' }), box = h('div', {});
  function drawTop() {
    const c = rec.comments || []; if (!c.length) { top.replaceChildren(); return; }
    top.replaceChildren(h('section', { class: 'note', 'aria-labelledby': 'com-h' }, h('h2', { id: 'com-h' }, t('com_h', { n: c.length })), c.filter(x => x.line < 0).map(x => h('p', {}, t('com_all', { x: x.text }))),
      h('div', { class: 'row' }, c.filter(x => x.line >= 0).map(x => h('button', { type: 'button', onclick: () => { const li = document.querySelector(`[data-line="${x.line}"]`); li?.scrollIntoView({ block: 'center' }); li?.focus(); } }, t('com_go', { n: x.line }))))));
  }
  const changed = () => { state.textContent = !rec.sent ? '' : lines().length > rec.sent ? t('hand_more') : t('hand_was'); };
  drawTop(); changed();
  (async () => { try { if (await pullComments(ctx.profile.id)) { rec.comments = (await db.session(rec.key))?.comments; drawTop(); onComments(); if (rec.comments?.length && top.isConnected) announce(t('com_h', { n: rec.comments.length })); } } catch { /* offline: the saved ones are shown */ } })();

  const open = h('button', { type: 'button', class: 'primary', onclick: () => {
    const name = h('input', { type: 'text', maxlength: 40, autocomplete: 'off', required: true, value: ctx.profile.name || '' }), warn = check(), err = h('p', { class: 'error', hidden: true });
    const close = () => { box.replaceChildren(); open.focus(); };
    const go = h('button', { class: 'primary' }, t('hand_go'));
    const f = h('form', { class: 'panel', 'aria-labelledby': 'hand-t', onkeydown: e => { if (e.key === 'Escape') { e.preventDefault(); close(); announce(t('cancelled')); } }, onsubmit: async e => {
      e.preventDefault(); go.disabled = true; const all = lines();
      try {
        await net.api('PUT', `/class/tasks/${rec.task}/work`, { session_id: rec.data.session_id, name: name.value.trim() || '?', lines: all });
        rec.sent = all.length; await db.patch(rec.key, { sent: rec.sent }); changed(); close(); announce(t('hand_sent'));
      } catch (x) { go.disabled = false; err.textContent = errorText(x.status === 404 ? { code: 'NO_TASK' } : x); err.hidden = false; announce(err.textContent); }
    } }, h('h3', { id: 'hand-t' }, t('hand_h')), err, warn.length > 0 && [h('h4', { id: 'hand-w' }, t('hand_check')), h('ul', {}, warn.map(x => h('li', {}, x)))], field('hname', t('hand_name'), name, t('hand_p')),
      h('div', { class: 'row' }, go, h('button', { type: 'button', onclick: close }, t('hand_back'))));
    box.replaceChildren(f); (name.value ? go : name).focus(); if (warn.length) announce(`${t('hand_found', { n: warn.length })}. ${warn.join('. ')}`);
  } }, t('hand_h'));
  return { top, changed, send: h('section', { class: 'sheet noprint', 'aria-labelledby': 'hand-h' }, h('h2', { id: 'hand-h' }, t('task_h')), h('p', {}, t('task_p')), state, open, box) };
}
