// 歪歪大戰場 — 3D 場景：地形、裝飾、特效
'use strict';

const V3 = THREE.Vector3;
const _c = new THREE.Color();

// ── 幾何合併工具：把許多帶顏色的基本形狀合成一個網格，大幅減少繪製次數 ──
class GeoBuilder {
  constructor() { this.parts = []; }
  add(geo, color, x, y, z, rx, ry, rz, sx, sy, sz) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone();
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rx || 0, ry || 0, rz || 0));
    m.compose(new V3(x || 0, y || 0, z || 0), q, new V3(sx || 1, sy || 1, sz || 1));
    g.applyMatrix4(m);
    this.parts.push({ g, color: new THREE.Color(color) });
    return this;
  }
  box(w, h, d, c, x, y, z, rx, ry, rz) { return this.add(new THREE.BoxGeometry(w, h, d), c, x, y, z, rx, ry, rz); }
  cyl(rt, rb, h, c, x, y, z, rx, ry, rz, seg) { return this.add(new THREE.CylinderGeometry(rt, rb, h, seg || 8), c, x, y, z, rx, ry, rz); }
  sph(r, c, x, y, z, sx, sy, sz, seg) { return this.add(new THREE.SphereGeometry(r, seg || 10, Math.max(6, (seg || 10) - 3)), c, x, y, z, 0, 0, 0, sx, sy, sz); }
  cone(r, h, c, x, y, z, rx, ry, rz, seg) { return this.add(new THREE.ConeGeometry(r, h, seg || 8), c, x, y, z, rx, ry, rz); }
  tor(r, t, c, x, y, z, rx, ry, rz) { return this.add(new THREE.TorusGeometry(r, t, 6, 14), c, x, y, z, rx, ry, rz); }
  build() {
    let n = 0;
    for (const p of this.parts) n += p.g.attributes.position.count;
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 3);
    let o = 0;
    for (const p of this.parts) {
      const a = p.g.attributes.position.array, b = p.g.attributes.normal.array, cnt = p.g.attributes.position.count;
      pos.set(a, o * 3); nor.set(b, o * 3);
      for (let i = 0; i < cnt; i++) { col[(o + i) * 3] = p.color.r; col[(o + i) * 3 + 1] = p.color.g; col[(o + i) * 3 + 2] = p.color.b; }
      o += cnt;
      p.g.dispose();
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    g.computeBoundingSphere();
    return g;
  }
}

const W = {
  scene: null, camera: null, renderer: null, map: null, mapId: null,
  colliders: [], terrainGroup: null, sun: null, hemi: null,
  matV: null, matGhost: null, shadows: true,
  water: null, lavaPools: [], ice: null, wall: 0, wind: [0, 0],
};

function initWorld(canvas) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  r.shadowMap.enabled = true;
  r.shadowMap.type = THREE.PCFSoftShadowMap;
  W.renderer = r;
  W.scene = new THREE.Scene();
  W.camera = new THREE.PerspectiveCamera(55, 1, 0.3, 900);
  W.hemi = new THREE.HemisphereLight(0xffffff, 0x445533, 0.75);
  W.scene.add(W.hemi);
  const sun = new THREE.DirectionalLight(0xfff2dd, 0.9);
  sun.position.set(40, 80, -30);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  const sc = sun.shadow.camera; sc.left = -75; sc.right = 75; sc.top = 70; sc.bottom = -70; sc.near = 10; sc.far = 220;
  sun.shadow.bias = -0.0008;
  W.scene.add(sun); W.scene.add(sun.target);
  W.sun = sun;
  W.matV = new THREE.MeshLambertMaterial({ vertexColors: true });
  W.matGhost = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: 0.45, depthWrite: false });
  W.matGhostBad = new THREE.MeshLambertMaterial({ color: 0xff3030, transparent: true, opacity: 0.45, depthWrite: false });
  FX.init();
}

function setShadows(on) {
  W.shadows = on;
  W.renderer.shadowMap.enabled = on;
  W.sun.castShadow = on;
  W.scene.traverse(o => { if (o.material) o.material.needsUpdate = true; });
}

