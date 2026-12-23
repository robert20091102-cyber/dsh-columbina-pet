// 產生單一檔 dist/index.html：模型先量化瘦身，再連同程式一起內嵌，離線雙擊也能開。
import { build } from 'esbuild';
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, weld, quantize } from '@gltf-transform/functions';
const at = (p) => new URL(p, import.meta.url);
const io = new NodeIO().setLogger({ debug() {}, info() {}, warn: console.warn, error: console.error }).registerExtensions(ALL_EXTENSIONS);
mkdirSync(at('assets/packed/'), { recursive: true }); mkdirSync(at('dist/'), { recursive: true });
let raw = 0, packed = 0;
for (const f of readdirSync(at('assets/models/')).filter((f) => f.endsWith('.glb'))) {
  const src = readFileSync(at('assets/models/' + f)), doc = await io.readBinary(src);
  await doc.transform(dedup(), weld(), prune({ keepLeaves: true, keepAttributes: true }), ...(f === 'anims.glb' ? [] : [quantize({ quantizePosition: 16, quantizeNormal: 10, quantizeColor: 12, quantizeTexcoord: 16 })]));
  const out = await io.writeBinary(doc); writeFileSync(at('assets/packed/' + f), out); raw += src.length; packed += out.length;
}
const r = await build({ entryPoints: [at('src/main.js').pathname], bundle: true, format: 'iife', target: 'es2021', minify: true, write: false, loader: { '.glb': 'binary', '.webp': 'binary' }, charset: 'utf8', legalComments: 'inline' });
const js = r.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
const html = readFileSync(at('src/index.html'), 'utf8').replace('/*__CSS__*/', () => readFileSync(at('src/style.css'), 'utf8')).replace('/*__JS__*/', () => js);
writeFileSync(at('dist/index.html'), html);
console.log(`模型 ${(raw / 1e6).toFixed(2)} → ${(packed / 1e6).toFixed(2)} MB，dist/index.html ${(html.length / 1e6).toFixed(2)} MB`);
