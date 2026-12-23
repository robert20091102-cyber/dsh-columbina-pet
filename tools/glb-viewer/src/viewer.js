// 繪圖核心：場景、相機、光影、後製、點選與走動。介面只透過這裡操作畫面。
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { TransformControls } from 'three/examples/jsm/controls/TransformControls.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/examples/jsm/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { BokehPass } from 'three/examples/jsm/postprocessing/BokehPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { ENVS, EnvBank, dirOf } from './env.js';
import { Shader, isData } from './shade.js';

const DEF_SUN = ENVS.studio.sun[3], DEF_TONE = 'neutral';
const TONES = { neutral: 1, aces: 2, agx: 3, reinhard: 4, linear: 5 };
// 最後一道：色調映射、背景合成、調色、暗角。背景在這裡才合成，所以選什麼顏色就是什麼顏色。
const FINAL = {
  uniforms: { tDiffuse: { value: null }, toneMappingExposure: { value: 1 }, uTone: { value: 1 }, uA: { value: new THREE.Color() }, uB: { value: new THREE.Color() }, uClear: { value: 0 }, uSat: { value: 1 }, uCon: { value: 1 }, uVig: { value: 0 }, uGrain: { value: 0 } },
  vertexShader: 'precision highp float; uniform mat4 modelViewMatrix,projectionMatrix; attribute vec3 position; attribute vec2 uv; varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `precision highp float; uniform sampler2D tDiffuse; uniform int uTone; uniform vec3 uA,uB; uniform float uClear,uSat,uCon,uVig,uGrain; varying vec2 vUv;
    #include <tonemapping_pars_fragment>
    #include <colorspace_pars_fragment>
    vec3 T(vec3 c){ c=max(c,0.); if(uTone==1) return NeutralToneMapping(c); if(uTone==2) return ACESFilmicToneMapping(c); if(uTone==3) return AgXToneMapping(c); if(uTone==4) return ReinhardToneMapping(c); if(uTone==5) return LinearToneMapping(c); return clamp(c,0.,1.); }
    vec3 enc(vec3 c){ return sRGBTransferOETF(vec4(clamp(c,0.,1.),1.)).rgb; }
    void main(){
      vec4 t=texture2D(tDiffuse,vUv); float a=clamp(t.a,0.,1.); vec2 q=vUv-.5; float r=length(q*vec2(1.15,1.));
      vec3 bg=mix(uA,uB,smoothstep(.05,.85,r)); vec3 hi=T(t.rgb/max(a,.02)), glow=T(t.rgb)*pow(1.-a,4.);
      if(uClear>.5){ vec3 g=enc(glow); float ga=max(g.r,max(g.g,g.b)); gl_FragColor=vec4(enc(hi)*a+g*(1.-a), a+ga*(1.-a)); return; }
      vec3 c=mix(enc(bg+glow),enc(hi),a);
      c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,uSat); c=(c-.5)*uCon+.5; c*=1.-uVig*smoothstep(.25,.95,r);
      c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)*(uGrain*.12+.004); gl_FragColor=vec4(c,1.);
    }`,
};
const tmpBox = new THREE.Box3(), v1 = new THREE.Vector3(), v2 = new THREE.Vector3();
export const visibleUp = (o) => { while (o) { if (!o.visible) return false; o = o.parent; } return true; };

export class Viewer {
  constructor(canvas, S) {
    this.S = S; this.canvas = canvas;
    const R = (this.r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' }));
    R.setClearColor(0, 0); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.autoClear = false; R.info.autoReset = false; R.localClippingEnabled = false;
    this.scene = new THREE.Scene(); this.models = new THREE.Group(); this.models.name = 'models'; this.scene.add(this.models);
    this.over = new THREE.Scene(); this.shade = new Shader(); this.scene.add(this.shade.twins); this.over.add(this.shade.hot);
    this.persp = new THREE.PerspectiveCamera(35, 1, 0.01, 1000); this.persp.position.set(3, 2, 4); this.orthoCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 1000); this.cam = this.persp;
    this.orbit = new OrbitControls(this.cam, canvas); Object.assign(this.orbit, { enableDamping: true, dampingFactor: 0.12, zoomToCursor: true, minDistance: 1e-3, screenSpacePanning: true });
    this.orbit.addEventListener('change', () => this.touch(2)); this.orbit.addEventListener('start', () => { this.fly = null; });
    this.gizmo = new TransformControls(this.cam, canvas); this.gizmo.setSize(0.85); this.over.add(this.gizmo.getHelper()); this.gizmo.addEventListener('change', () => this.touch()); this.gizmo.addEventListener('dragging-changed', (e) => { this.orbit.enabled = !e.value && !this.walk; });
    this.env = new EnvBank(R); this.box = new THREE.Box3(new THREE.Vector3(-1, 0, -1), new THREE.Vector3(1, 2, 1)); this.size = 2; this.center = new THREE.Vector3(0, 1, 0);
    const L = (this.sun = new THREE.DirectionalLight(0xffffff, 2)); L.castShadow = true; L.shadow.mapSize.set(2048, 2048); L.shadow.radius = 4; this.scene.add(L, L.target);
    this.hemi = new THREE.HemisphereLight(0xffffff, 0xd6cfca, 0); this.scene.add(this.hemi);
    this.ground = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.32, depthWrite: false })); this.ground.receiveShadow = true; this.scene.add(this.ground);
    this.grid = new THREE.Group(); this.scene.add(this.grid); this.aids = new THREE.Group(); this.over.add(this.aids);
    this.selBox = new THREE.Box3Helper(new THREE.Box3(), 0xff5a36); this.selBox.visible = false; this.over.add(this.selBox);
    this.ray = new THREE.Raycaster(); this.clip = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 0); this.before = new Set(); this.after = new Set(); this.need = 4; this.slow = 0; this.scale = 1; this.last = performance.now();
    this.buildComposer(); new ResizeObserver(() => this.resize()).observe(canvas.parentElement); this.resize();
    canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); this.lost = true; }); canvas.addEventListener('webglcontextrestored', () => { this.lost = false; this.touch(4); });
    const loop = (t) => { requestAnimationFrame(loop); this.tick(t); }; requestAnimationFrame(loop);
  }
  get maxDpr() { return Math.min(devicePixelRatio || 1, 2); }
  buildComposer() {
    const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }); this.comp = new EffectComposer(this.r, rt);
    this.pRender = new RenderPass(this.scene, this.cam, null, new THREE.Color(0), 0); this.pAo = new GTAOPass(this.scene, this.cam, 4, 4);
    this.pBloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.3, 0.55, 0.95); Object.assign(this.pBloom.blendMaterial, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
    this.pDof = new BokehPass(this.scene, this.cam, { focus: 3, aperture: 0.002, maxblur: 0.012 }); this.pDof.materialBokeh.fragmentShader = this.pDof.materialBokeh.fragmentShader.replace(/gl_FragColor\.a\s*=\s*1\.0;/, '');
    this.pFinal = new ShaderPass(new THREE.RawShaderMaterial({ ...FINAL, uniforms: THREE.UniformsUtils.clone(FINAL.uniforms), depthTest: false, depthWrite: false }));
    for (const p of [this.pRender, this.pAo, this.pDof, this.pBloom, this.pFinal]) this.comp.addPass(p);
  }
  touch(n = 1) { this.need = Math.max(this.need, n); this.lastTouch = performance.now(); }
  resize(w, h, dpr) {
    const p = this.canvas.parentElement; this.w = w || p.clientWidth || 2; this.h = h || p.clientHeight || 2; this.r.setPixelRatio(1); const k = dpr || this.maxDpr * this.scale;
    this.r.setPixelRatio(k); this.r.setSize(this.w, this.h, false); this.comp.setPixelRatio(k); this.comp.setSize(this.w, this.h); this.lens(); this.touch(2);
  }
  lens() {
    const a = this.w / this.h, d = Math.max(this.size, 0.01), dist = this.cam.position.distanceTo(this.orbit.target); let near = this.walk ? 0.03 : Math.max(dist / 2000, Math.min(d / 500, dist / 50)), far = dist + d * 12;
    this.persp.aspect = a; this.persp.fov = this.S.fov; this.persp.near = near; this.persp.far = Math.max(far, near * 100); this.persp.updateProjectionMatrix();
    const o = this.orthoCam, hh = this.orthoH || d; o.top = hh / 2; o.bottom = -hh / 2; o.left = -hh * a / 2; o.right = hh * a / 2; o.near = -d * 8; o.far = d * 12 + dist; o.updateProjectionMatrix();
    for (const m of [this.pAo.gtaoMaterial, this.pAo.pdMaterial, this.pAo.depthRenderMaterial]) { if (m.defines && 'PERSPECTIVE_CAMERA' in m.defines) { const v = this.cam.isPerspectiveCamera ? 1 : 0; if (m.defines.PERSPECTIVE_CAMERA !== v) { m.defines.PERSPECTIVE_CAMERA = v; m.needsUpdate = true; } } const u = m.uniforms; if (u.cameraNear) { u.cameraNear.value = this.cam.near; u.cameraFar.value = this.cam.far; } }
    const B = this.pDof.uniforms; B.nearClip.value = this.cam.near; B.farClip.value = this.cam.far; B.aspect.value = a;
  }
  setOrtho(on) {
    if (on === !!this.cam.isOrthographicCamera) return; const dist = this.persp.position.distanceTo(this.orbit.target), from = this.cam, to = on ? this.orthoCam : this.persp;
    if (on) { this.orthoH = 2 * dist * Math.tan(this.persp.fov * Math.PI / 360); to.zoom = 1; to.position.copy(from.position); } else { const h = this.orthoH / this.orthoCam.zoom, d = h / 2 / Math.tan(this.persp.fov * Math.PI / 360); to.position.copy(from.position).sub(this.orbit.target).setLength(d).add(this.orbit.target); }
    to.quaternion.copy(from.quaternion); this.cam = to; this.orbit.object = to; this.gizmo.camera = to; for (const p of [this.pRender, this.pAo, this.pDof]) p.camera = to; this.lens(); this.orbit.update(); this.touch(3);
  }

  // ---- 場景範圍、燈光、輔助線 ----
  meshes(root = this.models) { const l = []; root.traverse((o) => { if (o.isMesh) l.push(o); }); return l; }
  boxOf(root, out = new THREE.Box3()) {
    out.makeEmpty(); root.updateWorldMatrix(true, true);
    root.traverse((o) => { if (!o.isMesh || !visibleUp(o)) return; if (o.isSkinnedMesh) { o.skeleton.update(); o.computeBoundingBox(); tmpBox.copy(o.boundingBox); } else if (o.isInstancedMesh) { o.computeBoundingBox(); tmpBox.copy(o.boundingBox); } else { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); tmpBox.copy(o.geometry.boundingBox); } if (!tmpBox.isEmpty()) out.union(tmpBox.applyMatrix4(o.matrixWorld)); }); return out;
  }
  measureScene() {
    this.boxOf(this.models, this.box); if (this.box.isEmpty()) this.box.set(new THREE.Vector3(-1, 0, -1), new THREE.Vector3(1, 2, 1)); this.size = this.box.getSize(v1).length() || 1; this.center = this.box.getCenter(new THREE.Vector3());
    const rad = Math.max(v1.x, v1.z), s = this.size; this.ground.position.set(this.center.x, this.box.min.y - s * 0.0008, this.center.z); this.ground.scale.setScalar(rad * 6 + s);
    this.pAo.updateGtaoMaterial({ radius: Math.min(s * 0.05, 1.2), distanceExponent: 1.4, thickness: Math.min(s * 0.05, 1), scale: 1, samples: 16, distanceFallOff: 1 }); this.pAo.updatePdMaterial?.({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 16 }); this.drawAids(); this.light(); this.lens(); this.touch(3);
  }
  drawAids() {
    const S = this.S, s = this.size; for (const g of [this.grid, this.aids]) { g.traverse((o) => { o.geometry?.dispose(); o.material?.dispose?.(); }); g.clear(); }
    if (S.grid) { const span = Math.max(this.box.max.x - this.box.min.x, this.box.max.z - this.box.min.z, 0.02) * 2, step = 10 ** Math.floor(Math.log10(span / 4)), n = Math.min(200, Math.ceil(span / step / 2) * 2); this.gridStep = step; const lum = new THREE.Color(S.bgA).getHSL({}).l, dark = lum < 0.5 || S.bg === 'env' && ENVS[S.env]?.sky[2] < '#5'; const col = dark ? 0xffffff : 0x000000;
      const mk = (count, size, op) => { const g = new THREE.GridHelper(size, count, col, col); g.material.transparent = true; g.material.opacity = op; g.material.depthWrite = false; g.position.set(Math.round(this.center.x / step) * step, this.box.min.y - s * 0.0004, Math.round(this.center.z / step) * step); return g; }; this.grid.add(mk(n, n * step, 0.1)); if (n >= 10) this.grid.add(mk(Math.ceil(n / 10) * 2, Math.ceil(n / 10) * 2 * step * 5, 0.13)); }
    if (S.axes) { const a = new THREE.AxesHelper(s * 0.25); a.material.toneMapped = false; this.aids.add(a); }
    if (S.bounds) this.aids.add(new THREE.Box3Helper(this.box.clone(), 0x2f8f83)); if (S.skeleton) this.models.children.forEach((m) => { const h = new THREE.SkeletonHelper(m); if (h.bones.length) { h.material.toneMapped = false; this.aids.add(h); } });
    if (S.human) { const m = new THREE.MeshBasicMaterial({ color: 0x3a6ea5, transparent: true, opacity: 0.6 }), g = new THREE.Group(), c = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 0.95, 6, 20), m), h = new THREE.Mesh(new THREE.SphereGeometry(0.12, 20, 14), m); c.position.y = 0.72; h.position.y = 1.58; g.add(c, h); g.position.set(this.box.min.x - 0.6, this.box.min.y, this.center.z); this.grid.add(g); }
  }
  light() {
    const S = this.S, E = ENVS[S.env], data = isData(S.mode), tex = this.env.get(S.env in ENVS ? S.env : this.env.hdr ? 'custom' : 'studio'), rot = S.envRot * Math.PI / 180;
    this.scene.environment = data ? null : tex; this.scene.environmentIntensity = S.envInt; this.scene.environmentRotation.set(0, rot, 0);
    const envBg = S.bg === 'env' && !data; this.scene.background = envBg ? (S.env === 'custom' && this.env.hdr) || tex : null; this.scene.backgroundRotation.set(0, rot, 0); this.scene.backgroundBlurriness = S.bgBlur; this.scene.backgroundIntensity = S.envInt;
    const L = this.sun, R = this.size * 0.62; L.visible = S.sun && !data; L.color.set(S.sunColor); const toon = S.mode === 'toon'; L.intensity = toon ? S.sunInt / DEF_SUN * Math.PI * 0.62 : S.sunInt; dirOf(S.sunAz + S.envRot, S.sunEl, v2); L.target.position.copy(this.center || v1.set(0, 0, 0)); L.position.copy(L.target.position).addScaledVector(v2, this.size * 1.5);
    const c = L.shadow.camera; c.left = c.bottom = -R; c.right = c.top = R; c.near = this.size * 0.2; c.far = this.size * 3; c.updateProjectionMatrix(); L.castShadow = S.shadow; L.shadow.normalBias = this.size * 0.0012; L.shadow.bias = -0.0002; L.shadow.radius = S.shadowSoft; const mp = this.r.capabilities.maxTextureSize >= 8192 && !this.low ? 4096 : 2048; if (L.shadow.mapSize.x !== mp) { L.shadow.mapSize.set(mp, mp); L.shadow.map?.dispose(); L.shadow.map = null; }
    this.ground.visible = S.shadow && S.sun && S.ground && !data; this.ground.material.opacity = 0.42; this.hemi.intensity = toon ? Math.PI * 0.42 * S.envInt : 0; // 三渲二：受光面剛好是貼圖原色，陰影約八成亮
    const F = this.pFinal.uniforms; F.uTone.value = data || (toon && S.tone === DEF_TONE) ? 0 : TONES[S.tone] || 1; F.toneMappingExposure.value = S.exposure; F.uA.value.set(S.bgA); F.uB.value.set(S.bg === 'flat' ? S.bgA : S.bgB); F.uSat.value = data ? 1 : S.sat; F.uCon.value = data ? 1 : S.con; F.uVig.value = data ? 0 : S.vig; F.uGrain.value = data ? 0 : S.grain;
    this.pAo.blendIntensity = S.ao; this.pBloom.strength = S.bloom; this.pBloom.enabled = S.bloom > 0.001 && !data; this.pDof.enabled = S.dof > 0 && !data && this.cam.isPerspectiveCamera; this.data = data; this.touch(2);
  }
  applyMode() { this.shade.apply(this.meshes(), this.S); this.meshes().forEach((m) => { const o = this.shade.original(m), clear = m.material.transparent || /^(beam|glass)/.test(o.name); m.castShadow = !clear; m.receiveShadow = !clear; }); this.applyClip(); this.light(); this.drawAids(); }
  applyClip() {
    const S = this.S, on = S.clip !== 'off'; if (on) { const k = S.clip, sgn = S.clipFlip ? 1 : -1, at = this.box.min[k] + (this.box.max[k] - this.box.min[k]) * S.clipAt; this.clip.normal.set(0, 0, 0)[k] = sgn; this.clip.constant = -sgn * at; this.planes = [this.clip]; }
    // 只切模型和它的影子，地面與格線保持完整
    const P = on ? this.planes : null; this.r.localClippingEnabled = on; const set = (m) => { if (m) { m.clippingPlanes = P; m.clipShadows = on; } };
    for (const o of this.meshes()) { set(o.material); set(o.customDepthMaterial); } for (const t of [...this.shade.twins.children, ...this.shade.hot.children]) set(t.material); set(this.pAo.normalMaterial); set(this.pDof._materialDepth); this.touch(2);
  }

  // ---- 相機 ----
  fit(box = this.box, dir, instant) {
    const c = box.getCenter(new THREE.Vector3()), s = box.getSize(new THREE.Vector3()), rad = Math.max(s.length() / 2, 1e-4), f = this.S.fov * Math.PI / 360, a = this.w / this.h, d = dir ? dir.clone().normalize() : this.cam.position.clone().sub(this.orbit.target).normalize();
    // 依實際投影的八個角算距離，扁長的模型才不會縮成一小條
    const up = Math.abs(d.y) > 0.99 ? new THREE.Vector3(0, 0, -1) : new THREE.Vector3(0, 1, 0), x = new THREE.Vector3().crossVectors(up, d).normalize(), y = new THREE.Vector3().crossVectors(d, x); let dist = 0, hh = 0;
    for (let i = 0; i < 8; i++) { const p = new THREE.Vector3(i & 1 ? s.x : -s.x, i & 2 ? s.y : -s.y, i & 4 ? s.z : -s.z).multiplyScalar(0.5), px = Math.abs(p.dot(x)), py = Math.abs(p.dot(y)), pz = p.dot(d); dist = Math.max(dist, pz + py / Math.tan(f), pz + px / (Math.tan(f) * a)); hh = Math.max(hh, py, px / a); }
    const to = { pos: c.clone().addScaledVector(d, Math.max(dist * 1.14, rad * 0.2)), target: c }; if (this.cam.isOrthographicCamera) { this.orthoH = hh * 2.25; this.cam.zoom = 1; } this.go(to, instant);
  }
  go(to, instant) { if (this.walk) return; if (instant || matchMedia('(prefers-reduced-motion:reduce)').matches) { this.cam.position.copy(to.pos); this.orbit.target.copy(to.target); this.lens(); this.orbit.update(); this.touch(3); } else { this.fly = { t: 0, p0: this.cam.position.clone(), t0: this.orbit.target.clone(), ...to }; this.touch(); } }
  /** 專案的角色和舊版 VRM 正面朝 -Z，和 glTF 慣例相反，所以視圖方向要跟著轉。 */
  dir(x, y, z) { const k = this.flip ? -1 : 1; return new THREE.Vector3(x * k, y, z * k); }
  view(name) { const d = { front: [0, 0, 1], back: [0, 0, -1], left: [-1, 0, 0], right: [1, 0, 0], top: [0, 1, 0.0001], bottom: [0, -1, 0.0001], iso: [0.62, 0.36, 0.78] }[name]; this.fit(this.focusBox?.() || this.box, this.dir(...d)); }

  // ---- 點選 ----
  ndc(e) { const b = this.canvas.getBoundingClientRect(); return new THREE.Vector2(((e.clientX - b.left) / b.width) * 2 - 1, -((e.clientY - b.top) / b.height) * 2 + 1); }
  hit(ndc, root = this.models) { this.ray.setFromCamera(ndc, this.cam); return this.cast(root)[0]; }
  cast(root = this.models) {
    const list = []; root.traverseVisible((o) => { if (o.isMesh) { if (o.isSkinnedMesh) o.computeBoundingSphere(); list.push(o); } }); const P = this.planes && this.S.clip !== 'off' ? this.planes[0] : null;
    return this.ray.intersectObjects(list, false).filter((h) => !P || P.distanceToPoint(h.point) >= 0);
  }
  project(p) { v1.copy(p).project(this.cam); return { x: (v1.x * 0.5 + 0.5) * this.w, y: (-v1.y * 0.5 + 0.5) * this.h, on: v1.z < 1 && v1.z > -1 }; }

  // ---- 走動模式 ----
  startWalk(at) {
    this.setOrtho(false); this.saved ??= { pos: this.cam.position.clone(), target: this.orbit.target.clone() }; const p = at || this.floorNear(); const dir = this.center.clone().sub(p).setY(0); if (dir.lengthSq() < 0.5) dir.set(0, 0, -1);
    this.walk = { pos: p.clone().add(v1.set(0, this.S.eye, 0)), yaw: this.walk?.yaw ?? Math.atan2(-dir.x, -dir.z), pitch: this.walk?.pitch ?? 0, keys: new Set(), stick: { x: 0, y: 0 }, vel: new THREE.Vector3(), next: 0 }; this.orbit.enabled = false; this.fly = null; this.lens(); this.touch(3);
  }
  floorNear() {
    // 小東西站在外面看，建築才走進去
    const b = this.box, k = this.flip ? -1 : 1, wx = b.max.x - b.min.x, wz = b.max.z - b.min.z, out = new THREE.Vector3(this.center.x, b.min.y, (this.flip ? b.min.z : b.max.z) + k * Math.max(2, wx * 0.5)); if (Math.min(wx, wz) < 3) return out; const ys = b.min.y + Math.min(2.2, (b.max.y - b.min.y) * 0.9); for (const [fx, fz] of [[0.5, 0.88], [0.5, 0.5], [0.3, 0.7], [0.7, 0.3], [0.15, 0.5]]) { const p = new THREE.Vector3(b.min.x + (b.max.x - b.min.x) * fx, ys, b.min.z + (b.max.z - b.min.z) * fz), f = this.floor(p, 4); if (f != null && f < ys - this.S.eye * 0.8 && this.roomy(p.setY(f))) return p; } return out;
  }
  /** 四周都有空間才適合站進去，避免一開始就卡在機器裡。 */
  roomy(p) { const o = p.clone().setY(p.y + this.S.eye * 0.7); this.ray.far = 0.9; let ok = true; for (let i = 0; i < 8 && ok; i++) { this.ray.set(o, new THREE.Vector3(Math.sin(i * Math.PI / 4), 0, Math.cos(i * Math.PI / 4))); if (this.cast().length) ok = false; } this.ray.far = Infinity; return ok; }
  floor(p, far) { this.ray.set(p, v2.set(0, -1, 0)); this.ray.far = far; const h = this.cast()[0]; this.ray.far = Infinity; return h ? h.point.y : null; }
  stopWalk() { if (!this.walk) return; this.walk = null; this.orbit.enabled = true; if (this.saved) { this.cam.position.copy(this.saved.pos); this.orbit.target.copy(this.saved.target); this.saved = null; } this.lens(); this.orbit.update(); this.touch(3); }
  stepWalk(dt, t) {
    const W = this.walk, k = W.keys, f = (k.has('w') ? 1 : 0) - (k.has('s') ? 1 : 0) - W.stick.y, s = (k.has('d') ? 1 : 0) - (k.has('a') ? 1 : 0) + W.stick.x, u = (k.has('e') ? 1 : 0) - (k.has('q') ? 1 : 0), sp = this.S.walkSpeed * (k.has('shift') ? 2.4 : 1);
    const cy = Math.cos(W.yaw), sy = Math.sin(W.yaw), want = v1.set(s * cy - f * sy, 0, -s * sy - f * cy); if (want.lengthSq() > 1) want.normalize(); if (this.S.flyMode) want.y = u + f * Math.sin(W.pitch); W.vel.lerp(want.multiplyScalar(sp), Math.min(1, dt * 10)); if (W.vel.lengthSq() < 1e-5) W.vel.set(0, 0, 0);
    if (W.vel.lengthSq()) { const step = W.vel.clone().multiplyScalar(dt); if (!this.S.flyMode && this.S.walls) for (const ax of ['x', 'z']) { if (!step[ax]) continue; this.ray.set(v2.copy(W.pos).setY(W.pos.y - this.S.eye * 0.45), new THREE.Vector3(ax === 'x' ? Math.sign(step.x) : 0, 0, ax === 'z' ? Math.sign(step.z) : 0)); this.ray.far = 0.32 + Math.abs(step[ax]); if (this.cast().length) { step[ax] = 0; W.vel[ax] = 0; } this.ray.far = Infinity; } W.pos.add(step); this.touch(); }
    if (!this.S.flyMode && t > W.next) { W.next = t + 90; const y = this.floor(v2.clone().copy(W.pos).add({ x: 0, y: 0.1, z: 0 }), this.S.eye + 6); W.goal = y == null ? W.pos.y : y + this.S.eye; } if (!this.S.flyMode && W.goal != null && Math.abs(W.goal - W.pos.y) > 1e-3) { W.pos.y += (W.goal - W.pos.y) * Math.min(1, dt * 9); this.touch(); }
    this.cam.position.copy(W.pos); this.cam.rotation.set(W.pitch, W.yaw, 0, 'YXZ'); this.orbit.target.copy(W.pos).add(v1.set(0, 0, -1).applyQuaternion(this.cam.quaternion));
  }

  // ---- 主迴圈：畫面沒有變化就不重畫 ----
  tick(t) {
    const dt = Math.min(0.1, (t - this.last) / 1000), S = this.S, spin = S.spin && !this.walk && !this.hold; this.last = t; if (this.lost || this.busy) return;
    if (this.fly) { const F = this.fly; F.t = Math.min(1, F.t + dt / 0.45); const e = 1 - (1 - F.t) ** 3; this.cam.position.lerpVectors(F.p0, F.pos, e); this.orbit.target.lerpVectors(F.t0, F.target, e); this.lens(); if (F.t >= 1) this.fly = null; this.touch(); }
    this.orbit.autoRotate = spin; this.orbit.autoRotateSpeed = S.spinSpeed; if (this.walk) this.stepWalk(dt, t); else this.orbit.update(dt); for (const f of this.before) if (f(dt)) this.touch();
    const moving = t - (this.lastTouch || 0) < 220 || spin; if (!moving && this.scale < 1) { this.scale = 1; this.resize(); this.need = 1; } if (this.need <= 0) return; this.need--;
    this.draw(); const cost = performance.now() - t; if (moving && dt < 0.1) { this.slow = this.slow * 0.9 + dt * 0.1; if (this.slow > 0.045 && this.scale === 1) { this.scale = 0.6; this.resize(); } } this.frame = dt; this.cost = cost;
  }
  draw(clear = false, overlay = true) {
    const dist = this.cam.position.distanceTo(this.orbit.target); if (Math.abs(dist - (this.lensAt || 0)) > dist * 0.08) { this.lensAt = dist; this.lens(); }
    this.scene.updateMatrixWorld(); this.shade.sync(); this.pAo.enabled = this.S.ao > 0.01 && !this.data && this.scale === 1 && !this.noAo; if (this.pDof.enabled) { const U = this.pDof.uniforms; U.focus.value = this.focus ? this.cam.position.distanceTo(this.focus) : dist; U.aperture.value = this.S.dof * 0.004 / Math.max(0.2, this.size) * 4; U.maxblur.value = 0.012 * Math.min(1, this.S.dof); }
    this.pFinal.uniforms.uClear.value = clear ? 1 : 0; this.r.info.reset(); this.r.setRenderTarget(null); this.r.clear(); this.comp.render(); this.stats = { calls: this.r.info.render.calls, tris: this.r.info.render.triangles };
    if (overlay) { this.r.setRenderTarget(null); this.r.clearDepth(); this.r.render(this.over, this.cam); } for (const f of this.after) f();
  }
}
