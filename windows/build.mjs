// 建置 Windows 版：node build.mjs
// 1. 建置網頁（android/web）  2. 複製 assets（網頁、內建模型、內建動作）
// 3. 產生圖示  4. 用 @electron/packager 打包 win32-x64  5. 設定 exe 圖示與版本資訊  6. 壓縮成 zip
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { packager } from '@electron/packager';
import * as ResEdit from 'resedit';

const here = path.dirname(fileURLToPath(import.meta.url));
const android = path.join(here, '..', 'android');
const pkg = JSON.parse(fs.readFileSync(path.join(here, 'package.json'), 'utf8'));
const version = pkg.version;

console.log('• 建置網頁');
execFileSync('node', ['build.mjs'], { cwd: path.join(android, 'web'), stdio: 'inherit' });

console.log('• 複製 assets');
const src = path.join(android, 'app', 'src', 'main', 'assets');
const dst = path.join(here, 'assets');
fs.rmSync(dst, { recursive: true, force: true });
for (const d of ['web', 'models', 'motions']) {
  if (fs.existsSync(path.join(src, d))) fs.cpSync(path.join(src, d), path.join(dst, d), { recursive: true, filter: (f) => !f.endsWith('README.md') });
}
const count = (d, ext) => { let n = 0; const walk = (p) => { for (const e of fs.readdirSync(p, { withFileTypes: true })) { if (e.isDirectory()) walk(path.join(p, e.name)); else if (e.name.toLowerCase().endsWith(ext)) n++; } }; if (fs.existsSync(d)) walk(d); return n; };
console.log(`  內建模型 ${count(path.join(dst, 'models'), '.zip')} 個、內建動作 ${count(path.join(dst, 'motions'), '.vmd')} 個`);

console.log('• 圖示');
// 有個人圖示（android/app/src/personal，不進版本控制）就用它，否則用通用的預設圖示
const personal = path.join(android, 'app', 'src', 'personal', 'res', 'drawable-nodpi', 'ic_launcher_personal.png');
const iconSrc = fs.existsSync(personal) ? personal : path.join(here, 'icon-default.png');
execFileSync('python3', ['-c', `
import sys
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert('RGBA').resize((256, 256), Image.LANCZOS)
if sys.argv[1].endswith('ic_launcher_personal.png'):
    m = Image.new('L', (256, 256), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 255, 255), 56, fill=255); im.putalpha(m)
im.save(sys.argv[2]); im.save(sys.argv[3], sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
`, iconSrc, path.join(here, 'icon.png'), path.join(here, 'icon.ico')]);

console.log('• 打包 win32-x64');
const out = path.join(here, 'dist');
fs.rmSync(out, { recursive: true, force: true });
const [appDir] = await packager({
  dir: here, out, platform: 'win32', arch: 'x64', overwrite: true, asar: false, prune: true,
  name: 'MMDPet', executableName: 'MMDPet', appVersion: version,
  ignore: [/^\/dist($|\/)/, /^\/node_modules\/(?!$)/, /^\/build\.mjs$/, /^\/icon-default\.png$/, /^\/README\.md$/, /^\/test($|\/)/, /^\/\.gitignore$/],
});

console.log('• 設定 exe 圖示與版本資訊');
const exePath = path.join(appDir, 'MMDPet.exe');
const exe = ResEdit.NtExecutable.from(fs.readFileSync(exePath));
const res = ResEdit.NtExecutableResource.from(exe);
const ico = ResEdit.Data.IconFile.from(fs.readFileSync(path.join(here, 'icon.ico')));
const groups = ResEdit.Resource.IconGroupEntry.fromEntries(res.entries);
const gid = groups.length ? groups[0].id : 1, lang = groups.length ? groups[0].lang : 1033;
ResEdit.Resource.IconGroupEntry.replaceIconsForResource(res.entries, gid, lang, ico.icons.map((i) => i.data));
const vi = ResEdit.Resource.VersionInfo.fromEntries(res.entries)[0] || ResEdit.Resource.VersionInfo.createEmpty();
const [a, b, c] = version.split('.').map(Number);
vi.setFileVersion(a, b, c, 0, 1033);
vi.setProductVersion(a, b, c, 0, 1033);
vi.setStringValues({ lang: 1033, codepage: 1200 }, {
  FileDescription: 'MMD 桌寵', ProductName: 'MMD 桌寵', FileVersion: version, ProductVersion: version, OriginalFilename: 'MMDPet.exe', InternalName: 'MMDPet', CompanyName: '', LegalCopyright: '',
});
vi.outputToResourceEntries(res.entries);
res.outputResource(exe);
fs.writeFileSync(exePath, Buffer.from(exe.generate()));

console.log('• 壓縮');
const folder = `MMDPet-Windows-${version}`;
fs.renameSync(appDir, path.join(out, folder));
const zipName = `${folder}.zip`;
// 用 Python 的 zipfile 壓縮：中文檔名（內建模型）會標記為 UTF-8，Windows 檔案總管解壓才不會變亂碼
execFileSync('python3', ['-c', `
import os, sys, zipfile
root, name, out = sys.argv[1], sys.argv[2], sys.argv[3]
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for d, _, files in os.walk(os.path.join(root, name)):
        for f in files:
            p = os.path.join(d, f)
            z.write(p, os.path.relpath(p, root))
`, out, folder, path.join(out, zipName)]);
console.log('完成：' + path.join(out, zipName));
