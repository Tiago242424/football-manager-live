/* ui30.js: third polish pass. Global helpers gpReward / gpAchieve / gpCoach / gpScramble come from the game-ui-polish skill's game kit
   (Motion Primitives morphing-dialog + text-scramble, daisyUI toast/alert, Flowbite popover; all MIT). Game hooks below use one MutationObserver. */

/* gp:reward-reveal */
/*
 * game-ui-polish snippet: reward-reveal
 * Pattern source: ibelick/motion-primitives components/core/morphing-dialog.tsx + text-scramble.tsx
 * Licence: MIT (c) 2024 ibelick (ibelick/motion-primitives)
 * Vanilla HTML/CSS/JS rewrite (no framework at runtime), recoloured to --wl-* tokens. Honours prefers-reduced-motion.
 */
function gpReward(o){const w=document.createElement('div');w.className='gp-rw';w.setAttribute('role','dialog');w.setAttribute('aria-modal','true');w.setAttribute('aria-label',o.kicker||'Reward');w.innerHTML='<div class="gp-rw-c"><span class="gp-rw-burst">'+Array.from({length:14},(_,i)=>'<i style="--r:'+(i*360/14)+'deg"></i>').join('')+'</span><div class="gp-rw-k"></div><div class="gp-rw-t"></div><div class="gp-rw-s"></div><div class="gp-rw-v"></div><button type="button">Continue</button></div>';['k','t','s','v'].forEach((k,i)=>w.querySelector('.gp-rw-'+k).textContent=[o.kicker,o.title,o.sub,o.stat][i]||'');const ret=document.activeElement;const close=()=>{w.classList.add('out');setTimeout(()=>w.remove(),180);removeEventListener('keydown',kd,true);ret&&ret.focus&&ret.focus()};const kd=e=>{if(e.key==='Escape'||e.key==='Enter'){e.preventDefault();e.stopPropagation();close()}};w.onclick=e=>{if(e.target===w||e.target.tagName==='BUTTON')close()};addEventListener('keydown',kd,true);document.body.appendChild(w);w.querySelector('button').focus();return close}

/* gp:achievement-toast */
/*
 * game-ui-polish snippet: achievement-toast
 * Pattern source: saadeghi/daisyui toast.css + alert.css
 * Licence: MIT (c) 2020 Pouya Saadeghi (saadeghi/daisyui)
 * Vanilla HTML/CSS/JS rewrite (no framework at runtime), recoloured to --wl-* tokens. Honours prefers-reduced-motion.
 */
function gpAchieve(t,s,ms=3200){const d=document.createElement('div');d.className='gp-ach';d.setAttribute('role','status');d.innerHTML='<i aria-hidden="true">★</i><span><b></b><span></span></span>';d.querySelector('b').textContent=t;d.querySelector('span span').textContent=s;document.body.appendChild(d);setTimeout(()=>{d.classList.add('out');setTimeout(()=>d.remove(),250)},ms);return d}

/* gp:coach-marks */
/*
 * game-ui-polish snippet: coach-marks
 * Pattern source: themesberg/flowbite popover + tooltip (positioning pattern)
 * Licence: MIT (c) 2019 Hidenao Miyamoto / Themesberg (themesberg/flowbite)
 * Vanilla HTML/CSS/JS rewrite (no framework at runtime), recoloured to --wl-* tokens. Honours prefers-reduced-motion.
 */
function gpCoach(steps,done){let i=0;const ring=document.createElement('div'),card=document.createElement('div');ring.className='gp-cm-ring';card.className='gp-cm';card.setAttribute('role','dialog');card.setAttribute('aria-live','polite');const end=()=>{ring.remove();card.remove();removeEventListener('keydown',kd,true);removeEventListener('resize',show);done&&done()};const kd=e=>{if(e.key==='Escape'){e.stopPropagation();end()}};function show(){const s=steps[i],el=typeof s.el==='string'?document.querySelector(s.el):s.el;if(!el||!el.getClientRects().length){return ++i<steps.length?show():end()}const r=el.getBoundingClientRect();Object.assign(ring.style,{left:r.left-6+'px',top:r.top-6+'px',width:r.width+12+'px',height:r.height+12+'px'});card.innerHTML='<b></b><p></p><footer><small>'+(i+1)+' of '+steps.length+'</small><button type="button" class="s">Skip</button><button type="button" class="n">'+(i===steps.length-1?'Got it':'Next')+'</button></footer>';card.querySelector('b').textContent=s.t;card.querySelector('p').textContent=s.b;const below=r.bottom+12+160<innerHeight;card.style.left=Math.max(8,Math.min(innerWidth-268,r.left))+'px';card.style.top=(below?r.bottom+14:Math.max(8,r.top-14-card.offsetHeight-140))+'px';card.querySelector('.n').onclick=()=>++i<steps.length?show():end();card.querySelector('.s').onclick=end;card.querySelector('.n').focus({preventScroll:true})}document.body.append(ring,card);addEventListener('keydown',kd,true);addEventListener('resize',show);show();return end}

