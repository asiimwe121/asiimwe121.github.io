// Shared timing for the advert videos.
// mockups/render_videos.py calls render(t) for every frame (t in seconds) and films the page.
// Each video defines scene(t) for what happens on its phone screen.

const LENGTH = 14;          // seconds per video
const END_AT = LENGTH - 3.4; // when the end card with name and contacts slides in

function clamp(x, a = 0, b = 1) { return Math.min(b, Math.max(a, x)); }
// 0 before a, 1 after b, a smooth line in between
function prog(t, a, b) { return clamp((t - a) / (b - a)); }
function ease(x) { return 1 - Math.pow(1 - x, 3); }
function back(x) { const c1 = 1.5, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); }
function $(sel) { return document.querySelector(sel); }
function $$(sel) { return document.querySelectorAll(sel); }
function css(el, styles) { if (typeof el === 'string') el = $(el); if (el) Object.assign(el.style, styles); }
function money(n) { return Math.round(n).toLocaleString('en-US'); }
// A number counting from `from` to `to` between times a and b
function count(t, a, b, from, to) { return from + (to - from) * ease(prog(t, a, b)); }

// Fade and slide in at time a
function appear(el, t, a, dy = 40, dur = 0.4) {
  const k = ease(prog(t, a, a + dur));
  css(el, { opacity: k, transform: `translateY(${(1 - k) * dy}px)` });
}

// Pop (scale up with a little bounce) at time a
function pop(el, t, a, dur = 0.45) {
  const k = prog(t, a, a + dur);
  css(el, { opacity: k > 0 ? 1 : 0, transform: `scale(${k > 0 ? back(k) : 0})` });
}

// Notification dropping from the top between a and b
function notif(el, t, a, b) {
  const k = ease(prog(t, a, a + 0.45)) * (1 - ease(prog(t, b, b + 0.45)));
  css(el, { transform: `translateY(${-200 + k * 300}px)` });
}

// Finger taps: list of [time, x, y] in screen pixels, or [time, '#element'] to tap the middle of an element
function taps(t, list) {
  const el = $('.tap');
  let hit = null;
  for (const k of list) if (t >= k[0] - 0.3 && t <= k[0] + 0.35) hit = k;
  if (!hit) { css(el, { opacity: 0 }); return; }
  if (typeof hit[1] === 'string') {
    const box = $(hit[1]).getBoundingClientRect();
    const screen = $('.screen').getBoundingClientRect();
    hit = [hit[0], box.left + box.width / 2 - screen.left, box.top + box.height / 2 - screen.top];
  }
  const d = t - hit[0];
  const scale = d < 0 ? 1.4 - 0.4 * prog(d, -0.3, 0) : 0.85 + 0.6 * prog(d, 0, 0.35);
  const op = d < 0 ? prog(d, -0.3, -0.15) : 1 - prog(d, 0.1, 0.35);
  css(el, { left: hit[1] + 'px', top: hit[2] + 'px', opacity: op, transform: `scale(${scale})` });
}

// Parts every video shares: top line, phone sliding in, label, end card
function base(t) {
  appear('.hook', t, 0.1, 40, 0.6);
  const k = prog(t, 0.3, 1.2);
  const float = Math.sin(t * 1.5) * 6;
  css('.phone', { transform: `translateY(${(1 - back(k)) * 900 + float}px)` });
  appear('.tag', t, 1.4, 30);
  const e = ease(prog(t, END_AT, END_AT + 0.6));
  css('.end', { transform: `translateY(${(1 - e) * 100}%)` });
  $$('.end .in').forEach((el, i) => appear(el, t, END_AT + 0.45 + i * 0.14, 50, 0.45));
}

window.render = function (t) {
  base(t);
  if (window.scene) window.scene(t);
};
