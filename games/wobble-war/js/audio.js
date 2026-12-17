// 歪歪大戰場 — 合成音效（全部用 WebAudio 即時產生，不需要音檔）
'use strict';

const SFX = (() => {
  let ctx = null, master = null, noiseBuf = null, enabled = true, vol = 0.6;
  const last = {}; // 每種音效的節流
  function init() {
    if (ctx) { if (ctx.state === 'suspended') ctx.resume(); return; }
    try {
      ctx = new (window.AudioContext || window.webkitAudioContext)();
      master = ctx.createGain(); master.gain.value = vol;
      const comp = ctx.createDynamicsCompressor();
      master.connect(comp); comp.connect(ctx.destination);
      noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
      const d = noiseBuf.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    } catch (e) { ctx = null; }
  }
  function ok(name, gap, maxPer) {
    if (!ctx || !enabled) return false;
    const now = ctx.currentTime, l = last[name] || (last[name] = { t: 0, n: 0 });
    if (now - l.t > gap) { l.t = now; l.n = 0; }
    if (l.n >= (maxPer || 1)) return false;
    l.n++; return true;
  }
  function env(g, t, a, peak, d) {
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(peak, t + a);
    g.gain.exponentialRampToValueAtTime(0.0001, t + a + d);
  }
  function noise(dur, type, freq, q, peak, at) {
    const t = ctx.currentTime + (at || 0);
    const s = ctx.createBufferSource(); s.buffer = noiseBuf;
    s.playbackRate.value = 0.7 + Math.random() * 0.6;
    const f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q || 1;
    const g = ctx.createGain(); env(g, t, 0.005, peak, dur);
    s.connect(f); f.connect(g); g.connect(master); s.start(t); s.stop(t + dur + 0.05);
    return f;
  }
  function tone(type, f0, f1, dur, peak, at) {
    const t = ctx.currentTime + (at || 0);
    const o = ctx.createOscillator(); o.type = type;
    o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur);
    const g = ctx.createGain(); env(g, t, 0.01, peak, dur);
    o.connect(g); g.connect(master); o.start(t); o.stop(t + dur + 0.05);
    return o;
  }
  const api = {
    init,
    set enabled(v) { enabled = v; },
    get enabled() { return enabled; },
    setVolume(v) { vol = v; if (master) master.gain.value = v; },
    swing() { if (ok('swing', 0.05, 2)) noise(0.12, 'bandpass', 900 + Math.random() * 600, 2, 0.12); },
    hit(heavy) { if (!ok('hit', 0.04, 3)) return; noise(heavy ? 0.25 : 0.1, 'lowpass', heavy ? 500 : 1400, 1, heavy ? 0.5 : 0.3); tone('sine', heavy ? 120 : 220, 60, 0.12, heavy ? 0.4 : 0.2); },
    clank() { if (!ok('clank', 0.05, 2)) return; tone('square', 1800 + Math.random() * 600, 1200, 0.08, 0.06); noise(0.06, 'highpass', 3000, 1, 0.12); },
    bow() { if (!ok('bow', 0.05, 2)) return; tone('triangle', 520, 180, 0.12, 0.12); },
    throw() { if (ok('throw', 0.06, 2)) noise(0.15, 'bandpass', 600, 3, 0.15); },
    gun() { if (!ok('gun', 0.04, 2)) return; noise(0.18, 'lowpass', 2500, 1, 0.5); tone('square', 180, 50, 0.1, 0.15); },
    boom(big) { if (!ok('boom', 0.06, 2)) return; noise(big ? 1.1 : 0.6, 'lowpass', big ? 300 : 600, 1, big ? 0.9 : 0.6); tone('sine', big ? 90 : 140, 30, big ? 0.8 : 0.4, 0.6); },
    zap() { if (!ok('zap', 0.05, 2)) return; const o = tone('sawtooth', 1400, 200, 0.18, 0.1); noise(0.15, 'highpass', 4000, 1, 0.15); },
    magic() { if (!ok('magic', 0.08, 2)) return; tone('sine', 600, 1500, 0.25, 0.1); tone('sine', 900, 2200, 0.2, 0.06, 0.04); },
    heal() { if (!ok('heal', 0.2, 1)) return; tone('sine', 700, 1100, 0.3, 0.06); tone('sine', 1050, 1500, 0.3, 0.04, 0.08); },
    squeak() { if (!ok('squeak', 0.08, 2)) return; tone('square', 1200, 1700, 0.08, 0.06); tone('square', 1500, 900, 0.1, 0.06, 0.08); },
    death() {
      // 好笑的「唉喲」：帶顫音的下降方波
      if (!ok('death', 0.07, 2)) return;
      const t = ctx.currentTime, base = 250 + Math.random() * 250;
      const o = ctx.createOscillator(); o.type = 'square';
      o.frequency.setValueAtTime(base * 1.3, t); o.frequency.exponentialRampToValueAtTime(base * 0.55, t + 0.35);
      const lfo = ctx.createOscillator(); lfo.frequency.value = 22; const lg = ctx.createGain(); lg.gain.value = base * 0.08;
      lfo.connect(lg); lg.connect(o.frequency);
      const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 1400;
      const g = ctx.createGain(); env(g, t, 0.02, 0.05, 0.35);
      o.connect(f); f.connect(g); g.connect(master); o.start(t); lfo.start(t); o.stop(t + 0.42); lfo.stop(t + 0.42);
    },
    roar() { if (!ok('roar', 0.5, 1)) return; noise(0.8, 'lowpass', 400, 4, 0.4); tone('sawtooth', 90, 60, 0.8, 0.12); },
    place() { if (ok('place', 0.03, 1)) { tone('sine', 520, 780, 0.08, 0.12); } },
    remove() { if (ok('remove', 0.03, 1)) { tone('sine', 500, 260, 0.1, 0.12); } },
    click() { if (ok('click', 0.03, 1)) tone('triangle', 900, 700, 0.05, 0.1); },
    deny() { if (ok('deny', 0.1, 1)) { tone('square', 180, 150, 0.15, 0.08); } },
    thunder() { if (!ok('thunder', 0.5, 1)) return; noise(1.6, 'lowpass', 220, 1, 0.9); noise(0.2, 'highpass', 2000, 1, 0.3); },
    horn() {
      if (!ctx || !enabled) return;
      [0, 0.25, 0.5].forEach((d, i) => tone('sawtooth', [196, 262, 330][i], [196, 262, 330][i] * 0.99, i === 2 ? 0.8 : 0.22, 0.08, d));
    },
    win() {
      if (!ctx || !enabled) return;
      [523, 659, 784, 1046].forEach((f, i) => tone('triangle', f, f, i === 3 ? 0.7 : 0.18, 0.14, i * 0.14));
    },
    lose() {
      if (!ctx || !enabled) return;
      [392, 370, 349, 262].forEach((f, i) => tone('triangle', f, f * 0.98, i === 3 ? 0.9 : 0.3, 0.12, i * 0.3));
    },
    star(i) { if (ctx && enabled) tone('sine', 880 * Math.pow(1.26, i), 880 * Math.pow(1.26, i) * 1.5, 0.3, 0.12); },
    drum() { if (ok('drum', 0.4, 1)) { tone('sine', 140, 60, 0.15, 0.15); } },
  };
  return api;
})();
