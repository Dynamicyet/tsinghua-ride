// 普通建筑：OSM 轮廓 → 墙(立面着色器) + 勒脚/腰线/檐口/女儿墙 + 坡屋顶或平屋顶 + 门、雨篷、阳台、屋顶设备
import * as THREE from 'three';
import { Geo, offset, P3, Sty } from './geom';
import { Bld, rng } from './data';
import { L, uber } from './materials';
import { base } from './terrain';
const BAY = [3.7, 3.4, 4.0, 3.6, 3.0, 3.6, 3.5];
import { Kit } from './facade';
export interface Extra { ac: number[][]; kit: Kit }
const WW = [[1.45, 2.15, .95], [1.25, 1.5, .95], [2.5, 1.95, .95], [1.5, 2.5, .75], [3, 3, 0], [1.7, 1.75, .9], [1.65, 1.5, .95]];
const area = (r: number[][]) => { let a = 0; r.forEach((p, i) => { const q = r[(i + 1) % r.length]; a += p[0] * q[1] - q[0] * p[1]; }); return a / 2; };
function inside(p: number[], r: number[][]) { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > p[1] !== r[j][1] > p[1] && p[0] < (r[j][0] - r[i][0]) * (p[1] - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; }
export function building(g: Geo, b: Bld, ex: Extra) {
  const Z = g.dz = base(b.o), B0 = -1.6;
  const R = rng(b.seed * 977 + 13), s = b.s, v = 0.93 + R() * 0.14, w = (R() - 0.5) * 0.06, o = area(b.o) < 0 ? [...b.o].reverse() : b.o, holes = b.i.map(h => area(h) > 0 ? [...h].reverse() : h);
  const T = (r: number, gg: number, bb: number): P3 => [r * v * (1 + w), gg * v, bb * v * (1 - w)];
  const pal: [number, P3][] = [[L.brick_red, T(1, 1, 1)], [L.brick_grey, T(1, 1, 1)], [L.brick_modern, R() < .35 ? T(1.02, .9, .85) : T(1, 1, 1)], [L.stone, T(.84, .79, .71)], [L.concrete, T(.95, .95, .94)], [L.plaster, [T(.76, .73, .67), T(.80, .71, .58), T(.66, .67, .66)][R() * 3 | 0]], [L.plaster, [T(.80, .71, .57), T(.76, .73, .67), T(.74, .59, .48)][R() * 3 | 0]]];
  const [lay, tint] = pal[s], trim: Sty = { lay: L.stone, tint: [.98, .93, .85], wall: true }, conc: Sty = { lay: L.concrete, tint: [.95, .95, .95], wall: true }, H = b.h, pitched = !!b.roof, par = pitched ? 0 : s === 4 ? 0.7 : 0.95;
  const bay = BAY[s], z0 = s === 4 ? 0.35 : 0.45; let fl = b.fl, fh = b.fh; if (z0 + fl * fh > H + 0.2) fh = (H - z0) / fl;
  let best = -1, bi = 0; o.forEach((p, i) => { const q = o[(i + 1) % o.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]), ny = -(q[0] - p[0]) / l; const k = l * (1 + 0.35 * Math.max(0, -ny * -1 * -1)); if (k > best) { best = k; bi = i; } });
  let U = 0; const rings = [o, ...holes];
  rings.forEach((r, ri) => r.forEach((p, i) => {
    const q = r[(i + 1) % r.length], dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy); if (l < 0.05) return; const ex_ = dx / l, ey = dy / l, nx = ey, ny = -ex_;
    const n = l < 2.6 ? 0 : Math.max(1, Math.round((l - 0.9) / bay)), bw = n ? Math.min((l - 0.7) / n, bay * 1.35) : 1, x0 = U + (l - n * bw) / 2, seed = b.seed % 97 + i * 0.37, F = [x0, bw, n, z0], G = [fl, fh, s, seed];
    const st: Sty = { lay, tint, F, G, uv: [[U, B0], [U + l, B0], [U + l, H], [U, H]] }; // 近地与檐下略暗
    const m = Math.min(1.4, H * .3); g.quad([...p, B0], [...q, B0], [...q, m], [...p, m], { ...st, uv: [[U, B0], [U + l, B0], [U + l, m], [U, m]], ao: [.72, .72, 1, 1] }); g.quad([...p, m], [...q, m], [...q, H], [...p, H], { ...st, uv: [[U, m], [U + l, m], [U + l, H], [U, H]] });
    if (ri === 0 && s === 6 && l > 11 && ny < -0.6 && n >= 3) for (let k = 0; k < n; k += 3) { // 封闭阳台竖列
      const c = (x0 - U) + (k + .5) * bw, hw = bw * .46, d = 1.25, A = [p[0] + ex_ * (c - hw), p[1] + ey * (c - hw)], B = [p[0] + ex_ * (c + hw), p[1] + ey * (c + hw)], A2 = [A[0] + nx * d, A[1] + ny * d], B2 = [B[0] + nx * d, B[1] + ny * d], t2: P3 = [tint[0] * 1.05, tint[1] * 1.05, tint[2] * 1.06];
      const top = z0 + fl * fh - .1; g.quad([...A2, .3], [...B2, .3], [...B2, top], [...A2, top], { lay, tint: t2, F: [.05, hw * 2 - .1, 1, z0], G: [fl, fh, 6, seed + k], uv: [[0, .3], [hw * 2, .3], [hw * 2, top], [0, top]] }); g.quad([...A, .3], [...A2, .3], [...A2, top], [...A, top], { lay, tint: t2, wall: true }); g.quad([...B2, .3], [...B, .3], [...B, top], [...B2, top], { lay, tint: t2, wall: true }); g.quad([...A2, top], [...B2, top], [...B, top], [...A, top], conc); g.quad([...A, .3], [...B, .3], [...B2, .3], [...A2, .3], { ...conc, ao: [.4, .4, .4, .4] });
      for (let f = 1; f < fl; f++) { const z = z0 + f * fh - .12, e = .05; g.quad([A2[0] + nx * e, A2[1] + ny * e, z], [B2[0] + nx * e, B2[1] + ny * e, z], [B2[0] + nx * e, B2[1] + ny * e, z + .14], [A2[0] + nx * e, A2[1] + ny * e, z + .14], trim); g.quad([A2[0] + nx * e, A2[1] + ny * e, z + .14], [B2[0] + nx * e, B2[1] + ny * e, z + .14], [...B2, z + .14], [...A2, z + .14], trim); }
    }
    const door = ri === 0 && (i === bi || (l > 38 && R() < .5)), dk = Math.floor(n / 2), rot = Math.atan2(ey, ex_), at3 = (u: number, d: number) => [p[0] + ex_ * u + nx * d, p[1] + ey * u + ny * d], put = (k: string, u: number, z: number, sx = 1, sz = 1, d = 0) => { const q = at3(u, d); (ex.kit[k] ??= []).push([q[0], q[1], z + Z, rot, 1, sx, sz]); };
    if (n) { // 立体构件：每窗一套，整栋楼用同一种式样，底层可不同
      const [ww, wh, wz] = WW[s], W_ = Math.min(ww, bw - (s < 4 ? .5 : 0)), H_ = Math.min(wh, fh - wz - (s === 4 ? 0 : .35)), v2 = b.seed % 5, south = ny < -.6; for (let f = 0; f < fl; f++) for (let k = 0; k < n; k++) { if (door && f === 0 && k === dk) continue; const u = (x0 - U) + (k + .5) * bw, z = z0 + f * fh + wz; if (s === 6 && ri === 0 && l > 11 && south && n >= 3 && k % 3 === 0) continue;
        const t = s === 0 ? (f === 0 && fl > 1 && v2 < 3 ? 'w0c' : v2 % 2 ? 'w0b' : 'w0a') : s === 1 ? 'w1' : s === 2 ? (v2 < 3 ? 'w2a' : 'w2b') : s === 3 ? (f === 1 || fl < 3 ? 'w3a' : 'w3b') : s === 4 ? 'w4' : s === 5 ? (f === 0 || (k * 7 + f * 3 + b.seed) % 9 === 0 ? 'w5b' : 'w5a') : f === 0 || (k * 5 + f * 11 + b.seed) % 4 === 0 ? 'w6b' : 'w6a'; s === 4 ? put(t, u, z0 + f * fh + .35, bw / 3, fh / 3.6) : put(t, u, z, W_ / ww, H_ / wh);
        if ((s === 5 && south && fl > 2 && (k + b.seed) % 4 === 1 || s === 6 && f > 0 && k % 3 === 2 && ri === 0) && f > 0 && bw > 2.6) put((b.seed + (s === 6 ? 0 : 1)) % 2 ? 'b6a' : 'b6b', u, z0 + f * fh, Math.min(1.2, (bw - .3) / 2.7)); }
      if (s === 0 || s === 1 || s === 3) for (let k = 0; k < Math.max(1, Math.round(l / 3.6)); k++) { const m2 = Math.max(1, Math.round(l / 3.6)); put(s === 0 ? 'c0' : s === 1 ? 'c1' : 'c3', (k + .5) * l / m2, H, l / m2 / 3.6); }
    }
    if ((s === 0 && b.seed % 5 !== 1 || s === 3) && l > 3.2) for (let f = 0; f < fl; f++) { const za = f ? z0 + f * fh : .44, zb = f === fl - 1 ? H - .75 : z0 + (f + 1) * fh - .24; put('q0', 0, za, 1, (zb - za) / 3.6); put('q1', l, za, 1, (zb - za) / 3.6); }
    // 壁柱
    if (n > 1 && (s === 0 && b.seed % 5 !== 1 && b.seed % 3 || s === 3 || s === 2 && b.seed % 2)) for (let k = 1; k < n; k++) { const u = (x0 - U) + k * bw, pw = s === 2 ? .34 : .52, d = s === 2 ? .2 : .11, sy: Sty = s === 2 ? conc : s === 3 ? { lay, tint: [tint[0] * 1.04, tint[1] * 1.03, tint[2]], wall: true } : { lay, tint, wall: true }; if (pw + (s < 4 ? WW[s][0] + .36 : 0) > bw + .3) continue; const q = at3(u, d / 2), top = H - (s === 2 ? .1 : .72); g.box(q[0], q[1], .42, top, pw, d, rot, sy); if (s !== 2) { const e = at3(u, d / 2 + .03); g.box(e[0], e[1], top - .22, top, pw + .12, d + .08, rot, trim, true); g.box(e[0], e[1], .42, .78, pw + .1, d + .07, rot, trim); } }
    // 爬山虎：从地面沿窗间墙往上，越高越少
    if (s < 3 && n > 1 && l > 7 && (b.seed * 7 + i * 3) % 10 < (s === 0 ? 6 : 3)) { const ph = b.seed * .7 + i; for (let k = 0; k <= n; k++) { const u = Math.min(l - .6, Math.max(.6, (x0 - U) + k * bw)), hh = (.5 + .5 * Math.sin(k * .55 + ph)) * (.55 + .45 * Math.sin(k * 1.9 + ph * 2)) * (fl + .7); for (let f = 0; f < Math.min(fl, Math.ceil(hh)); f++) put(hh - f > .8 ? 'ivy1' : 'ivy0', u, f ? z0 + f * fh - .2 : 0, Math.max(.55, Math.min(1.25, (bw - WW[s][0] + .3) / 1.7)), 1); } }
    if ((s === 5 || s === 6 || s === 1) && n > 1) for (let f = 0; f < fl; f++) for (let k = 0; k < n; k++) if (R() < (s === 1 ? .14 : .34)) { const c = (x0 - U) + (k + 1) * bw - .05; if (s === 6 && ny < -.6 && k % 3 !== 1) continue; ex.ac.push([p[0] + ex_ * c + nx * .19, p[1] + ey * c + ny * .19, z0 + f * fh + .5 + Z, Math.atan2(ey, ex_)]); }
    if (s === 0 || s === 2 || s === 5) for (const c of [.35, l - .35]) if (l > 9) { const X = p[0] + ex_ * c + nx * .06, Y = p[1] + ey * c + ny * .06; g.box(X, Y, .15, H - .15, .1, .1, Math.atan2(ey, ex_), { lay: L.blank, tint: s === 5 ? [.75, .75, .74] : [.32, .3, .29], wall: true }); } // 雨水管
    if (door) entrance(g, p, ex_, ey, nx, ny, (x0 - U) + (Math.floor(n / 2) + .5) * bw, s, bw, fh, trim, conc, i === bi);
    U += l;
  }));
  // 勒脚、腰线、檐口
  for (const [ri, r] of rings.entries()) {
    g.band(r, .07, B0, s === 4 ? .3 : .42, s === 1 ? { ...conc, tint: [.75, .75, .75] } : { lay: L.granite, tint: [.82, .8, .78], wall: true }, 0, false);
    if (s === 0 || s === 3) { if (fl > 1) g.band(r, .09, z0 + fh - .22, z0 + fh - .02, trim); if (fl > 2) g.band(r, .07, z0 + (fl - 1) * fh - .16, z0 + (fl - 1) * fh - .02, trim); }
    if (s === 2) for (let f = 1; f < fl; f++) g.band(r, .03, z0 + f * fh - .3, z0 + f * fh - .06, { ...conc, tint: [1.05, 1.02, .98] });
    if (s === 5) for (let f = 1; f < fl; f++) g.band(r, .025, z0 + f * fh - .12, z0 + f * fh, { ...conc, tint: [.8, .8, .8] });
    if (pitched && !ri) { if (s === 0) { g.band(r, .14, H - .46, H - .34, trim); g.band(r, .28, H - .34, H - .2, trim); g.band(r, .4, H - .2, H, trim); } else { g.band(r, .10, H - .5, H - .28, trim); g.band(r, .22, H - .28, H, trim); } }
  }
  if (pitched) { const m = Math.max(...b.roof!.r.map(r => Math.min(r[2] - r[0], r[3] - r[1]))); for (const r of b.roof!.r) hip(g, r, b.roof!.a, H, s, m, v, R); }
  else {
    const top = H + par, W: Sty = { lay, tint, wall: true }; g.poly(o, holes, H, { lay: s === 6 || s === 1 ? L.concrete : L.slab, tint: [.78, .78, .77] }, .9);
    for (const r of rings) {
      const q = offset(r, -.28), n = r.length; for (let i = 0; i < n; i++) { const j = (i + 1) % n; g.quad([...r[i], H], [...r[j], H], [...r[j], top], [...r[i], top], W); g.quad([...q[j], H], [...q[i], H], [...q[i], top], [...q[j], top], { ...W, ao: [.6, .6, 1, 1] }); }
      const c = s === 4 ? { lay: L.blank, tint: [.55, .57, .6] as P3, wall: true } : trim; if (s !== 4) g.band(r, s === 3 ? .55 : .22, H - .12, H + .16, trim); if (s === 3) g.band(r, .3, H - .4, H - .12, trim); g.band(r, .08, top, top + .12, c, -.34);
    }
    const bb = [Math.min(...o.map(p => p[0])), Math.min(...o.map(p => p[1])), Math.max(...o.map(p => p[0])), Math.max(...o.map(p => p[1]))], q = offset(o, -2.8), e = o[bi], f = o[(bi + 1) % o.length], a = Math.atan2(f[1] - e[1], f[0] - e[0]), A = area(o); let huts = Math.min(6, 1 + (A / 500 | 0));
    for (let t = 0; t < 60 && huts > 0; t++) { const x = bb[0] + R() * (bb[2] - bb[0]), y = bb[1] + R() * (bb[3] - bb[1]), hw = huts > 1 && R() < .5 ? 1.6 : 4.4, ok = [[1, 1], [1, -1], [-1, 1], [-1, -1]].every(k => { const u = k[0] * hw * .6, w2 = k[1] * hw * .45, pt = [x + u * Math.cos(a) - w2 * Math.sin(a), y + u * Math.sin(a) + w2 * Math.cos(a)]; return inside(pt, q) && !holes.some(h => inside(pt, h)); }); if (!ok) continue; huts--;
      if (hw > 2) { g.box(x, y, H, H + 2.7, hw * 1.1, hw * .8, a, { lay, tint, wall: true }); g.box(x, y, H + 2.7, H + 2.9, hw * 1.1 + .5, hw * .8 + .5, a, conc, true); } else { g.box(x, y, H + .25, H + 1.5, 2, 1.1, a, { lay: L.blank, tint: [.72, .73, .72], wall: true }); g.box(x, y, H, H + .25, 1.7, .9, a, conc); } }
  }
}
function entrance(g: Geo, p: number[], ex: number, ey: number, nx: number, ny: number, c: number, s: number, bw: number, fh: number, trim: Sty, conc: Sty, main: boolean) {
  const a = Math.atan2(ey, ex), at = (u: number, d: number) => [p[0] + ex * (c + u) + nx * d, p[1] + ey * (c + u) + ny * d], w = Math.min(main ? 3 : 1.9, bw * .95), h = Math.min(2.75, fh - .3), z = .45, e = .3;
  const post = (u: number, W: number, z1: number, d = e, st = trim) => { const q = at(u, d / 2); g.box(q[0], q[1], -1.4, z1, W, d, a, st); }; post(-w / 2 - .14, .28, z + h + .28); post(w / 2 + .14, .28, z + h + .28); { const q = at(0, e / 2); g.box(q[0], q[1], z + h, z + h + .3, w + .56, e + .04, a, trim, true); }
  const A = at(-w / 2, .1), B = at(w / 2, .1), lw = w / (main ? 4 : 2); g.quad([...A, z], [...B, z], [...B, z + h], [...A, z + h], { lay: L.blank, tint: s < 2 ? [.24, .11, .08] : [.2, .2, .21], F: [0, lw, main ? 4 : 2, z], G: [1, h, s < 2 ? 6 : 4, c], uv: [[0, z], [w, z], [w, z + h], [0, z + h]] });
  for (let i = 0; i < 3; i++) { const d = .5 + (2 - i) * .32 + (main ? .7 : .3), q = at(0, d / 2); g.box(q[0], q[1], -1.4, .15 * (i + 1), w + 1 + (2 - i) * .3, d, a, { lay: L.granite, tint: [.95, .93, .9], wall: true }); }
  if (s > 1 && main) { const q = at(0, 1.2); g.box(q[0], q[1], z + h + .35, z + h + .6, w + 1.6, 2.4, a, s === 4 ? { lay: L.blank, tint: [.5, .52, .55], wall: true } : trim, true); for (const u of [-w / 2 - .5, w / 2 + .5]) { const k = at(u, 2.1); g.box(k[0], k[1], -1.4, z + h + .35, .28, .28, a, trim); } }
}
function hip(g: Geo, r: number[], a: number, H: number, s: number, _m: number, v: number, R: () => number) {
  const c = Math.cos(a), q = Math.sin(a), o = .62, x0 = r[0] - o, y0 = r[1] - o, x1 = r[2] + o, y1 = r[3] + o, P = (x: number, y: number, z: number): P3 => [x * c - y * q, x * q + y * c, z], w = x1 - x0, d = y1 - y0, sl = s === 6 || s === 5 ? .46 : .58, k = Math.min(w, d) / 2, z = H - .03, zr = z + k * sl, long = w >= d;
  const red = s === 6 || (s === 0 && v > 1.03), lay = s === 1 ? L.roof_tube : red ? L.roof_red : L.roof_grey, tint: P3 = s === 0 && !red ? [1.12 * v, .97 * v, .8 * v] : lay === L.roof_red ? [v, v * .95, v * .92] : lay === L.roof_tube ? [.8 * v, .82 * v, .84 * v] : [v, v, v]; const sec = Math.hypot(1, sl);
  const A = long ? P(x0 + k, y0 + k, zr) : P(x0 + k, y0 + k, zr), B = long ? P(x1 - k, y0 + k, zr) : P(x0 + k, y1 - k, zr), c0 = P(x0, y0, z), c1 = P(x1, y0, z), c2 = P(x1, y1, z), c3 = P(x0, y1, z), S: Sty = { lay, tint };
  if (long) { g.quad(c0, c1, B, A, { ...S, uv: [[0, 0], [w, 0], [w - k, k * sec], [k, k * sec]] }); g.quad(c2, c3, A, B, { ...S, uv: [[0, 0], [w, 0], [w - k, k * sec], [k, k * sec]] }); g.tri(c1, c2, B, { ...S, uv: [[0, 0], [d, 0], [k, k * sec], [k, k * sec]] }); g.tri(c3, c0, A, { ...S, uv: [[0, 0], [d, 0], [k, k * sec], [k, k * sec]] }); }
  else { g.quad(c1, c2, B, A, { ...S, uv: [[0, 0], [d, 0], [d - k, k * sec], [k, k * sec]] }); g.quad(c3, c0, A, B, { ...S, uv: [[0, 0], [d, 0], [d - k, k * sec], [k, k * sec]] }); g.tri(c0, c1, A, { ...S, uv: [[0, 0], [w, 0], [k, k * sec], [k, k * sec]] }); g.tri(c2, c3, B, { ...S, uv: [[0, 0], [w, 0], [k, k * sec], [k, k * sec]] }); }
  const e = z - .16, C = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]; for (let i = 0; i < 4; i++) { const m = C[i], n = C[(i + 1) % 4]; g.quad(P(m[0], m[1], e), P(n[0], n[1], e), P(n[0], n[1], z), P(m[0], m[1], z), { lay: L.blank, tint: s === 0 ? [.62, .6, .56] : [.4, .4, .4] }); } g.quad(P(x0, y1, e), P(x1, y1, e), P(x1, y0, e), P(x0, y0, e), { lay: L.plaster, tint: [.7, .68, .64], ao: [.6, .6, .6, .6] });
  // 屋脊与斜脊
  const rid = (m: P3, n: P3) => { const dx = n[0] - m[0], dy = n[1] - m[1], l = Math.hypot(dx, dy); if (l < .3) return; const ux = -dy / l * .13, uy = dx / l * .13, t: Sty = { lay: L.blank, tint: lay === L.roof_red ? [.42, .19, .13] : [.24, .25, .26] }; const up = .12; g.quad([m[0] + ux, m[1] + uy, m[2] - .03], [m[0], m[1], m[2] + up], [n[0], n[1], n[2] + up], [n[0] + ux, n[1] + uy, n[2] - .03], { ...t, n: [ux * 5, uy * 5, .8] }); g.quad([m[0], m[1], m[2] + up], [m[0] - ux, m[1] - uy, m[2] - .03], [n[0] - ux, n[1] - uy, n[2] - .03], [n[0], n[1], n[2] + up], { ...t, n: [-ux * 5, -uy * 5, .8] }); };
  rid(A, B); rid(c0, A); rid(c3, long ? A : B); rid(c1, long ? B : A); rid(c2, B);
  if (s === 0 && Math.max(w, d) > 24) { const L0 = long ? w : d, n = Math.max(1, Math.floor((L0 - 2 * k) / 9)); for (let i = 0; i < n; i++) for (const sd of [-1, 1]) if (R() < .75) { // 老虎窗
    const u = (i + .5) / n * (L0 - 2 * k) + k, dd = k * .42, X = long ? x0 + u : (sd < 0 ? x0 + dd : x1 - dd), Y = long ? (sd < 0 ? y0 + dd : y1 - dd) : y0 + u, f = long ? (sd < 0 ? 0 : Math.PI) : (sd < 0 ? -Math.PI / 2 : Math.PI / 2), zz = z + dd * sl, hw = .7, hh = .95, dp = (hh + .5) / sl; const ca = Math.cos(f), sa = Math.sin(f), Q = (m: number, n2: number, z2: number): P3 => P(X + m * ca - n2 * sa, Y + m * sa + n2 * ca, z2);
    g.quad(Q(-hw, 0, zz - .1), Q(hw, 0, zz - .1), Q(hw, 0, zz + hh), Q(-hw, 0, zz + hh), { lay: L.blank, tint: [.62, .6, .56], F: [.12, 1.16, 1, zz - .5], G: [1, 1.7, 6, u], uv: [[0, zz - .1], [1.4, zz - .1], [1.4, zz + hh], [0, zz + hh]] }); g.tri(Q(-hw, 0, zz + hh), Q(hw, 0, zz + hh), Q(0, 0, zz + hh + .5), { lay: L.blank, tint: [.62, .6, .56] });
    for (const m of [-1, 1]) { const a1 = Q(m * hw, 0, zz - .1), a2 = Q(m * hw, dp, zz + hh), a3 = Q(m * hw, 0, zz + hh); m < 0 ? g.tri(a2, a1, a3, { lay: L.blank, tint: [.5, .48, .45] }) : g.tri(a1, a2, a3, { lay: L.blank, tint: [.5, .48, .45] }); const e1 = Q(m * (hw + .15), -.18, zz + hh - .08), e2 = Q(m * (hw + .15), dp, zz + hh - .08), e3 = Q(0, dp + .3, zz + hh + .52), e4 = Q(0, -.18, zz + hh + .52); m < 0 ? g.quad(e2, e1, e4, e3, S) : g.quad(e1, e2, e3, e4, S); } } }
}
export function buildings(list: Bld[], group: THREE.Group, skip: Set<string>, mat: THREE.Material) {
  const T = new Map<string, Geo>(), ex: Extra = { ac: [], kit: {} };
  for (const b of list) { if (skip.has(b.n) && b.custom) continue; const k = Math.floor(b.o[0][0] / 256) + ',' + Math.floor(b.o[0][1] / 256); let g = T.get(k); if (!g) T.set(k, g = new Geo()); building(g, b, ex); }
  for (const g of T.values()) { const m = new THREE.Mesh(g.build(), mat); m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); } return ex;
}
void uber;
