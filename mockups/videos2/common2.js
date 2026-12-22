// Timing for the second set of advert videos.
// Each video has two scenes (#L1, #L2) and the end card (.end).
// Scene 1 -> scene 2 at SWITCH, scene 2 -> end card at END_AT, both using the
// video's own transition (window.TRANSITION).
// mockups/render_videos.py calls render(t) for every frame.

const LENGTH = 14;
const SWITCH = 5.4;
const END_AT = 10.4;
const DUR = 0.7;

function clamp(x, a = 0, b = 1) { return Math.min(b, Math.max(a, x)); }
function prog(t, a, b) { return clamp((t - a) / (b - a)); }
function ease(x) { return 1 - Math.pow(1 - x, 3); }
function easeIO(x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }
function back(x) { const c1 = 1.5, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); }
function $(sel) { return document.querySelector(sel); }
function $$(sel) { return document.querySelectorAll(sel); }
function css(el, styles) { if (typeof el === 'string') el = $(el); if (el) Object.assign(el.style, styles); }
function money(n) { return Math.round(n).toLocaleString('en-US'); }
function count(t, a, b, from, to) { return from + (to - from) * ease(prog(t, a, b)); }
function appear(el, t, a, dy = 40, dur = 0.4) {
  const k = ease(prog(t, a, a + dur));
  css(el, { opacity: k, transform: `translateY(${(1 - k) * dy}px)` });
}
function pop(el, t, a, dur = 0.45) {
  const k = prog(t, a, a + dur);
  css(el, { opacity: k > 0 ? 1 : 0, transform: `scale(${k > 0 ? back(k) : 0})` });
}
function notif(el, t, a, b) {
  const k = ease(prog(t, a, a + 0.45)) * (1 - ease(prog(t, b, b + 0.45)));
  css(el, { transform: `translateY(${-200 + k * 300}px)` });
}

// Finger taps inside one scene: list of [time, '#element'] or [time, x, y]
function taps(scene, t, list) {
  const el = $(scene + ' .tap');
  let hit = null;
  for (const k of list) if (t >= k[0] - 0.3 && t <= k[0] + 0.35) hit = k;
  if (!hit) { css(el, { opacity: 0 }); return; }
  const screen = el.parentElement.getBoundingClientRect();
  let x = hit[1], y = hit[2];
  if (typeof hit[1] === 'string') {
    const box = $(hit[1]).getBoundingClientRect();
    x = (box.left + box.width / 2 - screen.left) / (screen.width / el.parentElement.offsetWidth);
    y = (box.top + box.height / 2 - screen.top) / (screen.height / el.parentElement.offsetHeight);
  }
  const d = t - hit[0];
  const scale = d < 0 ? 1.4 - 0.4 * prog(d, -0.3, 0) : 0.85 + 0.6 * prog(d, 0, 0.35);
  const op = d < 0 ? prog(d, -0.3, -0.15) : 1 - prog(d, 0.1, 0.35);
  css(el, { left: x + 'px', top: y + 'px', opacity: op, transform: `scale(${scale})` });
}

