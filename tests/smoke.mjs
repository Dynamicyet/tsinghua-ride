// 用 file:// 打开打包结果，检查报错和外部请求，并截一张图。用法：npm run check
import { createRequire } from 'node:module'; import { execSync } from 'node:child_process'; import path from 'node:path'; import fs from 'node:fs';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(path.join(execSync('npm root -g').toString().trim(), 'playwright')); }
const out = process.argv[2] ?? 'screenshots/自检_最新.jpg', f = path.resolve(process.env.DIST || 'dist/index.html');
const b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 } }), errs = [], ext = [];
p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', e => errs.push(String(e)));
p.on('request', q => /^https?:/.test(q.url()) && ext.push(q.url()));
await p.goto('file://' + f); await p.waitForFunction('window.__ready', null, { timeout: 100000 });
const info = await p.evaluate('window.__ready'); await p.screenshot({ path: out, type: out.endsWith('.jpg') ? 'jpeg' : 'png', ...(out.endsWith('.jpg') ? { quality: 88 } : {}) }); await b.close();
console.log(JSON.stringify({ sizeMB: +(fs.statSync(f).size / 1e6).toFixed(2), info, errors: errs, external: ext }));
process.exit(errs.length || ext.length ? 1 : 0);
