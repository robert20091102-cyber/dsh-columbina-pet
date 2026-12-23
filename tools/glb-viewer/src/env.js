// 光照環境：全部用程式產生，不必下載 HDR。數值單位是相對亮度。
import * as THREE from 'three';
// 每組：天空三段色、地面色、發光板 [方位, 仰角, 寬, 高, 顏色, 強度]、主光、攝影棚背景、泛光
export const ENVS = {
  studio: { name: '攝影棚', sky: ['#5d6166', '#8d9298', '#b9bcc0'], ground: '#77736e', k: 0.75, panels: [[-40, 48, 5, 4, '#fff6ea', 9], [75, 28, 3, 6, '#dfeaff', 5], [165, 40, 6, 2.5, '#ffffff', 7]], sun: [-38, 52, '#fff3e2', 2.2], back: ['#d9d6d0', '#a9a49c'], bloom: 0.12 },
  edge: { name: '輪廓光', sky: ['#07080a', '#0c0e11', '#111418'], ground: '#08090a', k: 1, panels: [[118, 22, 1.6, 9, '#ffe2c4', 34], [-122, 22, 1.6, 9, '#c9dcff', 38], [0, 78, 5, 3, '#ffffff', 2.4]], sun: [150, 34, '#ffe9d2', 1.6], back: ['#22252a', '#0d0e10'], bloom: 0.3 },
  overcast: { name: '陰天', sky: ['#c3ccd4', '#d7dde1', '#c9ccca'], ground: '#6e6c64', k: 1.15, panels: [], sun: [-30, 65, '#f3f6fa', 0.9], back: ['#c4ccd2', '#9da3a4'], bloom: 0.05 },
  noon: { name: '正午', sky: ['#2f6fbf', '#86b4dd', '#d9e3e6'], ground: '#7d7463', k: 1, panels: [[35, 58, 1.1, 1.1, '#fff4dc', 120]], sun: [35, 58, '#fff1d8', 4.2], back: ['#8fb9dd', '#d5dcd6'], bloom: 0.1 },
  dusk: { name: '黃昏', sky: ['#2a3563', '#a8607a', '#f09a5a'], ground: '#40302c', k: 0.95, panels: [[-72, 9, 2.4, 1.5, '#ffb368', 90]], sun: [-72, 12, '#ff9d58', 4], back: ['#5a4a72', '#d98a62'], bloom: 0.25 },
  dojo: { name: '演武場', sky: ['#060b1c', '#0d1a38', '#1b2f55'], ground: '#0a1020', k: 1, panels: [[-88, 16, 0.5, 9, '#36e6ff', 60], [92, 16, 0.5, 9, '#ff5fae', 46], [180, 7, 16, 0.35, '#59b8ff', 30], [30, 62, 1.6, 1.6, '#cfe0ff', 26]], sun: [30, 52, '#bcd2ff', 1.9], back: ['#14233f', '#060a16'], bloom: 0.55 },
  hall: { name: '廠房窗光', sky: ['#1c2325', '#2b3638', '#364245'], ground: '#1a1e1f', k: 1, panels: [[-60, 26, 2.6, 2, '#dcebf2', 26], [-20, 26, 2.6, 2, '#dcebf2', 26], [20, 26, 2.6, 2, '#dcebf2', 26], [150, 30, 4, 1.4, '#ffd9a6', 7]], sun: [-48, 38, '#e4f0f6', 3], back: ['#4d5b5e', '#1d2325'], bloom: 0.22 },
};
const rad = Math.PI / 180;
export const dirOf = (az, el, out = new THREE.Vector3()) => out.set(Math.sin(az * rad) * Math.cos(el * rad), Math.sin(el * rad), Math.cos(az * rad) * Math.cos(el * rad));

function skyScene(E) {
  const s = new THREE.Scene(), c = (h) => new THREE.Color(h), u = { a: { value: c(E.sky[0]) }, b: { value: c(E.sky[1]) }, d: { value: c(E.sky[2]) }, g: { value: c(E.ground) }, k: { value: E.k } };
  s.add(new THREE.Mesh(new THREE.SphereGeometry(40, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: u, vertexShader: 'varying vec3 p; void main(){ p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec3 p; uniform vec3 a,b,d,g; uniform float k; void main(){ float y=normalize(p).y; vec3 s=mix(d,b,smoothstep(0.,.28,y)); s=mix(s,a,smoothstep(.2,.95,y)); gl_FragColor=vec4(mix(g*.75,s,smoothstep(-.05,.03,y))*k,1.); }' })));
  for (const [az, el, w, h, col, i] of E.panels) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c(col).multiplyScalar(i), side: THREE.DoubleSide })); m.position.copy(dirOf(az, el)).multiplyScalar(12); m.lookAt(0, 0, 0); s.add(m); }
  return s;
}
export class EnvBank {
  constructor(renderer) { this.pm = new THREE.PMREMGenerator(renderer); this.cache = new Map(); }
  get(key) { if (!this.cache.has(key)) { const s = skyScene(ENVS[key]); this.cache.set(key, this.pm.fromScene(s, 0, 0.1, 100, { size: 512 }).texture); s.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); } return this.cache.get(key); }
  addHdr(tex) { tex.mapping = THREE.EquirectangularReflectionMapping; this.cache.set('custom', this.pm.fromEquirectangular(tex).texture); this.hdr = tex; }
}
