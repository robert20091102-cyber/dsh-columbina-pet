// 背景執行緒：替大網格做減面替身與點選用的 BVH，不佔用畫面。
import { BufferGeometry, BufferAttribute } from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import { MeshoptSimplifier } from 'meshoptimizer';
/**
 * 減面替身一定要看起來和原本一樣：貼圖座標、法線一起計入誤差，開口邊緣鎖住，誤差有上限。
 * 減不到目標面數就算了，不可以改用 simplifySloppy：它會跨過貼圖接縫接三角形，衣服看起來像破掉。
 */
export function reduce(pos, idx, attr, stride, weights, target, eps) {
  const levels = []; let last = idx.length; for (const e of eps) { const [r, err] = MeshoptSimplifier.simplifyWithAttributes(idx, pos, 3, attr, stride, weights, null, target * 3, e, ['LockBorder']); if (r.length && r.length < last * 0.75) { levels.push({ idx: r.slice(), err: Math.min(e, Math.max(err, 1e-7)) }); last = r.length; } if (r.length <= target * 3.3) break; } return levels;
}
onmessage = async ({ data: { id, pos, idx, attr, stride, weights, target, eps, bvh } }) => {
  const out = { id }, move = [];
  try {
    if (target) { await MeshoptSimplifier.ready; out.lod = reduce(pos, idx, attr, stride, weights, target, eps); for (const l of out.lod) move.push(l.idx.buffer); }
    if (bvh) {
      const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(pos, 3)); g.setIndex(new BufferAttribute(idx, 1)); const s = MeshBVH.serialize(new MeshBVH(g, { indirect: true, maxLeafSize: 12 }), { cloneBuffers: false });
      s.index = null; out.bvh = s; move.push(...s.roots); if (s.indirectBuffer) move.push(s.indirectBuffer.buffer);
    }
  } catch (e) { out.error = e.message; }
  postMessage(out, move);
};
