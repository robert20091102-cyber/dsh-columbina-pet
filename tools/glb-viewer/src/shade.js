// 顯示模式：原始材質永遠保留，檢視用的材質只是暫時換上去。
import * as THREE from 'three';
export const MODES = [
  ['成品', [['pbr', '原始材質'], ['toon', '三渲二'], ['field', '小隊場地']]],
  ['造型', [['clay', '白模'], ['cwire', '白模加線框'], ['wire', '只看線框'], ['matcap', '光澤球'], ['normal', '法線方向'], ['face', '面朝向']]],
  ['貼圖', [['base', '底色'], ['rough', '粗糙度'], ['metal', '金屬度'], ['ao', '環境遮蔽'], ['nmap', '法線貼圖'], ['emis', '自發光'], ['vcol', '頂點色'], ['valpha', '頂點色 Alpha'], ['uv', 'UV 棋盤'], ['uv2', '第二組 UV'], ['density', '貼圖密度']]],
];
export const MODE_HINT = {
  field: '照專案的材質名稱上色：glow 發光、beam 光束、glass 玻璃，並讀取頂點色 Alpha 的表面種類。', face: '藍色是正面，紅色是反面。紅色在遊戲裡可能會消失。', uv: '格子被拉長代表 UV 變形，桃紅色代表沒有 UV。', uv2: '光照貼圖常用的第二組 UV。桃紅色代表沒有。',
  density: '每公尺分到幾個貼圖像素。藍色約 64，綠色約 256，黃色約 512，紅色 1024 以上，灰色沒有貼圖。', rough: '越白越粗糙。', metal: '白色是金屬。', valpha: '頂點色的第四個數值，專案用它記錄表面種類。',
};
/** 只看資料的模式不套色調映射與後製，數值才準。 */
export const isData = (m) => ['wire', 'normal', 'face', 'base', 'rough', 'metal', 'ao', 'nmap', 'emis', 'vcol', 'valpha', 'uv', 'uv2', 'density'].includes(m);
/** 大貼圖顯示時可能縮小過，這裡記原本的尺寸與檔案，匯出和檢查要用。 */
export const shrunk = new WeakMap();
export const sizeOf = (t) => shrunk.get(t.source) || { w: t.image.width, h: t.image.height };
const FIELD = /^(toon|static|glow|beam|outline|leaf[AB]?|glass|lamp)(\.\d+)?$/;
export const looksLikeField = (mats) => mats.some((m) => /^(glow|beam|outline|leafA)(\.\d+)?$/.test(m.name));