// 地形高度（解析函數，和網格一致）
function H(x, z) {
  const m = W.map;
  if (!m) return 0;
  if (m.hole && m.hole(x, z)) return -40;
  let h = m.h(x, z);
  for (const p of W.lavaPools) {
    const d = Math.hypot(x - p.x, z - p.z);
    if (d < p.r + 2) h -= 1.4 * (1 - smooth(p.r - 2, p.r + 2, d));
  }
  return h;
}
function groundNormal(x, z, out) {
  const e = 0.6;
  const hx = H(x + e, z) - H(x - e, z), hz = H(x, z + e) - H(x, z - e);
  return out.set(-hx, 2 * e, -hz).normalize();
}
function inLava(x, z) {
  for (const p of W.lavaPools) if ((x - p.x) ** 2 + (z - p.z) ** 2 < (p.r * 0.85) ** 2) return true;
  return false;
}
function inWater(x, z, y) { return W.water !== null && W.water !== undefined && H(x, z) < W.water - 0.15 && y < W.water + 0.2; }
function onIce(x, z) { const i = W.ice; return i && (x - i.x) ** 2 + (z - i.z) ** 2 < i.r * i.r; }

function buildMap(id) {
  if (W.terrainGroup) {
    W.scene.remove(W.terrainGroup);
    W.terrainGroup.traverse(o => { if (o.geometry) o.geometry.dispose(); });
  }
  const m = MAPS[id];
  W.map = m; W.mapId = id;
  W.lavaPools = (m.lava || []).map(p => Object.assign({}, p, { y: m.h(p.x, p.z) - 0.55 }));
  W.water = m.water !== undefined ? m.water : null;
  W.ice = m.ice || null;
  W.wall = m.wall || 0;
  W.wind = m.wind || [0, 0];
  W.colliders = [];
  const grp = new THREE.Group();
  W.terrainGroup = grp;

  // 天空、霧與光
  const sky = new THREE.Color(m.sky);
  W.scene.background = sky;
  W.scene.fog = new THREE.Fog(sky, m.fog[0], m.fog[1]);
  const night = m.night || 0;
  W.hemi.intensity = 0.62 - night * 0.12;
  W.hemi.color.set(night > 0.5 ? 0x8899ff : 0xffffff);
  W.hemi.groundColor.set(night > 0.5 ? 0x223344 : 0x556644);
  W.sun.intensity = (m.sun || 1) * 0.72 * (1 - night * 0.3);
  W.sun.color.set(night > 0.5 ? 0xaabbff : id === 'volcano' ? 0xffaa77 : 0xfff2dd);

  // 地形網格
  const SX = 260, SZ = 220, NX = 130, NZ = 110;
  const geo = new THREE.PlaneGeometry(SX, SZ, NX, NZ);
  geo.rotateX(-Math.PI / 2);
  const pos = geo.attributes.position, cols = new Float32Array(pos.count * 3);
  const c0 = new THREE.Color(m.ground[0]), c1 = new THREE.Color(m.ground[1]), cliff = new THREE.Color(id === 'sky' ? '#8a6a48' : '#7a6a58');
  const iceC = new THREE.Color('#bfe3f5'), lavaRim = new THREE.Color('#2a1a14'), mud = new THREE.Color('#6a5a3a');
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i);
    const y = H(x, z);
    pos.setY(i, y);
    const n = vnoise(x * 0.15, z * 0.15, 5) * 0.6 + vnoise(x * 0.5, z * 0.5, 6) * 0.4;
    _c.copy(c0).lerp(c1, Math.max(0, Math.min(1, n * 0.9 + (y - (m.flat ? 0 : -1)) * 0.08)));
    if (y < -20) _c.copy(cliff).multiplyScalar(0.8 + n * 0.3);
    if (m.planks) { const k = Math.floor((x + 200) / 6) % 2; _c.copy(k ? c0 : c1).multiplyScalar(0.94 + vnoise(x * 0.05, z * 2, 8) * 0.1); }
    if (W.ice && onIce(x, z)) _c.copy(iceC).multiplyScalar(0.95 + n * 0.1);
    for (const p of W.lavaPools) if (Math.hypot(x - p.x, z - p.z) < p.r + 2.5) _c.lerp(lavaRim, 0.7);
    if (W.water !== null && y < W.water + 0.3) _c.lerp(mud, 0.5);
    cols[i * 3] = _c.r; cols[i * 3 + 1] = _c.g; cols[i * 3 + 2] = _c.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  geo.computeVertexNormals();
  const terrain = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true }));
  terrain.receiveShadow = true;
  terrain.name = 'terrain';
  grp.add(terrain);
  W.terrain = terrain;

  // 浮島底部
  if (m.hole) {
    const b = new GeoBuilder();
    b.cone(52, 34, '#7a5a3a', 0, -22, 0, Math.PI, 0, 0, 14).cone(30, 22, '#6a4a30', 8, -44, 4, Math.PI, 0, 0, 10);
    const under = new THREE.Mesh(b.build(), W.matV); under.scale.set(1.05, 1, 0.85); grp.add(under);
  }
  // 水面
  if (W.water !== null) {
    const wm = new THREE.Mesh(new THREE.PlaneGeometry(SX, SZ), new THREE.MeshLambertMaterial({ color: id === 'swamp' ? 0x4d5a3a : 0x3a8fd0, transparent: true, opacity: 0.72 }));
    wm.rotation.x = -Math.PI / 2; wm.position.y = W.water; wm.receiveShadow = true; grp.add(wm);
    W.waterMesh = wm;
  } else W.waterMesh = null;
  // 岩漿池
  for (const p of W.lavaPools) {
    const lm = new THREE.Mesh(new THREE.CircleGeometry(p.r + 1, 24), new THREE.MeshBasicMaterial({ color: 0xff6a1a }));
    lm.rotation.x = -Math.PI / 2; lm.position.set(p.x, p.y, p.z); grp.add(lm);
    const glow = new THREE.PointLight(0xff6020, 1.2, 18); glow.position.set(p.x, p.y + 2, p.z); grp.add(glow);
  }
  // 競技場圍牆
  if (W.wall) {
    const b = new GeoBuilder();
    const N = 48;
    for (let i = 0; i < N; i++) {
      const a = i / N * Math.PI * 2, R = W.wall + 1.2;
      b.box(R * 2 * Math.PI / N + 0.2, 4.5, 2, i % 2 ? '#c9b48a' : '#bba67c', Math.sin(a) * R, 2, Math.cos(a) * R, 0, a, 0);
      if (i % 4 === 0) b.cyl(1.2, 1.4, 7, '#d8c8a0', Math.sin(a) * (R + 0.4), 3.5, Math.cos(a) * (R + 0.4));
    }
    for (let i = 0; i < 3; i++) { const R = W.wall + 4 + i * 3; for (let k = 0; k < 64; k++) { const a = k / 64 * Math.PI * 2; b.box(R * 2 * Math.PI / 64 + 0.1, 1, 2.6, '#a8946c', Math.sin(a) * R, 4.6 + i * 1.4, Math.cos(a) * R, 0, a, 0); } }
    const wm = new THREE.Mesh(b.build(), W.matV); wm.castShadow = true; wm.receiveShadow = true; grp.add(wm);
  }

  // 裝飾物
  const rnd = mulberry(id.length * 131 + 9);
  const deco = new GeoBuilder();
  for (const [type, count] of m.deco) {
    for (let i = 0; i < count; i++) {
      let x, z, tries = 0;
      do {
        x = (rnd() - 0.5) * 200; z = (rnd() - 0.5) * 170; tries++;
        const inField = Math.abs(x) < 42 && Math.abs(z) < 42;
        if (inField && !['flower', 'reed', 'bush', 'grave', 'mushroom', 'crayon'].includes(type) && rnd() > 0.18) continue;
        if (m.hole && m.hole(x, z)) continue;
        if (W.wall && Math.hypot(x, z) > W.wall - 3) continue;
        if (inLava(x, z) || onIce(x, z)) continue;
        if (W.water !== null && H(x, z) < W.water && !['reed'].includes(type)) continue;
        break;
      } while (tries < 30);
      if (tries >= 30) continue;
      const y = H(x, z), s = 0.7 + rnd() * 0.7, a = rnd() * 6.28;
      addDeco(deco, type, x, y, z, s, a, rnd);
    }
  }
  if (deco.parts.length) {
    const dm = new THREE.Mesh(deco.build(), W.matV); dm.castShadow = true; dm.receiveShadow = true; grp.add(dm);
  }
  // 雲
  if (m.clouds) {
    const b = new GeoBuilder();
    for (let i = 0; i < 40; i++) {
      const a = rnd() * 6.28, R = 70 + rnd() * 120, y = -15 - rnd() * 40;
      for (let k = 0; k < 4; k++) b.sph(5 + rnd() * 6, '#ffffff', Math.sin(a) * R + k * 5, y + rnd() * 3, Math.cos(a) * R + rnd() * 4, 1.4, 0.7, 1);
    }
    grp.add(new THREE.Mesh(b.build(), new THREE.MeshLambertMaterial({ vertexColors: true, emissive: 0x666666 })));
  }
  // 火山背景
  if (id === 'volcano') {
    const b = new GeoBuilder(); b.cone(60, 55, '#3a2e2a', 0, 18, 120, 0, 0, 0, 16).cyl(8, 10, 3, '#ff5a10', 0, 46, 120, 0, 0, 0, 12);
    grp.add(new THREE.Mesh(b.build(), W.matV));
  }
  W.scene.add(grp);
  FX.weather(m);
}