// ---------- transitions ----------
// Each one gets k (0 -> 1) and styles the outgoing (a) and incoming (b) layers.
const TRANSITIONS = {
  // the new scene pushes the old one out to the left
  push(k, a, b) {
    const e = easeIO(k);
    css(a, { transform: `translateX(${-100 * e}%)` });
    css(b, { transform: `translateX(${100 * (1 - e)}%)` });
  },
  // fly through the old scene into the new one
  zoom(k, a, b) {
    const e = easeIO(k);
    css(a, { transform: `scale(${1 + 1.8 * e})`, opacity: 1 - e });
    css(b, { transform: `scale(${0.5 + 0.5 * e})`, opacity: e });
  },
  // the new scene grows out of a circle
  circle(k, a, b) {
    css(b, { clipPath: `circle(${easeIO(k) * 120}% at 50% 62%)` });
  },
  // the new scene wipes up from the bottom
  wipe(k, a, b) {
    css(b, { clipPath: `inset(${(1 - easeIO(k)) * 100}% 0 0 0)` });
  },
  // 3D card flip
  flip(k, a, b) {
    const e = easeIO(k);
    if (e < 0.5) {
      css(a, { transform: `perspective(2400px) rotateY(${e * 180}deg)`, visibility: 'visible' });
      css(b, { visibility: 'hidden' });
    } else {
      css(a, { visibility: 'hidden' });
      css(b, { transform: `perspective(2400px) rotateY(${(e - 1) * 180}deg)`, visibility: 'visible' });
    }
  },
  // the new scene opens from the middle like doors
  doors(k, a, b) {
    const s = (1 - easeIO(k)) * 50;
    css(b, { clipPath: `inset(0 ${s}% 0 ${s}%)` });
  },
  // diagonal cut from left to right
  diagonal(k, a, b) {
    const x = easeIO(k) * 200;
    css(b, { clipPath: `polygon(0 0, ${x}% 0, ${x - 100}% 100%, 0 100%)` });
  },
  // soft blur dissolve
  blur(k, a, b) {
    const e = easeIO(k);
    css(a, { filter: `blur(${e * 30}px)`, opacity: 1 - e });
    css(b, { filter: `blur(${(1 - e) * 30}px)`, opacity: e });
  },
  // the old scene spins away, the new one spins in
  spin(k, a, b) {
    const e = easeIO(k);
    css(a, { transform: `rotate(${-25 * e}deg) scale(${1 - 0.7 * e})`, opacity: 1 - e });
    css(b, { transform: `rotate(${25 * (1 - e)}deg) scale(${0.3 + 0.7 * e})`, opacity: e });
  },
  // vertical blinds
  blinds(k, a, b) {
    const n = 6, w = easeIO(k) * 100 / n;
    let pts = '0% 100%';
    for (let i = 0; i < n; i++) {
      const x = i * 100 / n;
      pts += `, ${x}% 100%, ${x}% 0%, ${x + w}% 0%, ${x + w}% 100%`;
    }
    pts += ', 100% 100%';
    css(b, { clipPath: `polygon(${pts})` });
  },
};

function resetLayer(el) {
  css(el, { transform: 'none', opacity: 1, clipPath: 'none', filter: 'none', visibility: 'visible' });
}

function transition(t, at, a, b) {
  const k = prog(t, at, at + DUR);
  if (t < at) { css(b, { visibility: 'hidden' }); return; }
  if (k >= 1) { css(a, { visibility: 'hidden' }); resetLayer(b); return; }
  resetLayer(a); resetLayer(b);
  TRANSITIONS[window.TRANSITION](k, a, b);
}

function base(t) {
  const L1 = $('#L1'), L2 = $('#L2'), END = $('.end');
  resetLayer(L1); resetLayer(L2); resetLayer(END);
  transition(t, SWITCH, L1, L2);
  if (t >= SWITCH) transition(t, END_AT, L2, END); else css(END, { visibility: 'hidden' });

  appear('#L1 .hook', t, 0.1, 40, 0.6);
  appear('#L2 .hook', t, SWITCH + 0.5, 40, 0.5);
  appear('#L1 .tag', t, 1.2, 30);
  appear('#L2 .tag', t, SWITCH + 0.8, 30);
  // the first device rises in, both float gently
  const k = prog(t, 0.3, 1.2);
  css('#L1 .device', { transform: `translateY(${(1 - back(k)) * 900 + Math.sin(t * 1.5) * 6}px)` });
  css('#L2 .device', { transform: `translateY(${Math.sin(t * 1.5) * 6}px)` });
  $$('.end .in').forEach((el, i) => appear(el, t, END_AT + 0.5 + i * 0.14, 50, 0.45));
}

window.render = function (t) {
  base(t);
  if (window.scene) window.scene(t);
};
