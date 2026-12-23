import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import pump from '../../assets/packed/pump.glb';
import works from '../../assets/packed/works.glb';
import farm from '../../assets/packed/farm.glb';
import scrap from '../../assets/packed/scrap.glb';
import props from '../../assets/packed/props.glb';
import arms from '../../assets/packed/arms.glb';
import anims from '../../assets/packed/anims.glb';
import rin from '../../assets/packed/char_rin.glb';
import bastion from '../../assets/packed/char_bastion.glb';
import vesper from '../../assets/packed/char_vesper.glb';
import iris from '../../assets/packed/char_iris.glb';
import nyx from '../../assets/packed/char_nyx.glb';
import guard from '../../assets/packed/char_guard.glb';
import worker from '../../assets/packed/char_worker.glb';
const RAW = { pump, works, farm, scrap, props, arms, anims, rin, bastion, vesper, iris, nyx, guard, worker };

const steps = new THREE.DataTexture(new Uint8Array([120, 120, 200, 255]), 4, 1, THREE.RedFormat);
steps.minFilter = steps.magFilter = THREE.NearestFilter; steps.needsUpdate = true;
export const MATS = {
  toon: new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: steps }),
  glow: new THREE.MeshBasicMaterial({ vertexColors: true }),
  glass: new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false }),
  lamp: new THREE.MeshBasicMaterial({ color: 0x39434a }),
  outline: new THREE.MeshBasicMaterial({ color: 0x18202a }),
  leafA: new THREE.MeshToonMaterial({ color: 0x9a8a52, gradientMap: steps, side: THREE.DoubleSide }),
  leafB: new THREE.MeshToonMaterial({ color: 0x7d6b41, gradientMap: steps, side: THREE.DoubleSide }),
};
const loader = new GLTFLoader(), cache = new Map();
export async function load(name) {
  if (!cache.has(name)) cache.set(name, (async () => {
    const u = RAW[name], buf = u.buffer.slice(u.byteOffset, u.byteOffset + u.byteLength);
    const g = await loader.parseAsync(buf, '');
    g.scene.traverse((o) => { if (o.isMesh) { o.material = MATS[o.material.name] || MATS.toon; const solid = o.material === MATS.toon; o.castShadow = solid; o.receiveShadow = solid; } });
    return g;
  })());
  return cache.get(name);
}

/** 文字牌：場景裡的中文與字母標示。 */
export function sign(text, { w = 1, h = 0.4, bg = '#ffb52e', fg = '#20262f', size = 0.72, font = 900 } = {}) {
  const c = document.createElement('canvas'); c.height = 128; c.width = Math.max(32, Math.round((128 * w) / h));
  const g = c.getContext('2d'); if (bg) { g.fillStyle = bg; g.fillRect(0, 0, c.width, c.height); }
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `${font} ${Math.round(128 * size)}px "Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif`;
  if (!bg) { g.lineJoin = 'round'; g.lineWidth = 22; g.strokeStyle = '#0f262c'; g.strokeText(text, c.width / 2, 70, c.width - 30); }
  g.fillText(text, c.width / 2, 70, c.width - (bg ? 10 : 30));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: !bg, side: bg ? THREE.FrontSide : THREE.DoubleSide }));
}
export function tag(text) {
  const m = sign(text, { w: 1.2, h: 0.24, bg: null, fg: '#8ffbee', size: 0.62 }), t = m.material.map; m.geometry.dispose();
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false })); s.scale.set(1.2, 0.24, 1); return s;
}
export function dispose(root) {
  root.traverse((o) => { if (o.userData.own && o.isMesh) { o.geometry.dispose(); o.material.map?.dispose(); o.material.dispose(); } if (o.isSprite) { o.material.map?.dispose(); o.material.dispose(); } });
}