/* gp:text-scramble */
/*
 * game-ui-polish snippet: text-scramble
 * Pattern source: ibelick/motion-primitives components/core/text-scramble.tsx
 * Licence: MIT (c) 2024 ibelick (ibelick/motion-primitives)
 * Vanilla HTML/CSS/JS rewrite (no framework at runtime), recoloured to --wl-* tokens. Honours prefers-reduced-motion.
 */
function gpScramble(el,text,ms=700){if(matchMedia('(prefers-reduced-motion: reduce)').matches){el.textContent=text;return}const C='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',t0=performance.now();el.setAttribute('aria-label',text);(function f(n){const p=Math.min(1,(n-t0)/ms);el.textContent=[...text].map((c,i)=>c===' '||i<p*text.length?c:C[Math.random()*C.length|0]).join('');if(p<1)requestAnimationFrame(f)})(t0)}

(() => {
  "use strict";
  const RM = matchMedia("(prefers-reduced-motion: reduce)"), calm = () => RM.matches;
  const front = () => document.getElementById("front");
  const vis = el => !!el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== "hidden";
  const fm = () => { const f = front(); return f && f.classList.contains("fm") ? f : null; };

  /* 1. Leaderboard: stagger the points bars per row */
  function tables() { const f = fm(); if (!f) return; f.querySelectorAll("table.mnt tbody").forEach(tb => { if (tb.dataset.u30) return; tb.dataset.u30 = 1; [...tb.rows].forEach((r, i) => r.style.setProperty("--u30-i", Math.min(i, 12))); }); }

  /* 2. Segmented control thumb on single-choice filter chip groups */
  function segPlace(g) {
    const on = g.querySelector('.mnchip[aria-pressed="true"]'); g.classList.toggle("u30-none", !on); if (!on) return;
    g.style.setProperty("--u30-x", on.offsetLeft + "px"); g.style.setProperty("--u30-y", on.offsetTop + "px");
    g.style.setProperty("--u30-w", on.offsetWidth + "px"); g.style.setProperty("--u30-h", on.offsetHeight + "px");
  }
  function segs() { const f = fm(); if (!f) return; f.querySelectorAll(".mnchips").forEach(g => { if (g.querySelectorAll('.mnchip[aria-pressed="true"]').length > 1) return g.classList.remove("u30-seg"); g.classList.add("u30-seg"); segPlace(g); }); }
  addEventListener("resize", () => document.querySelectorAll(".mnchips.u30-seg").forEach(segPlace));

  /* 3. Kick-off countdown ring: fraction of the last 24 h, amber inside the last hour (reads the game's own data-ko) */
  function kick() {
    const f = fm(); if (!f) return;
    f.querySelectorAll(".mnkick").forEach(k => {
      const b = k.querySelector("b[data-ko]"); if (!b) return; const ko = +b.dataset.ko, left = Math.max(0, ko - Date.now());
      let r = k.querySelector(".u30-ring");
      if (!r) { k.querySelector("small") && k.querySelector("small").insertAdjacentHTML("afterbegin", '<svg class="u30-ring" viewBox="0 0 20 20" aria-hidden="true"><circle class="t" cx="10" cy="10" r="8"/><circle class="v" cx="10" cy="10" r="8" pathLength="100"/></svg>'); r = k.querySelector(".u30-ring"); }
      if (r) r.style.setProperty("--u30-f", Math.min(100, left / 864e5 * 100).toFixed(2));
      k.classList.toggle("u30-soon", left > 0 && left < 36e5);
    });
  }

  /* 6. Training stepper from "N of M sessions left today" + 9. energy-drink stock pips */
  function training() {
    const f = fm(); if (!f) return;
    f.querySelectorAll(".trhero h2").forEach(h => {
      const sib = h.nextElementSibling;
      const m = /(\d+) of (\d+) sessions? left today/.exec(f.textContent) || /(\d+) sessions? left today/.exec(h.textContent); if (!m) return;
      const left = +m[1], tot = +(m[2] || 3), key = left + "/" + tot; if (h.dataset.u30 === key) return; h.dataset.u30 = key;
      if (sib && sib.classList.contains("u30-steps")) sib.remove();
      h.insertAdjacentHTML("afterend", `<ol class="u30-steps" aria-label="${left} of ${tot} sessions left today">${Array.from({ length: tot }, (_, i) => `<li class="${i < left ? "on" : ""}"></li>`).join("")}</ol>`);
    });
    f.querySelectorAll(".shopbar .cl").forEach(s => {
      const m = /Energy drinks left today: (\d+) of (\d+)/.exec(s.textContent); if (!m) return; const key = m[1] + "/" + m[2]; if (s.dataset.u30 === key) return; s.dataset.u30 = key;
      const old = s.querySelector(".u30-stock"); old && old.remove();
      s.insertAdjacentHTML("beforeend", `<span class="u30-stock" aria-hidden="true">${Array.from({ length: +m[2] }, (_, i) => `<i class="${i < +m[1] ? "on" : ""}"></i>`).join("")}</span>`);
    });
  }

  /* 8. Wonderkid names decode once per academy visit (Motion Primitives text-scramble) */
  const scr = new WeakSet();
  function names() { const f = fm(); if (!f || calm()) return; f.querySelectorAll(".mkwk h3").forEach(h => { if (scr.has(h)) return; scr.add(h); const t = [...h.childNodes].find(n => n.nodeType === 3 && n.textContent.trim()); if (!t) return;
    const s = document.createElement("span"); s.textContent = t.textContent; t.replaceWith(s); gpScramble(s, s.textContent, 650); }); }

  /* Rewards: watch the league economy for real events (read-only) */
  let base = null, lastPoll = 0;
  function econ() { try { const O = window.__online; if (!O || !O.scan) return null; const c = O.scan.myClub(); if (c == null || c < 0) return null; return { c, E: O.scan.econ(O.scan.now()) }; } catch (e) { return null; } }
  const FAC = { training: "Training centre", coaching: "Coaching staff", medical: "Medical centre", scouting: "Scouting network" };
  function snapOf(x) { const { c, E } = x, F = (E.fac && E.fac[c]) || {}; return { c, feed: ((E.mk && E.mk.feed) || []).length, prod: (E.prodLog || []).length, fac: Object.fromEntries(Object.keys(FAC).map(k => [k, F[k] | 0])), acad: E.acad && E.acad[c] ? E.acad[c].lvl | 0 : null }; }
  function rw(o) { const close = gpReward(o); setTimeout(() => document.contains(document.querySelector('.gp-rw')) && close(), 6000); }   // auto-dismiss after 6 s
  function poll() {
    if (navigator.webdriver && !window.ui30Live) return;   // automated test browsers: no surprise modals unless a test opts in
    const now = performance.now(); if (now - lastPoll < 2500) return; lastPoll = now; const x = econ(); if (!x) return; const s = snapOf(x);
    if (!base || base.c !== s.c) { base = s; return; }
    const { c, E } = x, P = E.players || {}, money = v => (window.__fm && window.__fm.CR && window.__fm.CR.fmt) ? window.__fm.CR.fmt(v) : "€" + Math.round(v / 1000) + "k";
    (E.mk.feed || []).slice(base.feed).filter(t => t.to === c).slice(-1).forEach(t => { const p = P[t.pid] || {}; rw({ kicker: "Done deal", title: p.name || "New signing", sub: [p.pos, p.age && p.age + " yrs"].filter(Boolean).join(" · "), stat: t.price || t.fee ? money(t.price || t.fee) : "" }); });
    (E.prodLog || []).slice(base.prod).filter(t => t.kind === "signed" && t.club === c).slice(-1).forEach(t => { const p = P[t.pid] || {}; rw({ kicker: "Youth auction won", title: p.name || "Prodigy", sub: [p.pos, p.age && p.age + " yrs", p.potR && "potential " + p.potR].filter(Boolean).join(" · "), stat: "" }); });
    Object.keys(FAC).forEach(k => { if (s.fac[k] > base.fac[k]) gpAchieve("Level up", `${FAC[k]} reached level ${s.fac[k]}`); });
    if (s.acad != null && base.acad != null && s.acad > base.acad) gpAchieve("Level up", `Youth academy reached level ${s.acad}`);
    base = s;
  }
  window.ui30 = { poll, reward: o => gpReward(o), achieve: (t, s) => gpAchieve(t, s) };

  /* Coach marks: first visit to the hub, once per device, non-blocking (clicks pass through the dim layer) */
  const COACH = "u30-coach-v1";
  function coachSteps() { return [
    { el: "#front .frboard .fracts, #front .mnnext, #front .fdnext", t: "Your next match", b: "Go to match opens the ground. Until kick-off you can still change the team sheet." },
    { el: "#front .frneed, #front .mnkick", t: "What needs you", b: "Everything waiting for a decision today. A line in amber has to be done before you can continue." },
    { el: "#front .frbank, #front .mnmoney", t: "Your bank", b: "Cash in hand and what you earn a day after wages. Spend it on players and facilities." },
    { el: "#front .wsq, .u27-khint", t: "Jump anywhere", b: "Press Ctrl K (or /) to go straight to any screen or player." }]; }
  function coach(force) {
    try { if (!force && localStorage.getItem(COACH)) return; } catch (e) { return; }
    const f = fm(); if (!f || !vis(f.querySelector(".frhero, .mnnext, .fdnext"))) return;
    try { localStorage.setItem(COACH, "1"); } catch (e) {}
    return gpCoach(coachSteps());
  }
  window.ui30Coach = () => coach(true);

  let q = false, coachT = 0;
  function tick() { q = false; tables(); segs(); kick(); training(); names(); poll();
    if (!coachT && !navigator.webdriver && fm()) coachT = setTimeout(() => coach(false), 1500); }
  function boot() {
    new MutationObserver(() => { if (!q) { q = true; requestAnimationFrame(tick); } }).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["aria-pressed"] });
    setInterval(() => { kick(); poll(); }, 1000); tick();
  }
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", boot) : boot();
})();
