// 動作：播放、時間軸、交叉淡化、借用別的檔案的動作、表情。
import * as THREE from 'three';
import { $, h, icon, select, toast } from './ui.js';
const LOOPS = { repeat: [THREE.LoopRepeat, Infinity], once: [THREE.LoopOnce, 1], pingpong: [THREE.LoopPingPong, Infinity] };
export class Anim {
  constructor(app) { this.app = app; this.V = app.V; this.m = null; this.V.before.add((dt) => this.tick(dt)); }
  add(m) { m.mixer = new THREE.AnimationMixer(m.root); m.mixer.addEventListener('finished', () => { if (this.m === m) { this.playing = false; this.draw(); } }); if (m.clips.length) { this.m = m; this.play(m.clips.find((c) => /idle|stand|待機/i.test(c.name)) || m.clips[0]); } }
  drop(m) { m.mixer.stopAllAction(); m.mixer.uncacheRoot(m.root); if (this.m === m) { this.m = null; this.act = null; this.playing = false; } }
  refresh() { if (!this.m || !this.m.clips.length) { this.m = this.app.models.find((x) => x.clips.length) || null; if (this.m && !this.act) this.play(this.m.clips[0]); } this.draw(); this.app.refresh('anim'); }
  /** 有多少比例的動作軌道找得到對應的節點。 */
  match(m, clips) { const names = new Set(); m.root.traverse((o) => names.add(o.name)); let n = 0, ok = 0; for (const c of clips) for (const t of c.tracks) { n++; if (names.has(THREE.PropertyBinding.parseTrackName(t.name).nodeName)) ok++; } return n ? ok / n : 0; }
  adopt(m, clips) {
    const names = new Set(); m.root.traverse((o) => names.add(o.name)); const rot = this.app.S.rotOnly; let lost = 0; const got = clips.map((c) => { const d = c.clone(); d.tracks = d.tracks.filter((t) => { const p = THREE.PropertyBinding.parseTrackName(t.name), ok = names.has(p.nodeName); if (!ok) lost++; return ok && (!rot || p.propertyName === 'quaternion'); }); return d; }).filter((c) => c.tracks.length);
    if (!got.length) return toast('骨架名稱對不起來，沒有動作可以套用', 'bad'); m.clips.push(...got); this.V.unbatch(); this.m = m; m.mixer.stopAllAction(); this.act = null; this.play(got[0]); this.app.hist.push('加入動作', () => {}, () => { m.clips = m.clips.filter((c) => !got.includes(c)); this.rest(); this.refresh(); }); this.refresh(); toast(`已加入 ${got.length} 段動作` + (lost ? `，略過 ${lost} 條對不上的軌道` : ''));
  }
  get clip() { return this.act?.getClip() || null; }
  play(c, paused) {
    const m = this.m, S = this.app.S, prev = this.act, a = m.mixer.clipAction(c); a.reset(); a.setLoop(...LOOPS[S.loop]); a.clampWhenFinished = true; a.setEffectiveWeight(1); a.play();
    if (prev && prev !== a) { if (this.playing && S.fade > 0) { prev.enabled = true; prev.fadeOut(S.fade); a.fadeIn(S.fade); } else prev.stop(); } this.act = a; this.playing = !paused; m.mixer.update(0); this.V.posed(2); this.draw(); this.app.refresh('anim');
  }
  toggle() { if (!this.m) return; if (!this.act) return this.play(this.m.clips[0]); this.playing = !this.playing; if (this.playing && this.act.paused) { this.act.paused = false; if (this.act.time >= this.clip.duration) this.act.reset(); } this.act.enabled = true; this.draw(); this.V.touch(2); }
  seek(t) { if (!this.act) return; const a = this.act; this.playing = false; this.m.mixer.stopAllAction(); a.reset().play(); a.setEffectiveWeight(1); a.time = Math.max(0, Math.min(this.clip.duration, t)); this.m.mixer.update(0); this.V.posed(2); this.app.selBox(); this.draw(); }
  step(n) { if (this.act) this.seek(Math.round(this.act.time * this.app.S.fps + n) / this.app.S.fps); }
  rest() { this.playing = false; this.m?.mixer.stopAllAction(); this.act = null; this.draw(); this.V.posed(3); this.app.refresh('anim'); }
  setting(ks) { if (this.act && ks.includes('loop')) { this.act.setLoop(...LOOPS[this.app.S.loop]); this.act.paused = false; } if (ks.some((k) => ['speed', 'loop', 'fps'].includes(k))) this.draw(); }
  tick(dt) { if (!this.playing || !this.m) return false; this.m.mixer.update(dt * this.app.S.speed); this.sync(); return true; }
  sync() { if (!this.bar || !this.act) return; const t = this.act.time, f = this.app.S.fps; this.bar.value = t; this.out.textContent = `${t.toFixed(2)} / ${this.clip.duration.toFixed(2)} 秒，第 ${Math.round(t * f)} 格`; }
  draw() {
    const T = $('timeline'), S = this.app.S, on = !!(this.m && this.m.clips.length); T.hidden = !on; $('stage').classList.toggle('tl', on); if (!on) return; const clips = this.m.clips, cur = this.act ? clips.indexOf(this.clip) : -1;
    const sig = [this.m.id, clips.length, cur, this.playing, S.speed].join(); if (sig === this.sig && this.bar?.isConnected) return this.sync(); this.sig = sig;
    this.bar = h('input', { type: 'range', id: 'tl-bar', class: 'tr', min: 0, max: this.clip?.duration || 1, step: 0.001, value: this.act?.time || 0, 'aria-label': '時間軸', style: 'width:100%;accent-color:var(--hot);margin:0', oninput: () => this.seek(+this.bar.value) }); this.out = h('output', null, '原始姿勢');
    const had = document.activeElement?.id; T.replaceChildren(h('button', { class: 'ic main', id: 'tl-play', 'aria-label': this.playing ? '暫停' : '播放', title: '播放或暫停 空白鍵', onclick: () => this.toggle() }, icon(this.playing ? 'stop' : 'play')), select('', clips.map((c, i) => [i, c.name || `動作 ${i + 1}`]), { value: cur, id: 'tl-clip', on: (i) => this.play(clips[i], !this.playing) }), this.bar, this.out, (() => { const s = select('', [[0.1, '0.1×'], [0.25, '0.25×'], [0.5, '0.5×'], [1, '1×'], [1.5, '1.5×'], [2, '2×']], { value: S.speed, id: 'tl-speed', on: (v) => this.app.st.set('speed', +v) }); s.className = 'sp'; s.setAttribute('aria-label', '播放速度'); return s; })()); $('tl-clip').setAttribute('aria-label', '動作'); if (had?.startsWith('tl-')) $(had)?.focus(); this.sync();
  }
  /** 同一個模型裡同名的表情合成一條，因為臉、眉毛、睫毛常常分成好幾個網格。 */
  morphs() { const out = []; for (const m of this.app.models) { const by = new Map(); m.root.traverse((o) => { if (o.isMesh && o.morphTargetDictionary) for (const [n, i] of Object.entries(o.morphTargetDictionary)) { if (!by.has(n)) { by.set(n, { n, at: [] }); out.push(by.get(n)); } by.get(n).at.push([o, i]); } }); } return out; }
}
