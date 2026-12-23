import * as THREE from 'three';
const RIP = 28, DROPS = 220;

/** 淺水面：腳步在上面推出一圈圈波紋，方向與強弱都看得出來。 */
export class Water {
  constructor(size) {
    this.rip = Array.from({ length: RIP }, () => new THREE.Vector4(0, 0, 99, 0)); this.i = 0;
    this.mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, rip: { value: this.rip } },
      vertexShader: 'varying vec2 p; void main(){ p=(modelMatrix*vec4(position,1.)).xz; gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }',
      fragmentShader: `precision highp float; varying vec2 p; uniform float t; uniform vec4 rip[${RIP}];
        float w(vec2 q){ return sin(q.x*1.7+sin(q.y*1.1+t*.5)*1.6+t*.35)+sin(q.y*1.9+sin(q.x*.9-t*.4)*1.7-t*.3); }
        void main(){
          float a=.42; vec3 c=vec3(.10,.30,.34);
          float n=abs(w(p)); if(n<.055){ c=vec3(.42,.68,.70); a=.5; }
          float ring=0.;
          for(int i=0;i<${RIP};i++){ vec4 r=rip[i]; if(r.z>1.6) continue; float d=distance(p,r.xy); float R=.18+r.z*(1.1+r.w*1.1);
            float th=(.05+.05*r.w)*(1.-r.z/1.6); if(abs(d-R)<th) ring=max(ring,1.-r.z/1.6); if(r.w>.6&&abs(d-R*.55)<th) ring=max(ring,.8*(1.-r.z/1.6)); }
          if(ring>0.){ c=mix(c,vec3(.93,1.,1.),step(.02,ring)); a=mix(a,.95,step(.12,ring)*(.4+.6*ring)); }
          gl_FragColor=vec4(c,a);
          #include <colorspace_fragment>
        }`,
    });
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(size[0], size[1]).rotateX(-Math.PI / 2), this.mat);
    this.mesh.position.set(size[0] / 2, 0.07, size[1] / 2); this.mesh.userData.own = true;
  }
  ripple(x, z, power) { this.rip[this.i].set(x, z, 0, power); this.i = (this.i + 1) % RIP; }
  update(dt) { this.mat.uniforms.t.value += dt; for (const r of this.rip) r.z += dt; }
}

/** 水花／塵土／金屬火花共用一組實例。 */
export class Drops {
  constructor() {
    this.mesh = new THREE.InstancedMesh(new THREE.OctahedronGeometry(1, 0), new THREE.MeshBasicMaterial(), DROPS);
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
