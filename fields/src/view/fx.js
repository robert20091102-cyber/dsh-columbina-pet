import * as THREE from 'three';
import { U } from './materials.js';
const RIP = 28, DROPS = 220;

/** 淺水面：法線由水波與腳步漣漪算出，折出倒影；漣漪邊緣帶亮線，方向與強弱都讀得到。 */
export class Water {
  constructor(size) {
    this.rip = Array.from({ length: RIP }, () => new THREE.Vector4(0, 0, 99, 0)); this.i = 0;
    this.mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: { ...U, t: { value: 0 }, rip: { value: this.rip } },
      vertexShader: 'varying vec3 p; void main(){ vec4 w=modelMatrix*vec4(position,1.); p=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
      fragmentShader: `precision highp float; varying vec3 p; uniform float t,uReflOn; uniform vec4 rip[${RIP}]; uniform sampler2D uDetail,uRefl,uProbe; uniform vec2 uRes,uSize;
        vec3 dec(vec3 c){ return c*c*c*25.133; }
        void main(){
          vec2 q=p.xz; vec3 V=cameraPosition-p; float d=length(V); V/=d; float far=1./(1.+d*.055);
          vec2 s=(texture2D(uDetail,q*.16+t*vec2(.012,.008)).ba-.5)*.55+(texture2D(uDetail,q*.31-t*vec2(.01,.014)).ba-.5)*.5; s*=.5*far;
          s+=vec2(cos(q.x*1.3+q.y*.7+t*.8),cos(q.y*1.6-q.x*.5-t*.7))*.008; float line=0.;
          for(int i=0;i<${RIP};i++){ vec4 r=rip[i]; if(r.z>1.8) continue; vec2 e=q-r.xy; float l=length(e)+1e-4, R=.15+r.z*(1.1+r.w*1.1), w=.10+.10*r.w, x=(l-R)/w, k=exp(-x*x)*(1.-r.z/1.8)*(.35+r.w); s+=e/l*(-x)*k*.55*far; line=max(line,smoothstep(.55,1.,exp(-x*x*2.5))*(1.-r.z/1.8)*(.18+.5*r.w)); }
          vec3 N=normalize(vec3(-s.x,1.,-s.y)); float F=.03+.97*pow(1.-max(dot(N,V),0.),4.2);
          vec3 pb=dec(texture2D(uProbe,clamp(q/uSize,.012,.988)).rgb); vec3 rf=pb*.18+vec3(.008,.014,.024);
          if(uReflOn>.5){ vec2 uv=vec2(gl_FragCoord.x/uRes.x,1.-gl_FragCoord.y/uRes.y)+s*vec2(.5,.8); rf=textureLod(uRefl,clamp(uv,.003,.997),.6).rgb; }
          vec3 body=vec3(.012,.036,.042)*(pb*.8+.05); float a=mix(.5,1.,F); vec3 c=(body*(1.-F)*.8+rf*F)/a+line*(pb*.2+rf*.7+vec3(.05,.08,.1)); a=max(a,line*.8);
          gl_FragColor=vec4(c,a);
        }`,
    });
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(size[0], size[1]).rotateX(-Math.PI / 2), this.mat);
    this.mesh.position.set(size[0] / 2, 0.07, size[1] / 2); this.mesh.userData.own = true;
  }
  ripple(x, z, power) { this.rip[this.i].set(x, z, 0, power); this.i = (this.i + 1) % RIP; }
  update(dt) { this.mat.uniforms.t.value += dt; for (const r of this.rip) r.z += dt; }
}

