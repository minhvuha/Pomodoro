const $ = id => document.getElementById(id);
const C = 2 * Math.PI * 124;           // ring circumference
const bar = $("bar");
bar.style.strokeDasharray = C;

let mode = "idle", running = false, total = 0, remaining = 0, endAt = 0;
let studySecs = 0, sessions = 0, timer = null, ctx = null, lock = null;

const fmt = s => {
  s = Math.max(0, Math.ceil(s - 0.001));
  return String(Math.floor(s / 60)).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0");
};
const minutes = () => {
  const v = parseFloat($("mins").value.replace(",", "."));
  return v > 0 && v <= 600 ? v : null;
};

function setRing(frac) { bar.style.strokeDashoffset = C * (1 - Math.max(0, Math.min(1, frac))); }

function renderIdle() {
  const m = minutes();
  const plan = $("plan");
  if (m === null) {
    plan.textContent = "Enter a number between 1 and 600.";
    if (mode === "idle") { $("time").textContent = "--:--"; setRing(1); }
    return;
  }
  plan.innerHTML = "Your break afterwards: <b>" + fmt(m * 60 / 5) + "</b> (study time / 5)";
  if (mode === "idle") {
    $("time").textContent = fmt(m * 60);
    setRing(1);
    document.title = "Study Timer";
  }
  document.querySelectorAll("#chips button").forEach(b => b.classList.toggle("on", +b.dataset.m === m));
}

function beep() {
  try {
    if (!ctx) return;
    [0, 0.28, 0.56].forEach(t => {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.frequency.value = 880; o.connect(g); g.connect(ctx.destination);
      g.gain.setValueAtTime(0.2, ctx.currentTime + t);
      g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + t + 0.22);
      o.start(ctx.currentTime + t); o.stop(ctx.currentTime + t + 0.25);
    });
    if (navigator.vibrate) navigator.vibrate([200, 100, 200]);
  } catch (e) {}
}

async function keepAwake() {
  try { if ("wakeLock" in navigator) lock = await navigator.wakeLock.request("screen"); } catch (e) {}
}
function release() { try { if (lock) lock.release(); } catch (e) {} lock = null; }

function lockInputs(on) {
  ["mins", "minus", "plus"].forEach(id => $(id).disabled = on);
  document.querySelectorAll("#chips button").forEach(b => b.disabled = on);
}

function begin(m, secs) {
  mode = m; total = secs; remaining = secs; endAt = Date.now() + secs * 1000; running = true;
  document.body.dataset.mode = m;
  $("state").textContent = m === "study" ? "Studying" : "Break time";
  $("go").textContent = "Pause";
  lockInputs(true);
  keepAwake();
  clearInterval(timer);
  timer = setInterval(tick, 250);
  tick();
}

function tick() {
  if (!running) return;
  remaining = (endAt - Date.now()) / 1000;
  if (remaining <= 0) { finish(); return; }
  $("time").textContent = fmt(remaining);
  document.title = fmt(remaining) + (mode === "study" ? " - Studying" : " - Break");
  setRing(remaining / total);
}

function finish() {
  beep();
  if (mode === "study") {
    sessions++;
    $("foot").textContent = "Sessions completed: " + sessions;
    begin("break", studySecs / 5);           // break = study time / 5
  } else {
    clearInterval(timer); running = false; mode = "idle"; release();
    document.body.dataset.mode = "idle";
    $("state").textContent = "Break over. Ready for another round?";
    $("go").textContent = "Start";
    lockInputs(false);
    renderIdle();
  }
}

function toggle() {
  if (mode === "idle") {
    const m = minutes();
    if (m === null) { renderIdle(); $("mins").focus(); return; }
    if (!ctx) { try { ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) {} }
    if (ctx && ctx.state === "suspended") ctx.resume();
    studySecs = m * 60;
    begin("study", studySecs);
  } else if (running) {
    running = false; remaining = (endAt - Date.now()) / 1000; clearInterval(timer); release();
    $("go").textContent = "Resume";
  } else {
    running = true; endAt = Date.now() + remaining * 1000;
    $("go").textContent = "Pause"; keepAwake();
    timer = setInterval(tick, 250); tick();
  }
}

function reset() {
  clearInterval(timer); running = false; mode = "idle"; release();
  document.body.dataset.mode = "idle";
  $("state").textContent = "Ready to study";
  $("go").textContent = "Start";
  lockInputs(false);
  renderIdle();
}

function nudge(d) {
  const m = minutes() || 25;
  $("mins").value = String(Math.max(1, Math.min(600, Math.round(m + d))));
  renderIdle();
}

$("go").addEventListener("click", toggle);
$("reset").addEventListener("click", reset);
$("minus").addEventListener("click", () => nudge(-5));
$("plus").addEventListener("click", () => nudge(5));
$("mins").addEventListener("input", renderIdle);
$("mins").addEventListener("keydown", e => { if (e.key === "Enter") toggle(); });
document.querySelectorAll("#chips button").forEach(b =>
  b.addEventListener("click", () => { $("mins").value = b.dataset.m; renderIdle(); }));
document.addEventListener("visibilitychange", () => {
  if (!document.hidden) { tick(); if (running) keepAwake(); }
});

renderIdle();
