// 產生單一檔 dist/index.html：程式、解碼器、範例模型全部內嵌，離線雙擊也能開。
import { build } from 'esbuild';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const at = (p) => new URL(p, import.meta.url), read = (p) => readFileSync(at(p), 'utf8');
mkdirSync(at('dist/'), { recursive: true });
// 解碼器的 JS 要以純文字帶進 Worker，不能被當成模組打包
const asText = {
  name: 'as-text',
  setup(b) {
    b.onResolve({ filter: /^text:/ }, async (a) => ({ path: (await b.resolve(a.path.slice(5), { resolveDir: a.resolveDir, kind: 'import-statement' })).path, namespace: 'text' }));
    b.onResolve({ filter: /^node:/ }, (a) => ({ path: a.path, namespace: 'empty' })); b.onLoad({ filter: /.*/, namespace: 'empty' }, () => ({ contents: '' })); // glTF Transform 的 Node 專用路徑，瀏覽器不會走到
    // FBX 內嵌的貼圖常常沒有副檔名（例如由 GLB 轉來的），three.js 會直接丟掉；改成交給瀏覽器自己辨認
    b.onLoad({ filter: /FBXLoader\.js$/ }, (a) => { const s = readFileSync(a.path, 'utf8'), n = s.replace(/console\.warn\( 'FBXLoader: Image type "[^\n]+\n\s*return;/, "type = 'image/png'; break;"); if (n === s) throw new Error('FBXLoader 改版了，內嵌貼圖的修補要重看'); return { contents: n, loader: 'js' }; });
    // 背景執行緒的程式先各自打包，再以純文字內嵌
    b.onResolve({ filter: /^worker:/ }, async (a) => ({ path: (await b.resolve(a.path.slice(7), { resolveDir: a.resolveDir, kind: 'import-statement' })).path, namespace: 'worker' }));
    b.onLoad({ filter: /.*/, namespace: 'worker' }, async (a) => ({ contents: (await build({ entryPoints: [a.path], bundle: true, format: 'iife', target: 'es2022', minify: true, write: false, charset: 'utf8', legalComments: 'inline' })).outputFiles[0].text, loader: 'text' }));
    b.onLoad({ filter: /.*/, namespace: 'text' }, (a) => ({ contents: readFileSync(a.path, 'utf8'), loader: 'text' }));
  },
};
const r = await build({
  entryPoints: [fileURLToPath(at('src/main.js'))], bundle: true, format: 'iife', target: 'es2022', minify: true, write: false,
  loader: { '.glb': 'binary', '.wasm': 'binary' }, plugins: [asText], charset: 'utf8', legalComments: 'inline', logLevel: 'warning',
  define: { 'import.meta.url': '"file:///"' },
});
const js = r.outputFiles[0].text.replace(/<\/script/gi, '<\\/script').replace(/<!--/g, '<\\!--');
const html = read('src/index.html').replace('/*__CSS__*/', () => read('src/style.css')).replace('/*__JS__*/', () => js);
writeFileSync(at('dist/index.html'), html);
console.log(`dist/index.html ${(Buffer.byteLength(html) / 1e6).toFixed(2)} MB`);
