// 歪歪大戰場 — 兵種外觀（帽子、武器、坐騎、器械）
'use strict';

GeoBuilder.prototype.addB = function (other, x, y, z, rx, ry, rz, s) {
  const m = new THREE.Matrix4().compose(new V3(x || 0, y || 0, z || 0),
    new THREE.Quaternion().setFromEuler(new THREE.Euler(rx || 0, ry || 0, rz || 0)), new V3(s || 1, s || 1, s || 1));
  for (const p of other.parts) this.parts.push({ g: p.g.clone().applyMatrix4(m), color: p.color });
  return this;
};

const Models = (() => {
  const cache = {};
  const METAL = '#a8b0bc', DARK = '#3a3a3a', WOOD = '#8a5a30', GOLD = '#e8b830', BONE = '#efe8d8', LEATHER = '#6a4428';

  // 帽子：以頭部中心為原點、半徑約 0.25
  function hat(b, t, C) {
    const F = C.F, A = C.A, T = C.T;
    switch (t) {
      case 'band': b.cyl(0.258, 0.258, 0.07, F, 0, 0.08, 0, 0, 0, 0, 12); break;
      case 'feather': b.cyl(0.258, 0.258, 0.07, F, 0, 0.08, 0, 0, 0, 0, 12).box(0.04, 0.32, 0.1, '#d84a3a', 0, 0.3, -0.2, -0.3); break;
      case 'horns': b.sph(0.27, BONE, 0, 0.06, 0.02, 1, 0.75, 1.05, 10).cone(0.05, 0.3, BONE, 0.2, 0.28, 0, 0, 0, -0.6).cone(0.05, 0.3, BONE, -0.2, 0.28, 0, 0, 0, 0.6).box(0.3, 0.06, 0.05, '#1a1a1a', 0, 0.03, 0.25); break;
      case 'straw': b.cyl(0.46, 0.5, 0.04, '#e8c860', 0, 0.12, 0).cyl(0.16, 0.24, 0.18, '#e0bc50', 0, 0.22, 0); break;
      case 'hood': b.sph(0.29, F, 0, 0.04, -0.04, 1, 1.05, 1.05, 10).cone(0.12, 0.22, F, 0, 0.02, -0.3, -1.9); break;
      case 'greathelm': b.cyl(0.28, 0.28, 0.5, METAL, 0, 0.02, 0, 0, 0, 0, 12).box(0.4, 0.04, 0.05, DARK, 0, 0.04, 0.27).sph(0.1, T, 0, 0.32, 0, 1.4, 0.8, 2); break;
      case 'crown': b.cyl(0.24, 0.22, 0.12, GOLD, 0, 0.26, 0, 0, 0, 0, 12); for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; b.cone(0.04, 0.12, GOLD, Math.sin(a) * 0.22, 0.38, Math.cos(a) * 0.22, 0, 0, 0, 4); } b.sph(0.035, '#ff2a4a', 0, 0.26, 0.24); break;
      case 'crest': b.sph(0.28, '#c8962e', 0, 0.06, 0, 1, 0.8, 1, 12).box(0.06, 0.2, 0.5, T, 0, 0.32, -0.02).box(0.04, 0.2, 0.04, '#c8962e', 0, -0.04, 0.26); break;
      case 'gladhelm': b.sph(0.29, METAL, 0, 0.04, 0, 1, 0.9, 1, 12).cyl(0.36, 0.36, 0.03, METAL, 0, -0.02, 0); for (let i = -1; i <= 1; i++) b.box(0.02, 0.2, 0.02, DARK, i * 0.07, -0.02, 0.28); break;
      case 'ninja': b.sph(0.268, '#1e1e26', 0, 0.02, 0, 1, 1, 1, 12).box(0.42, 0.08, 0.05, '#f1c27d', 0, 0.04, 0.24).box(0.06, 0.08, 0.3, '#c0392b', 0, 0.08, -0.3, 0.4); break;
      case 'conical': b.cone(0.5, 0.25, '#d8b860', 0, 0.26, 0, 0, 0, 0, 12); break;
      case 'generalhelm': b.sph(0.29, GOLD, 0, 0.06, 0, 1, 0.9, 1, 12).cyl(0.03, 0.03, 0.2, GOLD, 0, 0.36, 0).sph(0.08, '#d82a2a', 0, 0.5, 0, 1, 1.4, 1).box(0.5, 0.04, 0.05, GOLD, 0, 0.1, 0.24); break;
      case 'horned': b.sph(0.28, METAL, 0, 0.07, 0, 1, 0.8, 1, 12).cone(0.07, 0.36, BONE, 0.3, 0.2, 0, 0, 0, -1.0).cone(0.07, 0.36, BONE, -0.3, 0.2, 0, 0, 0, 1.0).box(0.04, 0.16, 0.05, METAL, 0, -0.02, 0.27); break;
      case 'helm': b.sph(0.28, METAL, 0, 0.07, 0, 1, 0.8, 1, 12).box(0.04, 0.18, 0.05, METAL, 0, -0.02, 0.27); break;
      case 'wolfhood': b.sph(0.29, '#8a8a8a', 0, 0.05, -0.02, 1, 1, 1.05, 10).cone(0.08, 0.16, '#8a8a8a', 0.15, 0.3, 0, 0, 0, -0.3).cone(0.08, 0.16, '#8a8a8a', -0.15, 0.3, 0, 0, 0, 0.3).sph(0.12, '#7a7a7a', 0, 0.2, 0.18, 1, 0.7, 1.3); break;
      case 'tricorn': b.cyl(0.32, 0.34, 0.06, '#1a1a1a', 0, 0.16, 0, 0, 0, 0, 3).cyl(0.18, 0.22, 0.16, '#1a1a1a', 0, 0.24, 0).cyl(0.33, 0.33, 0.02, GOLD, 0, 0.13, 0, 0, 0, 0, 3); break;
      case 'mitre': b.cyl(0.14, 0.24, 0.42, F, 0, 0.32, 0, 0, 0, 0, 10).box(0.04, 0.4, 0.02, GOLD, 0, 0.32, 0.2); break;
      case 'shako': b.cyl(0.24, 0.22, 0.32, '#1a1a1a', 0, 0.26, 0, 0, 0, 0, 12).box(0.3, 0.03, 0.12, '#1a1a1a', 0, 0.12, 0.2).sph(0.06, T, 0, 0.5, 0.12, 0.8, 1.6, 0.8).cyl(0.245, 0.245, 0.04, GOLD, 0, 0.36, 0); break;
      case 'turban': b.sph(0.3, '#f2ead8', 0, 0.12, 0, 1, 0.75, 1, 10).sph(0.06, A, 0, 0.15, 0.28); break;
      case 'veil': b.sph(0.28, F, 0, 0.06, -0.02, 1, 0.95, 1.02, 10).box(0.4, 0.14, 0.06, F, 0, -0.08, 0.22); break;
      case 'topknot': b.sph(0.09, '#2a2a6a', 0, 0.28, 0).cone(0.05, 0.25, '#2a2a6a', 0, 0.42, -0.04, -0.4); break;
      case 'vamp': b.sph(0.265, '#1a1a1a', 0, 0.08, -0.03, 1, 0.8, 1, 10).cone(0.06, 0.1, '#1a1a1a', 0, 0.2, 0.2, 1.2); break;
      case 'goggles': b.cyl(0.258, 0.258, 0.06, LEATHER, 0, 0.1, 0, 0, 0, 0, 12).cyl(0.07, 0.07, 0.06, '#b87333', 0.09, 0.08, 0.24, 1.57).cyl(0.07, 0.07, 0.06, '#b87333', -0.09, 0.08, 0.24, 1.57).cyl(0.05, 0.05, 0.07, '#9ee6ff', 0.09, 0.08, 0.25, 1.57).cyl(0.05, 0.05, 0.07, '#9ee6ff', -0.09, 0.08, 0.25, 1.57); break;
      case 'gasmask': b.sph(0.275, '#4a4a40', 0, 0.02, 0, 1, 1, 1, 10).cyl(0.07, 0.09, 0.16, '#2a2a2a', 0, -0.06, 0.28, 1.57).cyl(0.06, 0.06, 0.04, '#ffb84a', 0.1, 0.07, 0.24, 1.57).cyl(0.06, 0.06, 0.04, '#ffb84a', -0.1, 0.07, 0.24, 1.57); break;
      case 'wizard': b.cyl(0.42, 0.44, 0.03, F, 0, 0.15, 0, 0, 0, 0, 14).cone(0.24, 0.6, F, 0, 0.45, -0.04, -0.15, 0, 0, 10).sph(0.04, A, 0.1, 0.4, 0.17); break;
      case 'halo': b.tor(0.2, 0.025, GOLD, 0, 0.45, 0, 1.57); break;
      case 'propeller': b.sph(0.265, '#4a8aff', 0, 0.08, 0, 1, 0.7, 1, 10).cyl(0.02, 0.02, 0.12, DARK, 0, 0.3, 0).box(0.5, 0.02, 0.07, '#ff3a3a', 0, 0.36, 0, 0, 0.4, 0); break;
      case 'nightcap': b.cone(0.26, 0.5, '#7ab0ff', 0, 0.3, -0.08, -0.6, 0, 0, 10).sph(0.07, '#ffffff', 0, 0.42, -0.34); break;
      case 'toyhat': b.cyl(0.22, 0.24, 0.42, '#1a1a1a', 0, 0.3, 0, 0, 0, 0, 12).sph(0.05, GOLD, 0, 0.3, 0.22).box(0.06, 0.06, 0.06, T, 0, 0.55, 0); break;
      case 'bearears': b.sph(0.1, C.S, 0.18, 0.22, 0, 1, 1, 0.6).sph(0.1, C.S, -0.18, 0.22, 0, 1, 1, 0.6).sph(0.1, '#e0c0a0', 0, -0.05, 0.22, 1, 0.8, 0.8); break;
      case 'visor': b.box(0.44, 0.1, 0.1, '#ff3a3a', 0, 0.04, 0.22).box(0.5, 0.5, 0.5, '#8a929c', 0, 0.02, -0.02); break;
    }
  }

  // 武器：以手為原點，沿 +Y 延伸（之後再整體旋轉）
  const WEAPON_POSE = {
    club: -1.8, sword: -1.9, rustysword: -1.9, greatsword: -1.9, sabre: -1.9, scimitar: -1.9, axe: -1.8, dualaxe: -1.8, hammer: -1.8, bigclub: -1.8,
    cleaver: -1.9, wrench: -1.8, pillow: -1.8, dagger: -1.9, scythe: -1.7,
    spear: -1.57, lance: -1.57, pitchfork: -1.57, trident: -1.57, guandao: -1.7, rapier: -1.57,
    staff: 0, skullstaff: 0, wand: -0.2, musket: 0, crossbow: 0, blowpipe: 0, flamer: 0, sling: 0,
  };
  const THRUST = { spear: 1, lance: 1, pitchfork: 1, trident: 1, rapier: 1, dagger: 1 };
  function weapon(t, C) {
    const b = new GeoBuilder();
    switch (t) {
      case 'club': b.cyl(0.07, 0.04, 0.7, WOOD, 0, 0.3, 0).sph(0.1, '#9a6a3a', 0, 0.62, 0); break;
      case 'bigclub': b.cyl(0.08, 0.05, 1.0, '#9ab8d0', 0, 0.4, 0).sph(0.2, '#c0d8ec', 0, 0.9, 0, 1, 1.4, 1); break;
      case 'sword': b.box(0.07, 0.8, 0.02, METAL, 0, 0.5, 0).box(0.25, 0.04, 0.05, GOLD, 0, 0.08, 0).cyl(0.025, 0.025, 0.14, LEATHER, 0, -0.02, 0); break;
      case 'rustysword': b.box(0.07, 0.7, 0.02, '#9a7a5a', 0, 0.45, 0).box(0.22, 0.04, 0.05, '#6a5a4a', 0, 0.08, 0); break;
      case 'greatsword': b.box(0.1, 1.2, 0.03, METAL, 0, 0.72, 0).box(0.4, 0.06, 0.06, GOLD, 0, 0.1, 0).cyl(0.03, 0.03, 0.25, LEATHER, 0, -0.05, 0); break;
      case 'sabre': case 'scimitar': b.box(0.07, 0.4, 0.02, METAL, 0, 0.28, 0).box(0.08, 0.4, 0.02, METAL, 0.04, 0.62, 0, 0, 0, -0.35).box(0.2, 0.04, 0.05, GOLD, 0, 0.07, 0); break;
      case 'axe': b.cyl(0.035, 0.035, 0.75, WOOD, 0, 0.3, 0).box(0.28, 0.2, 0.03, METAL, 0.12, 0.6, 0); break;
      case 'dualaxe': b.cyl(0.035, 0.035, 0.7, WOOD, 0, 0.3, 0).box(0.26, 0.22, 0.03, METAL, 0.12, 0.58, 0); break;
      case 'hammer': b.cyl(0.04, 0.04, 1.0, WOOD, 0, 0.4, 0).box(0.45, 0.25, 0.25, '#c08a3e', 0, 0.9, 0); break;
      case 'cleaver': b.cyl(0.03, 0.03, 0.25, WOOD, 0, 0.05, 0).box(0.35, 0.6, 0.03, METAL, 0.1, 0.45, 0); break;
      case 'wrench': b.box(0.06, 0.6, 0.04, METAL, 0, 0.3, 0).box(0.2, 0.08, 0.05, METAL, 0, 0.62, 0).box(0.05, 0.12, 0.05, METAL, 0.08, 0.7, 0).box(0.05, 0.12, 0.05, METAL, -0.08, 0.7, 0); break;
      case 'pillow': b.box(0.45, 0.6, 0.18, '#ffffff', 0, 0.38, 0).box(0.47, 0.06, 0.2, '#ffb8d8', 0, 0.38, 0); break;
      case 'dagger': b.box(0.05, 0.35, 0.02, METAL, 0, 0.22, 0).box(0.14, 0.03, 0.04, DARK, 0, 0.05, 0); break;
      case 'scythe': b.cyl(0.035, 0.035, 1.6, '#3a2a2a', 0, 0.3, 0).box(0.7, 0.12, 0.02, '#b8c0c8', -0.3, 1.05, 0, 0, 0, -0.25); break;
      case 'spear': b.cyl(0.03, 0.03, 2.0, WOOD, 0, 0.5, 0).cone(0.06, 0.24, '#e8e0cc', 0, 1.6, 0); break;
      case 'lance': b.cyl(0.03, 0.09, 2.6, '#e8e8e8', 0, 1.1, 0).cone(0.13, 0.3, METAL, 0, -0.15, 0, Math.PI).cyl(0.15, 0.15, 0.08, C.T, 0, -0.1, 0); break;
      case 'pitchfork': b.cyl(0.03, 0.03, 1.7, WOOD, 0, 0.45, 0).box(0.25, 0.04, 0.04, METAL, 0, 1.3, 0).box(0.03, 0.25, 0.03, METAL, -0.11, 1.42, 0).box(0.03, 0.25, 0.03, METAL, 0, 1.42, 0).box(0.03, 0.25, 0.03, METAL, 0.11, 1.42, 0); break;
      case 'trident': b.cyl(0.03, 0.03, 1.8, METAL, 0, 0.5, 0).box(0.28, 0.04, 0.04, METAL, 0, 1.4, 0).cone(0.04, 0.22, METAL, -0.13, 1.52, 0).cone(0.04, 0.26, METAL, 0, 1.54, 0).cone(0.04, 0.22, METAL, 0.13, 1.52, 0); break;
      case 'guandao': b.cyl(0.035, 0.035, 2.2, '#8a2a2a', 0, 0.5, 0).box(0.2, 0.6, 0.03, METAL, 0.06, 1.75, 0).sph(0.06, GOLD, 0, 1.42, 0); break;
      case 'rapier': b.cyl(0.012, 0.015, 1.0, METAL, 0, 0.55, 0).tor(0.07, 0.015, GOLD, 0, 0.06, 0, 1.57); break;
      case 'staff': b.cyl(0.035, 0.035, 1.8, WOOD, 0, 0.1, 0).sph(0.1, C.A, 0, 1.0, 0); break;
      case 'skullstaff': b.cyl(0.035, 0.035, 1.8, '#3a2a3a', 0, 0.1, 0).sph(0.13, BONE, 0, 1.05, 0).sph(0.035, '#7aff6a', 0.05, 1.06, 0.1).sph(0.035, '#7aff6a', -0.05, 1.06, 0.1); break;
      case 'wand': b.cyl(0.015, 0.02, 0.4, '#5a3a20', 0, 0.18, 0).sph(0.04, '#ffe07a', 0, 0.4, 0); break;
      case 'book': b.box(0.25, 0.3, 0.08, '#6a2a8a', 0, 0.05, 0.06).box(0.22, 0.28, 0.085, '#f2ead8', 0.015, 0.05, 0.06); break;
      case 'musket': b.cyl(0.025, 0.025, 1.3, '#3a3a3a', 0, 0.45, 0).box(0.06, 0.5, 0.1, WOOD, 0, -0.1, -0.03); break;
      case 'crossbow': b.box(0.08, 0.7, 0.08, WOOD, 0, 0.2, 0).box(0.8, 0.04, 0.04, '#5a3a20', 0, 0.45, 0).box(0.06, 0.15, 0.06, METAL, 0, 0.4, 0.06); break;
      case 'blowpipe': b.cyl(0.025, 0.025, 1.0, '#8a7a4a', 0, 0.35, 0); break;
      case 'flamer': b.cyl(0.05, 0.05, 0.9, '#4a4a4a', 0, 0.3, 0).cyl(0.07, 0.05, 0.15, '#b87333', 0, 0.78, 0).cyl(0.14, 0.14, 0.4, '#c0392b', 0, -0.05, -0.12); break;
      case 'sling': b.cyl(0.015, 0.015, 0.4, LEATHER, 0, 0.2, 0).sph(0.06, '#9a9a90', 0, 0.42, 0); break;
      case 'fist': b.sph(0.11, C.S, 0, 0.02, 0); break;
      case 'glove': b.sph(0.18, '#e0302a', 0, 0.08, 0.02, 1, 1, 1.1); break;
      case 'bow': b.cyl(0.02, 0.02, 1.2, WOOD, 0.08, 0, 0, 0, 0, 0, 5).cyl(0.025, 0.025, 0.45, WOOD, 0.03, 0.55, 0, 0, 0, 0.3, 5).cyl(0.025, 0.025, 0.45, WOOD, 0.03, -0.55, 0, 0, 0, -0.3, 5); break;
    }
    return b;
  }
  function shieldB(t, C) {
    const b = new GeoBuilder();
    switch (t) {
      case 'round': b.cyl(0.42, 0.42, 0.06, C.F, 0, 0, 0, 0, 0, 0, 14).cyl(0.12, 0.12, 0.08, GOLD, 0, 0.02, 0); break;
      case 'small': b.cyl(0.24, 0.24, 0.06, METAL, 0, 0, 0, 0, 0, 0, 12); break;
      case 'kite': b.box(0.5, 0.06, 0.7, C.T, 0, 0, 0.05).box(0.12, 0.07, 0.55, '#f2f2f2', 0, 0.01, 0.05).cone(0.25, 0.4, C.T, 0, 0, -0.45, -1.57, 0, 0, 4); break;
      case 'biground': b.cyl(0.6, 0.6, 0.07, C.F, 0, 0, 0, 0, 0, 0, 16).cyl(0.6, 0.6, 0.06, C.T, 0, 0.005, 0, 0, 0, 0, 4).cyl(0.13, 0.13, 0.1, METAL, 0, 0.03, 0); break;
    }
    return b;
  }

  function colors(def, team) {
    const fac = factionById(def.f);
    return { T: TEAM_COLORS[team], F: fac.color, A: fac.alt, S: def.skin || '#f1c27d', P: shade(fac.color, 0.65) };
  }
  function shade(hex, k) { const c = new THREE.Color(hex); c.multiplyScalar(k); return '#' + c.getHexString(); }

  // ── 人形 ──
  function humanoid(def, team) {
    const C = colors(def, team), s = 1;
    const thin = def.skeleton ? 0.6 : 1;
    // 身體：原點在骨盆，+Y 指向胸口（長 0.55）
    const torso = new GeoBuilder();
    if (def.bear) torso.sph(0.4, C.S, 0, 0.28, 0, 1, 1.1, 0.9, 12).sph(0.26, '#e0c0a0', 0, 0.25, 0.2, 1, 1.1, 0.6).box(0.12, 0.12, 0.05, C.T, 0, 0.62, 0.22, 0, 0, 0.785);
    else if (def.skeleton) torso.cyl(0.18, 0.13, 0.72, C.T, 0, 0.28, 0, 0, 0, 0, 8).cyl(0.09, 0.09, 0.2, BONE, 0, -0.08, 0);
    else {
      torso.cyl(0.27, 0.24, 0.6, C.T, 0, 0.32, 0, 0, 0, 0, 12).cyl(0.245, 0.24, 0.18, C.P, 0, 0.0, 0, 0, 0, 0, 12).sph(0.27, C.T, 0, 0.6, 0, 1, 0.45, 1, 12)
        .box(0.08, 0.5, 0.03, C.F, 0.08, 0.36, 0.25, 0, 0, 0.4);
    }
    if (def.w === 'drum') torso.cyl(0.24, 0.24, 0.26, '#f2f2f2', 0, 0.12, 0.38, 1.57).cyl(0.25, 0.25, 0.05, C.T, 0, 0.12, 0.45, 1.57).cyl(0.25, 0.25, 0.05, C.T, 0, 0.12, 0.31, 1.57);
    if (def.hat === 'vamp') torso.cone(0.3, 0.3, '#8a0a1a', 0, 0.72, -0.08, 0, 0, 0, 8);
    if (def.w === 'flamer') torso.cyl(0.13, 0.13, 0.5, '#c0392b', 0.1, 0.35, -0.3).cyl(0.13, 0.13, 0.5, '#c0392b', -0.1, 0.35, -0.3);
    if (def.ai === 'ranged' && ['bow', 'crossbow'].includes(def.w)) torso.cyl(0.08, 0.08, 0.5, LEATHER, 0.12, 0.4, -0.28, 0.3, 0, -0.4);
    if (!def.legs) torso.cone(0.26, 0.9, C.T, 0, -0.42, 0, Math.PI, 0, 0, 10);
    // 頭：原點在頭部中心
    const head = new GeoBuilder();
    head.sph(0.25, C.S, 0, 0, 0, 1, 1, 1, 14);
    if (def.skeleton) head.sph(0.06, '#1a1a1a', 0.09, 0.03, 0.2).sph(0.06, '#1a1a1a', -0.09, 0.03, 0.2).box(0.14, 0.04, 0.04, '#1a1a1a', 0, -0.12, 0.2);
    else if (def.hat === 'visor') {} else {
      head.sph(0.045, '#151515', 0.09, 0.04, 0.215).sph(0.045, '#151515', -0.09, 0.04, 0.215);
      if (def.size >= 2.5 && !def.bear) head.box(0.14, 0.03, 0.03, '#5a2a2a', 0, -0.1, 0.23, 0, 0, 0);
    }
    if (def.id === 'd_djinn') head.box(0.3, 0.06, 0.06, '#1a1a6a', 0, -0.1, 0.22).sph(0.1, '#ffd23f', 0.24, -0.02, 0, 0.5, 1, 1);
    hat(head, def.hat, C);
    // 手臂：原點在肩膀，+Y 指向手（長 0.6）
    const AL = 0.6;
    const armR = new GeoBuilder(), armL = new GeoBuilder();
    for (const a of [armR, armL]) {
      if (def.bear) a.cyl(0.13, 0.12, AL, C.S, 0, AL / 2, 0).sph(0.14, C.S, 0, AL, 0);
      else {
        a.cyl(0.08 * thin, 0.075 * thin, AL * 0.55, def.skeleton ? BONE : C.T, 0, AL * 0.27, 0).cyl(0.07 * thin, 0.065 * thin, AL * 0.5, C.S, 0, AL * 0.72, 0);
        a.sph(0.09, C.S, 0, AL, 0);
      }
    }
    const wp = def.w;
    if (wp !== 'none' && wp !== 'drum' && wp !== 'bow' && wp !== 'book') {
      armR.addB(weapon(wp, C), 0, AL, 0, WEAPON_POSE[wp] || 0, 0, 0);
      if (wp === 'dualaxe' || wp === 'glove' || wp === 'fist') armL.addB(weapon(wp, C), 0, AL, 0, WEAPON_POSE[wp] || 0, 0, 0);
    }
    if (wp === 'bow') armL.addB(weapon('bow', C), 0, AL, 0, 1.57, 0, 0);
    if (wp === 'book') armL.addB(weapon('book', C), 0, AL, 0, 0, 0, 0);
    if (wp === 'drum') { armR.cyl(0.015, 0.015, 0.35, WOOD, 0, AL + 0.12, 0.05, 0.5); armL.cyl(0.015, 0.015, 0.35, WOOD, 0, AL + 0.12, 0.05, 0.5); }
    if (def.shield) armL.addB(shieldB(def.shield, C), 0, AL - 0.05, 0.08, -0.61, 0, 0);
    // 腿：原點在髖關節，+Y 指向腳（長 0.82）
    const leg = new GeoBuilder();
    if (def.legs) {
      if (def.bear) leg.cyl(0.15, 0.14, 0.8, C.S, 0, 0.4, 0).sph(0.16, C.S, 0, 0.82, 0.04, 1, 0.7, 1.3);
      else leg.cyl(0.1 * thin, 0.085 * thin, 0.8, def.skeleton ? BONE : C.P, 0, 0.4, 0).box(0.15, 0.1, 0.26, def.skeleton ? BONE : '#3a2a1a', 0, 0.8, 0.06);
    }
    return { torso: torso.build(), head: head.build(), armR: armR.build(), armL: armL.build(), leg: def.legs ? leg.build() : null, thrust: !!THRUST[wp] };
  }

  // ── 坐騎／野獸：身體一塊，四條腿各自擺動 ──
  // 回傳 { body, leg, legPos:[[x,y,z]...], legLen, saddle:[x,y,z], riderFeet }
  function mountModel(type, def, team) {
    const C = colors(def, team), b = new GeoBuilder(), leg = new GeoBuilder();
    let legPos, legLen, saddle = [0, 1.7, 0], feet = 1.1;
    switch (type) {
      case 'horse': case 'chariot': {
        const zOff = type === 'chariot' ? 1.3 : 0, col = team ? '#7a4a2a' : '#5a3a26';
        b.box(0.7, 0.75, 1.7, col, 0, 1.35, zOff).box(0.32, 0.8, 0.4, col, 0, 1.85, 0.85 + zOff, 0.5).box(0.3, 0.32, 0.65, col, 0, 2.2, 1.2 + zOff, 0.25)
          .box(0.08, 0.5, 0.25, '#2a1a10', 0, 2.05, 0.75 + zOff, 0.5).box(0.12, 0.12, 0.5, '#2a1a10', 0, 1.3, -0.95 + zOff, -0.7)
          .sph(0.04, '#111', 0.15, 2.28, 1.35 + zOff).sph(0.04, '#111', -0.15, 2.28, 1.35 + zOff);
        if (type === 'chariot') {
          b.box(1.5, 0.6, 1.1, C.F, 0, 0.9, -0.8).box(1.6, 0.12, 1.2, C.T, 0, 1.25, -0.8).box(0.08, 0.08, 1.4, WOOD, 0, 1.0, 0.4)
            .cyl(0.55, 0.55, 0.12, WOOD, 0.85, 0.55, -0.8, 0, 0, 1.57, 12).cyl(0.55, 0.55, 0.12, WOOD, -0.85, 0.55, -0.8, 0, 0, 1.57, 12)
            .cone(0.08, 1.0, METAL, 1.25, 0.55, -0.8, 0, 0, -1.57).cone(0.08, 1.0, METAL, -1.25, 0.55, -0.8, 0, 0, 1.57);
          saddle = [0, 1.15, -0.8]; feet = 0.65;
        } else b.box(0.76, 0.12, 0.9, C.T, 0, 1.76, -0.05).box(0.78, 0.5, 0.06, C.T, 0, 1.5, 0.35);
        legPos = [[0.25, 1.05, 0.65 + zOff], [-0.25, 1.05, 0.65 + zOff], [0.25, 1.05, -0.65 + zOff], [-0.25, 1.05, -0.65 + zOff]]; legLen = 1.05;
        leg.cyl(0.09, 0.07, 1.0, col, 0, 0.5, 0).box(0.14, 0.12, 0.16, '#2a1a10', 0, 1.0, 0.02);
        if (type !== 'chariot') saddle = [0, 1.85, -0.05];
        break;
      }
      case 'boar':
        b.sph(0.55, '#6a4a3a', 0, 0.85, 0, 1, 0.9, 1.5, 12).sph(0.32, '#5a3a2a', 0, 0.85, 0.85, 1, 1, 1.1, 10).cyl(0.15, 0.15, 0.12, '#d8a8a0', 0, 0.8, 1.2, 1.57)
          .cone(0.05, 0.3, BONE, 0.15, 0.75, 1.15, -0.8, 0, 0).cone(0.05, 0.3, BONE, -0.15, 0.75, 1.15, -0.8, 0, 0)
          .sph(0.04, '#111', 0.15, 0.98, 1.05).sph(0.04, '#111', -0.15, 0.98, 1.05).box(0.06, 0.25, 0.8, '#3a2a1a', 0, 1.35, 0).box(0.7, 0.1, 0.6, C.T, 0, 1.38, -0.1);
        legPos = [[0.25, 0.55, 0.45], [-0.25, 0.55, 0.45], [0.25, 0.55, -0.45], [-0.25, 0.55, -0.45]]; legLen = 0.55;
        leg.cyl(0.09, 0.07, 0.55, '#5a3a2a', 0, 0.27, 0); saddle = [0, 1.45, -0.1]; feet = 0.9; break;
      case 'wolf':
        b.sph(0.45, '#8a8a90', 0, 1.05, 0, 1, 0.95, 1.7, 12).sph(0.3, '#9a9aa0', 0, 1.3, 0.85).box(0.2, 0.18, 0.35, '#9a9aa0', 0, 1.22, 1.15).cone(0.08, 0.2, '#7a7a80', 0.13, 1.6, 0.85).cone(0.08, 0.2, '#7a7a80', -0.13, 1.6, 0.85)
          .sph(0.04, '#ffd23f', 0.13, 1.38, 1.08).sph(0.04, '#ffd23f', -0.13, 1.38, 1.08).cone(0.12, 0.8, '#8a8a90', 0, 1.1, -0.9, -2.0).box(0.75, 0.1, 0.7, C.T, 0, 1.48, -0.05);
        legPos = [[0.22, 0.75, 0.5], [-0.22, 0.75, 0.5], [0.22, 0.75, -0.5], [-0.22, 0.75, -0.5]]; legLen = 0.78;
        leg.cyl(0.09, 0.06, 0.78, '#7a7a80', 0, 0.39, 0); saddle = [0, 1.55, -0.05]; feet = 1.0; break;
      case 'camel':
        b.box(0.7, 0.75, 1.8, '#c8a060', 0, 1.75, 0).sph(0.45, '#c8a060', 0, 2.25, -0.2, 1, 0.8, 1.2).box(0.25, 1.0, 0.28, '#c8a060', 0, 2.3, 0.95, 0.4).box(0.28, 0.28, 0.6, '#c8a060', 0, 2.75, 1.25)
          .sph(0.04, '#111', 0.14, 2.82, 1.4).sph(0.04, '#111', -0.14, 2.82, 1.4).box(0.8, 0.12, 0.8, C.T, 0, 2.6, -0.2).box(0.82, 0.5, 0.05, C.A, 0, 2.35, 0.2);
        legPos = [[0.25, 1.4, 0.65], [-0.25, 1.4, 0.65], [0.25, 1.4, -0.65], [-0.25, 1.4, -0.65]]; legLen = 1.4;
        leg.cyl(0.08, 0.06, 1.4, '#b89050', 0, 0.7, 0).box(0.16, 0.08, 0.2, '#8a6a40', 0, 1.4, 0.02); saddle = [0, 2.68, -0.2]; feet = 2.0; break;
      case 'mammoth':
        b.sph(0.8, '#6a4a32', 0, 1.45, 0, 1, 0.9, 1.35, 14).sph(0.5, '#6a4a32', 0, 1.7, 0.95, 1, 1, 0.9, 12).sph(0.32, '#7a5a3e', 0, 2.05, 0.7)
          .cyl(0.15, 0.07, 1.1, '#5a3a28', 0, 1.05, 1.42, 0.2, 0, 0).cone(0.07, 0.9, BONE, 0.28, 1.25, 1.42, 1.1, 0, -0.2).cone(0.07, 0.9, BONE, -0.28, 1.25, 1.42, 1.1, 0, 0.2)
          .sph(0.05, '#111', 0.3, 1.82, 1.22).sph(0.05, '#111', -0.3, 1.82, 1.22).sph(0.25, '#5a3a28', 0.45, 1.8, 0.85, 0.4, 1, 1).sph(0.25, '#5a3a28', -0.45, 1.8, 0.85, 0.4, 1, 1)
          .box(0.95, 0.08, 0.9, C.T, 0, 2.13, -0.1).box(0.06, 0.5, 0.85, C.T, 0.5, 1.92, -0.1, 0, 0, 0.35).box(0.06, 0.5, 0.85, C.T, -0.5, 1.92, -0.1, 0, 0, -0.35);
        legPos = [[0.4, 0.85, 0.5], [-0.4, 0.85, 0.5], [0.4, 0.85, -0.5], [-0.4, 0.85, -0.5]]; legLen = 0.85;
        leg.cyl(0.2, 0.18, 0.85, '#5a3a28', 0, 0.42, 0).cyl(0.2, 0.2, 0.08, BONE, 0, 0.83, 0); break;
      case 'lion':
        b.box(0.8, 0.6, 1.6, C.T, 0, 1.15, -0.2).box(0.85, 0.1, 1.65, GOLD, 0, 1.45, -0.2).sph(0.48, '#d82a2a', 0, 1.55, 0.75, 1.1, 1, 1, 12)
          .sph(0.18, '#ffffff', 0.18, 1.75, 1.12).sph(0.18, '#ffffff', -0.18, 1.75, 1.12).sph(0.08, '#111', 0.18, 1.75, 1.27).sph(0.08, '#111', -0.18, 1.75, 1.27)
          .box(0.7, 0.18, 0.3, '#ffffff', 0, 1.3, 1.1).cone(0.14, 0.25, GOLD, 0, 2.05, 0.75).box(0.6, 0.06, 0.3, '#ffd23f', 0, 1.95, 0.55)
          .sph(0.2, '#ffd23f', 0.42, 1.65, 0.5, 0.6, 1.4, 1).sph(0.2, '#ffd23f', -0.42, 1.65, 0.5, 0.6, 1.4, 1).cone(0.3, 0.5, GOLD, 0, 1.2, -1.15, -1.7);
        legPos = [[0.22, 0.9, 0.45], [-0.22, 0.9, 0.45], [0.22, 0.9, -0.75], [-0.22, 0.9, -0.75]]; legLen = 0.9;
        leg.cyl(0.1, 0.09, 0.9, '#f2d040', 0, 0.45, 0).box(0.16, 0.1, 0.25, '#1a1a1a', 0, 0.9, 0.05); break;
    }
    return { body: b.build(), leg: leg.build(), legPos, legLen, saddle, feet };
  }

  // ── 器械 ── 回傳 { body, part, partPos } ；part 會在發射時動
  function machineModel(type, def, team) {
    const C = colors(def, team), b = new GeoBuilder(), p = new GeoBuilder();
    let partPos = [0, 0, 0], h = 1.5;
    const wheels = (x, z, r) => { b.cyl(r, r, 0.15, WOOD, x, r, z, 0, 0, 1.57, 12).cyl(r * 0.3, r * 0.3, 0.2, METAL, x, r, z, 0, 0, 1.57, 8); };
    switch (type) {
      case 'catapult':
        b.box(1.8, 0.3, 3.0, WOOD, 0, 0.7, 0).box(0.15, 1.4, 0.15, WOOD, 0.7, 1.4, 0.3).box(0.15, 1.4, 0.15, WOOD, -0.7, 1.4, 0.3).box(1.6, 0.15, 0.2, WOOD, 0, 2.1, 0.3).box(1.85, 0.12, 0.3, C.T, 0, 0.9, -1.3);
        [[0.95, 1.1], [-0.95, 1.1], [0.95, -1.1], [-0.95, -1.1]].forEach(w => wheels(w[0], w[1], 0.5));
        p.box(0.18, 0.18, 2.6, '#7a4a28', 0, 0, -0.9).cyl(0.35, 0.25, 0.25, '#6a3a20', 0, 0.12, -2.1).sph(0.3, '#8a8a84', 0, 0.35, -2.1, 1, 1, 1, 8);
        partPos = [0, 1.1, 0.6]; h = 2.4; break;
      case 'ballista':
        b.box(1.0, 0.3, 2.2, WOOD, 0, 0.8, 0).box(0.25, 0.6, 0.25, WOOD, 0, 0.5, 0).box(1.05, 0.08, 0.3, C.T, 0, 0.98, -0.8);
        [[0.6, 0.7], [-0.6, 0.7], [0.6, -0.7], [-0.6, -0.7]].forEach(w => wheels(w[0], w[1], 0.4));
        p.box(0.25, 0.2, 2.4, WOOD, 0, 0, 0).box(2.6, 0.12, 0.12, '#6a3a20', 0, 0, 0.7, 0, 0.25, 0).box(0.06, 0.06, 2.2, '#5a5a5a', 0, 0.15, 0.2).cone(0.1, 0.3, METAL, 0, 0.15, 1.45, 1.57);
        partPos = [0, 1.15, 0]; h = 1.6; break;
      case 'rocketcart':
        b.box(1.4, 0.25, 2.2, WOOD, 0, 0.7, 0).box(1.45, 0.08, 0.3, C.T, 0, 0.86, -0.9);
        [[0.8, 0.7], [-0.8, 0.7], [0.8, -0.7], [-0.8, -0.7]].forEach(w => wheels(w[0], w[1], 0.45));
        p.box(1.3, 0.9, 1.4, '#a82a2a', 0, 0, 0).box(1.34, 0.12, 1.44, GOLD, 0, 0.3, 0);
        for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) p.cyl(0.1, 0.1, 0.1, '#1a1a1a', -0.45 + i * 0.3, -0.25 + j * 0.25, 0.71, 1.57);
        partPos = [0, 1.5, 0]; h = 2.2; break;
      case 'cannon':
        b.box(0.9, 0.35, 1.6, WOOD, 0, 0.75, -0.2).box(0.95, 0.08, 0.3, C.T, 0, 0.95, -0.8).box(0.2, 0.2, 1.4, WOOD, 0, 0.3, -1.4, 0.4);
        wheels(0.6, 0.1, 0.65); wheels(-0.6, 0.1, 0.65);
        p.cyl(0.2, 0.3, 2.0, '#2a2a2e', 0, 0, 0.5, 1.57, 0, 0, 12).cyl(0.26, 0.26, 0.15, '#3a3a3e', 0, 0, 1.45, 1.57, 0, 0, 12).sph(0.32, '#2a2a2e', 0, 0, -0.5, 1, 1, 1, 10);
        partPos = [0, 1.15, 0]; h = 1.5; break;
      case 'balloon':
        p.sph(2.4, C.T, 0, 3.2, 0, 1, 1.2, 1, 16).sph(2.42, C.F, 0, 3.2, 0, 0.35, 1.21, 1.01, 16).cone(1.2, 1.4, C.T, 0, 0.5, 0, Math.PI, 0, 0, 12)
          .box(1.3, 0.8, 1.3, '#9a6a3a', 0, -1.2, 0).box(1.35, 0.1, 1.35, '#6a4a2a', 0, -0.78, 0);
        for (let i = 0; i < 4; i++) p.cyl(0.02, 0.02, 1.4, '#3a2a1a', (i % 2 ? 0.6 : -0.6), -0.2, (i < 2 ? 0.6 : -0.6), (i < 2 ? -0.3 : 0.3), 0, (i % 2 ? 0.3 : -0.3));
        partPos = [0, 0, 0]; h = 5; break;
      case 'bombbot':
        b.sph(0.45, '#2a2a2e', 0, 0.55, 0, 1, 1, 1, 12).cyl(0.06, 0.06, 0.3, '#b87333', 0, 1.05, 0).sph(0.08, '#ffd23f', 0, 1.22, 0).cyl(0.47, 0.47, 0.1, C.T, 0, 0.55, 0, 0, 0, 0, 12)
          .sph(0.09, '#ff3a3a', 0, 0.65, 0.4);
        wheels(0.4, 0, 0.22); wheels(-0.4, 0, 0.22); h = 1.1; break;
      case 'tesla':
        b.cyl(1.0, 1.3, 0.5, '#4a4a52', 0, 0.25, 0, 0, 0, 0, 10).cyl(0.25, 0.4, 3.2, '#b87333', 0, 2.0, 0, 0, 0, 0, 8).cyl(1.02, 1.02, 0.12, C.T, 0, 0.5, 0, 0, 0, 0, 10);
        for (let i = 0; i < 5; i++) b.tor(0.45 - i * 0.04, 0.06, '#d89050', 0, 1.0 + i * 0.5, 0, 1.57);
        p.sph(0.55, '#9ee6ff', 0, 0, 0, 1, 1, 1, 12); partPos = [0, 3.9, 0]; h = 4.4; break;
      case 'tank':
        b.box(2.4, 1.0, 3.6, '#7a5a3a', 0, 1.0, 0).box(2.5, 0.12, 3.7, C.T, 0, 1.55, 0).box(0.7, 0.6, 3.8, '#2a2a2a', 1.3, 0.55, 0).box(0.7, 0.6, 3.8, '#2a2a2a', -1.3, 0.55, 0)
          .cyl(0.25, 0.3, 1.4, '#3a3a3a', 0.6, 2.2, -1.2).cyl(0.32, 0.32, 0.15, '#2a2a2a', 0.6, 2.95, -1.2).cyl(0.2, 0.2, 1.4, '#b87333', -0.5, 1.6, -1.4, 0, 0, 1.57);
        for (let i = 0; i < 5; i++) { b.cyl(0.3, 0.3, 0.75, '#4a4a4a', 1.3, 0.4, -1.5 + i * 0.75, 0, 0, 1.57).cyl(0.3, 0.3, 0.75, '#4a4a4a', -1.3, 0.4, -1.5 + i * 0.75, 0, 0, 1.57); }
        p.box(1.6, 0.8, 1.6, '#8a6a42', 0, 0, 0).cyl(0.18, 0.2, 2.2, '#3a3a3a', 0, 0, 1.6, 1.57).box(1.62, 0.1, 1.62, C.T, 0, 0.35, 0).sph(0.2, '#9ee6ff', 0.4, 0.42, 0.5);
        partPos = [0, 1.95, 0.1]; h = 3; break;
      case 'confetti':
        b.box(1.2, 0.3, 1.6, '#ffd23f', 0, 0.6, 0).box(1.25, 0.1, 0.3, C.T, 0, 0.78, -0.6);
        [[0.7, 0.5], [-0.7, 0.5], [0.7, -0.5], [-0.7, -0.5]].forEach(w => wheels(w[0], w[1], 0.38));
        p.cyl(0.35, 0.45, 1.8, '#ff5ca8', 0, 0, 0.3, 1.2, 0, 0, 12);
        for (let i = 0; i < 4; i++) p.cyl(0.46, 0.46, 0.1, ['#4ac0ff', '#ffd23f', '#7aff6a', '#b07aff'][i], 0, -0.25 + i * 0.12, -0.15 + i * 0.3, 1.2, 0, 0, 12);
        partPos = [0, 1.1, 0]; h = 1.8; break;
      // ── 工事（簡易造型，之後可以換成正式模型） ──
      case 'palisade':
        for (let i = 0; i < 6; i++) { const x = -1.35 + i * 0.54, hh = 2.0 + (i % 2) * 0.25; b.cyl(0.2, 0.22, hh, i % 2 ? WOOD : '#9a6a3a', x, hh / 2, 0, 0, 0, 0, 7).cone(0.2, 0.35, '#c8a070', x, hh + 0.17, 0, 0, 0, 0, 7); }
        b.box(3.2, 0.16, 0.12, '#6a4428', 0, 0.7, 0.2).box(3.2, 0.16, 0.12, '#6a4428', 0, 1.5, 0.2).box(0.6, 0.3, 0.05, C.T, 0, 1.1, 0.27);
        h = 2.4; break;
      case 'wall':
        b.box(3.25, 2.6, 1.3, '#9a968c', 0, 1.3, 0).box(3.3, 0.12, 1.4, '#7a766c', 0, 2.62, 0);
        for (let i = 0; i < 3; i++) b.box(0.7, 0.55, 1.3, '#a8a498', -1.1 + i * 1.1, 2.95, 0);
        b.box(0.9, 0.9, 0.05, C.T, 0, 1.7, 0.67).box(1.0, 0.12, 0.6, '#6a665c', 0, 0.06, 0.3);
        h = 3.2; break;
      case 'gate':
        b.box(1.3, 4.6, 1.8, '#9a968c', -1.75, 2.3, 0).box(1.3, 4.6, 1.8, '#9a968c', 1.75, 2.3, 0).box(4.8, 1.0, 1.8, '#a8a498', 0, 4.1, 0)
          .box(2.2, 3.4, 0.4, '#7a4a28', 0, 1.7, 0.1).box(2.3, 0.14, 0.45, DARK, 0, 1.0, 0.1).box(2.3, 0.14, 0.45, DARK, 0, 2.6, 0.1)
          .box(1.0, 1.2, 0.05, C.T, 0, 4.1, 0.92);
        for (let i = 0; i < 4; i++) b.box(0.5, 0.5, 1.8, '#a8a498', -1.8 + i * 1.2, 4.85, 0);
        h = 5; break;
      case 'tower':
        for (const q of [[-0.8, -0.8], [0.8, -0.8], [-0.8, 0.8], [0.8, 0.8]]) b.cyl(0.14, 0.18, 4.6, WOOD, q[0], 2.3, q[1], 0, 0, 0, 6);
        b.box(1.8, 0.1, 0.1, '#6a4428', 0, 1.6, 0.8).box(1.8, 0.1, 0.1, '#6a4428', 0, 1.6, -0.8).box(0.1, 0.1, 1.8, '#6a4428', 0.8, 1.6, 0).box(0.1, 0.1, 1.8, '#6a4428', -0.8, 1.6, 0)
          .box(2.4, 0.2, 2.4, '#7a5030', 0, 4.6, 0).box(2.4, 0.8, 0.12, '#9a6a3a', 0, 5.1, 1.15).box(2.4, 0.8, 0.12, '#9a6a3a', 0, 5.1, -1.15).box(0.12, 0.8, 2.4, '#9a6a3a', 1.15, 5.1, 0).box(0.12, 0.8, 2.4, '#9a6a3a', -1.15, 5.1, 0)
          .cone(1.9, 1.3, C.T, 0, 6.6, 0, 0, 0.785, 0, 4).box(0.7, 0.4, 0.05, C.T, 0, 5.1, 1.22);
        h = 6.2; break;
      case 'barrel':
        b.cyl(0.42, 0.42, 1.0, '#a8322a', 0, 0.5, 0, 0, 0, 0, 10).cyl(0.44, 0.44, 0.08, DARK, 0, 0.2, 0, 0, 0, 0, 10).cyl(0.44, 0.44, 0.08, DARK, 0, 0.8, 0, 0, 0, 0, 10)
          .box(0.3, 0.3, 0.05, '#ffd23f', 0, 0.5, 0.42).cyl(0.03, 0.03, 0.25, '#b87333', 0, 1.1, 0);
        h = 1.2; break;
      case 'keep':
        b.box(5.2, 4.2, 5.2, '#9a968c', 0, 2.1, 0).box(5.4, 0.2, 5.4, '#7a766c', 0, 4.25, 0);
        for (let i = 0; i < 4; i++) for (const sd of [-1, 1]) { b.box(0.8, 0.7, 0.5, '#a8a498', -1.95 + i * 1.3, 4.7, sd * 2.45).box(0.5, 0.7, 0.8, '#a8a498', sd * 2.45, 4.7, -1.95 + i * 1.3); }
        b.box(1.6, 2.4, 0.2, '#6a4428', 0, 1.2, 2.6).cyl(0.07, 0.07, 3.2, DARK, 0, 6.0, 0).box(1.4, 0.9, 0.05, C.T, 0.72, 7.0, 0).box(1.6, 1.6, 0.05, C.T, 0, 3.0, 2.62);
        h = 5.2; break;
    }
    return { body: b.parts.length ? b.build() : null, part: p.parts.length ? p.build() : null, partPos, h };
  }

  // 投射物外觀
  function projGeo(type) {
    const b = new GeoBuilder();
    switch (type) {
      case 'arrow': b.cyl(0.02, 0.02, 0.9, WOOD, 0, 0, 0, 1.57).cone(0.04, 0.12, METAL, 0, 0, 0.5, 1.57).box(0.02, 0.1, 0.15, '#ffffff', 0, 0, -0.4); break;
      case 'bolt': b.cyl(0.05, 0.05, 2.0, WOOD, 0, 0, 0, 1.57).cone(0.1, 0.3, METAL, 0, 0, 1.1, 1.57).box(0.04, 0.25, 0.3, '#ffffff', 0, 0, -0.9); break;
      case 'javelin': b.cyl(0.03, 0.03, 1.6, WOOD, 0, 0, 0, 1.57).cone(0.05, 0.25, METAL, 0, 0, 0.9, 1.57); break;
      case 'dart': b.cyl(0.015, 0.015, 0.35, '#6a8a3a', 0, 0, 0, 1.57).cone(0.03, 0.1, '#7aff6a', 0, 0, -0.18, -1.57); break;
      case 'rock': b.add(new THREE.DodecahedronGeometry(0.13, 0), '#8a8a84'); break;
      case 'boulder': b.add(new THREE.DodecahedronGeometry(0.55, 0), '#8a8a84'); break;
      case 'axe': b.cyl(0.03, 0.03, 0.6, WOOD, 0, 0, 0).box(0.25, 0.18, 0.03, METAL, 0.1, 0.25, 0); break;
      case 'bullet': b.sph(0.06, '#3a3a3a', 0, 0, 0, 1, 1, 3, 6); break;
      case 'grenade': b.sph(0.16, '#2a2a2a', 0, 0, 0, 1, 1, 1, 8).cyl(0.02, 0.02, 0.15, '#ffaa30', 0, 0.18, 0); break;
      case 'cannonball': b.sph(0.32, '#2a2a2e', 0, 0, 0, 1, 1, 1, 10); break;
      case 'bomb': b.sph(0.4, '#1a1a1e', 0, 0, 0, 1, 1, 1, 10).cyl(0.05, 0.05, 0.25, '#b87333', 0, 0.42, 0); break;
      case 'rocket': b.cyl(0.06, 0.06, 0.7, '#c0392b', 0, 0, 0, 1.57).cone(0.08, 0.18, GOLD, 0, 0, 0.42, 1.57).cyl(0.01, 0.01, 1.3, WOOD, 0, 0.08, -0.6, 1.57); break;
      case 'firebottle': b.sph(0.14, '#5aa040', 0, 0, 0, 1, 1.2, 1, 8).cyl(0.05, 0.05, 0.15, '#5aa040', 0, 0.2, 0).sph(0.06, '#ff8a1a', 0, 0.3, 0); break;
      case 'frost': b.add(new THREE.IcosahedronGeometry(0.35, 0), '#bfefff'); break;
      case 'missile': b.sph(0.18, '#c08aff', 0, 0, 0, 1, 1, 1.6, 8); break;
      case 'fireball': b.sph(0.45, '#ff7a1a', 0, 0, 0, 1, 1, 1, 10).sph(0.3, '#ffe07a', 0, 0, 0.12, 1, 1, 1, 8); break;
      case 'meteor': b.add(new THREE.DodecahedronGeometry(1.4, 0), '#5a3a2a').sph(1.2, '#ff7a1a', 0, 0, 0, 1, 1, 1, 8); break;
      case 'duck': b.sph(0.22, '#ffd23f', 0, 0, 0, 1, 0.85, 1.2, 10).sph(0.14, '#ffd23f', 0, 0.2, 0.15).cone(0.06, 0.14, '#ff8a1a', 0, 0.19, 0.32, 1.57).sph(0.025, '#111', 0.07, 0.25, 0.25).sph(0.025, '#111', -0.07, 0.25, 0.25); break;
      case 'confetti': b.sph(0.35, '#ff5ca8', 0, 0, 0, 1, 1, 1, 8).tor(0.35, 0.06, '#ffd23f', 0, 0, 0, 1.57); break;
      case 'tornado': for (let i = 0; i < 6; i++) b.tor(0.4 + i * 0.35, 0.12, '#c8d8e0', 0, i * 0.8, 0, 1.57); break;
      case 'skelhand': b.sph(0.2, BONE); break;
    }
    return b.build();
  }

  function get(key, fn) { return cache[key] || (cache[key] = fn()); }
  return {
    humanoid: (d, t) => get('h:' + d.id + t, () => humanoid(d, t)),
    mount: (type, d, t) => get('m:' + type + d.id + t, () => mountModel(type, d, t)),
    machine: (d, t) => get('x:' + d.id + t, () => machineModel(d.mach, d, t)),
    carpet: (t) => get('carpet' + t, () => { const b = new GeoBuilder(); b.box(1.6, 0.08, 2.2, '#8a1a4a', 0, 0, 0).box(1.4, 0.09, 2.0, '#ffd23f', 0, 0, 0).box(1.3, 0.1, 1.9, '#6a1a9a', 0, 0, 0); return b.build(); }),
    proj: (type) => get('p:' + type, () => projGeo(type)),
  };
})();