/** 浮塵：跟著鏡頭循環的細點，亮度取當地的探針光。 */
export class Dust {
  constructor(size, col, n = 420) {
    const g = new THREE.BufferGeometry(), a = new Float32Array(n * 3).map(() => Math.random()); g.setAttribute('position', new THREE.BufferAttribute(a, 3));
    this.mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { ...U, c: { value: new THREE.Vector3() }, col: { value: new THREE.Color(col) } },
      vertexShader: `uniform vec3 c; uniform float uT; uniform vec2 uSize,uRes; uniform sampler2D uProbe; varying float b; void main(){ vec3 B=vec3(18.,6.,18.); vec3 q=mod(position*B+vec3(uT*.12+sin(uT*.3+position.y*40.)*.3,-uT*.05,uT*.07+cos(uT*.23+position.x*40.)*.3)-c,B)-B*.5+c; vec4 v=viewMatrix*vec4(q,1.); float d=-v.z; vec3 p=texture2D(uProbe,clamp(q.xz/uSize,.01,.99)).rgb; b=(.15+dot(p*p*p,vec3(6.)))*smoothstep(.4,2.,d)*smoothstep(9.,5.,d)*step(.05,q.y)*(.4+position.x); gl_Position=projectionMatrix*v; gl_PointSize=max(1.,uRes.y*.0042*(.5+position.z)/max(d,.3)*2.); }`,
      fragmentShader: 'uniform vec3 col; varying float b; void main(){ float r=length(gl_PointCoord-.5); gl_FragColor=vec4(col*b*smoothstep(.5,.1,r)*.5,1.); }' });
    this.mesh = new THREE.Points(g, this.mat); this.mesh.frustumCulled = false; this.mesh.userData.own = true;
  }
  update(cam) { this.mat.uniforms.c.value.copy(cam.position); }
}

