// 背景執行緒：替大網格做減面替身與點選用的 BVH，不佔用畫面。
import { BufferGeometry, BufferAttribute } from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import { MeshoptSimplifier } from 'meshoptimizer';
onmessage = async ({ data: { id, pos, idx, target, bvh } }) => {
  const out = { id }, move = [];
  try {
    if (target) {
      await MeshoptSimplifier.ready; let r = MeshoptSimplifier.simplify(idx, pos, 3, target * 3, 0.02)[0];
      // 零碎或接縫太多的網格減不下去，改用較粗略的方法；反正只在移動時顯示
      if (r.length > target * 6) r = MeshoptSimplifier.simplifySloppy(idx, pos, 3, null, target * 3, 0.05)[0];
      if (r.length && r.length < idx.length * 0.8) { out.lod = r.slice(); move.push(out.lod.buffer); }
    }
    if (bvh) {
      const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(pos, 3)); g.setIndex(new BufferAttribute(idx, 1)); const s = MeshBVH.serialize(new MeshBVH(g, { indirect: true, maxLeafSize: 12 }), { cloneBuffers: false });
      s.index = null; out.bvh = s; move.push(...s.roots); if (s.indirectBuffer) move.push(s.indirectBuffer.buffer);
    }
  } catch (e) { out.error = e.message; }
  postMessage(out, move);
};
