// 陈设：绿篱、石墩、重点建筑上的爬山虎
import * as THREE from 'three';
import { Parts, propMat } from './props';
import { rng } from './data';
import { H } from './terrain';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
/** 一段修剪过的绿篱：长 1.2 m，外壳密铺小枝叶 */
export function hedgeGeo(n: number) {
  const R = rng(91), p: number[] = [], nn: number[] = [], u: number[] = [], d: number[] = [], ix: number[] = [], hx = .62, hy = .66, hz = .30;
  for (let i = 0; i < n; i++) { const f = R(), sz = .30 + R() * .16; let c: THREE.Vector3, o: THREE.Vector3; if (f < .42) { c = V((R() * 2 - 1) * hx, hy * (.95 + R() * .1), (R() * 2 - 1) * hz); o = V(0, 1, 0); } else { const s = f < .71 ? 1 : -1; c = V((R() * 2 - 1) * hx, R() * hy, s * hz * (.92 + R() * .14)); o = V(0, .15, s); } const fc = o.clone().add(V(R() - .5, R() - .5, R() - .5).multiplyScalar(1.3)).normalize(), up = V(R() - .5, R() * 1.4, R() - .5); up.addScaledVector(fc, -up.dot(fc)).normalize(); const r = fc.clone().cross(up), N = o.clone().add(V((R() - .5) * .7, .3, (R() - .5) * .7)).normalize(), id = R(), ao = .4 + .6 * Math.min(1, c.y / hy), b = p.length / 3; for (const [x, y] of [[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]]) { const q = c.clone().addScaledVector(r, x * sz).addScaledVector(up, y * sz); q.y = Math.max(q.y, .01); p.push(q.x, q.y, q.z); nn.push(N.x, N.y, N.z); u.push(.752 + (x + .5) * .246 - .75 + .75, .502 + (y + .5) * .496); d.push(.1, ao, id); } ix.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  const g = new THREE.BufferGeometry(), F = (k: string, a: number[], m: number) => g.setAttribute(k, new THREE.Float32BufferAttribute(a, m)); F('position', p, 3); F('normal', nn, 3); F('uv', u, 2); F('aD', d, 3); g.setIndex(ix); return g;
}
export function hedgeCore() { const p = new Parts(); p.box(0, .29, 0, 1.2, .58, .46, [.018, .028, .010], .95); return p.merge(); }
/** 花岗岩石墩：二校门门洞与两侧 */
export function bollards(grp: THREE.Object3D, col: { circ(x: number, y: number, r: number): void }) {
  const p = new Parts(), at = [-13.2, -11.4, -8.6, -7.0, 7.0, 8.6, 11.4, 13.2].map(x => [x, -4.3]).concat([[-1.1, 3.9], [1.1, 3.9], [-4.55, 3.2], [4.55, 3.2]]);
  for (const [x, y] of at) { const g = new THREE.CylinderGeometry(.13, .23, .52, 8, 1), h = H(x, y); g.translate(x, h + .26, -y); p.add(g, [.40, .38, .34], .85); const t = new THREE.SphereGeometry(.135, 8, 5, 0, 6.3, 0, 1.57); t.translate(x, h + .51, -y); p.add(t, [.40, .38, .34], .85); col.circ(x, y, .22); }
  const m = new THREE.Mesh(p.merge(), propMat); m.castShadow = m.receiveShadow = true; grp.add(m);
}
/** 重点建筑立面上的爬山虎：[E,N,朝向, 起x,止x,墙面y, 底,顶]（局部坐标与 hero.py 一致，按照片标注） */
const IVY: number[][] = [[61.95, 419.2, 223.3, 5.8, 10.6, -1.35, 0, 12.4], [61.95, 419.2, 223.3, 1.0, 5.4, .22, 3.6, 12.6], [61.95, 419.2, 223.3, -10.4, -7.4, -1.45, 0, 5],
  [-33.9, 206.05, 94, 5.4, 17.5, -.04, 0, 12.2], [-33.9, 206.05, 94, 1.2, 4.6, -1.0, 7.5, 13], [-33.9, 206.05, 94, 17.5, 23, -.04, 0, 6], [-233.65, 451.05, 85.6, -27.5, -15.6, 4.1, 0, 7.4], [-233.65, 451.05, 85.6, 15.6, 33, 4.1, 0, 7.4]];
export function heroIvy(out: { ivy0?: number[][]; ivy1?: number[][] }) {
  const R = rng(55); for (const [E, N, f, x0, x1, y, z0, z1] of IVY) { const t = (180 - f) * Math.PI / 180, c = Math.cos(t), s = Math.sin(t), nx = Math.max(1, Math.round((x1 - x0) / 1.5)), h0 = H(E, N); for (let i = 0; i <= nx; i++) { const x = x0 + (x1 - x0) * i / nx, top = z1 * (.72 + .28 * Math.sin(i * 1.7 + E)); for (let z = z0; z < top - .5; z += 3.3) { const sx = .85 + R() * .35, sz = Math.min(1.05, (top - z) / 3.7), k = top - z > 3 ? 'ivy1' : 'ivy0'; (out[k] ??= []).push([E + x * c - y * s, N + x * s + y * c, h0 + z, t, 1, sx, sz]); } } }
}
/** 球形盆栽灌木（工字厅门前红花盆里） */
export function bushGeo(n: number, r: number) {
  const R = rng(12), p: number[] = [], nn: number[] = [], u: number[] = [], d: number[] = [], ix: number[] = [];
  for (let i = 0; i < n; i++) { const z = 1 - 2 * (i + .5) / n, a = i * 2.4, q = Math.sqrt(1 - z * z), o = V(Math.cos(a) * q, z, Math.sin(a) * q), c = o.clone().multiplyScalar(r * (.86 + R() * .3)), sz = .24 + R() * .14, fc = o.clone().add(V(R() - .5, R() - .5, R() - .5).multiplyScalar(1.2)).normalize(), up = V(R() - .5, R(), R() - .5); up.addScaledVector(fc, -up.dot(fc)).normalize(); const t = fc.clone().cross(up), id = R(), b = p.length / 3; for (const [x, y] of [[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]]) { const e = c.clone().addScaledVector(t, x * sz).addScaledVector(up, y * sz); p.push(e.x, e.y, e.z); nn.push(o.x, o.y + .2, o.z); u.push(.252 + (x + .5) * .246, .502 + (y + .5) * .496); d.push(.1, .5 + .5 * (o.y * .5 + .5), id); } ix.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  const g = new THREE.BufferGeometry(), F = (k: string, a: number[], m: number) => g.setAttribute(k, new THREE.Float32BufferAttribute(a, m)); F('position', p, 3); F('normal', nn, 3); F('uv', u, 2); F('aD', d, 3); g.setIndex(ix); return g;
}
export function bushSpots() { const a = 7.4 * Math.PI / 180, t = (180 - 183.9) * Math.PI / 180; return [-2.6, 2.6].map(x => { const y = -4.75, X = 9.45 + x * Math.cos(a) - y * Math.sin(a), Y = -70.8 + x * Math.sin(a) + y * Math.cos(a), E = -120.1 + X * Math.cos(t) - Y * Math.sin(t), N = 224.2 + X * Math.sin(t) + Y * Math.cos(t); return [E, N, H(E, N) + 1.36, 0, 1]; }); }