const canvasTex = (w, h, draw, srgb = true) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
let checker, ball; const ramps = {};
const getChecker = () => (checker ??= canvasTex(1024, 1024, (g) => {
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const on = (x + y) % 2; g.fillStyle = `hsl(${x * 45} ${on ? 38 : 30}% ${on ? 80 - y * 2.5 : 46 - y * 1.8}%)`; g.fillRect(x * 128, y * 128, 128, 128); g.fillStyle = on ? '#1c1c1c' : '#ffffff'; g.font = '700 46px system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('ABCDEFGH'[x] + (y + 1), x * 128 + 64, y * 128 + 68); }
}));
const getBall = () => (ball ??= canvasTex(512, 512, (g, n) => {
  g.fillStyle = '#2a2725'; g.fillRect(0, 0, n, n); const r = (x, y, R, a, b) => { const q = g.createRadialGradient(x, y, 0, x, y, R); q.addColorStop(0, a); q.addColorStop(1, b); g.fillStyle = q; g.fillRect(0, 0, n, n); };
  r(210, 190, 330, '#d8c9bb', 'rgba(60,54,50,0)'); r(180, 150, 110, 'rgba(255,255,255,.95)', 'rgba(255,255,255,0)'); r(420, 400, 170, 'rgba(120,150,190,.75)', 'rgba(120,150,190,0)');
}));
const getRamp = (n) => (ramps[n] ??= (() => { const d = new Uint8Array(n); for (let i = 0; i < n; i++) d[i] = Math.round(70 + 185 * (i / (n - 1))); const t = new THREE.DataTexture(d, n, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })());
const swap = (s, stage, a, b) => { if (!s[stage].includes(a)) throw new Error('著色器插入點不存在：' + a); s[stage] = s[stage].replace(a, b); };
const patch = (m, key, fn) => { m.onBeforeCompile = fn; m.customProgramCacheKey = () => key; return m; };

/** 每個網格依模式產生材質。o 是原始材質，geo 用來判斷有沒有 UV 與頂點色。 */
function derive(mode, o, geo, S) {
  const vc = !!geo.attributes.color, uv = !!geo.attributes.uv, uv1 = !!geo.attributes.uv1;
  const cut = { side: o.side, transparent: o.transparent, opacity: o.opacity, alphaTest: o.alphaTest, depthWrite: o.depthWrite }, cutMap = o.alphaTest || o.transparent ? { alphaMap: null } : {};
  const basic = (p) => new THREE.MeshBasicMaterial({ ...cut, transparent: false, opacity: 1, ...p });
  const data = (key, tex, expr, factor) => { const m = basic({ map: tex || null }); m.color.setScalar(1); if (!tex) { m.color.setRGB(factor, factor, factor, THREE.SRGBColorSpace); return m; } return patch(m, 'data-' + key, (s) => swap(s, 'fragmentShader', '#include <map_fragment>', `vec4 q=texture2D(map,vMapUv); vec3 e=${expr}; diffuseColor.rgb=mix(e/12.92,pow((e+.055)/1.055,vec3(2.4)),step(.04045,e));`)); };
  const dataF = (key, tex, ch, f) => { const m = data(key + ch, tex, `vec3(q.${ch})*opacity`, f); if (tex) { m.opacity = f; } return m; };
  switch (mode) {
    case 'pbr': return o;
    case 'clay': case 'cwire': return new THREE.MeshStandardMaterial({ color: 0xc9c5be, roughness: 0.78, metalness: 0, side: o.side, normalMap: S.clayNormal ? o.normalMap || null : null });
    case 'wire': return basic({ color: 0x3b4654, wireframe: true, transparent: true, opacity: 0.35, depthWrite: false });
    case 'matcap': return new THREE.MeshMatcapMaterial({ matcap: getBall(), side: o.side, normalMap: o.normalMap || null });
    case 'normal': return new THREE.MeshNormalMaterial({ side: o.side, normalMap: o.normalMap || null });
    case 'face': return patch(basic({ side: THREE.DoubleSide }), 'face', (s) => { swap(s, 'vertexShader', '#include <common>', '#include <common>\nvarying vec3 vFP;'); swap(s, 'vertexShader', '#include <project_vertex>', '#include <project_vertex>\nvFP=mvPosition.xyz;'); swap(s, 'fragmentShader', '#include <common>', '#include <common>\nvarying vec3 vFP;'); swap(s, 'fragmentShader', '#include <map_fragment>', 'float sh=.35+.65*abs(normalize(cross(dFdx(vFP),dFdy(vFP))).z); diffuseColor.rgb=(gl_FrontFacing?vec3(.09,.26,.75):vec3(.85,.07,.05))*sh;'); });
    case 'base': return basic({ map: o.map || null, color: o.color || new THREE.Color(1, 1, 1), vertexColors: vc && o.vertexColors, alphaTest: o.alphaTest });
    case 'rough': return dataF('r', o.roughnessMap, 'g', o.roughness ?? 1);
    case 'metal': return dataF('m', o.metalnessMap, 'b', o.metalness ?? 0);
    case 'ao': return dataF('a', o.aoMap, 'r', 1);
    case 'nmap': return o.normalMap ? data('n', o.normalMap, 'q.rgb', 0) : basic({ color: new THREE.Color().setRGB(0.5, 0.5, 1, THREE.SRGBColorSpace) });
    case 'emis': return basic({ map: o.emissiveMap || null, color: o.emissive ? o.emissive.clone().multiplyScalar(Math.min(1, o.emissiveIntensity ?? 1)) : new THREE.Color(0) });
    case 'vcol': return vc ? basic({ vertexColors: true }) : basic({ color: 0x5a5a5a });
    case 'valpha': return vc && geo.attributes.color.itemSize === 4 ? patch(basic({ vertexColors: true }), 'valpha', (s) => swap(s, 'fragmentShader', '#include <color_fragment>', 'diffuseColor.rgb=pow(vec3(vColor.a),vec3(2.2));')) : basic({ color: 0x5a5a5a });
    case 'uv': case 'uv2': { const has = mode === 'uv' ? uv : uv1; if (!has) return basic({ color: 0xe0218a }); const t = getChecker().clone(); t.channel = mode === 'uv' ? 0 : 1; t.repeat.setScalar(S.uvRepeat || 1); return basic({ map: t }); }
    case 'density': {
      const t = o.map || o.normalMap || o.roughnessMap || o.emissiveMap, im = t?.image; if (!im || !uv) return basic({ color: 0x5a5a5a }); const real = sizeOf(t), w = real.w || 1, h = real.h || 1;
      return patch(basic({ map: t, color: new THREE.Color(w / 4096, h / 4096, 1) }), 'density', (s) => { swap(s, 'vertexShader', '#include <common>', '#include <common>\nvarying vec3 vFP;'); swap(s, 'vertexShader', '#include <project_vertex>', '#include <project_vertex>\nvFP=mvPosition.xyz;'); swap(s, 'fragmentShader', '#include <common>', '#include <common>\nvarying vec3 vFP;');
        swap(s, 'fragmentShader', '#include <map_fragment>', `vec2 px=diffuse.xy*4096., a=dFdx(vMapUv)*px, b=dFdy(vMapUv)*px; float d=sqrt(abs(a.x*b.y-a.y*b.x)/max(1e-12,length(cross(dFdx(vFP),dFdy(vFP))))); float k=clamp((log2(max(d,1.))-6.)/4.,0.,1.);
          diffuseColor.rgb=k<.5?mix(vec3(.03,.12,.7),vec3(.03,.5,.1),k*2.):k<.75?mix(vec3(.03,.5,.1),vec3(.9,.6,.02),k*4.-2.):mix(vec3(.9,.6,.02),vec3(.8,.03,.02),k*4.-3.); diffuseColor.rgb*=.75+.25*texture2D(map,vMapUv).g;`); });
    }
    case 'toon': return new THREE.MeshToonMaterial({ ...cut, ...cutMap, map: o.map || null, color: o.color || 0xffffff, vertexColors: vc && o.vertexColors !== false, normalMap: o.normalMap || null, gradientMap: getRamp(S.toonSteps || 3), emissive: o.emissive || 0, emissiveMap: o.emissiveMap || null, emissiveIntensity: o.emissiveIntensity ?? 1 });
    case 'field': return field(o, vc && geo.attributes.color.itemSize === 4, S);
  }
  return o;
}
/** 專案場地的命名規則，和 fields/src/view/materials.js 對應的簡化版。頂點色 Alpha：1 霧面、.8 烤漆、.55 裸金屬、.3 濕亮。 */
function field(o, alpha, S) {
  const n = o.name.replace(/\.\d+$/, ''); if (!FIELD.test(o.name)) return o;
  if (n === 'outline') return new THREE.MeshBasicMaterial({ color: 0x05080c, side: o.side }); if (n === 'lamp') return new THREE.MeshBasicMaterial({ color: 0x39434a });
  if (n === 'glow') return patch(new THREE.MeshBasicMaterial({ vertexColors: true }), 'f-glow' + alpha, (s) => swap(s, 'fragmentShader', '#include <color_fragment>', `diffuseColor.rgb*=vColor.rgb*${alpha ? 'vColor.a*8.' : '3.'}; diffuseColor.a=1.;`));
  if (n === 'beam') return patch(new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }), 'f-beam', (s) => swap(s, 'fragmentShader', '#include <color_fragment>', `diffuseColor.rgb*=vColor.rgb*${alpha ? 'vColor.a' : '.2'}*.5; diffuseColor.a=1.;`));
  if (n === 'glass') return new THREE.MeshStandardMaterial({ color: 0x9fc9bf, roughness: 0.06, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false });
  if (n.startsWith('leaf')) return new THREE.MeshStandardMaterial({ color: n === 'leafB' ? 0x7d6b41 : 0x9a8a52, roughness: 0.85, side: THREE.DoubleSide });
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0, side: o.side, lightMap: o.lightMap || null, lightMapIntensity: o.lightMapIntensity ?? 1 }); if (!alpha) return m;
  return patch(m, 'f-lit', (s) => {
    swap(s, 'fragmentShader', '#include <color_fragment>', 'float kA=vColor.a, kM=step(.42,kA)*(1.-step(.68,kA)), kP=step(.68,kA)*(1.-step(.9,kA)), kW=1.-step(.42,kA); diffuseColor.rgb*=vColor.rgb; diffuseColor.a=1.;');
    swap(s, 'fragmentShader', '#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(mix(.86,.38,kP),.34,kM),.1,kW);'); swap(s, 'fragmentShader', '#include <metalnessmap_fragment>', 'float metalnessFactor=kM*.85;');
  });
}

