// 3D 檢視器：載入 PMX/PMD、三種渲染風格（MMD 原版 / 三渲二 / 平面 2D）、待機動作、物理、VMD 動作。
import * as THREE from 'three';
import { MMDLoader } from 'three/examples/jsm/loaders/MMDLoader.js';
import { MMDAnimationHelper } from 'three/examples/jsm/animation/MMDAnimationHelper.js';
import { MMDPhysics } from 'three/examples/jsm/animation/MMDPhysics.js';
import { preparePhysicsWorker, PhysicsWorker } from './physics-client.js';
import { patchRigidBodies, PhysicsTuner, PenetrationGuard } from './physics-tune.js';
import { OutlineEffect } from 'three/examples/jsm/effects/OutlineEffect.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { createResolver, dirname } from './vfs.js';
import { ACTIONS, STATES, legStance, JUMP } from './actions.js';
import { NORMAL_STATES, NORMAL_ACTIONS, normalLegs, normalArms } from './normal-motion.js';
import * as stance from './stance.js';
import { Ripples } from './ripple.js';

// MMD 的 toon 貼圖是彩色的（膚色陰影偏粉等），three.js 預設只取 R 通道；改成取 RGB 更接近 MMD 原版效果。
THREE.ShaderChunk.gradientmap_pars_fragment = THREE.ShaderChunk.gradientmap_pars_fragment.replace(
  'return vec3( texture2D( gradientMap, coord ).r );',
  'return texture2D( gradientMap, coord ).rgb;'
);

function rampTexture(stops) {
  // stops: [[位置 0..1, [r,g,b] 0..255], ...]，以最近點取樣形成色階
  const w = 64;
  const data = new Uint8Array(w * 4);
  for (let i = 0; i < w; i++) {
    const x = i / (w - 1);
    let c = stops[0][1];
    for (const [pos, col] of stops) if (x >= pos) c = col;
    data.set([c[0], c[1], c[2], 255], i * 4);
  }
  const t = new THREE.DataTexture(data, w, 1, THREE.RGBAFormat);
  t.magFilter = t.minFilter = THREE.NearestFilter;
  t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true;
  return t;
}
// 三渲二：硬邊兩階明暗，陰影帶一點冷紫色調（動畫賽璐珞風）
const CEL_RAMP = rampTexture([[0, [188, 175, 216]], [0.52, [255, 255, 255]]]);
// 平面 2D：完全不受光
const FLAT_RAMP = rampTexture([[0, [255, 255, 255]]]);

const STYLE = {
  mmd: { ramp: null, outline: 1.0, specular: true, fov: 30, ambient: 2.1, direct: 2.3 },
  cel: { ramp: CEL_RAMP, outline: 1.6, specular: false, fov: 30, ambient: 2.6, direct: 2.4 },
  flat: { ramp: FLAT_RAMP, outline: 2.4, specular: false, fov: 6, ambient: 3.2, direct: 1.8 },
};

const EXPRESSIONS = [
  ['笑い', 'あ'], ['にこり', 'ω'], ['ウィンク', 'にやり'], ['びっくり', 'お'], ['なごみ', 'ω'], ['ウィンク右', 'い'],
];

/**
 * AnimationMixer 只在數值「有變化」時才寫回骨骼；我們每格會先把骨骼重設成基準姿勢，
 * 所以要強制把混合結果寫回去（靜止的影格 / dt=0 時也一樣）。
 */
function forceApply(mixer) {
  const k = mixer._accuIndex;
  const list = mixer._bindings;
  for (let i = 0, n = mixer._nActiveBindings; i < n; i++) {
    const pm = list[i];
    pm.binding.setValue(pm.buffer, k * pm.valueSize + pm.valueSize);
  }
}

/**
 * 閉眼版本的模型（檔名含「闭眼 / 閉眼」）：眼睛本來就是閉著的，而「まばたき」「びっくり」
 * 「じと目」「怒り目」「悲しむ」「ウィンク２」等眼部表情在這種模型上反而會把眼睛打開。
 * 回傳要強制歸零的表情索引；只保留會讓眼睛維持閉著的眼部表情。
 */
const CLOSED_EYE_RE = /闭眼|閉眼|閉じ目|目閉じ|closed[ _-]?eyes?/i;
const CLOSED_EYE_OK = new Set(['笑い', 'ウィンク', 'ウィンク右', 'なごみ', 'なごみ左', 'なごみ右', '眼角上', '眼角下', '下眼上', 'はぅ', 'はちゅ目']);
const EYE_OPENERS = ['まばたき', 'びっくり', 'じと目', 'ジト目', '怒り目', '悲しむ', 'ウィンク２', 'ウィンク２右', 'キリッ', '瞳小', '瞳大', '星目', 'はぁと', '白目'];
function closedEyeLock(pmxPath, dict, panels) {
  const name = String(pmxPath || '').split('/').pop();
  if (!CLOSED_EYE_RE.test(name)) return null;
  const idx = new Set();
  for (const [n, i] of Object.entries(dict)) {
    if ((panels[n] === 2 && !CLOSED_EYE_OK.has(n)) || EYE_OPENERS.includes(n)) idx.add(i);
  }
  return idx.size ? [...idx] : null;
}

const _fv = new THREE.Vector3();

/**
 * 表情改在 CPU 上套用（效能最佳化）：three.js 會把所有表情做成「頂點數 × 表情數」的浮點貼圖，
 * 頂點著色器每個頂點、每次繪製（含描邊）都要跑過全部表情——這個模型是 5.6 萬頂點 × 62 個表情，
 * 約 55MB 顯示記憶體。實際上每個表情只動到臉上少數頂點，所以改成只記錄有變動的頂點，
 * 表情數值改變時才更新那些頂點並上傳一小段位置資料。
 */
function setupCpuMorphs(mesh) {
  const g = mesh.geometry;
  const list = g.morphAttributes.position;
  if (!list || !list.length) return null;
  const pos = g.attributes.position;
  const base = pos.array.slice();
  const rel = g.morphTargetsRelative;
  const morphs = list.map((attr) => {
    const a = attr.array;
    const idx = [];
    const d = [];
    for (let v = 0, n = pos.count; v < n; v++) {
      const o = v * 3;
      const dx = rel ? a[o] : a[o] - base[o];
      const dy = rel ? a[o + 1] : a[o + 1] - base[o + 1];
      const dz = rel ? a[o + 2] : a[o + 2] - base[o + 2];
      if (Math.abs(dx) + Math.abs(dy) + Math.abs(dz) > 1e-6) { idx.push(v); d.push(dx, dy, dz); }
    }
    return { idx: Uint32Array.from(idx), d: Float32Array.from(d), lo: idx.length ? idx[0] : 0, hi: idx.length ? idx[idx.length - 1] : -1 };
  });
  // 不再交給 GPU：沒有 morphAttributes 就不會產生表情貼圖與著色器迴圈
  delete g.morphAttributes.position;
  delete g.morphAttributes.normal;
  return { morphs, base, cur: new Float32Array(list.length), touched: new Set() };
}

function applyCpuMorphs(mesh, st) {
  const inf = mesh.morphTargetInfluences;
  const pos = mesh.geometry.attributes.position;
  const p = pos.array;
  let lo = Infinity, hi = -1, any = false;
  for (let i = 0; i < st.cur.length; i++) {
    const w = inf[i] || 0;
    if (w !== 0) any = true;
    const dw = w - st.cur[i];
    if (dw === 0) continue;
    st.cur[i] = w;
    const m = st.morphs[i];
    if (!m.idx.length) continue;
    const { idx, d } = m;
    for (let k = 0; k < idx.length; k++) {
      const o = idx[k] * 3, q = k * 3;
      p[o] += dw * d[q]; p[o + 1] += dw * d[q + 1]; p[o + 2] += dw * d[q + 2];
    }
    st.touched.add(i);
    if (m.lo < lo) lo = m.lo;
    if (m.hi > hi) hi = m.hi;
  }
  // 全部表情歸零時，把動過的頂點精確還原，避免浮點誤差累積
  if (!any && st.touched.size) {
    for (const i of st.touched) {
      const m = st.morphs[i];
      for (let k = 0; k < m.idx.length; k++) {
        const o = m.idx[k] * 3;
        p[o] = st.base[o]; p[o + 1] = st.base[o + 1]; p[o + 2] = st.base[o + 2];
      }
      if (m.lo < lo) lo = m.lo;
      if (m.hi > hi) hi = m.hi;
    }
    st.touched.clear();
  }
  if (hi < 0) return;
  pos.clearUpdateRanges();
  pos.addUpdateRange(lo * 3, (hi - lo + 1) * 3);
  pos.needsUpdate = true;
}

