// 產生 iOS / 瀏覽器試用的網頁版（GitHub Pages 用）：node build.mjs && node build-pages.mjs
// 只複製程式碼，不含模型與動作檔（使用規約禁止二次配布）；使用者在裝置上自行導入。
import { copyFileSync, mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, '../app/src/main/assets/web');
const out = join(here, '../../docs');
mkdirSync(out, { recursive: true });
for (const f of ['app.js', 'physics-worker.js', 'ammo.wasm.js', 'ammo.wasm.wasm']) copyFileSync(join(src, f), join(out, f));
copyFileSync(join(here, 'pages/icon.png'), join(out, 'icon.png'));
writeFileSync(join(out, '.nojekyll'), '');
writeFileSync(join(out, 'manifest.webmanifest'), JSON.stringify({
  name: 'MMD 桌寵（網頁版）', short_name: 'MMD 桌寵', start_url: './', scope: './', display: 'standalone',
  background_color: '#1d1830', theme_color: '#1d1830', icons: [{ src: 'icon.png', sizes: '512x512', type: 'image/png' }],
}, null, 1));
let html = readFileSync(join(src, 'index.html'), 'utf8');
const head = [
  '<meta name="apple-mobile-web-app-capable" content="yes">',
  '<meta name="mobile-web-app-capable" content="yes">',
  '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">',
  '<meta name="apple-mobile-web-app-title" content="MMD 桌寵">',
  '<meta name="theme-color" content="#1d1830">',
  '<link rel="apple-touch-icon" href="icon.png">',
  '<link rel="manifest" href="manifest.webmanifest">',
].join('\n');
if (!html.includes('apple-mobile-web-app-capable')) html = html.replace('<title>', head + '\n<title>');
writeFileSync(join(out, 'index.html'), html);
if (existsSync(join(out, 'index.html'))) console.log('  docs/ 已更新');
