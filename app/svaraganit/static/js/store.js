/* IndexedDB. Everything belongs to a profile, so wiping a guest is one deletion by index. */
let db;
const open = () => new Promise((ok, no) => {
  const r = indexedDB.open('svaraganit', 1);
  r.onupgradeneeded = () => {
    const d = r.result;
    d.createObjectStore('kv');
    d.createObjectStore('profiles', { keyPath: 'id' });
    for (const n of ['sessions', 'packs']) d.createObjectStore(n, { keyPath: 'key' }).createIndex('profile', 'profile');
  };
  r.onsuccess = () => { r.result.onversionchange = () => r.result.close(); ok(r.result); };
  r.onerror = () => no(r.error);
});
async function tx(store, mode, fn) {
  db ||= await open();
  return new Promise((ok, no) => {
    const t = db.transaction(store, mode), q = fn(t.objectStore(store));
    t.oncomplete = () => ok(q?.result); t.onerror = t.onabort = () => no(t.error);
  });
}
export const get = k => tx('kv', 'readonly', s => s.get(k));
export const set = (k, v) => tx('kv', 'readwrite', s => s.put(v, k));
export const profiles = () => tx('profiles', 'readonly', s => s.getAll());
export const saveProfile = p => tx('profiles', 'readwrite', s => s.put(p));
const mine = (store, id) => tx(store, 'readonly', s => s.index('profile').getAll(id));
export const sessions = async id => (await mine('sessions', id)).sort((a, b) => b.updated - a.updated);
export const session = key => tx('sessions', 'readonly', s => s.get(key));
export const saveSession = r => tx('sessions', 'readwrite', s => s.put({ ...r, updated: Date.now() }));
/* Save only if the stored copy still has the lines we started from. Check and write share one transaction, so two tabs cannot both win. */
export const saveSessionIf = (r, lines) => { let ok = false; return tx('sessions', 'readwrite', s => { s.get(r.key).onsuccess = e => { const x = e.target.result; if (x && x.data.steps.length === lines && x.data.status === 'open') { ok = true; s.put({ ...r, updated: Date.now() }); } }; }).then(() => ok); };
/* Change named fields of the newest copy, and nothing else. */
export const patch = (key, fields) => tx('sessions', 'readwrite', s => { s.get(key).onsuccess = e => { if (e.target.result) s.put({ ...e.target.result, ...fields }); }; });
/* The sync result is merged into the newest copy, because more lines may have been written while the request was running. */
export const markSync = (key, count, state) => tx('sessions', 'readwrite', s => { s.get(key).onsuccess = e => { const r = e.target.result; if (r) { if (state !== 'synced' || r.data.steps.length === count) r.sync = state; s.put(r); } }; });
export const packs = id => mine('packs', id);
export const savePack = (profile, pack) => tx('packs', 'readwrite', s => s.put({ key: `${profile}/${pack.pack_id}`, profile, pack }));
export const removePack = (profile, id) => tx('packs', 'readwrite', s => s.delete(`${profile}/${id}`));
export async function wipeProfile(id) {
  for (const n of ['sessions', 'packs']) await tx(n, 'readwrite', s => { s.index('profile').openKeyCursor(IDBKeyRange.only(id)).onsuccess = e => { const c = e.target.result; if (c) { s.delete(c.primaryKey); c.continue(); } }; });
  await tx('profiles', 'readwrite', s => s.delete(id));
}
export const token = () => [...crypto.getRandomValues(new Uint8Array(24))].map(b => b.toString(16).padStart(2, '0')).join('');