export class Viewer {
  constructor(canvas, { mode = 'app', onStatus = () => { } } = {}) {
    this.mode = mode;
    this.onStatus = onStatus;
    this.canvas = canvas;
    this.renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, premultipliedAlpha: true });
    this.renderer.setClearColor(0x000000, 0);
    this.renderer.setPixelRatio(this.pixelRatioFor('medium'));
    this.effect = new OutlineEffect(this.renderer);
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(30, 1, 0.5, 2000);
    this.ambient = new THREE.AmbientLight(0xaaaaaa, 3);
    this.light = new THREE.DirectionalLight(0xffffff, 3);
    this.light.position.set(-1, 1.2, 1.6).normalize();
    this.scene.add(this.ambient, this.light);
    this.rig = new THREE.Group(); // 拖曳桌寵時整體平移，讓物理（頭髮、裙擺）產生甩動
    this.scene.add(this.rig);
    this.ripples = new Ripples(this.scene); // 腳尖點地時的漣漪

    this.settings = { style: 'mmd', outline: true, outlineScale: 0.2, physics: true, fps: 60, quality: 'medium' };
    this.phys = null; // 物理（Worker 或主執行緒備援）
    this.mesh = null;
    this.helper = null;
    this.clock = new THREE.Clock();
    this.time = 0;
    this.paused = false;
    this.motionPaused = false; // App 的「暫停動作」：姿勢與物理停住，畫面、視角照常
    this.onPauseChange = null;
    this.lastFrame = 0;

    // 待機動畫狀態
    this.look = new THREE.Vector2(); // 頭部朝向（目前值）
    this.lookTarget = new THREE.Vector2();
    this.nextLook = 2;
    this.nextBlink = 2;
    this.blinkT = -1;
    this.react = null; // 點擊反應 {t, expr, mouth}
    this.lean = 0;
    this.dragVel = new THREE.Vector2();
    this.rigPending = new THREE.Vector2(); // 拖曳 / 甩動要讓模型在物理世界裡移動的量（每格限速後套用）
    this.rigVel = new THREE.Vector2(); // 模型在物理世界裡實際的移動速度（限制加速度）
    this.calmT = 0; // 靜止（沒被拖、沒在飛）的時間：用來檢查頭髮是否纏住
    this.untangle = { t: 0, tries: 0 };
    this.airMove = new THREE.Vector2(); // 這一格累積的移動（世界單位）
    this.airVel = new THREE.Vector2(); // 平滑後的移動速度 → 空氣阻力
    this.morphOverrides = {};
    this.action = null; // 內建動作 {key, t}
    this.state = null; // 持續狀態 {name, t, dir}
    this.stateFade = null; // 剛結束、正在淡出的狀態
    this.faceYaw = 0;
    this.faceYawV = 0;
    this.turnTime = 0.8; // 散步轉身所需秒數
    this.onActionEnd = null;
    // VMD 動作：base = 循環的待機動作（可無），top = 一次性的手勢動作；都以權重和程序姿勢混合
    this.base = null;
    this.top = null;
    this.freeze = null; // 切換動作瞬間凍結的姿勢，短時間內淡出（避免跳格）
    this.clipCache = new Map();
    this.standClip = null;
    this.stanceStyle = true; // 哥倫比婭風格待機（雙手垂在兩側、踮腳）；false = 普通角色（normal-motion.js）
    this.stanceLib = stance; // 方便除錯 / 調整
    this.anchor = null;
    this.legW = 0; // 踮腳站姿的權重
    this.gravity = 1; // 物理重力倍率
    this.walkFloat = true; // 走路時兩步之間浮起
    this.modelName = '';

    if (mode === 'app') {
      this.controls = new OrbitControls(this.camera, canvas);
      this.controls.enableDamping = true;
      this.controls.dampingFactor = 0.12;
      this.controls.enablePan = true;
    }
    this._resize = () => this.resize();
    window.addEventListener('resize', this._resize);
    // 版面改變（設定面板改成左右排列、收合）時畫布大小會變，視窗大小不一定變
    if (window.ResizeObserver) new ResizeObserver(() => this.resize()).observe(canvas);
    document.addEventListener('visibilitychange', () => { this.paused = document.hidden; if (!this.paused) this.clock.getDelta(); });
    this.resize();
    const loop = (now) => { requestAnimationFrame(loop); this.frame(now); };
    requestAnimationFrame(loop);
  }

  /** 底部被面板遮住的高度（px）：把畫面中心往上移，讓角色不被擋住 */
  setInset(px) {
    if (Math.abs((this.inset || 0) - px) < 1) return;
    this.inset = px;
    this.updateProjection(); // 只改鏡頭，不重建畫布（面板動畫時才不會卡）
  }

  /** 畫質：限制裝置像素比（越低越順） */
  pixelRatioFor(q) {
    const caps = this.mode === 'pet' ? { high: 3, medium: 2, low: 1.5 } : { high: 2.5, medium: 1.5, low: 1 };
    return Math.min(window.devicePixelRatio || 1, caps[q] || caps.medium);
  }

  resize() {
    const w = this.canvas.clientWidth || window.innerWidth;
    const h = this.canvas.clientHeight || window.innerHeight;
    this.renderer.setSize(w, h, false);
    this.updateProjection();
  }

  updateProjection() {
    const w = this.canvas.clientWidth || window.innerWidth;
    const h = this.canvas.clientHeight || window.innerHeight;
    this.camera.aspect = w / h;
    this.applyViewOffset(w, h);
    if (this.mesh) this.frameCamera(false);
  }

  applyViewOffset(w = this.canvas.clientWidth || window.innerWidth, h = this.canvas.clientHeight || window.innerHeight) {
    const sh = this.viewShift;
    // 被面板擋住時：縮小畫面讓角色完整落在可見區域，並把中心往上移
    if (this.inset) {
      this.camera.zoom = Math.max(0.3, (h - this.inset) / h);
      this.camera.setViewOffset(w, h, 0, this.inset / 2, w, h);
    } else if (sh && (sh.x || sh.y)) {
      this.camera.zoom = 1;
      this.camera.setViewOffset(w, h, -sh.x, -sh.y, w, h);
    } else {
      this.camera.zoom = 1;
      this.camera.clearViewOffset();
    }
    this.camera.updateProjectionMatrix();
  }

  /**
   * 桌寵：把模型在視窗裡平移 (x, y)（CSS px）。視窗不能移出螢幕時，
   * 超出的距離由這裡把模型往外移著畫，看起來和視窗移出螢幕一樣。
   */
  setViewShift(x, y) {
    const sh = this.viewShift || (this.viewShift = { x: 0, y: 0 });
    if (Math.abs(sh.x - x) < 0.01 && Math.abs(sh.y - y) < 0.01) return;
    sh.x = x; sh.y = y;
    this.applyViewOffset();
  }

  /** App：縮放（k < 1 拉近、> 1 拉遠），以目前注視點為中心 */
  zoomView(k) {
    const c = this.controls;
    if (!c || !this.mesh) return;
    const off = this.camera.position.clone().sub(c.target);
    const base = this.camDist || off.length();
    off.setLength(THREE.MathUtils.clamp(off.length() * k, base * 0.06, base * 6));
    this.camera.position.copy(c.target).add(off);
    c.userMoved = true;
    c.update();
  }

  /** App：把整個模型在畫面上移動（dx 往右、dy 往上為正，單位 = 畫面高度的比例） */
  panView(dx, dy) {
    const c = this.controls;
    if (!c || !this.mesh) return;
    const dist = this.camera.position.distanceTo(c.target);
    const viewH = 2 * dist * Math.tan(THREE.MathUtils.degToRad(this.camera.fov) / 2) / (this.camera.zoom || 1);
    this.camera.updateMatrixWorld();
    const right = new THREE.Vector3().setFromMatrixColumn(this.camera.matrixWorld, 0);
    const up = new THREE.Vector3().setFromMatrixColumn(this.camera.matrixWorld, 1);
    // 模型往右 = 鏡頭往左
    const move = right.multiplyScalar(-dx * viewH).add(up.multiplyScalar(-dy * viewH));
    this.camera.position.add(move);
    c.target.add(move);
    c.userMoved = true;
    c.update();
  }

  // ------------------------------------------------------------ 載入

  /**
   * @param {Record<string, Blob>} files 模型所有檔案
   * @param {string} pmxPath 模型檔路徑
   */
  async load(files, pmxPath) {
    this.unload();
    const resolver = createResolver(files);
    this.resolver = resolver;
    const manager = new THREE.LoadingManager();
    manager.setURLModifier((u) => resolver.resolve(u));
    const loader = new MMDLoader(manager);
    const dir = dirname(pmxPath);
    loader.setResourcePath('vfs:' + (dir ? dir + '/' : ''));
    this.onStatus('解析模型…');
    // 攔截解析結果，取得表情面板分類等 MMDLoader 沒保留的資訊
    let parsed = null;
    const build = loader.meshBuilder.build.bind(loader.meshBuilder);
    loader.meshBuilder.build = (data, ...rest) => { parsed = data; return build(data, ...rest); };
    const mesh = await new Promise((res, rej) => loader.load('vfs:' + pmxPath, res, undefined, rej));
    this.morphPanels = {};
    for (const m of (parsed && parsed.morphs) || []) this.morphPanels[m.name] = m.panel ?? m.type ?? 4;
    const matMorphDefs = ((parsed && parsed.morphs) || []).filter((m) => m.type === 8);
    const meta = (parsed && parsed.metadata) || {};
    this.modelName = [meta.modelName, meta.englishModelName].filter(Boolean).join(' / ');
    parsed = null;
    this.loader = loader;
    await waitTextures(mesh);
    mesh.castShadow = false;
    this.mesh = mesh;
    this.rig.add(mesh);

    // 記錄原始材質參數（切換風格時還原）
    for (const m of this.materials()) {
      m.userData.orig = {
        gradientMap: m.gradientMap,
        specular: m.specular ? m.specular.clone() : null,
        outline: m.userData.outlineParameters ? { ...m.userData.outlineParameters } : null,
      };
    }

    // 骨骼：把 T/A 字形的手臂放下，作為待機基準姿勢
    this.bones = mesh.skeleton.bones;
    this.boneByName = {};
    for (const b of this.bones) this.boneByName[b.name] = b;
    mesh.pose();
    mesh.updateMatrixWorld(true);
    this.restPose = this.bones.map((b) => [b.position.clone(), b.quaternion.clone()]);
    this.relaxArms();
    this.basePose = this.bones.map((b) => [b.position.clone(), b.quaternion.clone()]);
    this.snapA = this.makeSnap();
    this.snapB = this.makeSnap();
    this.poser = this.makePoser();
    this.morphCount = mesh.morphTargetInfluences ? mesh.morphTargetInfluences.length : 0;
    this.cpuMorph = setupCpuMorphs(mesh);
    this.morphDict = mesh.morphTargetDictionary || {};
    // PMX 材質表情（例如「Mask Off」摘眼罩、「shoes off」脫鞋）：three.js 不支援，自己套用透明度
    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    this.matMorphs = matMorphDefs.map((m) => ({
      i: this.morphDict[m.name],
      els: m.elements.filter((e) => e.index >= 0 && mats[e.index]).map((e) => ({ mat: mats[e.index], add: e.type === 1, a: e.diffuse[3] })),
    })).filter((m) => m.i !== undefined && m.els.length);
    for (const mm of this.matMorphs) for (const e of mm.els) {
      e.mat.userData.baseOpacity ??= e.mat.opacity;
      e.mat.userData.baseTransparent ??= e.mat.transparent;
    }
    this.eyeLock = closedEyeLock(pmxPath, this.morphDict, this.morphPanels);
    this.modelPath = pmxPath;

    // IK / 付與親 求解器（物理另外處理）
    this.helper = new MMDAnimationHelper({ afterglow: 0 });
    this._legIdx = null;
    this.helper.add(mesh, { physics: false });
    this.objects = this.helper.objects.get(mesh);
    this.clipCache = new Map();
    // 身高要在擺基準姿勢之前量好（手的位置以身高比例計算；之前會沿用上一個模型的值或是空的）
    mesh.geometry.computeBoundingBox();
    this.modelHeight = mesh.geometry.boundingBox.getSize(new THREE.Vector3()).y;
    this.setStandPose(this.standClip, false);
    this.applyBase();
    mesh.updateMatrixWorld(true);
    // 物理在背景建立，不阻塞畫面
    if (mesh.geometry.userData.MMD.rigidBodies.length) this.startPhysics(mesh);

    this.applyStyle();
    this.frameCamera(true);
    this.onStatus('');
    return { missing: [...resolver.missing], morphs: this.morphList() };
  }

  /** 建立物理：優先放到 Web Worker（不佔用畫面執行緒），失敗才在主執行緒跑 */
  async startPhysics(mesh) {
    const token = (this.physToken = {});
    const alive = () => this.physToken === token && this.mesh === mesh;
    // 剛體要以原始姿勢建立（下一幀 pose() 會恢復目前動作）
    const atRest = (fn) => {
      this.restoreRest(); mesh.rotation.y = 0; mesh.updateMatrixWorld(true);
      return fn();
    };
    let phys = null;
    if (await preparePhysicsWorker()) {
      const w = new PhysicsWorker();
      try {
        await atRest(() => w.init(mesh));
        phys = w;
      } catch (e) {
        console.warn('worker physics failed, fallback to main thread', e);
        w.dispose();
      }
    }
    if (!phys && alive()) {
      try {
        await ensureMainAmmo();
        phys = atRest(() => new MainPhysics(mesh));
      } catch (e) { console.warn('physics disabled', e); }
    }
    if (!alive()) { if (phys) phys.dispose(); return; }
    this.phys = phys;
    if (phys && this.gravity !== 1) phys.setGravity(this.gravity);
    if (phys && this.physTune) phys.tune(this.physTune);
    this.physReset(40);
  }

  /**
   * 重力倍率（1 = 地球重力）：哥倫比婭受到的引力較弱，預設 0.6。
   * 頭髮、衣服的物理也會跟著變輕飄。
   */
  setGravity(k) {
    k = Math.max(0.05, Math.min(3, +k || 1));
    if (k === this.gravity) return;
    this.gravity = k;
    if (this.phys && this.phys.setGravity) this.phys.setGravity(k);
  }

  /**
   * 物理微調：clothK = 衣物（裙擺、披肩、袖子）的重力相對於目前重力的倍率（越小越輕飄）；
   * sleeveFollow = 拖曳桌寵時袖子跟著身體平移、不會甩動或卡到手。
   */
  setPhysTune(opts) {
    const cur = this.physTune || {};
    if (cur.clothK === opts.clothK && cur.sleeveFollow === opts.sleeveFollow) return;
    this.physTune = { ...cur, ...opts };
    if (this.phys && this.phys.tune) this.phys.tune(this.physTune);
  }

  /** 以目前姿勢重置物理（可預先模擬幾步讓頭髮 / 裙擺自然下垂） */
  physReset(warmup = 0, blend = 0) {
    if (!this.phys || !this.mesh || !this.settings.physics) return;
    this.pose(0);
    this.phys.reset(this.mesh, warmup, blend);
  }

  unload() {
    if (!this.mesh) return;
    this.stopMotion({ fade: 0 });
    this.endTop(false);
    this.freeze = null;
    this.clipCache = new Map();
    this.physToken = null;
    this.untangle = { t: 0, tries: 0 }; // 換模型：重新記錄正常站姿的基準
    if (this.phys) { this.phys.dispose(); this.phys = null; }
    if (this.helper) this.helper.remove(this.mesh);
    this.ripples.clear();
    this._toes = null;
    this.rig.remove(this.mesh);
    this.mesh.geometry.dispose();
    for (const m of this.materials()) {
      for (const k of ['map', 'matcap', 'gradientMap']) {
        const t = m[k];
        if (t && t !== CEL_RAMP && t !== FLAT_RAMP) t.dispose();
      }
      if (m.userData.orig && m.userData.orig.gradientMap) m.userData.orig.gradientMap.dispose();
      m.dispose();
    }
    if (this.resolver) this.resolver.dispose();
    this.mesh = this.helper = this.objects = null;
  }

  /**
   * 只顯示身體：隱藏外衣（袖子、披肩、披風、裙擺、腰帶），方便觀察被衣服遮住的手腳動作。
   * 只是不畫出來，物理照常計算；回傳找到的外衣材質數（0 = 這個模型找不到可隱藏的衣物）。
   */
  setOuterHidden(on) {
    this.outerHidden = !!on;
    return this._applyClothes().outer;
  }

  /** 顯示 / 隱藏頭飾；回傳找到的頭飾部件數 */
  setHeadShown(on) {
    this.headShown = on !== false;
    return this._applyClothes().head;
  }

  _applyClothes() {
    if (!this.mesh) return { outer: 0, head: 0 };
    const parts = this._outerParts();
    const hideOuter = !!this.outerHidden, hideHead = this.headShown === false;
    let outer = 0, head = 0;
    for (const p of parts) {
      if (p.split) {
        // 連身裙：上衣（胸口、領口）一律顯示，頭部飾品跟著頭飾開關，其餘（裙片、肩飾…）跟著只顯示身體
        p.mat.userData.outerHidden = false;
        p.split.head.count = hideHead ? 0 : p.split.head.full;
        p.split.rest.count = hideOuter ? 0 : p.split.rest.full;
        outer++;
        if (p.split.head.full) head++;
      } else if (p.head) {
        p.mat.userData.outerHidden = hideHead;
        head++;
      } else {
        p.mat.userData.outerHidden = hideOuter;
        outer++;
      }
      p.mat.visible = !p.mat.userData.outerHidden && !p.mat.userData.morphHidden;
    }
    return { outer, head };
  }

  /**
   * 找出外衣與頭飾材質。連身裙類（DRESS_RE）的上衣常和裙子、甚至頭上的髮夾同一個材質，
   * 所以把它的三角形依骨骼權重重新排列並拆成三段繪製：
   * 上衣（綁在上半身、首）／頭部飾品（綁在頭）／其餘（裙片、肩飾、背後飾片）。
   */
  _outerParts() {
    const mesh = this.mesh;
    if (this._outer?.mesh === mesh) return this._outer.parts;
    const parts = [];
    const g = mesh.geometry, mats = this.materials();
    const idx = g.index, si = g.attributes.skinIndex, sw = g.attributes.skinWeight;
    const bones = mesh.skeleton?.bones || [];
    const torso = bones.map((b) => TORSO_RE.test(b.name));
    const headB = bones.map((b) => HEAD_BONE_RE.test(b.name));
    // 綁在某組骨骼上的權重比例
    const weightOn = (set, v) => {
      let t = 0;
      for (let k = 0; k < 4; k++) if (set[si.getComponent(v, k)]) t += sw.getComponent(v, k);
      return t;
    };
    const on = (set, tri) => tri.filter((v) => weightOn(set, v) >= 0.5).length >= 2;
    mats.forEach((mat, mi) => {
      const name = mat.name || '';
      if (HEAD_RE.test(name)) { parts.push({ mat, head: true }); return; }
      if (!OUTER_RE.test(name)) return;
      const gi = g.groups.findIndex((gr) => gr.materialIndex === mi);
      const group = g.groups[gi];
      if (!DRESS_RE.test(name) || !group || !idx || !si || !sw) { parts.push({ mat }); return; }
      const keep = [], head = [], rest = [];
      for (let i = group.start; i < group.start + group.count; i += 3) {
        const tri = [idx.getX(i), idx.getX(i + 1), idx.getX(i + 2)];
        (on(headB, tri) ? head : on(torso, tri) ? keep : rest).push(...tri);
      }
      // 背後的飾片（例如肩胛骨上那對小翅膀狀的布）：整塊都在背面、沒有和上衣連在一起的，也一起藏起來
      const back = this._backPieces(keep, g.attributes.position);
      if (back.size) {
        const k2 = [];
        for (let j = 0; j < keep.length; j += 3) (back.has(j) ? rest : k2).push(keep[j], keep[j + 1], keep[j + 2]);
        keep.length = 0; keep.push(...k2);
      }
      if (!keep.length && !head.length) { parts.push({ mat }); return; }
      const all = keep.concat(head, rest);
      for (let j = 0; j < all.length; j++) idx.setX(group.start + j, all[j]);
      idx.needsUpdate = true;
      // 原本一段拆成三段（同一個材質），各自控制要不要畫
      const seg = (start, n) => ({ start, count: n, full: n, materialIndex: mi });
      const split = {
        body: seg(group.start, keep.length),
        head: seg(group.start + keep.length, head.length),
        rest: seg(group.start + keep.length + head.length, rest.length),
      };
      g.groups.splice(gi, 1, split.body, split.head, split.rest);
      parts.push({ mat, split });
    });
    this._outer = { mesh, parts };
    return parts;
  }

  /**
   * 把三角形依位置相連分成一塊塊（頂點位置相同就算相連），回傳「整塊都在背面」那些塊的三角形起點。
   * 只看獨立的小塊：和上衣本體連在一起的部分不會被拆掉，所以不會在衣服、身體上留下破洞。
   */
  _backPieces(tris, pos) {
    const out = new Set();
    if (tris.length < 3) return out;
    const key = (v) => Math.round(pos.getX(v) * 1e3) + ',' + Math.round(pos.getY(v) * 1e3) + ',' + Math.round(pos.getZ(v) * 1e3);
    const par = new Map();
    const find = (a) => { while (par.get(a) !== a) { const p = par.get(par.get(a)); par.set(a, p); a = p; } return a; };
    const keys = tris.map(key);
    for (const k of keys) if (!par.has(k)) par.set(k, k);
    for (let j = 0; j < keys.length; j += 3) {
      for (const o of [1, 2]) { const a = find(keys[j]), b = find(keys[j + o]); if (a !== b) par.set(a, b); }
    }
    const maxZ = new Map(), count = new Map();
    for (let j = 0; j < keys.length; j++) {
      const r = find(keys[j]);
      maxZ.set(r, Math.max(maxZ.get(r) ?? -Infinity, pos.getZ(tris[j])));
      count.set(r, (count.get(r) || 0) + 1);
    }
    // 最大的那塊是上衣本體，一定保留；模型面向 +Z，背面 = Z 小於 -1.5% 身高
    let main = null;
    for (const [r, n] of count) if (!main || n > count.get(main)) main = r;
    const limit = -0.015 * (this.modelHeight || 20);
    for (let j = 0; j < keys.length; j += 3) {
      const r = find(keys[j]);
      if (r !== main && maxZ.get(r) < limit) out.add(j);
    }
    return out;
  }

  /** 套用材質表情的不透明度（乘算 / 加算），完全透明時直接不畫（連描邊一起） */
  applyMatMorphs(inf) {
    const f = this._matF || (this._matF = new Map());
    f.clear();
    for (const mm of this.matMorphs) {
      const w = inf[mm.i] || 0;
      for (const e of mm.els) {
        let k = f.has(e.mat) ? f.get(e.mat) : 1;
        if (w > 0) k = e.add ? k + e.a * w : k * (1 + (e.a - 1) * w);
        f.set(e.mat, k);
      }
    }
    for (const [mat, k0] of f) {
      const k = Math.max(0, Math.min(1, k0));
      const ud = mat.userData;
      ud.morphHidden = k < 0.02;
      mat.opacity = ud.baseOpacity * k;
      mat.transparent = ud.baseTransparent || k < 0.999;
      mat.visible = !ud.morphHidden && !ud.outerHidden;
    }
  }

  materials() {
    if (!this.mesh) return [];
    return Array.isArray(this.mesh.material) ? this.mesh.material : [this.mesh.material];
  }

  morphList() {
    // PMX 的 panel：1 眉 2 眼 3 口 4 其他（PMD 以 type 表示同樣的分類）
    return Object.keys(this.morphDict).map((n) => ({ name: n, panel: this.morphPanels[n] || 4 }));
  }

  restoreRest() {
    this.bones.forEach((b, i) => { b.position.copy(this.restPose[i][0]); b.quaternion.copy(this.restPose[i][1]); });
  }
  applyBase() {
    this.bones.forEach((b, i) => { b.position.copy(this.basePose[i][0]); b.quaternion.copy(this.basePose[i][1]); });
  }

  /** 把手臂旋轉到身體兩側（約離垂直 22°），手肘微彎 */
  relaxArms() {
    const down = new THREE.Vector3(0, -1, 0);
    for (const side of ['左', '右']) {
      const arm = this.boneByName[side + '腕'];
      const elbow = this.boneByName[side + 'ひじ'];
      if (!arm || !elbow) continue;
      this.mesh.updateMatrixWorld(true);
      const a = new THREE.Vector3().setFromMatrixPosition(arm.matrixWorld);
      const e = new THREE.Vector3().setFromMatrixPosition(elbow.matrixWorld);
      const dir = e.sub(a).normalize();
      const angle = dir.angleTo(down);
      const target = THREE.MathUtils.degToRad(22);
      if (angle < target + 0.15) continue; // 已經是放下的姿勢
      const axis = new THREE.Vector3().crossVectors(dir, down).normalize();
      const qWorld = new THREE.Quaternion().setFromAxisAngle(axis, angle - target);
      const parentQ = new THREE.Quaternion();
      arm.parent.getWorldQuaternion(parentQ);
      const local = parentQ.clone().invert().multiply(qWorld).multiply(parentQ);
      arm.quaternion.premultiply(local);
      // 手肘向前微彎
      this.mesh.updateMatrixWorld(true);
      const bend = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, side === '左' ? 1 : -1, 0), 0.25);
      const pq = new THREE.Quaternion();
      elbow.parent.getWorldQuaternion(pq);
      elbow.quaternion.premultiply(pq.clone().invert().multiply(bend).multiply(pq));
    }
    this.mesh.updateMatrixWorld(true);
  }

  // ------------------------------------------------------------ 渲染風格

  setSettings(s) {
    const prev = this.settings;
    this.settings = { ...prev, ...s };
    if (s.physics && !prev.physics) this.physReset(10);
    if (this.settings.quality !== prev.quality) {
      this.dynScale = 1;
      this.renderer.setPixelRatio(this.pixelRatioFor(this.settings.quality));
      this.resize();
    }
    this.applyStyle();
    if (this.mesh && prev.style !== this.settings.style) this.frameCamera(false);
  }

  applyStyle() {
    const st = STYLE[this.settings.style] || STYLE.mmd;
    this.ambient.intensity = st.ambient;
    this.light.intensity = st.direct;
    for (const m of this.materials()) {
      const o = m.userData.orig;
      if (!o) continue;
      if (o.gradientMap) m.gradientMap = st.ramp || o.gradientMap;
      if (m.specular && o.specular) m.specular.copy(st.specular ? o.specular : new THREE.Color(0, 0, 0));
      const op = m.userData.outlineParameters;
      if (op && o.outline) {
        op.thickness = o.outline.thickness * st.outline * (this.settings.outlineScale || 1);
        op.visible = !!this.settings.outline && o.outline.visible !== false;
      }
    }
    if (this.camera.fov !== st.fov) {
      this.camera.fov = st.fov;
      this.camera.updateProjectionMatrix();
    }
  }

  /** 依模型包圍盒調整鏡頭 */
  frameCamera(resetOrbit) {
    const box = new THREE.Box3();
    this.mesh.geometry.computeBoundingBox();
    box.copy(this.mesh.geometry.boundingBox);
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    const fov = THREE.MathUtils.degToRad(this.camera.fov);
    const aspect = this.camera.aspect;
    // 桌寵：上方多留一點空間（走路時身體會輕輕浮起），下方留給落地漣漪
    const pad = this.mode === 'pet' ? 1.1 : 1.25;
    if (this.mode === 'pet') center.y += size.y * 0.02;
    const fitH = (size.y * pad) / 2 / Math.tan(fov / 2);
    const fitW = (size.x * pad) / 2 / Math.tan(fov / 2) / aspect;
    const dist = Math.max(fitH, fitW) + size.z / 2;
    this.modelHeight = size.y;
    this.camera.near = Math.max(0.1, dist / 50);
    this.camera.far = dist * 20;
    this.camera.updateProjectionMatrix();
    const rig = this.rig.position;
    if (this.mode === 'pet') {
      this.camera.position.set(center.x + rig.x, center.y + rig.y, center.z + dist);
      this.camera.lookAt(center.x + rig.x, center.y + rig.y, center.z);
      this.lookCenter = center;
    } else if (resetOrbit || !this.controls.userMoved) {
      this.controls.target.copy(center);
      this.camera.position.set(center.x, center.y + size.y * 0.04, center.z + dist);
      this.controls.update();
    } else {
      // 使用者轉過 / 縮放過視角：保留旋轉角度與縮放比例（相對於「剛好放得下」的距離），
      // 畫面大小改變（切換分頁、面板收合、動態解析度）時才不會突然跳回預設大小
      const off = this.camera.position.clone().sub(this.controls.target);
      const k = this.camDist > 0 ? off.length() / this.camDist : 1;
      off.setLength(dist * k);
      this.camera.position.copy(this.controls.target).add(off);
      this.controls.update();
    }
    this.camDist = dist;
  }

  // ------------------------------------------------------------ 動作

  /** 讀入 VMD（同一個 key 會快取） */
  async loadClip(blob, key) {
    if (!this.mesh) return null;
    if (key && this.clipCache.has(key)) return this.clipCache.get(key);
    const mesh = this.mesh;
    const url = URL.createObjectURL(blob);
    try {
      const clip = await new Promise((res, rej) => this.loader.loadAnimation(url, mesh, res, undefined, rej));
      if (this.mesh !== mesh) return null;
      clip.userData = { hasBlink: clip.tracks.some((t) => t.name.includes('まばたき')) };
      if (key) this.clipCache.set(key, clip);
      return clip;
    } finally {
      URL.revokeObjectURL(url);
    }
  }

  makeLayer(clip, loop) {
    const mixer = new THREE.AnimationMixer(this.mesh);
    const action = mixer.clipAction(clip);
    action.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, Infinity);
    action.clampWhenFinished = true;
    action.play();
    return { mixer, clip, action, hasBlink: clip.userData && clip.userData.hasBlink };
  }

  disposeLayer(l) {
    if (!l) return;
    // 停用動作時 three.js 會把骨骼寫回「啟用前的原始值」，這裡保留目前姿勢
    if (!this._keep) this._keep = this.makeSnap();
    this.capture(this._keep);
    l.mixer.stopAllAction();
    l.mixer.uncacheRoot(this.mesh);
    this.blendTo(this._keep, 1);
  }

  /** 以「從這一格」淡出的方式切換動作 */
  freezeNow(dur = 0.35) {
    if (!this.mesh) return;
    if (!this.freeze) this.freeze = { snap: this.makeSnap(), w: 1, dur };
    this.capture(this.freeze.snap);
    this.freeze.w = 1;
    this.freeze.dur = dur;
  }

  /** 播放 VMD：預設當成循環的待機動作（base），loop:false 則是一次性手勢（top） */
  async playMotion(blob, { loop = true, key = null } = {}) {
    if (!this.mesh) return;
    const clip = await this.loadClip(blob, key);
    if (!clip) return;
    if (loop) {
      this.freezeNow();
      this.disposeLayer(this.base);
      this.base = this.makeLayer(clip, true);
      this.base.w = 1;
      this.base.mixer.addEventListener('loop', () => { this.loopFreeze = true; });
    } else {
      this.playGesture(clip, {});
    }
    return clip.duration;
  }

  /**
   * 播放一次性手勢：從目前姿勢淡入，結束前淡回待機。
   * opts: { expr: {表情: 值}, eyes, key, onEnd, fadeIn, fadeOut }
   */
  playGesture(clip, opts = {}) {
    this.setMotionPaused(false); // 下了新動作就自動繼續
    if (!this.mesh || !clip) return false;
    if (this.top && this.top.w > 0.01) this.freezeNow();
    this.endTop(false);
    this.action = null;
    this.react = null;
    if (this.state) this.setState(null);
    const l = this.makeLayer(clip, false);
    Object.assign(l, {
      t: 0, w: 0, dur: clip.duration,
      fadeIn: opts.fadeIn ?? 0.4, fadeOut: Math.min(opts.fadeOut ?? 0.6, clip.duration * 0.3),
      expr: opts.expr || null, eyes: opts.eyes || 0, key: opts.key || null, onEnd: opts.onEnd || null,
      upperOnly: !!opts.upperOnly,
    });
    this.top = l;
    return true;
  }

  /** 結束手勢（fade=true 時淡出） */
  endTop(fade = true) {
    const l = this.top;
    if (!l) return;
    if (fade) { l.stopping = true; l.fadeOut = Math.min(l.fadeOut, 0.3); return; }
    this.disposeLayer(l);
    this.top = null;
  }

  /** 是否正在播放 VMD（待機循環或手勢） */
  get motion() { return this.top || this.base; }
  get busy() { return !!(this.top || this.action || (this.state && this.state.name !== 'walk')); }

  /** 停止循環待機動作（以淡出方式） */
  stopMotion({ fade = 0.35 } = {}) {
    this.endTop(fade > 0);
    if (!this.base) return;
    if (fade > 0) this.freezeNow(fade);
    this.disposeLayer(this.base);
    this.base = null;
  }

  /** 以 VMD 的第一格作為待機基準姿勢（例如「初始站立」）；clip 傳 null 則恢復程序姿勢 */
  setStandPose(clip, reset = true) {
    this.standClip = clip;
    if (!this.mesh) return;
    const mesh = this.mesh;
    const yaw = mesh.rotation.y;
    mesh.rotation.y = 0;
    if (clip) {
      const l = this.makeLayer(clip, false);
      this.restoreRest();
      l.mixer.update(0);
      forceApply(l.mixer);
      mesh.updateMatrixWorld(true);
      if (this.objects.ikSolver) this.objects.ikSolver.update();
      this.disposeLayer(l);
    } else {
      this.restoreRest();
      mesh.updateMatrixWorld(true);
      this.relaxArms();
    }
    // 哥倫比婭風格：雙手自然垂在身體兩側（腿部的踮腳站姿在 idle 裡依狀態淡入淡出）
    mesh.updateMatrixWorld(true);
    this.anchor = stance.measure(this);
    // 雙手自然垂在身體兩側（哥倫比婭與普通角色相同；張開角度可在設定調整：handAngle）
    if (this.anchor) stance.sideHands(this);
    this.basePose = this.bones.map((b) => [b.position.clone(), b.quaternion.clone()]);
    this.stanceLift = this.measureLift();
    if (!this.state) this.legW = 1;
    mesh.rotation.y = yaw;
    if (reset) this.physReset(30);
  }

  /** 踮腳後支撐腳的腳尖會往下，量出身體要抬高多少才不會穿過地面 */
  measureLift() {
    const toes = this.toeBones();
    if (!toes.length || !this.anchor) return 0;
    const mesh = this.mesh;
    const v = new THREE.Vector3();
    const low = () => { mesh.updateMatrixWorld(true); return Math.min(...toes.map((t) => stance.localPos(mesh, t, v).y)); };
    const y0 = low();
    this.poser.w = 1;
    legStance(this.poser, 0, 0);
    const y1 = low();
    this.applyBase();
    mesh.updateMatrixWorld(true);
    return Math.max(0, y0 - y1) / this.modelHeight;
  }

  // 姿勢快照（位置 + 旋轉），用來混合
  makeSnap() {
    const n = this.bones ? this.bones.length : 0;
    return { p: new Float32Array(n * 3), q: new Float32Array(n * 4) };
  }
  capture(snap) {
    const bs = this.bones;
    if (snap.p.length !== bs.length * 3) { snap.p = new Float32Array(bs.length * 3); snap.q = new Float32Array(bs.length * 4); }
    for (let i = 0; i < bs.length; i++) {
      bs[i].position.toArray(snap.p, i * 3);
      bs[i].quaternion.toArray(snap.q, i * 4);
    }
  }
  /** 骨骼 = lerp(目前, snap, k) */
  blendTo(snap, k) {
    if (k <= 0) return;
    const bs = this.bones;
    for (let i = 0; i < bs.length; i++) {
      const b = bs[i];
      _v.fromArray(snap.p, i * 3);
      _q.fromArray(snap.q, i * 4);
      if (k >= 1) { b.position.copy(_v); b.quaternion.copy(_q); }
      else { b.position.lerp(_v, k); b.quaternion.slerp(_q, k); }
    }
  }

  /** 套用一層 VMD：從原始姿勢計算，再依權重和目前姿勢混合 */
  applyLayer(l, dt, w) {
    const mesh = this.mesh;
    if (w < 1 || l.upperOnly) this.capture(this.snapA);
    const yaw = mesh.rotation.y;
    this.restoreRest();
    mesh.rotation.y = 0;
    l.mixer.update(dt);
    forceApply(l.mixer);
    mesh.updateMatrixWorld(true);
    if (this.objects.ikSolver) this.objects.ikSolver.update();
    mesh.rotation.y = yaw;
    if (w < 1) this.blendTo(this.snapA, 1 - S(w));
    if (l.upperOnly) this.restoreBones(this.snapA, this.legBones());
  }

  /** 腿部與重心骨骼的索引（只套用上半身動作時保留程序生成的踮腳站姿） */
  legBones() {
    if (!this._legIdx) {
      const re = /^(左|右)(足|ひざ|足首|つま先)|^(センター|グルーブ|腰|全ての親)$|足ＩＫ|足IK|つま先ＩＫ|足先EX|ひざ補助|腰キャンセル/;
      this._legIdx = this.bones.map((b, i) => (re.test(b.name) ? i : -1)).filter((i) => i >= 0);
    }
    return this._legIdx;
  }
  restoreBones(snap, idx) {
    const bs = this.bones;
    for (const i of idx) {
      bs[i].position.fromArray(snap.p, i * 3);
      bs[i].quaternion.fromArray(snap.q, i * 4);
    }
  }

  setMorphOverrides(map) { this.morphOverrides = map || {}; this.poseDirty = true; }

  /** 暫停 / 繼續動作（姿勢、表情、物理全部停在當下，仍可轉動視角） */
  setMotionPaused(on) {
    on = !!on;
    if (on === this.motionPaused) return;
    this.motionPaused = on;
    if (this.onPauseChange) this.onPauseChange(on);
  }

  setMorph(name, v) {
    const i = this.morphDict[name];
    if (i !== undefined) this.mesh.morphTargetInfluences[i] = Math.max(this.mesh.morphTargetInfluences[i], v);
  }

  /** 動作用的姿勢操作介面（角度會乘上目前的權重 w） */
  makePoser() {
    const v = this;
    const B = this.boneByName;
    const axes = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 1, 0), z: new THREE.Vector3(0, 0, 1) };
    const pq = new THREE.Quaternion();
    const mq = new THREE.Quaternion();
    const dq = new THREE.Quaternion();
    const iq = new THREE.Quaternion();
    const P = {
      w: 1,
      rot(name, x, y, z) {
        const b = B[name];
        if (b) b.quaternion.multiply(_q.setFromEuler(_e.set(x * P.w, y * P.w, z * P.w)));
      },
      /** 以模型空間的軸旋轉骨骼（不受父骨骼目前角度影響） */
      rotW(name, axis, angle) {
        const b = B[name];
        if (!b || !angle) return;
        b.parent.updateWorldMatrix(true, false);
        b.parent.getWorldQuaternion(pq);
        v.mesh.getWorldQuaternion(mq);
        pq.premultiply(mq.invert()); // 父骨骼在模型空間的旋轉
        dq.setFromAxisAngle(axes[axis], angle * P.w);
        b.quaternion.premultiply(iq.copy(pq).invert().multiply(dq).multiply(pq));
      },
      /** 腿部骨骼往初始姿勢（伸直、不旋轉）靠攏，權重 P.w */
      restLegs() {
        for (const n of ['左足', '左ひざ', '左足首', '右足', '右ひざ', '右足首']) {
          const b = B[n];
          if (b) b.quaternion.slerp(_qid, P.w);
        }
      },
      morph(name, val) { v.setMorph(name, val * P.w); },
      center(dy) {
        const c = B['センター'] || B['全ての親'];
        if (c) c.position.y += dy * P.w * v.modelHeight;
      },
      /** 屈膝（0..1），搭配 center 往下 */
      legs(k) {
        for (const side of ['左', '右']) {
          P.rotW(side + '足', 'x', -0.7 * k);
          P.rotW(side + 'ひざ', 'x', 1.4 * k);
          P.rotW(side + '足首', 'x', -0.7 * k);
        }
      },
      yaw(a) { v.actionYaw += a * P.w; },
      /** 把手放到相對位置（見 stance.reach） */
      reach(side, pos, elbow) { stance.reach(v, side, pos, elbow, P.w); },
      /** 手臂往外張開（見 stance.spreadArm） */
      spread(side, angle, fwd, reachK, bend = stance.handsFor(v).bend) { stance.spreadArm(v, side, angle, fwd, reachK, bend, P.w); },
      /** 待機基準的雙手（套用設定的張開角度），見 stance.handsFor */
      get hands() { return stance.handsFor(v); },
      /** 跳躍高度（0..1）：桌寵模式由視窗本身往上移動，App 內則抬高模型 */
      air(k, height = JUMP.height) { if (!v.hopByWindow) P.center(k * height * v.jumpK); },
      /** 跳躍的姿勢幅度（設定「跳躍幅度」；姿勢最多放大到 1.5 倍，避免關節折過頭） */
      get jumpPose() { return Math.min(1.5, Math.max(0, v.jumpK)); },
      /** 讓最低的腳尖離地 h（身高比例）：h = 0 就是剛好踩在地上 */
      floor(h = 0) {
        const a = v.anchor;
        const c = B['センター'] || B['全ての親'];
        if (!a || !c || P.w <= 0) return;
        let min = Infinity;
        // getWorldPosition 只會更新腳的骨骼鏈（不必更新整個模型）
        for (const t of v.toeBones()) min = Math.min(min, stance.localPos(v.mesh, t, _fv).y);
        if (min === Infinity) return;
        c.position.y += (a.toeY + h * a.H - min) * P.w;
      },
      /** 在最低的那隻腳下方產生漣漪 */
      ripple(k = 1, side = null) {
        if (!v.anchor || P.w < 0.5) return;
        v.mesh.updateMatrixWorld(true);
        let best = null;
        const toes = v.toeBones();
        for (const t of side ? toes.filter((b) => b.name.startsWith(side)) : toes) {
          const p = t.getWorldPosition(new THREE.Vector3());
          if (!best || p.y < best.y) best = p;
        }
        if (!best) return;
        best.y = v.mesh.localToWorld(_fv.set(0, v.anchor.toeY, 0)).y;
        v.ripples.spawn(best, v.modelHeight * 0.1, k);
      },
      /** 動作中只觸發一次（例如起跳、落地的漣漪） */
      once(key) {
        const a = v.action;
        if (!a) return false;
        a.fired = a.fired || new Set();
        if (a.fired.has(key)) return false;
        a.fired.add(key);
        return true;
      },
      lift: 0,
      aim(side, dir) { stance.aimHand(v, side, dir, P.w); },
    };
    return P;
  }

  /** 目前動作風格的持續狀態 / 內建動作（普通角色的走路、跳躍、下落、落地不同，其餘共用） */
  /** 跳躍幅度（這個模型的設定） */
  get jumpK() { return (this.armPose && this.armPose.jumpScale) || 1; }
  get stateDefs() { return this.stanceStyle ? STATES : NORMAL_STATE_DEFS; }
  get actionDefs() { return this.stanceStyle ? ACTIONS : NORMAL_ACTION_DEFS; }

  /** 目前的模型是不是哥倫比婭（依模型內的名稱或檔名判斷） */
  get isColumbina() {
    return /columbina|哥[倫伦]比[婭娅亞亚]|コロンビーナ/i.test(this.modelName + ' ' + (this.modelPath || ''));
  }

  toeBones() {
    if (!this._toes) {
      const B = this.boneByName;
      this._toes = ['左', '右'].map((s) => B[s + 'つま先'] || B[s + '足先EX'] || B[s + '足首']).filter(Boolean);
    }
    return this._toes;
  }

  /** 播放內建動作；回傳是否成功 */
  play(key) {
    this.setMotionPaused(false); // 下了新動作就自動繼續
    const AC = this.actionDefs;
    if (!this.mesh || this.top || !AC[key]) return false;
    if (this.state && this.state.name !== 'walk') return false;
    // 從還在淡出的狀態接續（例如下落 → 落地：手從目前張開的程度慢慢放下，不會先跳到全開）
    const f = this.stateFade;
    this.action = { key, t: 0, from: f && f.w > 0 ? S(f.w) : null, fromState: f && f.name };
    this.react = null;
    // 跳躍：桌寵模式下讓視窗跟著往上跳（物理也會跟著反應），否則抬高模型
    this.hopByWindow = !!(AC[key].hop && this.onHop && this.onHop(key));
    return true;
  }

  /**
   * 動作重置：停止手勢、循環動作、內建動作與狀態（走路、睡覺…），從目前姿勢平順回到待機站姿，
   * 淡出後再把頭髮、衣服的物理重新擺好（卡住或纏在一起時也能恢復）
   */
  resetMotion() {
    this.setMotionPaused(false); // 下了新動作就自動繼續
    if (!this.mesh) return;
    this.freezeNow(0.35);
    this.endTop(false);
    this.stopMotion({ fade: 0 });
    this.state = null; this.stateFade = null;
    this.action = null; this.react = null;
    this.hopByWindow = false;
    this.dragVel.set(0, 0); this.airVel.set(0, 0); this.airMove.set(0, 0); this.rigVel.set(0, 0); this.rigPending.set(0, 0);
    clearTimeout(this._resetT);
    this._resetT = setTimeout(() => this.physReset(30), 400);
  }

  /** 設定持續狀態：held / fly / walk / sleep / null */
  setState(name, opts = {}) {
    this.setMotionPaused(false); // 下了新動作就自動繼續
    const cur = this.state && this.state.name;
    if (cur === name) { if (this.state) Object.assign(this.state, opts); return; }
    // 從目前的權重開始淡出（還沒完全淡入就結束時不會先跳到全開）
    if (this.state) this.stateFade = { ...this.state };
    this.state = name ? { name, t: 0, w: 0, ...opts } : null;
    if (name && name !== 'walk') {
      this.action = null; this.react = null;
      if (this.top) { this.freezeNow(0.25); this.endTop(false); }
    }
  }

  /** 螢幕座標（CSS px）是否點在頭上 */
  hitHead(x, y) {
    const head = this.boneByName['頭'];
    if (!head || !this.mesh) return false;
    const p = head.getWorldPosition(new THREE.Vector3());
    const top = p.clone().add(new THREE.Vector3(0, this.modelHeight * 0.1, 0));
    p.project(this.camera); top.project(this.camera);
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
    const sx = (p.x + 1) / 2 * w, sy = (1 - p.y) / 2 * h;
    const r = Math.abs((top.y - p.y) / 2 * h) * 1.3;
    return Math.hypot(x - sx, y - (sy - r * 0.3)) < r;
  }

  /** 點擊反應：隨機表情 + 小跳 */
  tap(nx = 0.5, ny = 0.3) {
    if (!this.mesh || this.top || (this.state && this.state.name !== 'walk') || this.action) return;
    const avail = EXPRESSIONS.filter(([e]) => this.morphDict[e] !== undefined);
    const [expr, mouth] = avail.length ? avail[(Math.random() * avail.length) | 0] : [null, null];
    this.react = { t: 0, expr, mouth, dur: 1.6 };
    this.lookTarget.set((nx - 0.5) * 1.2, (0.4 - ny) * 0.8);
    this.nextLook = 2.5;
  }

  /**
   * 把拖曳累積的移動套到模型（相機同步移動，所以畫面不變，只影響物理的慣性）。
   * - 速度最多每秒 RIG_MAX_SPEED 個身高：甩得再快，頭和身體的碰撞體一步也只前進一小段，不會穿過頭髮；
   *   超過的部分丟掉（只是慣性小一點，空氣阻力仍照實際速度計算）。
   * - 加速度最多每秒² RIG_MAX_ACCEL 個身高：左右急甩、撞牆反彈時速度不會一格之內整個反過來，
   *   裙擺、頭髮不會被猛力一拉就翻到另一邊；手指拖動時每格位移忽大忽小的抖動也一併抹平。
   */
  stepRig(dt) {
    const p = this.rigPending, v = this.rigVel;
    if (!p.x && !p.y && !v.x && !v.y) return;
    if (!(dt > 0)) return;
    const H = this.modelHeight || 20;
    let tx = p.x / dt, ty = p.y / dt;
    p.set(0, 0);
    const vmax = H * RIG_MAX_SPEED, tl = Math.hypot(tx, ty);
    if (tl > vmax) { tx *= vmax / tl; ty *= vmax / tl; }
    let ax = tx - v.x, ay = ty - v.y;
    const al = Math.hypot(ax, ay), amax = H * RIG_MAX_ACCEL * dt;
    if (al > amax) { ax *= amax / al; ay *= amax / al; }
    v.x += ax; v.y += ay;
    if (Math.hypot(v.x, v.y) < H * 1e-3) { v.set(0, 0); return; }
    const mx = v.x * dt, my = v.y * dt;
    this.rig.position.x += mx; this.rig.position.y += my;
    this.camera.position.x += mx; this.camera.position.y += my;
    this.ripples.shift(mx, my);
  }

  /**
   * 頭髮 / 衣物纏住時自動恢復：桌寵靜止一段時間後，和這個模型「正常站著」時比起來
   * - 偏離原本姿勢 100° 以上的骨骼明顯變多、或平均偏離大很多（例如頭髮被甩到臉前面卡住），或
   * - 有幾根骨骼比它自己平常的樣子多轉了 TANGLE_BONE 以上（例如裙擺一角翻到另一邊、卡在腿後面），
   * 就重新擺好物理，並在 0.4 秒內平順地過渡，不會一下子跳掉。
   * 同一次靜止最多試兩次（有些模型本來就長這樣，避免一直重置）。
   */
  checkTangle(dt) {
    const ph = this.phys;
    if (!ph || !ph.tangle || !this.settings.physics) return;
    const u = this.untangle;
    u.t -= dt;
    // 只在單純待機時檢查（做手勢、睡覺、走路時頭髮本來就會偏離）
    const calm = !this.state && !this.action && !(this.top && this.top.w > 0.01)
      && this.airVel.lengthSq() < 0.01 && this.rigPending.lengthSq() === 0 && this.rigVel.lengthSq() === 0;
    if (!calm) { this.calmT = 0; u.tries = 0; return; }
    this.calmT += dt;
    if (this.calmT < 1.2) return;
    const { big, avg } = ph.tangle;
    // 這個模型「正常站著」時的偏離量（取靜止時的最小值）：每個模型的頭髮、衣物垂下來的樣子不同
    u.baseAvg = Math.min(u.baseAvg ?? avg, avg);
    u.baseBig = Math.min(u.baseBig ?? big, big);
    // 每根骨骼各自的基準（靜止時的最小偏離）
    // 循環播放 VMD 時骨骼一直在大動作，頭髮本來就會落後很多，不做逐根的檢查
    const ang = this.base ? null : ph.tangleAng;
    let flipped = 0;
    if (ang) {
      if (!u.base || u.base.length !== ang.length) u.base = Float32Array.from(ang);
      const b = u.base;
      for (let k = 0; k < ang.length; k++) {
        if (ang[k] < b[k]) b[k] = ang[k];
        else if (ang[k] - b[k] > TANGLE_BONE) flipped++;
      }
    }
    if (u.t > 0 || u.tries >= 2) return;
    if (big > u.baseBig + 0.02 || avg > u.baseAvg * 2.2 + 8 || flipped >= TANGLE_BONES) {
      u.tries++;
      u.t = 2.5;
      this.physReset(30, 0.4);
    }
  }

  /** 一格的模擬（姿勢 → 物理）；frame() 與測試共用。afterPose：姿勢算完、套用物理之前呼叫 */
  simulate(dt, afterPose) {
    this.ripples.update(dt);
    if (!this.mesh) return;
    this.stepRig(dt);
    this.pose(dt);
    if (afterPose) afterPose();
    if (this.phys && this.settings.physics) {
      this.updateAir(dt);
      this.phys.tick(this.mesh, dt); // 送出目前姿勢（Worker 平行計算）
      this.phys.apply(this.mesh); // 套用最新的物理結果
      this.checkTangle(dt);
    }
    if (this.mode === 'pet') this.recenterRig(dt);
  }

  /** 移動速度（拖動、散步）平滑後交給物理當作空氣阻力 */
  updateAir(dt) {
    if (!this.phys || !this.phys.setWind || dt <= 0) return;
    const f = 1 - Math.exp(-dt / 0.25);
    this.airVel.x += (this.airMove.x / dt - this.airVel.x) * f;
    this.airVel.y += (this.airMove.y / dt - this.airVel.y) * f;
    this.airMove.set(0, 0);
    if (Math.abs(this.airVel.x) + Math.abs(this.airVel.y) < 0.05) this.airVel.set(0, 0);
    this.phys.setWind(this.airVel.x, this.airVel.y, 0);
  }

  /** 拖曳桌寵視窗：dx/dy 為螢幕位移（CSS px） */
  drag(dx, dy) {
    if (!this.mesh) return;
    const h = this.canvas.clientHeight || 300;
    let k = (this.modelHeight * 1.05) / h * 0.6; // 世界單位 / px，稍微縮小避免甩過頭
    // 空氣阻力用的實際移動量（不受下面散步縮小影響）
    this.airMove.x += dx * k;
    this.airMove.y -= dy * k;
    // 散步時視窗等速移動：物理的阻尼會讓頭髮一直往後飄，縮小才接近遊戲內（約往後 30°）
    if (this.state && this.state.name === 'walk') k *= 0.2;
    // 實際移動在 stepRig() 裡限速後才套用（甩太快時頭、身體的碰撞體會一步穿過頭髮，頭髮就卡到臉前面）
    this.rigPending.x += dx * k;
    this.rigPending.y -= dy * k;
    // 漣漪留在螢幕上腳踩到的地方：先扣掉視窗在螢幕上的移動，模型移動的部分在 stepRig() 補回
    const kScreen = 2 * this.camera.position.distanceTo(this.rig.position) * Math.tan(THREE.MathUtils.degToRad(this.camera.fov) / 2) / h;
    this.ripples.shift(-dx * kScreen, dy * kScreen);
    this.dragVel.x = THREE.MathUtils.lerp(this.dragVel.x, dx, 0.5);
    this.dragVel.y = THREE.MathUtils.lerp(this.dragVel.y, dy, 0.5);
  }

  /** 每格姿勢：基準姿勢 → 程序待機 / 狀態 → 循環 VMD → 手勢 VMD → 表情 */
  pose(dt) {
    const mesh = this.mesh;
    if (this.loopFreeze) { this.loopFreeze = false; this.freezeNow(0.3); } // 循環動作接回開頭
    this.applyBase();
    const inf = mesh.morphTargetInfluences;
    if (inf) inf.fill(0);

    this.idle(dt);
    let vmd = false;
    // 循環待機 VMD：狀態 / 程序動作進行時淡出
    if (this.base) {
      const b = this.base;
      const want = this.state || this.action ? 0 : 1;
      b.w += Math.sign(want - b.w) * Math.min(Math.abs(want - b.w), dt * 4);
      if (b.w > 0.001) { this.applyLayer(b, dt, b.w); vmd = true; }
    }
    // 凍結姿勢淡出
    if (this.freeze) {
      const f = this.freeze;
      this.blendTo(f.snap, S(f.w));
      f.w -= dt / f.dur;
      if (f.w <= 0) this.freeze = null;
    }
    // 手勢
    const g = this.top;
    if (g) {
      g.t += dt;
      if (!g.stopping && g.t >= g.dur) g.stopping = true;
      if (g.stopping) g.w -= dt / Math.max(0.05, g.fadeOut);
      else if (g.dur - g.t < g.fadeOut) g.w = Math.min(g.w, (g.dur - g.t) / g.fadeOut);
      else g.w = Math.min(1, g.w + dt / g.fadeIn);
      if (g.w <= 0) {
        this.endTop(false);
        if (g.onEnd) g.onEnd(g.key);
      } else {
        this.applyLayer(g, dt, g.w);
        vmd = true;
        if (g.expr) for (const n in g.expr) this.setMorph(n, g.expr[n] * S(g.w));
        if (g.eyes) this.setMorph('まばたき', g.eyes * S(g.w));
      }
    }
    if (this.objects.grantSolver) { mesh.updateMatrixWorld(true); this.objects.grantSolver.update(); }
    // 閉眼版本：不論做什麼動作（程序動作、VMD 手勢、點擊表情），會讓眼睛張開的表情一律歸零
    if (this.eyeLock && inf) for (const i of this.eyeLock) inf[i] = 0;
    for (const [n, v] of Object.entries(this.morphOverrides)) if (v > 0) this.setMorph(n, v);
    if (this.cpuMorph) applyCpuMorphs(mesh, this.cpuMorph);
    if (this.matMorphs && this.matMorphs.length && inf) this.applyMatMorphs(inf);
    mesh.updateMatrixWorld(true);
    return vmd;
  }

  blink(dt) {
    this.nextBlink -= dt;
    if (this.nextBlink <= 0 && this.blinkT < 0) { this.blinkT = 0; this.nextBlink = 1.8 + Math.random() * 4; }
    if (this.blinkT >= 0) {
      this.blinkT += dt;
      const d = 0.16;
      const v = this.blinkT < d ? this.blinkT / d : Math.max(0, 1 - (this.blinkT - d) / d);
      this.setMorph('まばたき', v);
      if (this.blinkT > d * 2) this.blinkT = -1;
    }
  }

  idle(dt) {
    const t = this.time;
    const B = this.boneByName;
    const rot = (bone, x, y, z) => {
      if (!bone) return;
      bone.quaternion.multiply(_q.setFromEuler(_e.set(x, y, z)));
    };
    // 視線：隨機看看四周，或看向點擊處
    this.nextLook -= dt;
    if (this.nextLook <= 0) {
      this.lookTarget.set((Math.random() - 0.5) * 0.7, (Math.random() - 0.4) * 0.35);
      if (Math.random() < 0.35) this.lookTarget.set(0, 0);
      this.nextLook = 2.5 + Math.random() * 4;
    }
    if (this.state && this.state.name === 'sleep') this.lookTarget.set(0, 0);
    this.look.lerp(this.lookTarget, 1 - Math.exp(-dt * 3));

    // 拖曳慣性 → 身體傾斜
    this.dragVel.multiplyScalar(Math.exp(-dt * 6));
    this.lean = THREE.MathUtils.lerp(this.lean, THREE.MathUtils.clamp(-this.dragVel.x * 0.02, -0.25, 0.25), 1 - Math.exp(-dt * 8));

    const breath = Math.sin(t * Math.PI * 2 / 3.6);
    const sway = Math.sin(t * 0.9);
    rot(B['上半身'], -0.012 * breath, sway * 0.03, sway * 0.018 + this.lean * 0.5);
    rot(B['上半身2'] || B['上半身1'], -0.01 * breath, 0, 0);
    rot(B['下半身'], 0, -sway * 0.02, -this.lean * 0.2);
    rot(B['首'], this.look.y * -0.3, this.look.x * 0.35, 0);
    rot(B['頭'], this.look.y * -0.45, this.look.x * 0.5, Math.sin(t * 0.55) * 0.04 - this.look.x * 0.12);
    rot(B['左肩'], 0, 0, 0.02 * breath);
    rot(B['右肩'], 0, 0, -0.02 * breath);
    rot(B['左腕'], 0, 0, Math.sin(t * 0.9 + 1) * 0.025);
    rot(B['右腕'], 0, 0, -Math.sin(t * 0.9 + 1) * 0.025);
    // 眼球跟隨
    rot(B['両目'], this.look.y * -0.25, this.look.x * 0.35, 0);

    // 點擊反應
    let exprV = 0;
    if (this.react) {
      const r = this.react;
      r.t += dt;
      const p = r.t / r.dur;
      exprV = p < 0.12 ? p / 0.12 : p > 0.8 ? Math.max(0, (1 - p) / 0.2) : 1;
      const hop = r.t < 0.42 ? Math.sin((r.t / 0.42) * Math.PI) : 0;
      const center = B['センター'] || B['全ての親'];
      if (center) center.position.y += hop * this.modelHeight * 0.035;
      rot(B['頭'], 0, 0, Math.sin(Math.min(1, r.t / 0.4) * Math.PI) * 0.12);
      if (r.expr) this.setMorph(r.expr, exprV);
      if (r.mouth) this.setMorph(r.mouth, exprV * 0.7);
      if (r.t >= r.dur) this.react = null;
    }

    const P = this.poser;
    P.lift = this.stanceStyle ? this.stanceLift || 0 : 0;
    P.float = this.walkFloat ? 1 : 0;
    this.actionYaw = 0;
    // 踮腳站姿：走路 / 被拿起 / 飛行時淡出
    const wantLeg = !this.state || this.state.name === 'sleep' ? 1 : 0;
    this.legW += Math.sign(wantLeg - this.legW) * Math.min(Math.abs(wantLeg - this.legW), dt * 4);
    if (this.legW > 0.001) {
      P.w = S(this.legW);
      if (this.stanceStyle) legStance(P, t, this.stanceLift || 0);
      else { normalLegs(P, t); normalArms(P, t); }
    }
    const STS = this.stateDefs;
    // 持續狀態（淡入 / 淡出）
    if (this.stateFade) {
      const f = this.stateFade;
      f.t += dt; f.w -= dt / stateFadeTime(f.name);
      if (f.w <= 0) this.stateFade = null;
      else { P.w = S(f.w); STS[f.name](P, f.t); }
    }
    if (this.state) {
      const st = this.state;
      st.t += dt; st.w = Math.min(1, st.w + dt / stateFadeTime(st.name));
      P.w = S(st.w);
      STS[st.name](P, st.t);
      if (st.name === 'sleep') exprV = 1; // 睡覺時不眨眼
    }
    // 內建動作
    if (this.action) {
      const a = this.action;
      const def = this.actionDefs[a.key];
      a.t += dt;
      const fade = Math.min(0.35, def.dur * 0.25);
      P.w = 1;
      P.from = a.from; P.fromState = a.fromState;
      def.pose(P, a.t, S(Math.min(1, a.t / fade, Math.max(0, (def.dur - a.t) / fade))));
      exprV = 1;
      if (a.t >= def.dur) {
        this.action = null;
        if (this.onActionEnd) this.onActionEnd(a.key);
      }
    }
    P.w = 1;
    // 走路時轉向行進方向：臨界阻尼彈簧（從靜止慢慢加速、到位前慢慢減速，不會一開始就猛轉，
    // 身體的碰撞體也不會一下子甩開頭髮和裙擺）；約 turnTime 秒轉完（設定「轉身時間」）
    const targetYaw = this.state && this.state.name === 'walk' ? (this.state.dir || 1) * 1.15 : 0;
    const om = 4.7 / Math.max(0.1, this.turnTime || 0.8);
    { // 解析解（任何幀率都穩定）
      const e = this.faceYaw - targetYaw, v = this.faceYawV, c = (v + om * e) * dt, x = Math.exp(-om * dt);
      this.faceYaw = targetYaw + (e + c) * x;
      this.faceYawV = (v - om * c) * x;
    }
    this.mesh.rotation.y = this.faceYaw + this.actionYaw;
    if (exprV < 0.5 && !this.eyeLock) this.blink(dt);
  }

  // ------------------------------------------------------------ 主迴圈

  frame(now) {
    if (this.paused) { this.lastRaf = 0; return; }
    const minGap = 1000 / (this.settings.fps || 60) - 2;
    // 螢幕更新間隔（只用「跳過不畫」的幀量，不受渲染速度影響）
    if (this.lastRaf && this.skipped) {
      const g = now - this.lastRaf;
      if (g > 4 && g < 60) this.displayGap = this.displayGap ? this.displayGap * 0.9 + g * 0.1 : g;
    }
    this.lastRaf = now;
    if (now - this.lastFrame < minGap) { this.skipped = true; return; }
    this.skipped = false;
    if (this.lastFrame) this.adaptResolution(now - this.lastFrame);
    this.lastFrame = now;
    const dt = Math.min(this.clock.getDelta(), 1 / 15);
    if (this.controls) {
      this.controls.update();
    }
    if (this.motionPaused) {
      // 暫停中：只重畫（可轉視角）；表情等設定改了就用同一個時間點重算一次姿勢
      if (this.mesh && this.poseDirty) {
        this.poseDirty = false;
        this.pose(0);
        if (this.phys && this.settings.physics) this.phys.apply(this.mesh);
      }
      this.effect.render(this.scene, this.camera);
      this.readProbes();
      return;
    }
    this.time += dt;
    this.poseDirty = false;
    this.simulate(dt);
    this.effect.render(this.scene, this.camera);
    this.readProbes();
  }

  /**
   * 畫面上 (x, y)（CSS px）附近有沒有畫到東西（不透明度 > 約 8%）；在下一次繪製後讀取。
   * Windows 版用來讓透明的地方點下去穿透到後面的視窗。
   */
  probeAlpha(x, y, r = 3) {
    return new Promise((resolve) => {
      (this.probes ||= []).push({ x, y, r, resolve });
      setTimeout(() => resolve(null), 300); // 沒在繪製（暫停等）就不判斷
    });
  }

  readProbes() {
    if (!this.probes || !this.probes.length) return;
    const list = this.probes; this.probes = [];
    const gl = this.renderer.getContext(), c = this.canvas;
    const k = c.width / Math.max(1, c.clientWidth);
    for (const p of list) {
      const n = Math.max(1, Math.round(p.r * 2 * k));
      const px = Math.round(p.x * k - n / 2), py = Math.round(c.height - p.y * k - n / 2);
      const x0 = Math.max(0, px), y0 = Math.max(0, py), x1 = Math.min(c.width, px + n), y1 = Math.min(c.height, py + n);
      if (x1 <= x0 || y1 <= y0) { p.resolve(false); continue; }
      const buf = new Uint8Array((x1 - x0) * (y1 - y0) * 4);
      gl.readPixels(x0, y0, x1 - x0, y1 - y0, gl.RGBA, gl.UNSIGNED_BYTE, buf);
      let hit = false;
      for (let i = 3; i < buf.length; i += 4) if (buf[i] > 20) { hit = true; break; }
      p.resolve(hit);
    }
  }

  /**
   * 動態解析度：實際幀間隔持續超過目標時（手機跑不動、發熱降頻），逐步降低渲染解析度；
   * 順暢一段時間後再慢慢調回來。
   */
  adaptResolution(gap) {
    if (this.settings.adaptive === false || !this.mesh) {
      if (this.dynScale && this.dynScale !== 1) { this.dynScale = 1; this.renderer.setPixelRatio(this.pixelRatioFor(this.settings.quality)); this.resize(); }
      return;
    }
    const target = Math.max(1000 / (this.settings.fps || 60), this.displayGap || 1000 / 60);
    gap = Math.min(gap, 250);
    this.gapAvg = this.gapAvg ? this.gapAvg * 0.94 + gap * 0.06 : target;
    this.adaptT = (this.adaptT || 0) + gap;
    if (this.adaptT < 1500) return;
    this.adaptT = 0;
    const k0 = this.dynScale || 1;
    let k = k0;
    if (this.gapAvg > target * 1.3) k = Math.max(0.55, k * 0.85);
    else if (this.gapAvg < target * 1.08 && k < 1) { this.goodT = (this.goodT || 0) + 1; if (this.goodT >= 3) { k = Math.min(1, k / 0.9); this.goodT = 0; } }
    else this.goodT = 0;
    if (k === k0) return;
    this.dynScale = k;
    this.renderer.setPixelRatio(Math.max(0.75, this.pixelRatioFor(this.settings.quality) * k));
    this.resize();
  }

  /** 拖曳結束後，讓平移量緩慢歸零（避免浮點誤差累積），相機同步移動所以畫面不變 */
  recenterRig(dt) {
    const r = this.rig.position;
    if (r.lengthSq() > 1e4) {
      // 太遠了：直接整體歸位並重置物理
      this.camera.position.sub(r);
      this.ripples.shift(-r.x, -r.y);
      r.set(0, 0, 0);
      this.physReset(0);
    }
  }

  /** 拍照：以目前視角輸出透明背景 PNG（dataURL），自動裁掉四周空白 */
  snapshot(scale = 2) {
    const r = this.renderer;
    const size = r.getSize(new THREE.Vector2());
    const pr = r.getPixelRatio();
    const max = r.capabilities.maxTextureSize || 4096;
    const ratio = Math.min(scale * (window.devicePixelRatio > 1 ? 1.5 : 1), max / Math.max(size.x, size.y));
    r.setPixelRatio(ratio);
    r.setSize(size.x, size.y, false);
    this.effect.render(this.scene, this.camera);
    const src = r.domElement;
    const full = document.createElement('canvas');
    full.width = src.width; full.height = src.height;
    const ctx = full.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(src, 0, 0);
    r.setPixelRatio(pr);
    r.setSize(size.x, size.y, false);
    this.effect.render(this.scene, this.camera);
    // 依 alpha 找出角色範圍
    const { data, width, height } = ctx.getImageData(0, 0, full.width, full.height);
    let x0 = width, y0 = height, x1 = -1, y1 = -1;
    for (let y = 0; y < height; y++) {
      const row = y * width * 4;
      for (let x = 0; x < width; x++) {
        if (data[row + x * 4 + 3] > 8) {
          if (x < x0) x0 = x; if (x > x1) x1 = x;
          if (y < y0) y0 = y; if (y > y1) y1 = y;
        }
      }
    }
    if (x1 < 0) return full.toDataURL('image/png');
    const pad = Math.round(Math.max(width, height) * 0.02);
    x0 = Math.max(0, x0 - pad); y0 = Math.max(0, y0 - pad);
    x1 = Math.min(width - 1, x1 + pad); y1 = Math.min(height - 1, y1 + pad);
    const out = document.createElement('canvas');
    out.width = x1 - x0 + 1; out.height = y1 - y0 + 1;
    out.getContext('2d').drawImage(full, x0, y0, out.width, out.height, 0, 0, out.width, out.height);
    return out.toDataURL('image/png');
  }
}

