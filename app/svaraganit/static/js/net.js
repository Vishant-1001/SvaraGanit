/* Server access. The app works without any of this; the server adds a second check, storage and optional AI. */
import * as db from './store.js';
export const state = { reachable: false, genai: false, token: null, sync: true };
export async function api(method, path, body) {
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 45000);
  let r;
  try {
    r = await fetch(`/api/v5${path}`, { method, signal: ctl.signal, headers: { ...(body ? { 'Content-Type': 'application/json' } : {}), ...(state.token ? { 'X-Svara-Owner': state.token } : {}) }, body: body && JSON.stringify(body) });
  } catch { state.reachable = false; throw Object.assign(new Error('offline'), { code: 'OFFLINE' }); } finally { clearTimeout(timer); }
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(new Error(typeof j.detail === 'string' ? j.detail : 'error'), { code: j.code || `HTTP_${r.status}`, detail: j.symbol, status: r.status });
  return j;
}
export async function probe() {
  try { const j = await api('GET', '/health'); state.reachable = true; state.genai = j.genai === 'configured'; } catch { state.reachable = false; state.genai = false; }
  return state.reachable;
}
let busy = Promise.resolve();
/* One at a time, so two quick commits cannot race each other. */
export const syncSession = key => (busy = busy.then(() => push(key)).catch(() => 'pending'));
async function push(key) {
  const r = await db.session(key);
  if (!r || r.kind === 'reaction' || !state.sync || !state.reachable || r.sync === 'synced' || r.sync === 'conflict') return r?.sync;
  const d = r.data;
  try {
    const out = await api('PUT', `/sessions/${encodeURIComponent(d.session_id)}/sync`, { pack: { ...d.pack, diagram_img: undefined }, mode: d.mode, status: d.status, scaffold_stage: d.stage,
      steps: d.steps.map(({ kind, raw_expression, assumed_branch_tag, committed_at, sha256_chain_hash }) => ({ kind, raw_expression, assumed_branch_tag, committed_at, sha256_chain_hash })) });
    const differs = out.verdicts.some(v => { const s = d.steps[v.step_index]; return s && v.step_index > 0 && s.kind === 'step' && (s.valid ?? null) !== v.valid; });
    const st = differs ? 'differs' : 'synced';
    await db.markSync(key, d.steps.length, st); return st;
  } catch (e) {
    if (e.code === 'OFFLINE') return 'pending';
    const st = e.status === 409 ? 'conflict' : 'failed';
    await db.markSync(key, d.steps.length, st); return st;
  }
}
export async function syncAll(profile) { for (const r of await db.sessions(profile)) if (r.sync !== 'synced') await syncSession(r.key); }
/* Wipes requested while offline are carried out on the next contact. */
export async function flushWipes() {
  const list = (await db.get('wipes')) || [], keep = [];
  for (const tk of list) { try { const old = state.token; state.token = tk; try { await api('DELETE', '/owner-data'); } finally { state.token = old; } } catch { keep.push(tk); } }
  if (list.length) await db.set('wipes', keep);
}
