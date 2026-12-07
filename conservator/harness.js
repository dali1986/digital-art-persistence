// conservator replay harness v0.1
// Injected before any page script. Makes a browser artwork repeatable by
//   1. seeding Math.random and crypto.getRandomValues,
//   2. replacing the clock (Date, performance.now) with a virtual one,
//   3. replacing timers and requestAnimationFrame with queues that only
//      advance when window.__conservatorStep(frames) is called.
// Not virtualised: Web Workers, AudioContext time, CSS animations, <video>.
(() => {
  if (window.__conservatorStep) return;
  const cfg = Object.assign({ seed: 1, epoch: 1767225600000, fps: 60 }, window.__CONSERVATOR__ || {});
  const dt = 1000 / cfg.fps;

  // --- seeded randomness (mulberry32) ---
  let s = cfg.seed >>> 0;
  const rnd = () => {
    s = (s + 0x6D2B79F5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  Math.random = rnd;
  if (window.crypto && crypto.getRandomValues) {
    crypto.getRandomValues = (arr) => {
      const bytes = new Uint8Array(arr.buffer, arr.byteOffset, arr.byteLength);
      for (let i = 0; i < bytes.length; i++) bytes[i] = (rnd() * 256) | 0;
      return arr;
    };
  }

  // --- virtual clock ---
  let now = 0;
  const RealDate = Date;
  window.Date = new Proxy(RealDate, {
    construct(T, a) { return a.length ? new T(...a) : new T(cfg.epoch + now); },
    apply() { return new RealDate(cfg.epoch + now).toString(); },
    get(T, k) { return k === 'now' ? () => cfg.epoch + now : Reflect.get(T, k); },
  });
  try { performance.now = () => now; } catch (e) {}

  // --- virtual timers and animation frames ---
  let nextId = 1;
  const timers = new Map();
  let rafs = new Map();
  window.setTimeout = (fn, ms = 0, ...args) => { const id = nextId++; timers.set(id, { at: now + Math.max(0, +ms || 0), fn, args, every: 0 }); return id; };
  window.setInterval = (fn, ms = 0, ...args) => { const id = nextId++; const every = Math.max(1, +ms || 0); timers.set(id, { at: now + every, fn, args, every }); return id; };
  window.clearTimeout = window.clearInterval = (id) => { timers.delete(id); };
  window.requestAnimationFrame = (fn) => { const id = nextId++; rafs.set(id, fn); return id; };
  window.cancelAnimationFrame = (id) => { rafs.delete(id); };

  const call = (fn, args) => { try { if (typeof fn === 'function') fn(...args); } catch (e) { console.error(e); } };

  window.__conservatorStep = (frames) => {
    for (let f = 0; f < frames; f++) {
      now += dt;
      for (let guard = 0; guard < 1000; guard++) {
        let pick = null, pickId = 0;
        for (const [id, t] of timers) if (t.at <= now && (!pick || t.at < pick.at)) { pick = t; pickId = id; }
        if (!pick) break;
        if (pick.every) pick.at += pick.every; else timers.delete(pickId);
        call(pick.fn, pick.args);
      }
      const due = [...rafs.values()];
      rafs = new Map();
      for (const cb of due) call(cb, [now]);
    }
    return now;
  };
})();
