// 介面小工具：建立元素、設定值綁定、復原紀錄、提示。使用者的檔名與節點名一律走 textContent。
export const $ = (id) => document.getElementById(id);
export function h(tag, props, ...kids) {
  const e = document.createElement(tag); for (const k in props || {}) { const v = props[k]; if (v == null || v === false) continue; if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'class') e.className = v; else if (k in e && k !== 'list' && typeof v !== 'string') e[k] = v; else if (k === 'value') e.value = v; else e.setAttribute(k, v === true ? '' : v); }
  e.append(...kids.flat(9).filter((x) => x != null && x !== false)); return e;
}
const P = { open: 'M3 7h6l2 2h10v10H3z', undo: 'M9 7 4 12l5 5M4 12h10a5 5 0 0 1 0 10', redo: 'm15 7 5 5-5 5M20 12H10a5 5 0 0 0 0 10', cam: 'M4 8h4l2-3h4l2 3h4v11H4zM12 17a4 4 0 1 0 0-8 4 4 0 0 0 0 8', pick: 'M6 3l12 9-5.5 1.2L10 19z', move: 'M12 3v18M3 12h18M12 3 9.5 5.5M12 3l2.500 2.500M12 21l-2.500-2.500M12 21l2.500-2.500M3 12l2.500-2.500M3 12l2.500 2.500M21 12l-2.500-2.500M21 12l-2.500 2.500', rot: 'M20 12a8 8 0 1 1-2.500-5.800M20 3v5h-5', size: 'M4 20 20 4M13 4h7v7M4 13v7h7', rule: 'M3 16 16 3l5 5L8 21zM7 12l2 2M10 9l3 3M13 6l2 2', pin: 'M12 21s7-6.500 7-11.500a7 7 0 0 0-14 0C5 14.500 12 21 12 21zM12 12a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5', walk: 'M13 5.500a1.800 1.800 0 1 0 0-3.600 1.800 1.800 0 0 0 0 3.600M12 8l-1 6 4 3 1 5M11 14l-2 4-3 3M12 8l-4 2-1 4M12 8l3 3 3 1', tree: 'M4 5h7M8 5v14M8 12h5M8 19h5M16 12h4M16 19h4', eye: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6', sun: 'M12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10M12 1v3M12 20v3M1 12h3M20 12h3M4.200 4.200l2.100 2.100M17.700 17.700l2.100 2.100M4.200 19.800l2.100-2.100M17.700 6.300l2.100-2.100', mat: 'M12 21a9 9 0 1 1 9-9c0 3-2 4-4 4h-2a2 2 0 0 0-1 3.700c.5.800-.5 1.300-2 1.300zM7.500 12h.01M10 7.500h.01M15 8h.01', film: 'M4 4h16v16H4zM8 4v16M16 4v16M4 9h4M4 15h4M16 9h4M16 15h4', cut: 'M4 7l8-4 8 4v10l-8 4-8-4zM4 12h16', check: 'M4 12.500l5 5L20 6.500', out: 'M12 3v12M7 10l5 5 5-5M4 20h16', x: 'M5 5l14 14M19 5 5 19', play: 'M7 4l13 8-13 8z', stop: 'M7 5v14M17 5v14', hide: 'M3 3l18 18M10 5.300C16 4 22 12 22 12s-1 1.800-3 3.700M6 7.500C3.500 9.500 2 12 2 12s4 7 10 7c1.500 0 2.800-.4 4-1', aim: 'M12 19a7 7 0 1 0 0-14 7 7 0 0 0 0 14M12 1v6M12 17v6M1 12h6M17 12h6', help: 'M9 9a3 3 0 1 1 4.500 2.600c-1 .6-1.500 1.200-1.500 2.400M12 18h.01' };
export const icon = (n) => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS(s.namespaceURI, 'path'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true'); s.classList.add('i'); p.setAttribute('d', P[n]); s.append(p); return s; };
export const num = (n) => Math.round(n).toLocaleString('en-US');
export const bytes = (n) => (n < 1024 ? n + ' B' : n < 1048576 ? (n / 1024).toFixed(0) + ' KB' : (n / 1048576).toFixed(n < 1048576 * 10 ? 2 : n < 1048576 * 100 ? 1 : 0) + ' MB');
export const len = (m) => { const a = Math.abs(m); return a >= 1000 ? (m / 1000).toFixed(2) + ' km' : a >= 1 ? m.toFixed(a >= 100 ? 1 : 2) + ' m' : a >= 0.01 ? (m * 100).toFixed(1) + ' cm' : (m * 1000).toFixed(1) + ' mm'; };

export function toast(msg, kind = '', act) { for (const o of [...$('toasts').children]) if (o.firstChild.textContent === msg) o.remove(); const t = h('div', { class: 'toast ' + kind, role: kind === 'bad' ? 'alert' : 'status' }, h('span', null, msg), act && h('button', { onclick: () => { act[1](); t.remove(); } }, act[0])); $('toasts').append(t); while ($('toasts').children.length > 3) $('toasts').firstChild.remove(); setTimeout(() => t.remove(), kind === 'bad' ? 9000 : act ? 7000 : 3600); }

/** 復原紀錄。連續拖同一個滑桿只算一步。 */
export class History {
  constructor(on) { this.l = []; this.i = 0; this.on = on; }
  push(label, redo, undo, key) { const p = this.l[this.i - 1]; if (key && p?.key === key && this.i === this.l.length && performance.now() - p.t < 1200) { p.redo = redo; p.t = performance.now(); } else { this.l.length = this.i; this.l.push({ label, redo, undo, key, t: performance.now() }); if (this.l.length > 200) this.l.shift(); this.i = this.l.length; } this.on(); }
  run(label, redo, undo, key) { redo(); this.push(label, redo, undo, key); }
  undo() { if (!this.i) return null; const c = this.l[--this.i]; c.undo(); this.on(); return c.label; }
  redo() { if (this.i >= this.l.length) return null; const c = this.l[this.i++]; c.redo(); this.on(); return c.label; }
  clear() { this.l = []; this.i = 0; this.on(); }
}

/** 設定值：改值、存檔、通知。控制項向它登記，外部改值時畫面會跟著更新。 */
export class Store {
  constructor(defaults, key) { this.d = defaults; this.key = key; this.v = { ...defaults }; try { const s = JSON.parse(localStorage.getItem(key) || '{}'); for (const k in s) if (k in defaults && typeof s[k] === typeof defaults[k]) this.v[k] = s[k]; } catch { /* 沒有儲存空間就用預設 */ } this.subs = new Map(); this.apply = () => {}; }
  set(k, val) { this.many({ [k]: val }); }
  many(o) { Object.assign(this.v, o); for (const k in o) this.subs.get(k)?.forEach((f) => f(o[k])); clearTimeout(this.t); this.t = setTimeout(() => { try { localStorage.setItem(this.key, JSON.stringify(this.v)); } catch { /* 同上 */ } }, 300); this.apply(Object.keys(o)); }
  sub(k, f, owner) { if (!this.subs.has(k)) this.subs.set(k, new Set()); this.subs.get(k).add(f); f(this.v[k]); (owner || this.bag)?.push(() => this.subs.get(k).delete(f)); }
}
let uid = 0;
/** 滑桿加數字框。雙擊名稱回到預設值。 */
export function range(label, { min, max, step = 0.01, value, def, unit = '', on, id, commit }) {
  id = id || 'r' + ++uid; const r = h('input', { type: 'range', min, max, step, id }), n = h('input', { type: 'number', step, class: 'n', 'aria-label': label + '數值', id: id + '-n' }), dec = Math.max(0, -Math.floor(Math.log10(step) + 1e-9)), show = (v) => { r.value = v; if (document.activeElement !== n) n.value = (+v).toFixed(dec); };
  r.addEventListener('input', () => { show(r.value); on(+r.value); }); n.addEventListener('input', () => { if (n.value !== '' && isFinite(+n.value)) { r.value = n.value; on(+n.value); } }); if (commit) for (const e of [r, n]) e.addEventListener('change', commit); show(value ?? min);
  const el = h('div', { class: 'f range' }, h('label', { for: id, title: def != null ? '雙擊回到預設' : null, ondblclick: () => { if (def != null) { show(def); on(def); } } }, label), h('span', { class: 'nu' }, n, unit && h('small', null, unit)), r); el.show = show; return el;
}
export const toggle = (label, { value, on, id, hint }) => { const c = h('input', { type: 'checkbox', id: id || 'c' + ++uid, checked: !!value, onchange: () => on(c.checked) }), el = h('label', { class: 'f sw' }, h('span', null, label, hint && h('small', null, hint)), c); el.show = (v) => { c.checked = !!v; }; return el; };
export const select = (label, opts, { value, on, id }) => { const s = h('select', { id: id || 's' + ++uid, 'aria-label': label, onchange: () => on(s.value) }, opts.map((o) => (Array.isArray(o[1]) ? h('optgroup', { label: o[0] }, o[1].map(([v, t]) => h('option', { value: v }, t))) : h('option', { value: o[0] }, o[1])))); s.value = value; const el = label ? h('div', { class: 'f sel' }, h('label', { for: s.id }, label), s) : s; el.show = (v) => { s.value = v; }; return el; };
export const color = (label, { value, on, id }) => { const c = h('input', { type: 'color', id: id || 'k' + ++uid, value, oninput: () => on(c.value) }), el = h('label', { class: 'f col' }, h('span', null, label), c); el.show = (v) => { c.value = v; }; return el; };
export const seg = (label, opts, { value, on }) => { const g = h('div', { class: 'seg', role: 'group', 'aria-label': label }, opts.map(([v, t]) => h('button', { 'data-v': v, onclick: () => { g.show(v); on(v); } }, t))); g.show = (v) => { for (const b of g.children) b.setAttribute('aria-pressed', String(b.dataset.v === String(v))); }; g.show(value); return g; };
export const btn = (label, on, cls = '', ic) => h('button', { class: cls, onclick: on }, ic && icon(ic), h('span', null, label));
export const sec = (title, ...kids) => h('section', null, title && h('h2', null, title), ...kids);
/** 把控制項接到 Store 的某個設定。 */
export const bind = (st, kind, label, key, a, b) => { const o = { value: st.v[key], def: st.d[key], id: 'set-' + key, on: (v) => st.set(key, v), ...(kind === select || kind === seg ? b : a) }; const e = kind === select || kind === seg ? kind(label, a, o) : kind(label, o); st.sub(key, e.show); return e; };