const _q = new THREE.Quaternion();
const _qid = new THREE.Quaternion();
const _e = new THREE.Euler();
const _v = new THREE.Vector3();
const S = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };

function waitTextures(mesh) {
  const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
  const texs = new Set();
  for (const m of mats) for (const k of ['map', 'matcap', 'gradientMap']) if (m[k]) texs.add(m[k]);
  return Promise.all([...texs].map((t) => new Promise((res) => {
    if (t.image || !t.readyCallbacks) return res();
    t.readyCallbacks.push(() => res());
    setTimeout(res, 15000);
  })));
}

// ------------------------------------------------------------ 主執行緒物理（Worker 無法使用時的備援）

let mainAmmo = null;
function ensureMainAmmo() {
  if (!mainAmmo) {
    mainAmmo = new Promise((resolve, reject) => {
      const go = () => window.Ammo().then((lib) => { window.Ammo = lib; resolve(); }, reject);
      if (typeof window.Ammo === 'function') return go();
      if (typeof window.Ammo === 'object') return resolve();
      const sc = document.createElement('script');
      sc.src = 'ammo.wasm.js';
      sc.onload = go;
      sc.onerror = () => reject(new Error('ammo load failed'));
      document.head.append(sc);
    });
  }
  return mainAmmo;
}

