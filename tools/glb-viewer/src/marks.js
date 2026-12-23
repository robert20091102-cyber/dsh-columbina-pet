// 量測、註記、爆炸圖：畫在模型上層的東西。
import * as THREE from 'three';
import { $, h, len, toast } from './ui.js';
const HOT = 0xff5a36, v = new THREE.Vector3();
export class Marks {
  constructor(app) { this.app = app; this.V = app.V; this.rules = []; this.pins = []; this.g = new THREE.Group(); this.V.over.add(this.g); this.k = 0; this.dot = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), new THREE.MeshBasicMaterial({ color: HOT, depthTest: false, toneMapped: false })); this.dot.visible = false; this.V.over.add(this.dot); }
  /** 點到面上時，靠近頂點就吸附過去。 */
  snap(hit) {
    if (!hit) return null; if (!this.app.S.snap || !hit.face) return hit.point.clone(); const o = hit.object, V = this.V, s = V.project(hit.point); let best = hit.point, d = 14;
    for (const i of [hit.face.a, hit.face.b, hit.face.c]) { o.getVertexPosition(i, v).applyMatrix4(o.matrixWorld); const q = V.project(v.clone()), l = Math.hypot(q.x - s.x, q.y - s.y); if (l < d) { d = l; best = o.getVertexPosition(i, new THREE.Vector3()).applyMatrix4(o.matrixWorld); } } return best.clone();
  }
  hover(e) { this.at = e; if (this.wait) return; this.wait = requestAnimationFrame(() => { this.wait = 0; if (this.app.tool === 'rule') this.track(this.at); }); }
  track(e) { const p = this.snap(this.V.hit(this.V.ndc(e))); this.dot.visible = !!p; if (p) this.dot.position.copy(p); this.live = p; this.V.look(); }
  click(hit) {
    if (!hit) return; const p = this.snap(hit); if (this.app.tool === 'pin') { const o = hit.object; this.pins.push({ o, local: o.worldToLocal(hit.point.clone()), node: this.nameOf(o), mat: this.V.shade.original(o).name || '', text: '' }); this.app.tab2('tool'); this.draw(); this.save(); setTimeout(() => $('pin-' + (this.pins.length - 1))?.focus(), 60); return; }
    if (!this.a) this.a = p; else { this.rules.push({ a: this.a, b: p }); this.a = null; this.app.refresh('tool'); } this.draw();
  }
  nameOf(o) { while (o && !o.name) o = o.parent; return o?.name || '未命名'; }
  cancel() { const had = !!this.a; this.a = null; this.live = null; this.dot.visible = false; this.draw(); return had; }
  draw() {
    this.g.traverse((o) => { o.geometry?.dispose(); }); this.g.clear(); this.lm ??= new THREE.LineBasicMaterial({ color: HOT, depthTest: false, toneMapped: false }); const L = $('labels'); L.replaceChildren(); this.items = []; const lab = (p, text, cls, on) => { const e = h(on ? 'button' : 'div', { class: 'lab ' + cls, onclick: on }, text); L.append(e); this.items.push({ e, p, cls }); };
    for (const r of this.rules) { this.g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([r.a, r.b]), this.lm)); for (const p of [r.a, r.b]) { const d = new THREE.Mesh(this.dot.geometry.clone(), this.dot.material); d.position.copy(p); this.g.add(d); } lab(() => r.a.clone().lerp(r.b, 0.5), len(r.a.distanceTo(r.b)), ''); }
    if (this.a) { const d = new THREE.Mesh(this.dot.geometry.clone(), this.dot.material); d.position.copy(this.a); this.g.add(d); this.rub = new THREE.Line(new THREE.BufferGeometry().setFromPoints([this.a, this.a]), this.lm); this.rub.frustumCulled = false; this.g.add(this.rub); lab(() => this.live || this.a, '', 'live'); } else this.rub = null;
    this.pins.forEach((p, i) => lab(() => p.o.localToWorld(p.local.clone()), String(i + 1), 'pinl', () => this.look(p))); this.V.touch(2);
  }
  look(p) { const w = p.o.localToWorld(p.local.clone()), d = this.V.cam.position.clone().sub(w); this.V.go({ pos: w.clone().add(d.setLength(Math.min(d.length(), this.V.size * 0.45))), target: w }); this.app.tab2('tool'); }
  place() {
    const V = this.V, k = (p) => (V.cam.isOrthographicCamera ? V.orthoH / V.cam.zoom : V.cam.position.distanceTo(p) * Math.tan(V.S.fov * Math.PI / 360) * 2) / V.h * 4; for (const o of [this.dot, ...this.g.children]) if (o.isMesh) o.scale.setScalar(k(o.position));
    if (this.rub && this.live) { this.rub.geometry.setFromPoints([this.a, this.live]); } for (const it of this.items || []) { const w = it.p(), s = V.project(w); if (it.cls === 'live') it.e.textContent = this.live ? len(this.a.distanceTo(this.live)) : '再點一個位置'; it.e.style.display = s.on ? '' : 'none'; it.e.style.transform = it.cls === 'pinl' ? `translate(${s.x}px,${s.y - 26}px)` : `translate(${s.x + 8}px,${s.y - 28}px)`; }
  }
  /** 截圖時把標籤畫上去。 */
  paint = (g, w, hh) => { const k = Math.max(1, hh / 900), f = Math.round(15 * k); g.font = `700 ${f}px "Noto Sans TC",sans-serif`; g.textBaseline = 'middle'; g.textAlign = 'center'; for (const it of this.items || []) { const s = this.V.project(it.p()), t = it.e.textContent; if (!s.on || !t) continue; const tw = g.measureText(t).width + f; g.fillStyle = it.cls === 'pinl' ? '#d43a17' : '#1c1b19'; g.beginPath(); g.roundRect(s.x - tw / 2, s.y - f * 2.2, tw, f * 1.7, f * 0.35); g.fill(); g.fillStyle = '#fff'; g.fillText(t, s.x, s.y - f * 1.32); } };
  key() { const m = this.app.models[0]; return m ? `glb-viewer.pins:${m.name}:${m.size}` : null; }
  save() { const k = this.key(); if (!k) return; const m = this.app.models[0]; try { localStorage.setItem(k, JSON.stringify(this.pins.filter((p) => this.app.modelOf(p.o) === m).map((p) => ({ node: p.o.name, local: p.local.toArray(), text: p.text })))); } catch { /* 沒有儲存空間 */ } }
  load() { const k = this.key(); if (k === this.loaded) return; this.loaded = k; if (!k) return; try { for (const p of JSON.parse(localStorage.getItem(k) || '[]')) { const o = this.app.models[0].root.getObjectByName(p.node); if (o?.isMesh) this.pins.push({ o, local: new THREE.Vector3(...p.local), node: this.nameOf(o), mat: this.V.shade.original(o).name || '', text: p.text }); } } catch { /* 壞掉的紀錄就略過 */ } this.draw(); }
  clear(m) { if (m) this.pins = this.pins.filter((p) => { let o = p.o; while (o && o !== m.root) o = o.parent; return !o; }); this.rules = []; this.a = null; this.k = 0; this.base = null; this.loaded = null; this.draw(); }
  report() { return `# ${this.app.models[0]?.name || '模型'} 修改註記\n\n` + this.pins.map((p, i) => { const w = p.o.localToWorld(p.local.clone()); return `${i + 1}. ${p.text || '（未填）'}\n   - 節點：${p.node}${p.mat ? `，材質：${p.mat}` : ''}\n   - 位置（公尺，Y 朝上）：x ${w.x.toFixed(3)}，y ${w.y.toFixed(3)}，z ${w.z.toFixed(3)}`; }).join('\n'); }
  /** 爆炸圖：零件從中心往外推。k 為 0 時完全回到原位。 */
  explode(k) {
    const V = this.V; if (!k && !this.k) return; if (!this.base) { const c = V.box.getCenter(new THREE.Vector3()); this.base = V.meshes().filter((m) => { if (m.isSkinnedMesh) return false; for (let p = m.parent; p; p = p.parent) if (p.isMesh) return false; return true; }).map((o) => { const w = V.boxOf(o, new THREE.Box3()).getCenter(new THREE.Vector3()), d = w.sub(c), inv = new THREE.Matrix3().setFromMatrix4(o.parent.matrixWorld).invert(); return { o, p: o.position.clone(), d: d.applyMatrix3(inv) }; }); if (this.base.length < 2) { this.base = null; toast('這個模型只有一個零件，沒有東西可以分開'); return; } }
    this.k = k; V.unbatch(); for (const b of this.base) b.o.position.copy(b.p).addScaledVector(b.d, k * 1.6); if (!k) this.base = null; this.app.selBox(); V.touch(2);
  }
}