function addDeco(b, type, x, y, z, s, a, rnd) {
  const C = W.colliders;
  switch (type) {
    case 'oak':
      b.cyl(0.35 * s, 0.5 * s, 3 * s, '#7a5230', x, y + 1.5 * s, z);
      b.sph(2.2 * s, rnd() > 0.5 ? '#4f9a3a' : '#5fae44', x, y + 4.2 * s, z, 1, 0.85, 1, 8);
      b.sph(1.5 * s, '#62b048', x + 1.1 * s, y + 3.6 * s, z + 0.5 * s, 1, 0.9, 1, 7);
      C.push({ x, z, r: 0.6 * s }); break;
    case 'pine':
      b.cyl(0.3 * s, 0.4 * s, 2 * s, '#6a4a30', x, y + 1 * s, z);
      for (let k = 0; k < 3; k++) b.cone((2.4 - k * 0.6) * s, 2.4 * s, k % 2 ? '#3f7a52' : '#356a48', x, y + (2.4 + k * 1.4) * s, z, 0, 0, 0, 7);
      b.cone(1.3 * s, 0.8 * s, '#ffffff', x, y + 5.6 * s, z, 0, 0, 0, 7);
      C.push({ x, z, r: 0.5 * s }); break;
    case 'palm':
      b.cyl(0.25 * s, 0.38 * s, 5 * s, '#9a7a4a', x, y + 2.5 * s, z, 0.12, 0, 0.1);
      for (let k = 0; k < 6; k++) { const aa = k / 6 * 6.28; b.box(3 * s, 0.1, 0.8 * s, '#4aa040', x + Math.cos(aa) * 1.4 * s, y + 5 * s, z + Math.sin(aa) * 1.4 * s, 0, -aa, -0.35); }
      C.push({ x, z, r: 0.4 * s }); break;
    case 'cactus':
      b.cyl(0.35 * s, 0.4 * s, 2.6 * s, '#5a9a4a', x, y + 1.3 * s, z, 0, 0, 0, 8);
      b.cyl(0.22 * s, 0.22 * s, 1 * s, '#5a9a4a', x + 0.6 * s, y + 1.6 * s, z, 0, 0, 1.57);
      b.cyl(0.22 * s, 0.22 * s, 0.9 * s, '#5a9a4a', x + 0.95 * s, y + 2.0 * s, z);
      C.push({ x, z, r: 0.45 * s }); break;
    case 'rock': case 'icerock': case 'basalt': {
      const col = type === 'icerock' ? '#cfe8f6' : type === 'basalt' ? '#2e2828' : (rnd() > 0.5 ? '#8a8a84' : '#9a968c');
      b.add(new THREE.DodecahedronGeometry(1.2 * s, 0), col, x, y + 0.5 * s, z, a, a * 2, 0, 1.2, 0.8, 1);
      if (rnd() > 0.5) b.add(new THREE.DodecahedronGeometry(0.6 * s, 0), col, x + 1.2 * s, y + 0.2 * s, z + 0.4 * s, a, 0, a);
      C.push({ x, z, r: 1.2 * s }); break;
    }
    case 'bush': b.sph(0.9 * s, '#4f9a3a', x, y + 0.4 * s, z, 1.3, 0.8, 1.1, 7); b.sph(0.6 * s, '#5aa844', x + 0.7 * s, y + 0.35 * s, z, 1, 0.8, 1, 7); break;
    case 'flower': { const fc = ['#ff6b8a', '#ffd23f', '#ffffff', '#b07aff'][Math.floor(rnd() * 4)]; b.cyl(0.03, 0.03, 0.4, '#3a8a30', x, y + 0.2, z); b.sph(0.12, fc, x, y + 0.42, z, 1, 0.6, 1, 6); break; }
    case 'reed': for (let k = 0; k < 4; k++) b.cyl(0.04, 0.05, 1.6 * s, '#8a9a50', x + (rnd() - 0.5) * 0.6, y + 0.8 * s, z + (rnd() - 0.5) * 0.6, (rnd() - 0.5) * 0.3, 0, (rnd() - 0.5) * 0.3, 4); break;
    case 'bamboo':
      for (let k = 0; k < 3; k++) { const bx = x + (rnd() - 0.5) * 1.5, bz = z + (rnd() - 0.5) * 1.5, hh = (6 + rnd() * 4) * s; b.cyl(0.15, 0.17, hh, '#7cb04a', bx, y + hh / 2, bz, 0, 0, 0, 6); for (let j = 1; j < 4; j++) b.cyl(0.19, 0.19, 0.12, '#5a8a38', bx, y + hh * j / 4, bz, 0, 0, 0, 6); b.box(1.2, 0.05, 0.3, '#6aaa40', bx + 0.5, y + hh * 0.9, bz, 0, rnd() * 3, 0.3); }
      C.push({ x, z, r: 0.8 }); break;
    case 'lantern': b.box(0.8, 0.3, 0.8, '#9a9a90', x, y + 0.15, z).cyl(0.18, 0.22, 1.2, '#9a9a90', x, y + 0.9, z).box(0.8, 0.6, 0.8, '#b0b0a6', x, y + 1.8, z).cone(0.8, 0.5, '#8a8a80', x, y + 2.35, z, 0, 0.785, 0, 4); C.push({ x, z, r: 0.5 }); break;
    case 'grave': b.box(0.9, 1.2, 0.25, '#8a8f98', x, y + 0.6, z, 0, a * 0.2, (rnd() - 0.5) * 0.3).box(0.7, 0.12, 1.4, '#5a4a3a', x, y + 0.05, z - 0.9 * Math.cos(a * 0.2), 0, a * 0.2, 0); C.push({ x, z, r: 0.45 }); break;
    case 'deadtree': b.cyl(0.25 * s, 0.4 * s, 3.5 * s, '#4a3a30', x, y + 1.75 * s, z, 0.1, 0, 0.05).cyl(0.1 * s, 0.15 * s, 1.8 * s, '#4a3a30', x + 0.6 * s, y + 3 * s, z, 0, 0, -0.9).cyl(0.1 * s, 0.14 * s, 1.4 * s, '#4a3a30', x - 0.5 * s, y + 2.6 * s, z, 0, 0, 0.8); C.push({ x, z, r: 0.45 * s }); break;
    case 'pumpkin': b.sph(0.5 * s, '#ff8a1a', x, y + 0.35 * s, z, 1.2, 0.85, 1.2, 10).cyl(0.06, 0.08, 0.3, '#4a6a2a', x, y + 0.8 * s, z); break;
    case 'bones': b.cyl(0.06, 0.06, 1.2, '#eee8d8', x, y + 0.1, z, 1.57, a, 0).sph(0.25, '#eee8d8', x + 0.7, y + 0.2, z, 1.2, 1, 1, 6); break;
    case 'crystal': b.cone(0.6 * s, 2.6 * s, '#9ee6ff', x, y + 1.2 * s, z, 0.2, 0, 0.1, 5).cone(0.4 * s, 1.6 * s, '#c09eff', x + 0.6, y + 0.7 * s, z + 0.3, -0.3, 0, -0.3, 5); C.push({ x, z, r: 0.7 * s }); break;
    case 'block': { const bc = ['#ff5a5a', '#4a8aff', '#ffd23f', '#4ac060', '#b07aff'][Math.floor(rnd() * 5)]; const bs = 2 + rnd() * 2.5; b.box(bs, bs, bs, bc, x, y + bs / 2, z, 0, a, 0); for (let k = 0; k < 2; k++) for (let j = 0; j < 2; j++) b.cyl(bs * 0.15, bs * 0.15, bs * 0.15, bc, x + (k - 0.5) * bs * 0.5, y + bs * 1.07, z + (j - 0.5) * bs * 0.5); C.push({ x, z, r: bs * 0.65 }); break; }
    case 'ball': b.sph(2.2 * s, '#ff4a6a', x, y + 2.2 * s, z, 1, 1, 1, 14).tor(2.2 * s, 0.25 * s, '#ffffff', x, y + 2.2 * s, z, 1.57, 0, 0); C.push({ x, z, r: 2.2 * s }); break;
    case 'crayon': { const cc = ['#ff3a3a', '#3a7aff', '#2ab050', '#ffaa00'][Math.floor(rnd() * 4)]; b.cyl(0.35, 0.35, 4, cc, x, y + 0.35, z, 1.57, a, 0, 6).cone(0.35, 0.8, '#f0d0a0', x + Math.cos(a) * 2.3, y + 0.35, z - Math.sin(a) * 2.3, 0, a, -1.57, 6); break; }
    case 'mushroom': b.cyl(0.12 * s, 0.15 * s, 0.6 * s, '#efe8d8', x, y + 0.3 * s, z).sph(0.4 * s, '#b04040', x, y + 0.6 * s, z, 1, 0.5, 1, 8); break;
  }
}