const lineMat = (color, bias) => patch(new THREE.MeshBasicMaterial({ color, wireframe: true, transparent: true, opacity: 0.38, toneMapped: false }), 'line' + bias, (s) => swap(s, 'vertexShader', '#include <project_vertex>', `#include <project_vertex>\n{ vec4 near=projectionMatrix*vec4(mvPosition.xyz*(1.-${bias}),1.); gl_Position.z=near.z/near.w*gl_Position.w; }`));
const inkMat = (w) => { const m = new THREE.MeshBasicMaterial({ color: 0x0b0d10, side: THREE.BackSide }), u = { value: w }; patch(m, 'ink', (s) => { s.uniforms.uInk = u; swap(s, 'vertexShader', '#include <common>', '#include <common>\nuniform float uInk;'); swap(s, 'vertexShader', '#include <project_vertex>', '#include <project_vertex>\n{ vec2 nn=(projectionMatrix*vec4(-transformedNormal,0.)).xy; float asp=projectionMatrix[1][1]/projectionMatrix[0][0]; nn.x*=asp; float l=length(nn); if(l>1e-5){ nn/=l; nn.x/=asp; gl_Position.xy+=nn*uInk*gl_Position.w; } }'); swap(s, 'vertexShader', '#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )', '#if 1'); }); m.userData.u = u; return m; };

