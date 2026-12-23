// 界面自检：真实按键骑行、切视角、F3、大地图、打卡、换时段；手机模拟：摇杆拖动。用法：node tests/ui.mjs 输出目录 [deskA|deskB|deskC|phone]
import { createRequire } from 'node:module'; import { execSync } from 'node:child_process'; import path from 'node:path'; import fs from 'node:fs';
const require = createRequire(import.meta.url); let pw; try { pw = require('playwright'); } catch { pw = require(path.join(execSync('npm root -g').toString().trim(), 'playwright')); }
const out = process.argv[2], what = process.argv[3] ?? 'deskA'; fs.mkdirSync(out, { recursive: true }); const url = 'file://' + path.resolve(process.env.DIST || 'dist/index.html'), errs = [], ext = [], R = {};
const b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] }), phone = what === 'phone';
const c = await b.newContext(phone ? { viewport: { width: 740, height: 340 }, hasTouch: true, isMobile: true, deviceScaleFactor: 1 } : { viewport: { width: 640, height: 360 } }), p = await c.newPage(); p.on('pageerror', e => errs.push(String(e))); p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('request', q => /^https?:/.test(q.url()) && ext.push(q.url()));
await p.goto(url + '#q=low&t=dusk'); await p.waitForFunction('window.__ready', null, { timeout: 100000 }); await p.waitForTimeout(1500);
const st = () => p.evaluate(() => { const r = window.__g.rider; return { x: +r.x.toFixed(1), y: +r.y.toFixed(1), v: +(r.v * 3.6).toFixed(1), first: r.first, cn: document.querySelector('#cn').textContent }; }), snap = n => p.screenshot({ path: `${out}/${what}_${n}.png`, timeout: 60000 });
R.起点 = await st();
if (phone) {
  const j = await p.locator('#js').boundingBox(); R.摇杆可见 = !!j; const cdp = await c.newCDPSession(p), T = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] }); await T('touchStart', j.x + 65, j.y + 65); await T('touchMove', j.x + 75, j.y + 15); await p.waitForTimeout(7000); R.摇杆推前 = await st(); await snap('骑行'); await T('touchEnd'); await p.waitForTimeout(500); R.松手后输入 = await p.evaluate(() => [window.__g.inp.jx, window.__g.inp.jy]);
} else if (what === 'deskA') {
  await p.keyboard.down('KeyW'); await p.waitForTimeout(9000); R.按W9秒 = await st(); await p.keyboard.up('KeyW'); await p.keyboard.press('KeyC'); await p.keyboard.press('F3'); await p.waitForTimeout(4000); R.按C = await st(); R.F3 = (await p.locator('#f3').textContent()).slice(0, 160); await snap('第三人称与F3');
} else if (what === 'deskB') {
  await p.keyboard.press('KeyM'); await p.waitForTimeout(4000); await snap('大地图'); await p.keyboard.press('KeyM'); await p.evaluate(() => window.__g.rider.place(9, 90, 1.57)); await p.waitForTimeout(5000); R.日晷打卡 = await st(); await p.locator('#mn button', { hasText: '声音' }).click(); R.声音按钮 = await p.locator('#mn button', { hasText: '声音' }).textContent(); R.存档 = await p.evaluate(() => JSON.stringify({ ...localStorage }));
} else {
  await p.evaluate(() => localStorage.setItem('thu-ride-done', JSON.stringify(['二校门', '日晷', '大礼堂']))); await p.locator('#mn button', { hasText: '雪天' }).click({ noWaitAfter: true, timeout: 90000 }); await p.waitForTimeout(9000); R.雪天 = await p.evaluate(() => window.__g.sky.cur); await snap('雪天'); await p.reload(); await p.waitForFunction('window.__ready', null, { timeout: 100000 }); await p.waitForTimeout(3000); R.刷新后进度 = await st();
}
R.报错 = errs; R.外部请求 = ext; console.log(JSON.stringify(R, null, 1)); await b.close();
