// 材質：標準 PBR 加上烘焙光照、光照探針、世界座標細節紋理與地面反射。
import * as THREE from 'three';
const RANGE = 8 * Math.PI; // 烘焙值是 (E/π/8)^(1/3)
const black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); black.needsUpdate = true;

/** 可無縫拼貼的細節圖：R 大片髒污、G 細顆粒、BA 法線斜率。 */
function detail(N = 512) {
  const rnd = (() => { let a = 77; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; })();
  const layer = (P, out, amp) => { const g = Float32Array.from({ length: P * P }, rnd), s = P / N; for (let y = 0; y < N; y++) { const v = y * s, j = v | 0, b = v - j, fb = b * b * (3 - 2 * b), j1 = ((j + 1) % P) * P, j0 = j * P; for (let x = 0; x < N; x++) { const u = x * s, i = u | 0, a = u - i, fa = a * a * (3 - 2 * a), i1 = (i + 1) % P, p = g[j0 + i], q = g[j1 + i]; out[y * N + x] += amp * (p + (g[j0 + i1] - p) * fa) * (1 - fb) + amp * (q + (g[j1 + i1] - q) * fa) * fb; } } };
  const A = new Float32Array(N * N), B = new Float32Array(N * N), D = new Uint8Array(N * N * 4);
  [[4, 0.42], [8, 0.26], [16, 0.16], [32, 0.1], [64, 0.06]].forEach(([p, a]) => layer(p, A, a)); [[32, 0.3], [64, 0.3], [128, 0.25], [256, 0.15]].forEach(([p, a]) => layer(p, B, a));
  for (let k = 0; k < 90; k++) { let x = rnd() * N, y = rnd() * N; const a = rnd() * 6.28, L = 20 + rnd() * 90, w = 0.1 + rnd() * 0.18; for (let i = 0; i < L; i++) { B[(((y + Math.sin(a) * i) & (N - 1)) * N) + ((x + Math.cos(a) * i) & (N - 1))] -= w; } }
  const c = (v) => Math.max(0, Math.min(255, v * 255)), M = N - 1;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = y * N + x, r = y * N + ((x + 1) & M), d = ((y + 1) & M) * N + x; D[i * 4] = c((A[i] - 0.5) * 2 + 0.5); D[i * 4 + 1] = c(B[i]); D[i * 4 + 2] = c(0.5 + (B[r] - B[i]) * 1.6 + (A[r] - A[i]) * 3); D[i * 4 + 3] = c(0.5 + (B[d] - B[i]) * 1.6 + (A[d] - A[i]) * 3); }
  const t = new THREE.DataTexture(D, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
/** 全部材質共用的即時參數。 */
export const U = {
  uDetail: { value: detail() }, uLm: { value: black }, uProbe: { value: black }, uSize: { value: new THREE.Vector2(1, 1) }, uRefl: { value: black }, uReflOn: { value: 0 }, uRes: { value: new THREE.Vector2(1, 1) },
  uWet: { value: 0.6 }, uT: { value: 0 }, uRim: { value: 0.5 },
};
export const nullTex = black;
const VS = `varying vec3 vW; varying vec3 vWN;`;
const PARS = `varying vec3 vW; varying vec3 vWN; uniform sampler2D uDetail,uLm,uProbe,uRefl; uniform vec2 uSize,uRes; uniform float uReflOn,uWet,uT,uRim;
vec3 dec(vec3 t){ return t*t*t*${RANGE.toFixed(4)}; } float lumi(vec3 c){ return dot(c,vec3(.2126,.7152,.0722)); }
vec3 probeAt(vec2 p){ return dec(texture2D(uProbe, clamp(p/uSize,.012,.988)).rgb); }`;
const inject = (mat, key, edit) => {
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${VS}\n${key === 'static' ? 'varying vec2 vLm;' : ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;\n${key === 'basic' ? 'vWN=vec3(0.);' : 'vWN=normalize(mat3(modelMatrix)*objectNormal);'}\n${key === 'static' ? 'vLm=uv;' : ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${PARS}\n${key === 'static' ? 'varying vec2 vLm;' : ''}`); edit(s);
  };
  mat.customProgramCacheKey = () => key; return mat;
};
const swap = (s, a, b) => { if (!s.fragmentShader.includes(a)) throw new Error('著色器插入點不存在：' + a); s.fragmentShader = s.fragmentShader.replace(a, b); };
// 頂點色 alpha：1 霧面、.8 烤漆、.55 裸金屬、.3 濕亮
const SURF = `float kM=1.-step(.68,vColor.a), kP=step(.68,vColor.a)*(1.-step(.9,vColor.a)); kM*=step(.42,vColor.a); float kW=1.-step(.42,vColor.a);`;

export function lit(kind, o = {}) {
  const st = kind === 'static', leaf = kind === 'leaf', m = new THREE.MeshStandardMaterial({ vertexColors: !leaf, roughness: 1, metalness: 0, envMapIntensity: 1, shadowSide: THREE.DoubleSide, ...o });
  return inject(m, kind, (s) => {
    swap(s, '#include <color_fragment>', leaf ? `float grain=.75+.5*fract(sin(dot(floor(vW.xz*3.),vec2(12.9,78.2)))*43758.5); diffuseColor.rgb*=grain;` : `${SURF} diffuseColor.rgb*=vColor.rgb; diffuseColor.a=1.;
      vec3 wn=normalize(vWN), an=abs(wn); vec3 dx=dFdx(vW), dy=dFdy(vW); vec2 duv,gx,gy; float ax=an.y>.62?1.:an.x>an.z?0.:2.;
      if(ax==1.){duv=vW.xz;gx=dx.xz;gy=dy.xz;} else if(ax==0.){duv=vW.zy;gx=dx.zy;gy=dy.zy;} else {duv=vW.xy;gx=dx.xy;gy=dy.xy;}
      float dk=${st ? '1.' : '2.2'}; vec4 d1=textureGrad(uDetail,duv*.09*dk,gx*.09*dk,gy*.09*dk), d2=textureGrad(uDetail,duv*.46*dk+.37,gx*.46*dk,gy*.46*dk);
      float flo=${st ? 'step(.9,wn.y)*step(vW.y,.03)' : '0.'}, pud=0.;
      ${st ? 'if(flo>.5){ float w=texture2D(uDetail,vW.xz*.021+.13).r*.72+d1.r*.28; pud=smoothstep(uWet,uWet+.07,w); }' : ''}
      float dirt=d1.r*.65+d2.g*.35; diffuseColor.rgb*=mix(1.,mix(.62,1.22,dirt),${st ? '.9' : '.4'});
      ${st ? 'float low=(1.-smoothstep(0.,1.3+d1.r,vW.y))*(1.-flo); diffuseColor.rgb*=1.-.45*low*smoothstep(.25,.75,d1.r+.2); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.13,.05)*lumi(diffuseColor.rgb)*2.2,kM*smoothstep(.62,.8,d1.r)*.7); diffuseColor.rgb*=mix(1.,.4,pud);' : ''}`);
    swap(s, '#include <roughnessmap_fragment>', leaf ? 'float roughnessFactor=.85;' : `float roughnessFactor=mix(.86,.38,kP); roughnessFactor=mix(roughnessFactor,.34,kM); roughnessFactor=mix(roughnessFactor,.1,kW); roughnessFactor=mix(roughnessFactor,.42,flo); roughnessFactor=clamp(roughnessFactor+(d1.r-.45)*.5+(d2.g-.5)*.22,.08,1.); roughnessFactor=mix(roughnessFactor,.04,pud);`);
    swap(s, '#include <metalnessmap_fragment>', leaf ? 'float metalnessFactor=0.;' : 'float metalnessFactor=kM*.85*(1.-smoothstep(.6,.8,d1.r)*.7);');
    swap(s, '#include <normal_fragment_maps>', leaf ? '' : `{ vec2 sl=((d1.ba-.5)*.6+(d2.ba-.5))*${st ? '.62' : '.22'}*(1.-pud*.96)*mix(1.,.4,kP); vec3 o=ax==1.?vec3(sl.x,0.,sl.y):ax==0.?vec3(0.,sl.y,sl.x):vec3(sl.x,sl.y,0.); normal=normalize(normal-(viewMatrix*vec4(o,0.)).xyz); }`);
    swap(s, '#include <lights_fragment_maps>', st ? `
      vec3 lm=dec(texture2D(uLm,vLm).rgb); irradiance+=lm; float occ=clamp(lumi(lm)*1.6+.06,0.,1.);
      vec3 env=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*occ;
      if(uReflOn>.5&&flo>.5){ vec3 nw=(vec4(geometryNormal,0.)*viewMatrix).xyz; vec2 q=vec2(gl_FragCoord.x/uRes.x,1.-gl_FragCoord.y/uRes.y)+nw.xz*vec2(.12,.12); env=textureLod(uRefl,clamp(q,.002,.998),material.roughness*7.).rgb; }
      radiance+=env; if(flo>.5) material.specularColorBlended=mix(material.specularColorBlended,vec3(.05),1.);`
      : `vec3 pb=probeAt(vW.xz); vec3 gn=inverseTransformDirection(geometryNormal,viewMatrix); irradiance+=pb*mix(.42,1.12,gn.y*.5+.5);
      radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*clamp(lumi(pb)*1.6+.08,0.,1.);`);
    if (!st && !leaf) swap(s, '#include <opaque_fragment>', `{ float rim=pow(1.-saturate(dot(normal,geometryViewDir)),3.2); outgoingLight+=rim*uRim*(pb*.35+vec3(.02))*mix(.4,1.,gn.y*.5+.5); }\n#include <opaque_fragment>`);
  });
}
/** 發光面：頂點色 alpha × 8 為強度。 */
export const glow = () => inject(new THREE.MeshBasicMaterial({ vertexColors: true }), 'basic', (s) => swap(s, '#include <color_fragment>', 'diffuseColor.rgb*=vColor.rgb*vColor.a*8.; diffuseColor.a=1.;'));
export const glass = () => { const m = new THREE.MeshStandardMaterial({ color: 0x9fc9bf, roughness: 0.06, metalness: 0, transparent: true, opacity: 0.1, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 1.2 }); m.onBeforeCompile = (s) => swap(s, '#include <opaque_fragment>', `diffuseColor.a=clamp(0.035+pow(1.-saturate(abs(dot(normal,geometryViewDir))),4.)*.34,0.,.5);\n#include <opaque_fragment>`); return m; };
export const beam = () => new THREE.ShaderMaterial({
  uniforms: { uT: U.uT, uDetail: U.uDetail }, vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
  vertexShader: 'varying vec4 vC; varying vec3 vW; varying vec3 vN; void main(){ vC=vec4(color); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }',
  fragmentShader: `varying vec4 vC; varying vec3 vW; varying vec3 vN; uniform float uT; uniform sampler2D uDetail;
    void main(){ vec3 v=cameraPosition-vW; float d=length(v); float f=abs(dot(normalize(vN),v/d)); float n=texture2D(uDetail,vec2(vW.x+vW.z,vW.y)*.03+uT*vec2(.004,-.006)).r*.8+texture2D(uDetail,vec2(vW.x-vW.z,vW.y)*.071-uT*.007).r*.5;
      float a=vC.a*smoothstep(.02,.75,f)*(.45+n)*smoothstep(.6,5.,d)*exp(-d*.012); gl_FragColor=vec4(vC.rgb*a,1.); }`,
});