/** 管理全場景的檢視材質與跟隨網格（線框、描邊、選取高亮）。 */
export class Shader {
  constructor() { this.orig = new WeakMap(); this.made = new Map(); this.twins = new THREE.Group(); this.twins.name = '檢視輔助'; this.pairs = []; this.owned = []; this.extras = []; this.trash = []; this.hot = new THREE.Group(); this.hotPairs = []; }
  original(mesh) { return this.orig.get(mesh) || mesh.material; }
  setOriginal(mesh, mat) { this.orig.set(mesh, mat); }
  apply(meshes, S) {
    this.release(); const mode = S.mode;
    for (const m of meshes) {
      if (!this.orig.has(m)) this.orig.set(m, m.material); const o = this.orig.get(m), g = m.geometry, key = [o.uuid, !!g.attributes.color, g.attributes.color?.itemSize, !!g.attributes.uv, !!g.attributes.uv1].join();
      if (!this.made.has(key)) { const d = derive(mode, o, g, S); if (d !== o) this.owned.push(d); this.made.set(key, d); } m.material = this.made.get(key);
    }
    if (mode === 'cwire' || S.wireOver) this.add(meshes, this.lm ??= lineMat(0x101418, 0.0015), () => true); if (mode === 'toon' && S.ink > 0) { this.im ??= inkMat(0); this.im.userData.u.value = S.ink / 1000; this.add(meshes, this.im, (m) => m.geometry.attributes.normal && !/outline/.test(this.original(m).name)); }
  }
  twin(m, mat) { const t = m.isSkinnedMesh ? new THREE.SkinnedMesh(m.geometry, mat) : new THREE.Mesh(m.geometry, mat); if (m.isSkinnedMesh) { t.bindMode = m.bindMode; t.bindMatrix.copy(m.bindMatrix); t.bindMatrixInverse.copy(m.bindMatrixInverse); t.skeleton = m.skeleton; } if (m.isInstancedMesh) { const i = new THREE.InstancedMesh(m.geometry, mat, m.count); i.instanceMatrix = m.instanceMatrix; i.frustumCulled = false; i.matrixAutoUpdate = false; return i; } t.morphTargetInfluences = m.morphTargetInfluences; t.morphTargetDictionary = m.morphTargetDictionary; t.frustumCulled = !m.isSkinnedMesh && !m.morphTargetInfluences; t.matrixAutoUpdate = false; return t; }
  add(meshes, mat, ok) { this.extras.push([mat, ok]); for (const m of meshes) { if (!ok(m)) continue; const t = this.twin(m, mat); this.twins.add(t); this.pairs.push([m, t]); } }
  highlight(meshes) { this.hot.clear(); this.hm ??= new THREE.MeshBasicMaterial({ color: 0xff5a36, transparent: true, opacity: 0.2, depthTest: false, depthWrite: false, toneMapped: false }); this.hotPairs = meshes.slice(0, 80).map((m) => { const t = this.twin(m, this.hm); this.hot.add(t); return [m, t]; }); }
  sync() { const shown = (o) => { while (o) { if (!o.visible) return false; o = o.parent; } return true; }; for (const l of [this.pairs, this.hotPairs]) for (const [m, t] of l) { t.visible = shown(m); t.matrix.copy(m.matrixWorld); if (t.isSkinnedMesh && t.bindMode === THREE.AttachedBindMode) t.bindMatrixInverse.copy(m.matrixWorld).invert(); t.matrixWorldNeedsUpdate = true; } }
  /** 舊材質等下一次畫完再丟：太早丟會讓著色器重新編譯，拉滑桿時就會卡。 */
  release() { this.twins.clear(); this.pairs = []; this.extras = []; this.trash.push(...this.owned); this.owned = []; this.made.clear(); }
  empty() { if (this.trash.length) { for (const m of this.trash) m.dispose(); this.trash = []; } }
  /** 還原原始材質，匯出前後使用。 */
  restore(meshes) { for (const m of meshes) if (this.orig.has(m)) m.material = this.orig.get(m); }
}
