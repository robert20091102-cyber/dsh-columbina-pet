// 落地漣漪：她只有真正踩到地面時（走路每一步的腳尖點地、起跳、落地）地上才會出現的發光圓環。
// 圓環放在場景（不是模型）裡，所以桌寵移動時會留在原地、慢慢擴散淡出。
import * as THREE from 'three';

function ringTexture() {
  const s = 128;
  const c = document.createElement('canvas');
  c.width = c.height = s;
  const g = c.getContext('2d');
  const grad = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  grad.addColorStop(0, 'rgba(255,255,255,0)');
  grad.addColorStop(0.66, 'rgba(220,210,255,0)');
  grad.addColorStop(0.78, 'rgba(225,215,255,0.85)');
  grad.addColorStop(0.84, 'rgba(255,255,255,1)');
  grad.addColorStop(0.9, 'rgba(170,145,255,0.9)');
  grad.addColorStop(1, 'rgba(140,110,255,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, s, s);
  // 幾個小光點
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * Math.PI * 2 + Math.random() * 0.4;
    const r = s * (0.36 + Math.random() * 0.1);
    g.fillStyle = 'rgba(255,255,255,0.9)';
    g.beginPath();
    g.arc(s / 2 + Math.cos(a) * r, s / 2 + Math.sin(a) * r, 1.4, 0, Math.PI * 2);
    g.fill();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export class Ripples {
  constructor(scene) {
    this.scene = scene;
    this.list = [];
    this.tex = null;
    this.geo = null;
    this.enabled = true;
  }

  /** pos：地面上的世界座標；size：最大半徑（世界單位） */
  spawn(pos, size, strength = 1) {
    if (!this.enabled) return;
    if (!this.tex) {
      this.tex = ringTexture();
      this.geo = new THREE.PlaneGeometry(2, 2);
      this.geo.rotateX(-Math.PI / 2);
    }
    if (this.list.length > 6) this.remove(this.list[0]);
    for (const delay of [0, 0.12]) {
      const mat = new THREE.MeshBasicMaterial({
        map: this.tex, transparent: true, depthWrite: false, opacity: 0, // 一般混合：在透明的桌寵視窗上也看得到
      });
      const m = new THREE.Mesh(this.geo, mat);
      m.position.copy(pos);
      m.renderOrder = 10;
      m.scale.setScalar(0.001);
      this.scene.add(m);
      this.list.push({ m, t: -delay, dur: 0.75, size: size * (delay ? 0.7 : 1), k: strength * (delay ? 0.6 : 1) });
    }
  }

  /** 整批平移（世界座標）：桌寵視窗移動時讓漣漪留在螢幕上原本的位置 */
  shift(dx, dy) {
    for (const r of this.list) { r.m.position.x += dx; r.m.position.y += dy; }
  }

  remove(r) {
    this.scene.remove(r.m);
    r.m.material.dispose();
    this.list.splice(this.list.indexOf(r), 1);
  }

  update(dt) {
    for (const r of [...this.list]) {
      r.t += dt;
      if (r.t < 0) continue;
      const p = r.t / r.dur;
      if (p >= 1) { this.remove(r); continue; }
      const e = 1 - (1 - p) * (1 - p) * (1 - p); // ease-out
      r.m.scale.setScalar(r.size * (0.25 + 0.75 * e));
      r.m.material.opacity = r.k * (p < 0.12 ? p / 0.12 : 1 - (p - 0.12) / 0.88);
    }
  }

  /** 桌寵視窗移動時（相機與模型一起平移）不需要處理：圓環留在場景原地，正好像留在地上 */
  clear() { for (const r of [...this.list]) this.remove(r); }
}
