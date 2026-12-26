/* A balance you can hear. Level: the same note on both sides. Tipped: two notes, the heavier side lower.
   Left is played first, then right, then both, so it still works on one speaker or with hearing in one ear.
   Sound is never the only way to know: every caller also says and shows the same result in words. */
import { quiet } from './ui.js';

let ac, playing = 0, live = [];
export const stop = () => { playing++; live.forEach(o => { try { o.stop(); } catch { /* already stopped */ } }); live = []; };
/* How far it tips, from -1 (left heavier) to 1 (right heavier). 0 only when exactly level. */
export const tilt = (l, r) => { const d = r.cmp(l); if (!d) return 0; const a = Number(l.n) / Number(l.d), b = Number(r.n) / Number(r.d), k = Math.abs(b - a) / (Math.abs(a) + Math.abs(b) || 1); return d * Math.max(0.15, Math.min(1, k || 0)); };
/* Each side moves by two to six semitones, so even a small tilt is easy to tell from level. */
export const notes = x => { const s = x ? Math.sign(x) * (2 + 4 * Math.abs(x)) : 0; return [392 * 2 ** (s / 12), 392 * 2 ** (-s / 12)]; };

/* Resolves to false if something newer started, so an old result is never announced late. */
export async function play(tilts, on = true) {
  stop(); const me = playing; if (!on) return true;
  quiet();
  try {
    ac ||= new AudioContext(); await Promise.race([ac.resume(), new Promise(r => setTimeout(r, 300))]);
    if (me !== playing) return false;
    const short = tilts.length > 1, one = short ? 0.16 : 0.32, both = short ? 0.26 : 0.6; let at = ac.currentTime + 0.05;
    const note = (hz, side, from, len) => {
      const o = ac.createOscillator(), g = ac.createGain(), p = ac.createStereoPanner(); o.type = 'triangle'; o.frequency.value = hz; p.pan.value = side;
      g.gain.setValueAtTime(0.0001, from); g.gain.exponentialRampToValueAtTime(0.2, from + 0.02); g.gain.setValueAtTime(0.2, from + len - 0.05); g.gain.exponentialRampToValueAtTime(0.0001, from + len);
      o.connect(g).connect(p).connect(ac.destination); o.start(from); o.stop(from + len + 0.02); live.push(o);
    };
    for (const x of tilts) { const [l, r] = notes(x); note(l, -1, at, one); note(r, 1, at + one, one); note(l, -1, at + 2 * one, both); note(r, 1, at + 2 * one, both); at += 2 * one + both + 0.12; }
    if (tilts.some(Boolean)) navigator.vibrate?.([60, 60, 60]);  // an extra on phones that have it
    await new Promise(r => setTimeout(r, (at - ac.currentTime) * 1000));
  } catch { /* no sound on this device: the words still follow */ }
  return me === playing;
}
/* The same thing drawn, for people who see some of the screen. */
export function beam(x) {
  const a = x ? Math.sign(x) * (6 + 10 * Math.abs(x)) : 0, y = s => 30 + s * 70 * Math.sin(a * Math.PI / 180), side = s => { const cx = 100 + s * 70 * Math.cos(a * Math.PI / 180), cy = y(s); return `M${cx} ${cy}L${cx - 22} ${cy + 30}H${cx + 22}Z`; };
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 92" class="beam" aria-hidden="true"><path d="M100 30V86M75 86H125M${100 - 70 * Math.cos(a * Math.PI / 180)} ${y(-1)}L${100 + 70 * Math.cos(a * Math.PI / 180)} ${y(1)}${side(-1)}${side(1)}"/></svg>`;
  return document.importNode(new DOMParser().parseFromString(svg, 'image/svg+xml').documentElement, true);
}