/**
 * 物理至少累積這麼多時間才送出一步。60Hz 螢幕的幀間隔會有 ±1ms 的抖動，門檻設在 1/61 秒時
 * 約四分之一的幀會被跳過、下一幀再補兩步，頭髮看起來一頓一頓的；1/75 秒就不會。
 */
const MIN_STEP = 1 / 75;

/** 拖曳 / 甩動時模型在物理世界裡每秒最多移動幾個身高（再快頭髮會被碰撞體穿過去而卡住） */
const NORMAL_STATE_DEFS = { ...STATES, ...NORMAL_STATES };
const NORMAL_ACTION_DEFS = { ...ACTIONS, ...NORMAL_ACTIONS };
const RIG_MAX_SPEED = 1.5;
const RIG_MAX_ACCEL = 8;
/** 纏住偵測：骨骼比平常多轉 70° 以上算翻過去了，有 3 根以上就重新擺好物理 */
const TANGLE_BONE = 70 / 57.3;
const TANGLE_BONES = 3;

/** 外衣材質名稱（簡繁中文、日文、英文） */
const OUTER_RE = /袖|披肩|披风|披風|斗篷|裙|带|帶|sleeve|skirt|cape|cloak|coat|ribbon/i;
/** 頭飾材質 */
const HEAD_RE = /头饰|頭飾|髪飾|帽|headdress|headwear|tiara|crown/i;
/** 頭部骨骼（連身裙材質裡綁在頭上的部分算頭飾，例如側邊的髮夾） */
const HEAD_BONE_RE = /^(頭|head)$/i;
/** 上衣與裙子同材質的連身裙：只隱藏不在軀幹上的部分 */
const DRESS_RE = /裙|dress|skirt/i;
/** 軀幹骨骼（胸口、領口跟著它們動） */
const TORSO_RE = /^(上半身\d?|首|upper ?body\d?|neck|chest|spine)$/i;

