// 建置網頁資源到 app/src/main/assets/web/：node build.mjs [--dev]
import { build } from 'esbuild';
import { copyFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const here = dirname(fileURLToPath(import.meta.url));
const out = join(here, '..', 'app', 'src', 'main', 'assets', 'web');
const dev = process.argv.includes('--dev');
mkdirSync(out, { recursive: true });

await build({
  entryPoints: [join(here, 'src', 'main.js')],
  bundle: true,
  format: 'iife',
  target: ['chrome80'],
  minify: !dev,
  sourcemap: dev ? 'inline' : false,
  legalComments: 'none',
  outfile: join(out, 'app.js'),
  logLevel: 'info',
});

// 物理 Worker（執行時會接在 ammo.wasm.js 後面以 blob 啟動）
await build({
  entryPoints: [join(here, 'src', 'physics-worker.js')],
  bundle: true,
  format: 'iife',
  target: ['chrome80'],
  minify: !dev,
  legalComments: 'none',
  outfile: join(out, 'physics-worker.js'),
  logLevel: 'info',
});

const require = createRequire(import.meta.url);
const libs = join(dirname(require.resolve('three')), '..', 'examples', 'jsm', 'libs');
copyFileSync(join(libs, 'ammo.wasm.js'), join(out, 'ammo.wasm.js'));
copyFileSync(join(libs, 'ammo.wasm.wasm'), join(out, 'ammo.wasm.wasm'));
copyFileSync(join(here, 'index.html'), join(out, 'index.html'));
console.log('web assets ->', out);
