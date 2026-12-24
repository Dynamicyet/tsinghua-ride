// 几何收集器：输入校园坐标 (东, 北, 高)，输出 three 坐标；附带通用材质需要的属性
import * as THREE from 'three';
import { L } from './materials';
export type P3 = [number, number, number];
export interface Sty { lay?: number; tint?: P3; F?: number[]; G?: number[]; ao?: number[]; uv?: number[][]; n?: P3; wall?: boolean }
const F0 = [0, 1, 0, -1], FW = [0, 1, 0, 0], G0 = [0, 1, 0, 0], W: P3 = [1, 1, 1], A1 = [1, 1, 1, 1];
export class Geo {
  p: number[] = []; n: number[] = []; u: number[] = []; l: number[] = []; t: number[] = []; f: number[] = []; g: number[] = []; a: number[] = []; ix: number[] = []; dz = 0;
  vert(p: number[], n: number[], u: number, v: number, s: Sty, ao: number) {
    this.p.push(p[0], p[2] + this.dz, -p[1]); this.n.push(n[0], n[2], -n[1]); this.u.push(u, v); this.l.push(s.lay ?? L.plaster); const t = s.tint ?? W; this.t.push(t[0], t[1], t[2]);
    const F = s.F ?? (s.wall ? FW : F0), G = s.G ?? G0; this.f.push(F[0], F[1], F[2], F[3]); this.g.push(G[0], G[1], G[2], G[3]); this.a.push(ao); return this.l.length - 1;
  }
  quad(a: number[], b: number[], c: number[], d: number[], s: Sty = {}) {
    const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], h = [d[0] - a[0], d[1] - a[1], d[2] - a[2]];
    let n: number[] = s.n ?? [e[1] * h[2] - e[2] * h[1], e[2] * h[0] - e[0] * h[2], e[0] * h[1] - e[1] * h[0]]; const q = Math.hypot(n[0], n[1], n[2]) || 1; n = [n[0] / q, n[1] / q, n[2] / q];
    let uv = s.uv; if (!uv) { const w = Math.hypot(e[0], e[1], e[2]), v = Math.hypot(h[0], h[1], h[2]), o = (a[0] * 1.3 + a[1] * 0.7) % 7; uv = [[o, a[2]], [o + w, a[2]], [o + w, a[2] + v], [o, a[2] + v]]; }
    const ao = s.ao ?? A1, i = this.vert(a, n, uv[0][0], uv[0][1], s, ao[0]); this.vert(b, n, uv[1][0], uv[1][1], s, ao[1]); this.vert(c, n, uv[2][0], uv[2][1], s, ao[2]); this.vert(d, n, uv[3][0], uv[3][1], s, ao[3]); this.ix.push(i, i + 1, i + 2, i, i + 2, i + 3);
  }
  tri(a: number[], b: number[], c: number[], s: Sty = {}) { this.quad(a, b, c, c, s); this.ix.length -= 3; }
  /** 盒子：中心 (x,y)，绕竖轴转 r，尺寸 w(局部x) d(局部y)，z0..z1 */
  box(x: number, y: number, z0: number, z1: number, w: number, d: number, r: number, s: Sty = {}, bottom = false) {
    const c = Math.cos(r), q = Math.sin(r), P = (u: number, v: number, z: number) => [x + u * c - v * q, y + u * q + v * c, z]; w /= 2; d /= 2; const k = [[-w, -d], [w, -d], [w, d], [-w, d]];
    for (let i = 0; i < 4; i++) { const a = k[i], b = k[(i + 1) % 4]; this.quad(P(a[0], a[1], z0), P(b[0], b[1], z0), P(b[0], b[1], z1), P(a[0], a[1], z1), s); }
    this.quad(P(-w, -d, z1), P(w, -d, z1), P(w, d, z1), P(-w, d, z1), s); if (bottom) this.quad(P(-w, d, z0), P(w, d, z0), P(w, -d, z0), P(-w, -d, z0), { ...s, ao: [.6, .6, .6, .6] });
  }
  /** 水平多边形（可带洞） */
  poly(o: number[][], holes: number[][][], z: number, s: Sty = {}, ao = 1) {
    const V = (r: number[][]) => r.map(p => new THREE.Vector2(p[0], p[1])); const all = [...o, ...holes.flat()], t = THREE.ShapeUtils.triangulateShape(V(o), holes.map(V)), b = this.l.length;
    for (const p of all) this.vert([p[0], p[1], z], [0, 0, 1], p[0], p[1], s, ao); for (const k of t) { const [A, B, C] = k.map(i => all[i]); const cw = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]) < 0; this.ix.push(b + k[0], b + k[cw ? 2 : 1], b + k[cw ? 1 : 2]); }
  }
  /** 沿闭合环的截面带：off 向外偏移，从 z0 到 z1，含上下面 */
  band(r: number[][], off: number, z0: number, z1: number, s: Sty, inner = 0, bot = true) {
    const o = offset(r, off), q = offset(r, inner), n = r.length;
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; this.quad([...o[i], z0], [...o[j], z0], [...o[j], z1], [...o[i], z1], s); this.quad([...o[i], z1], [...o[j], z1], [...q[j], z1], [...q[i], z1], s); if (bot) this.quad([...q[i], z0], [...q[j], z0], [...o[j], z0], [...o[i], z0], { ...s, ao: [.45, .45, .7, .7] }); }
  }
  build() {
    const g = new THREE.BufferGeometry(), f = (k: string, a: number[], n: number) => g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(a), n));
    f('position', this.p, 3); f('normal', this.n, 3); f('aUM', this.u, 2); f('aLay', this.l, 1); f('aTint', this.t, 3); f('aF', this.f, 4); f('aG', this.g, 4); f('aAO', this.a, 1); g.setIndex(this.l.length > 65535 ? new THREE.BufferAttribute(new Uint32Array(this.ix), 1) : new THREE.BufferAttribute(new Uint16Array(this.ix), 1)); g.computeBoundingSphere(); return g;
  }
}
/** 逆时针环向外偏移（斜接，尖角截断） */
export function offset(r: number[][], d: number): number[][] {
  if (!d) return r; const n = r.length, o: number[][] = [];
  for (let i = 0; i < n; i++) { const a = r[(i + n - 1) % n], b = r[i], c = r[(i + 1) % n]; let x1 = b[0] - a[0], y1 = b[1] - a[1], x2 = c[0] - b[0], y2 = c[1] - b[1]; const l1 = Math.hypot(x1, y1) || 1, l2 = Math.hypot(x2, y2) || 1; x1 /= l1; y1 /= l1; x2 /= l2; y2 /= l2; const nx = y1 + y2, ny = -x1 - x2, k = d / Math.max(0.35, 1 + x1 * x2 + y1 * y2); o.push([b[0] + nx * k, b[1] + ny * k]); } return o;
}
/** 管子（沿折线扫掠）→ 普通几何，three 坐标 */
export function tube(pts: THREE.Vector3[], r: number | number[], seg = 8, cap = true) {
  const p: number[] = [], n: number[] = [], u: number[] = [], ix: number[] = [], T = new THREE.Vector3(), N = new THREE.Vector3(), B = new THREE.Vector3(); let len = 0; N.set(0.123, 0.4, 0.9);
  pts.forEach((q, i) => {
    T.copy(pts[Math.min(i + 1, pts.length - 1)]).sub(pts[Math.max(i - 1, 0)]).normalize(); if (Math.abs(N.dot(T)) > 0.95) N.set(1, 0.1, 0.05); N.addScaledVector(T, -N.dot(T)).normalize(); B.crossVectors(T, N); if (i) len += q.distanceTo(pts[i - 1]); const R = typeof r === 'number' ? r : r[i];
    for (let k = 0; k <= seg; k++) { const a = k / seg * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), x = N.x * c + B.x * s, y = N.y * c + B.y * s, z = N.z * c + B.z * s; p.push(q.x + x * R, q.y + y * R, q.z + z * R); n.push(x, y, z); u.push(k / seg, len); }
  });
  for (let i = 0; i < pts.length - 1; i++) for (let k = 0; k < seg; k++) { const a = i * (seg + 1) + k, b = a + seg + 1; ix.push(a, a + 1, b, a + 1, b + 1, b); }
  if (cap) for (const e of [0, pts.length - 1]) { const c = p.length / 3, q = pts[e], o = e * (seg + 1); T.copy(pts[e ? e : 0]).sub(pts[e ? e - 1 : 1]).normalize(); p.push(q.x, q.y, q.z); n.push(T.x, T.y, T.z); u.push(0, 0); for (let k = 0; k < seg; k++) e ? ix.push(c, o + k, o + k + 1) : ix.push(c, o + k + 1, o + k); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(ix); return g;
}