/** 狀態淡入 / 淡出的秒數：手臂動作大的狀態（下落張開雙手、飄浮）慢一點，手才會連貫地張開、放下 */
const STATE_FADE = { fly: 0.6, float: 0.5, held: 0.35 };
function stateFadeTime(name) { return STATE_FADE[name] || 0.25; }

class MainPhysics {
  constructor(mesh) {
    const d = mesh.geometry.userData.MMD;
    const names = mesh.skeleton.bones.map((b) => b.name);
    this.physics = new MMDPhysics(mesh, patchRigidBodies(d.rigidBodies, names), d.constraints, { unitStep: 1 / 60, maxStepNum: 2 });
    this.tuner = new PhysicsTuner(this.physics, names);
    this.guard = new PenetrationGuard(this.physics);
    this.acc = 0;
    this.mesh = mesh;
  }
  follow() {
    const e = this.mesh.matrixWorld.elements;
    this.tuner.follow(e[12], e[13], e[14]);
  }
  tick(mesh, dt) {
    // 與 Worker 版相同：最多 60Hz 更新，避免高幀率時物理跑太快
    this.acc = Math.min(this.acc + dt, 2 / 60);
    if (this.acc < MIN_STEP) { this.reapply(); return; }
    this.follow();
    this.physics.update(this.acc);
    this.guard.check();
    this.guarded = this.guard.ignored;
    this.acc = 0;
    this.save();
  }
  save() {
    this.last = this.physics.bodies.filter((b) => b.params.type !== 0 && b.bone)
      .map((b) => [b.bone, b.bone.position.clone(), b.bone.quaternion.clone(), b.params.type === 1]);
  }
  reapply() {
    if (!this.last) return;
    for (const [bone, p, q, pos] of this.last) { if (pos) bone.position.copy(p); bone.quaternion.copy(q); }
  }
  apply() { }
  reset(mesh, warmup) { this.physics.reset(); if (warmup) this.physics.warmup(warmup); this.tuner.forget(); this.guard.forget(); this.follow(); this.save(); }
  setGravity(k) { this.tuner.set({ gravity: k }); }
  setWind(x, y, z) { this.tuner.setWind(x, y, z); }
  tune(opts) { this.tuner.set(opts); }
  dispose() { try { Ammo.destroy(this.physics.world); } catch (_) { } }
}