/** 天空：漸層、日月暈、雲與星。 */
export function sky(L) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(L.top) }, mid: { value: new THREE.Color(L.mid) }, fogc: { value: new THREE.Color(L.fog[0]) }, sun: { value: new THREE.Vector3(...L.sun).normalize() }, sc: { value: new THREE.Color(L.sunCol) }, stars: { value: L.stars }, uT: U.uT, uDetail: U.uDetail },
    vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 d; uniform vec3 top,mid,fogc,sun,sc; uniform float stars,uT; uniform sampler2D uDetail;
      void main(){ vec3 n=normalize(d); float h=max(n.y,0.); vec3 c=mix(mid,top,pow(smoothstep(0.,.75,h),.62)); c=mix(fogc,c,smoothstep(-.02,.16,n.y)); float k=max(dot(n,sun),0.);
        vec2 u=n.xz/(h+.16)*.055; float cl=texture2D(uDetail,u+uT*.0006).r*.62+texture2D(uDetail,u*2.7-uT*.0009).r*.38; cl=smoothstep(.5,.78,cl)*smoothstep(.02,.22,n.y); c=mix(c,mix(c*.75,sc*1.1,.28+.6*pow(k,3.)),cl*.75);
        c+=sc*(pow(k,6.)*.35+pow(k,90.)*1.4+smoothstep(.9991,.9995,k)*18.*(1.-cl*.8));
        if(stars>0.){ vec3 g=floor(n*150.); float r=fract(sin(dot(g,vec3(12.99,78.23,37.72)))*43758.5); vec3 f=fract(n*150.)-.5; c+=stars*step(.9965,r)*smoothstep(.35,0.,length(f))*(1.-cl)*smoothstep(.05,.4,n.y)*1.6; }
        gl_FragColor=vec4(c,1.); }` }));
  m.renderOrder = -5; m.frustumCulled = false; m.userData.own = true; return m;
}
let soft; /** 腳下的接觸陰影，暗處的人物才不會浮著。 */
export function blob(s) {
  if (!soft) { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 2, 32, 32, 31); r.addColorStop(0, 'rgba(0,0,0,.78)'); r.addColorStop(0.45, 'rgba(0,0,0,.4)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); soft = [new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), color: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })]; }
  const m = new THREE.Mesh(...soft); m.name = 'blob'; m.position.y = 0.03; m.scale.setScalar(s); return m;
}

/** 水花／塵土／金屬火花共用一組實例。 */
export class Drops {
  constructor() {
    this.mesh = new THREE.InstancedMesh(new THREE.OctahedronGeometry(1, 0), new THREE.MeshBasicMaterial({ color: 0xffffff }), DROPS);
    this.mesh.frustumCulled = false; this.p = Array.from({ length: DROPS }, () => ({ life: 0 })); this.i = 0; this.m = new THREE.Matrix4(); this.c = new THREE.Color(); this.mesh.userData.own = true;
    for (let i = 0; i < DROPS; i++) { this.mesh.setMatrixAt(i, this.m.makeScale(0, 0, 0)); this.mesh.setColorAt(i, this.c); }
  }
  burst(x, y, z, n, { col = 0xeefcff, up = 2.4, out = 1.4, dir = null, size = 0.045, life = 0.6, g = 9 } = {}) {
    for (let k = 0; k < n; k++) {
      const q = this.p[this.i], a = Math.random() * 6.283, s = out * (0.4 + Math.random() * 0.8);
      Object.assign(q, { x, y, z, vx: Math.cos(a) * s + (dir ? dir.x : 0), vz: Math.sin(a) * s + (dir ? dir.z : 0), vy: up * (0.6 + Math.random() * 0.7), life, max: life, size: size * (0.6 + Math.random() * 0.9), g });
      this.mesh.setColorAt(this.i, this.c.set(col)); this.i = (this.i + 1) % DROPS;
    }
    this.mesh.instanceColor.needsUpdate = true;
  }
  update(dt) {
    for (let i = 0; i < DROPS; i++) {
      const q = this.p[i]; if (q.life <= 0) continue;
      q.life -= dt; q.vy -= q.g * dt; q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; if (q.y < 0.02) q.life = Math.min(q.life, 0.02);
      const s = q.life > 0 ? q.size * Math.min(1, q.life / q.max * 1.6) : 0; this.m.makeScale(s, s * 1.5, s).setPosition(q.x, q.y, q.z); this.mesh.setMatrixAt(i, this.m);
    }
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}

/** 只有場景本身會發出的聲音；沒有預警音。 */
export class Sound {
  constructor() { this.on = true; this.ctx = null; }
  start() {
    if (this.ctx) { this.ctx.resume?.(); return; }
    try {
      const A = window.AudioContext || window.webkitAudioContext; if (!A) return; const c = (this.ctx = new A());
      this.out = c.createGain(); this.out.gain.value = 0.5; this.out.connect(c.destination);
      const b = (this.noise = c.createBuffer(1, c.sampleRate, c.sampleRate)), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    } catch { this.ctx = null; }
  }
  chain(vol, pan) { const c = this.ctx, g = c.createGain(), p = c.createStereoPanner ? c.createStereoPanner() : null; g.gain.value = vol; if (p) { p.pan.value = pan; g.connect(p).connect(this.out); } else g.connect(this.out); return g; }
  hiss(f, dur, vol, pan = 0, q = 0.8) {
    if (!this.on || !this.ctx || vol < 0.004) return; const c = this.ctx, s = c.createBufferSource(), b = c.createBiquadFilter(), g = this.chain(0, pan), t = c.currentTime;
    s.buffer = this.noise; b.type = 'bandpass'; b.frequency.setValueAtTime(f, t); b.frequency.exponentialRampToValueAtTime(f * 0.5, t + dur); b.Q.value = q;
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0005, t + dur); s.connect(b).connect(g); s.start(t, Math.random() * 0.5, dur + 0.05);
  }
  tone(f0, f1, dur, vol, pan = 0, type = 'sine') {
    if (!this.on || !this.ctx || vol < 0.004) return; const c = this.ctx, o = c.createOscillator(), g = this.chain(0, pan), t = c.currentTime;
    o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0005, t + dur); o.connect(g); o.start(t); o.stop(t + dur);
  }
}
