// 後製：HDR 畫面 → 多層泛光 → 色調映射、調色、暗角。
import * as THREE from 'three';
const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }', LV = 5;
const mat = (fs, uniforms) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: `precision highp float; varying vec2 v; ${fs}`, uniforms, depthTest: false, depthWrite: false });
const rt = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, ...o });
export class Post {
  constructor(renderer) {
    this.r = renderer; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.quad);
    this.down = Array.from({ length: LV }, () => rt()); this.up = Array.from({ length: LV - 1 }, () => rt());
    this.mD = mat(`uniform sampler2D t; uniform vec2 px; uniform float first; vec3 s(vec2 o){ vec3 c=min(texture2D(t,v+o*px).rgb,vec3(30.)); if(first>.5){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(.65,1.7,l)/(1.+l*.08); } return c; }
      void main(){ vec3 c=s(vec2(0.))*4.+s(vec2(-1.,-1.))+s(vec2(1.,-1.))+s(vec2(-1.,1.))+s(vec2(1.,1.)); gl_FragColor=vec4(c/8.,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } });
    this.mU = mat(`uniform sampler2D t,b; uniform vec2 px; void main(){ vec3 c=vec3(0.); c+=texture2D(t,v+px*vec2(-1.,0.)).rgb+texture2D(t,v+px*vec2(1.,0.)).rgb+texture2D(t,v+px*vec2(0.,-1.)).rgb+texture2D(t,v+px*vec2(0.,1.)).rgb; c+=2.*(texture2D(t,v+px*vec2(-.5,-.5)).rgb+texture2D(t,v+px*vec2(.5,-.5)).rgb+texture2D(t,v+px*vec2(-.5,.5)).rgb+texture2D(t,v+px*vec2(.5,.5)).rgb); gl_FragColor=vec4(texture2D(b,v).rgb+c/12.*.9,1.); }`, { t: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() } });
    this.mC = mat(`uniform sampler2D t,b; uniform float bloom,exposure,time; uniform vec3 lo,hi;
      vec3 aces(vec3 c){ c=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777)*c; vec3 a=c*(c+.0245786)-.000090537, d=c*(.983729*c+.4329510)+.238081; return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/d),0.,1.); }
      void main(){ vec2 q=v-.5; vec3 c=max(texture2D(t,v).rgb,0.)+texture2D(b,v).rgb*bloom; c*=exposure*(1.-dot(q,q)*.62); c=aces(c); c=lo*(1.-c)*(1.-c)*.6+c*mix(vec3(1.),hi,c);
        float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,1.08); c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));
        c+=(fract(sin(dot(gl_FragCoord.xy+time,vec2(12.9898,78.233)))*43758.5453)-.5)*.012; gl_FragColor=vec4(c,1.); }`,
    { t: { value: null }, b: { value: null }, bloom: { value: 0.5 }, exposure: { value: 1 }, time: { value: 0 }, lo: { value: new THREE.Color(0) }, hi: { value: new THREE.Color(1, 1, 1) } });
  }
  size(w, h, samples) {
    if (this.main && this.w === w && this.h === h && this.main.samples === samples) return; this.w = w; this.h = h;
    this.main?.dispose(); this.main = rt({ depthBuffer: true, samples }); this.main.setSize(w, h);
    for (let i = 0; i < LV; i++) { const k = 2 ** (i + 1), a = Math.max(2, Math.round(w / k)), b = Math.max(2, Math.round(h / k)); this.down[i].setSize(a, b); this.up[i]?.setSize(a, b); }
  }
  pass(m, to) { this.quad.material = m; this.r.setRenderTarget(to); this.r.render(this.sc, this.cam); }
  finish(bloom) {
    const D = this.mD.uniforms, P = this.mU.uniforms, C = this.mC.uniforms;
    if (bloom) {
      let src = this.main; for (let i = 0; i < LV; i++) { D.t.value = src.texture; D.px.value.set(1 / src.width, 1 / src.height); D.first.value = i ? 0 : 1; this.pass(this.mD, this.down[i]); src = this.down[i]; }
      for (let i = LV - 2; i >= 0; i--) { P.t.value = src.texture; P.b.value = this.down[i].texture; P.px.value.set(1 / src.width, 1 / src.height); this.pass(this.mU, this.up[i]); src = this.up[i]; }
      C.b.value = src.texture;
    }
    C.t.value = this.main.texture; C.bloom.value = bloom ? this.strength / LV * 1.6 : 0; this.pass(this.mC, null);
  }
}