// ── 特效：粒子、爆炸、閃電、天氣 ──
const FX = (() => {
  const MAXP = 5000;
  let pts, geo, posA, colA, sizeA, alphaA;
  const P = []; // 粒子狀態
  const flashes = [], bolts = [], rings = [];
  let rain = null, rainOn = false;
  const shader = {
    vertexShader: `attribute float size; attribute float alpha; attribute vec3 color; varying vec3 vC; varying float vA;
      void main(){ vC=color; vA=alpha; vec4 mv=modelViewMatrix*vec4(position,1.0); gl_PointSize=size*(600.0/-mv.z); gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `varying vec3 vC; varying float vA; void main(){ vec2 d=gl_PointCoord-0.5; float r=dot(d,d); if(r>0.25) discard; gl_FragColor=vec4(vC, vA*(1.0-r*2.5)); }`,
  };
  function init() {
    geo = new THREE.BufferGeometry();
    posA = new Float32Array(MAXP * 3); colA = new Float32Array(MAXP * 3); sizeA = new Float32Array(MAXP); alphaA = new Float32Array(MAXP);
    geo.setAttribute('position', new THREE.BufferAttribute(posA, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(colA, 3));
    geo.setAttribute('size', new THREE.BufferAttribute(sizeA, 1));
    geo.setAttribute('alpha', new THREE.BufferAttribute(alphaA, 1));
    geo.boundingSphere = new THREE.Sphere(new V3(), 1e4);
    const mat = new THREE.ShaderMaterial({ vertexShader: shader.vertexShader, fragmentShader: shader.fragmentShader, transparent: true, depthWrite: false });
    pts = new THREE.Points(geo, mat); pts.frustumCulled = false;
    W.scene.add(pts);
  }
  function emit(x, y, z, n, o) {
    o = o || {};
    const col = new THREE.Color(o.color || '#c8b89a');
    for (let i = 0; i < n; i++) {
      if (P.length >= MAXP) P.shift();
      const sp = o.speed !== undefined ? o.speed : 3;
      const th = Math.random() * 6.283, ph = Math.random() * (o.up ? 1.2 : 3.14);
      P.push({
        x, y, z,
        vx: Math.cos(th) * Math.sin(ph) * sp * Math.random() + (o.vx || 0),
        vy: Math.cos(ph) * sp * Math.random() * (o.up ? 1.5 : 1) + (o.vy || 0),
        vz: Math.sin(th) * Math.sin(ph) * sp * Math.random() + (o.vz || 0),
        life: (o.life || 0.8) * (0.6 + Math.random() * 0.8), age: 0,
        size: (o.size || 0.4) * (0.6 + Math.random() * 0.8), grow: o.grow || 0,
        g: o.g !== undefined ? o.g : 6, drag: o.drag || 1.5,
        r: col.r * (0.85 + Math.random() * 0.3), gC: col.g * (0.85 + Math.random() * 0.3), b: col.b * (0.85 + Math.random() * 0.3),
        a: o.alpha || 0.9, ground: o.ground !== false,
      });
    }
  }
  function explosion(x, y, z, r, kind) {
    const fire = kind !== 'confetti' && kind !== 'frost' && kind !== 'magic';
    if (kind === 'confetti') {
      for (const c of ['#ff5ca8', '#ffd23f', '#4ac0ff', '#7aff6a', '#b07aff']) emit(x, y + 0.5, z, 30, { color: c, speed: r * 4, up: true, life: 2.2, size: 0.28, g: 4, drag: 2 });
    } else if (kind === 'frost') {
      emit(x, y + 0.5, z, 60, { color: '#bfefff', speed: r * 3, life: 1.2, size: 0.5, g: 1 });
    } else if (kind === 'magic') {
      emit(x, y + 0.5, z, 40, { color: '#c08aff', speed: r * 3, life: 0.8, size: 0.45, g: 0 });
    } else {
      emit(x, y + 0.5, z, 30 + r * 10, { color: '#ffb030', speed: r * 3.5, life: 0.5, size: 0.7, g: -1 });
      emit(x, y + 0.5, z, 20 + r * 6, { color: '#605048', speed: r * 2, up: true, life: 1.8, size: 1.4, grow: 1.2, g: -1.5, alpha: 0.6 });
      emit(x, y + 0.3, z, 20, { color: '#8a7a5a', speed: r * 4, up: true, life: 1.2, size: 0.3, g: 9 });
    }
    flash(x, y + 0.5, z, r, kind === 'frost' ? 0xbfefff : kind === 'magic' ? 0xc08aff : kind === 'confetti' ? 0xffe0f0 : 0xffc060);
    if (fire) ring(x, y + 0.15, z, r);
  }
  const flashGeo = new THREE.SphereGeometry(1, 14, 10);
  function flash(x, y, z, r, color) {
    let f = flashes.find(f => !f.on);
    if (!f) { f = { m: new THREE.Mesh(flashGeo, new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false })) }; flashes.push(f); W.scene.add(f.m); }
    f.on = true; f.t = 0; f.r = r; f.m.visible = true; f.m.position.set(x, y, z); f.m.material.color.set(color);
  }
  const ringGeo = new THREE.RingGeometry(0.8, 1, 32);
  function ring(x, y, z, r) {
    let f = rings.find(f => !f.on);
    if (!f) { f = { m: new THREE.Mesh(ringGeo, new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false, side: THREE.DoubleSide })) }; f.m.rotation.x = -Math.PI / 2; rings.push(f); W.scene.add(f.m); }
    f.on = true; f.t = 0; f.r = r; f.m.visible = true; f.m.position.set(x, y, z);
  }
  const boltGeo = new THREE.CylinderGeometry(1, 1, 1, 4, 1);
  boltGeo.translate(0, 0.5, 0);
  const boltMat = new THREE.MeshBasicMaterial({ color: 0xcfe8ff, transparent: true, depthWrite: false });
  const _up = new V3(0, 1, 0), _d = new V3();
  function bolt(a, b, thick, color) {
    // 鋸齒狀的閃電，由多段細圓柱組成
    const segs = 8, pts = [a.clone()];
    const len = a.distanceTo(b);
    for (let i = 1; i < segs; i++) {
      const p = a.clone().lerp(b, i / segs);
      p.x += (Math.random() - 0.5) * len * 0.12; p.y += (Math.random() - 0.5) * len * 0.12; p.z += (Math.random() - 0.5) * len * 0.12;
      pts.push(p);
    }
    pts.push(b.clone());
    const meshes = [];
    for (let i = 0; i < segs; i++) {
      const m = new THREE.Mesh(boltGeo, boltMat);
      _d.subVectors(pts[i + 1], pts[i]);
      m.position.copy(pts[i]);
      m.scale.set(thick || 0.08, _d.length(), thick || 0.08);
      m.quaternion.setFromUnitVectors(_up, _d.normalize());
      W.scene.add(m); meshes.push(m);
    }
    bolts.push({ meshes, t: 0 });
    flash(b.x, b.y, b.z, 1.2, color || 0xcfe8ff);
  }
  function weather(m) {
    rainOn = !!m.rain;
    if (rain) { W.scene.remove(rain); rain.geometry.dispose(); rain = null; }
    if (rainOn) {
      const n = 3000, g = new THREE.BufferGeometry(), p = new Float32Array(n * 6);
      for (let i = 0; i < n; i++) { const x = (Math.random() - 0.5) * 160, y = Math.random() * 60, z = (Math.random() - 0.5) * 140; p.set([x, y, z, x - 0.3, y - 1.2, z], i * 6); }
      g.setAttribute('position', new THREE.BufferAttribute(p, 3));
      rain = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xaabbd0, transparent: true, opacity: 0.45 }));
      rain.frustumCulled = false;
      W.scene.add(rain);
    }
  }
  function update(dt) {
    let n = 0;
    for (let i = P.length - 1; i >= 0; i--) {
      const p = P[i];
      p.age += dt;
      if (p.age >= p.life) { P[i] = P[P.length - 1]; P.pop(); continue; }
      p.vy -= p.g * dt;
      const dr = Math.exp(-p.drag * dt); p.vx *= dr; p.vy *= dr; p.vz *= dr;
      p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt;
      if (p.ground) { const gy = H(p.x, p.z) + 0.05; if (p.y < gy) { p.y = gy; p.vy *= -0.3; p.vx *= 0.6; p.vz *= 0.6; } }
    }
    for (const p of P) {
      const k = p.age / p.life;
      posA[n * 3] = p.x; posA[n * 3 + 1] = p.y; posA[n * 3 + 2] = p.z;
      colA[n * 3] = p.r; colA[n * 3 + 1] = p.gC; colA[n * 3 + 2] = p.b;
      sizeA[n] = p.size * (1 + p.grow * k); alphaA[n] = p.a * (1 - k * k);
      n++;
    }
    geo.setDrawRange(0, n);
    geo.attributes.position.needsUpdate = true; geo.attributes.color.needsUpdate = true;
    geo.attributes.size.needsUpdate = true; geo.attributes.alpha.needsUpdate = true;
    for (const f of flashes) if (f.on) {
      f.t += dt; const k = f.t / 0.35;
      if (k >= 1) { f.on = false; f.m.visible = false; continue; }
      f.m.scale.setScalar(f.r * (0.4 + k * 0.9)); f.m.material.opacity = 0.85 * (1 - k);
    }
    for (const f of rings) if (f.on) {
      f.t += dt; const k = f.t / 0.5;
      if (k >= 1) { f.on = false; f.m.visible = false; continue; }
      f.m.scale.setScalar(f.r * (0.3 + k * 1.4)); f.m.material.opacity = 0.7 * (1 - k);
    }
    for (let i = bolts.length - 1; i >= 0; i--) {
      const b = bolts[i]; b.t += dt;
      if (b.t > 0.22) { b.meshes.forEach(m => W.scene.remove(m)); bolts.splice(i, 1); }
      else b.meshes.forEach(m => m.visible = Math.random() > 0.15);
    }
    if (rain) {
      const p = rain.geometry.attributes.position.array;
      for (let i = 0; i < p.length; i += 6) {
        p[i + 1] -= 40 * dt; p[i + 4] -= 40 * dt; p[i] -= 8 * dt; p[i + 3] -= 8 * dt;
        if (p[i + 1] < -2) { const x = (Math.random() - 0.5) * 160, z = (Math.random() - 0.5) * 140; p[i] = x; p[i + 1] = 60; p[i + 2] = z; p[i + 3] = x - 0.3; p[i + 4] = 58.8; p[i + 5] = z; }
      }
      rain.geometry.attributes.position.needsUpdate = true;
    }
  }
  function clear() {
    P.length = 0;
    flashes.forEach(f => { f.on = false; f.m.visible = false; });
    rings.forEach(f => { f.on = false; f.m.visible = false; });
    bolts.forEach(b => b.meshes.forEach(m => W.scene.remove(m))); bolts.length = 0;
  }
  return { init, emit, explosion, flash, bolt, update, clear, weather, ring };
})();
