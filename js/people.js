/* people.js: invented people. 36 footballers and 12 club directors and agents, made with an image generator; nobody in them exists (docs/credits/lineup.md).
   Players: OFF unless the manager turns it on. Tiago's rule of 16 Dec stands: without the mod a player has no face, he is shown by his shirt.
   Directors and agents, who sit opposite you in transfer talks, always have one. */
(() => {
  "use strict";
  const N = 36, DIR = 12, KEY = "fml-people", hash = v => { let h = 2166136261; for (const c of String(v)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 15; h = Math.imul(h, 2246822507); return (h ^ h >>> 13) >>> 0; }, z = n => String(n).padStart(2, "0");
  const YOUNG = new Set([3, 13, 14, 19, 21, 24, 25, 28, 29, 32, 35]), OLD = new Set([2, 7, 15, 18, 20, 28, 30, 31]);   // portraits that look 21 and under, and past 30
  const on = () => { try { return localStorage.getItem(KEY) === "1"; } catch (e) { return false; } };
  // seven steps per id: men who came through the same club stand next to each other in the list, so they never share a face
  const pick = p => { const id = Math.abs(Math.round(+p.id) || hash(p.id)), a = p.age || 25; let i = id * 7 % N; for (let k = 0; k < N; k++) { if (a <= 20 ? !OLD.has(i) || YOUNG.has(i) : a >= 32 ? !YOUNG.has(i) || OLD.has(i) : true) break; i = (i + 11) % N; } return i; };
  const of = p => on() && p ? "media/people/p" + z(pick(p)) : "";
  const director = key => "media/people/d" + z(hash("dir|" + key) % DIR);
  window.People = { on, of, face: p => "media/people/p" + z(pick(p)), director, set: v => { try { v ? localStorage.setItem(KEY, "1") : localStorage.removeItem(KEY); } catch (e) {} } };
})();
