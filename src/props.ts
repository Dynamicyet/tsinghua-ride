// 小物件：自行车(可拆部件)、路灯、长椅、空调外机、垃圾桶；共用一个带 颜色/粗糙度/金属度 顶点属性的材质，按距离实例化
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { patch } from './materials';
import { tube } from './geom';
import { castIn } from './shadow';
import { rng } from './data';
type C3 = [number, number, number]; export const PAINT: C3 = [-1, 0, 0];
const V = (x: number, y: number, z = 0) => new THREE.Vector3(x, y, z);
export class Parts {
  g: THREE.BufferGeometry[] = [];
  add(q: THREE.BufferGeometry, c: C3, r = .5, m = 0, M?: THREE.Matrix4) { let g = q.index ? q.toNonIndexed() : q; if (M) g = g.applyMatrix4(M); const n = g.attributes.position.count, a = new Float32Array(n * 3), b = new Float32Array(n * 2); for (let i = 0; i < n; i++) { a.set(c, i * 3); b[i * 2] = r; b[i * 2 + 1] = m; } const o = new THREE.BufferGeometry(); o.setAttribute('position', g.attributes.position); o.setAttribute('normal', g.attributes.normal); o.setAttribute('aCol', new THREE.BufferAttribute(a, 3)); o.setAttribute('aRM', new THREE.BufferAttribute(b, 2)); this.g.push(o); return this; }
  tube(p: THREE.Vector3[], r: number | number[], c: C3, seg = 8, ro = .4, m = 0) { return this.add(tube(p, r, seg), c, ro, m); }
  box(x: number, y: number, z: number, w: number, h: number, d: number, c: C3, ro = .6, m = 0, rz = 0) { return this.add(new THREE.BoxGeometry(w, h, d), c, ro, m, new THREE.Matrix4().makeRotationZ(rz).setPosition(x, y, z)); }
  merge(...o: Parts[]) { const g = mergeGeometries([...this.g, ...o.flatMap(p => p.g)])!; g.computeBoundingSphere(); return g; }
  moved(x: number, y: number, z: number, ry = 0, rz = 0) { const M = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(0, ry, rz)).setPosition(x, y, z), p = new Parts(); p.g = this.g.map(g => g.clone().applyMatrix4(M)); return p; }
}
export const propMat = patch(new THREE.MeshStandardMaterial({ side: THREE.DoubleSide }), {
  key: 'prop', vpars: 'attribute vec3 aCol; attribute vec2 aRM; varying vec3 vC; varying vec2 vRM; varying vec3 vOP;\n', vbegin: 'vC = aCol; vRM = aRM; vOP = position;',
  fpars: `varying vec3 vC; varying vec2 vRM; varying vec3 vOP;
  const vec3 PAL[8] = vec3[8]( vec3(.02,.022,.025), vec3(.03,.06,.16), vec3(.28,.03,.025), vec3(.45,.46,.47), vec3(.02,.14,.12), vec3(.62,.33,.02), vec3(.02,.02,.02), vec3(.5,.52,.5) );`,
  fcolor: 'float hId = fract( sin( dot( vIO.xz, vec2( 12.98, 78.23 ) ) ) * 4375.85 ); vec3 bc = vC.r < -0.5 ? PAL[ int( hId * 7.99 ) ] : vC; if ( vRM.x > 0.86 && vRM.x < 0.96 && vRM.y < 0.01 ) bc *= 0.78 + 0.44 * texture( uNoise, vOP.xy * 3.0 + vOP.z ).r; diffuseColor.rgb = bc * ( 0.9 + 0.2 * texture( uNoise, vWP.xz * 0.7 + vWP.y ).r );\nfloat snw = uSnow * smoothstep( 0.55, 0.85, normalize( cross( dFdx( vWP ), dFdy( vWP ) ) ).y ) * step( 0.5, length( vIO ) ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.85 ), snw );',
  frough: 'roughnessFactor = mix( vRM.x, 0.8, snw );', // 布料：褶皱与织纹（粗糙度 0.86–0.96 的部件）
  fnormal: `if ( vRM.x > 0.86 && vRM.x < 0.96 && vRM.y < 0.01 ) { float an = atan( vOP.z, vOP.x ); float wr = texture( uNoise, vec2( vOP.y * 1.9 + an * 0.06, an * 0.09 + 0.3 ) ).r * 0.010 + texture( uNoise, vec2( vOP.y * 6.0 + vOP.x * 2.0, vOP.z * 5.0 + 0.7 ) ).r * 0.0035 + sin( ( vOP.y + vOP.x ) * 2400.0 ) * sin( ( vOP.y - vOP.z ) * 2400.0 ) * 0.00012 * smoothstep( 1.6, 0.4, length( vViewPosition ) ); vec3 sx = dFdx( - vViewPosition ), sy = dFdy( - vViewPosition ), r1 = cross( sy, normal ), r2 = cross( normal, sx ); float dt = dot( sx, r1 ); vec3 gd = sign( dt ) * ( dFdx( wr ) * r1 + dFdy( wr ) * r2 ); normal = normalize( max( abs( dt ), 1e-9 ) * normal - gd ); }`, giOff: 'vWP + gwN * 0.6',
});
{ const f = propMat.onBeforeCompile; propMat.onBeforeCompile = (s, r) => { f.call(propMat, s, r); s.fragmentShader = s.fragmentShader.replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vRM.y * ( 1.0 - snw );').replace('totalEmissiveRadiance = emissive', 'totalEmissiveRadiance = vC.g > 1.5 ? vec3( 1.0, 0.72, 0.4 ) * uLit * 9.0 : vec3( 0.0 )').replace('vec3 totalEmissiveRadiance = emissive;', 'vec3 totalEmissiveRadiance = vC.g > 1.5 ? vec3( 1.0, 0.72, 0.4 ) * uLit * 9.0 : vec3( 0.0 );'); }; }
const RUB: C3 = [.018, .018, .02], CHR: C3 = [.62, .63, .65], BLK: C3 = [.025, .025, .027], ALU: C3 = [.5, .51, .52];
export function wheel(d: number) {
  const p = new Parts(), n = d > 1 ? 40 : 14, t = new THREE.TorusGeometry(.325, .0185, d > 1 ? 10 : 5, n); p.add(t, RUB, .85); p.add(new THREE.TorusGeometry(.3, .012, d > 1 ? 6 : 4, n), CHR, .3, .9);
  p.tube([V(0, 0, -.05), V(0, 0, .05)], .02, ALU, d > 1 ? 10 : 5, .3, .9);
  if (d > 1) for (let i = 0; i < 32; i++) { const a = i / 32 * Math.PI * 2, s = i % 2 ? 1 : -1, b = a + (i % 4 < 2 ? .5 : -.5); p.add(tube([V(Math.cos(b) * .022, Math.sin(b) * .022, s * .035), V(Math.cos(a) * .298, Math.sin(a) * .298, 0)], .0011, 3, false), CHR, .25, 1); }
  else for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; p.add(tube([V(0, 0, 0), V(Math.cos(a) * .298, Math.sin(a) * .298, 0)], .0022, 3, false), CHR, .25, 1); }
  return p;
}
const arc = (cx: number, cy: number, r: number, a: number, b: number, n: number, z = 0) => Array.from({ length: n + 1 }, (_, i) => { const t = a + (b - a) * i / n; return V(cx + Math.cos(t) * r, cy + Math.sin(t) * r, z); });
export const BIKE = { rear: V(0, .343), front: V(1.09, .343), bb: V(.45, .285), saddle: V(.2, .985), headB: V(.905, .69), headT: V(.845, .9), grip: V(.6, 1.08) };
function fender(p: Parts, r: number, a: number, b: number, n: number, c: C3) { const g: number[] = [], ix: number[] = [], nn: number[] = [], w = [-.032, -.02, 0, .02, .032], h = [-.014, 0, .004, 0, -.014]; for (let i = 0; i <= n; i++) { const t = a + (b - a) * i / n; for (let k = 0; k < 5; k++) { const R = r + h[k]; g.push(Math.cos(t) * R, Math.sin(t) * R, w[k]); const z = [-.8, -.35, 0, .35, .8][k], q = Math.sqrt(1 - z * z); nn.push(Math.cos(t) * q, Math.sin(t) * q, z); } } for (let i = 0; i < n; i++) for (let k = 0; k < 4; k++) { const o = i * 5 + k; ix.push(o, o + 5, o + 1, o + 1, o + 5, o + 6); } const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(g, 3)); q.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(new Array(g.length / 3 * 2).fill(0), 2)); q.setIndex(ix); p.add(q, c, .3, .3); }
export function bikeParts(d: number, basket = true, paint: C3 = PAINT) {
  const B = BIKE, s = d > 1 ? 12 : 5, f = new Parts(), k = new Parts(), cr = new Parts(), seat = V(.285, .82), P = paint;
  f.tube([B.headT.clone().lerp(B.headB, .25), seat.clone().lerp(B.bb, .1)], .0155, P, s, .28, .25); f.tube([B.headB.clone().lerp(B.headT, .12), B.bb], .0175, P, s, .28, .25); f.tube([B.bb, seat], .0155, P, s, .28, .25); f.tube([B.headB, B.headT], .021, P, s, .28, .25);
  for (const z of [-1, 1]) { f.tube([B.bb.clone().setZ(z * .025), V(.02, .343, z * .062)], .0095, P, s, .28, .25); f.tube([seat.clone().add(V(-.01, -.04, z * .012)), V(.02, .343, z * .062)], .0075, P, s, .28, .25); if (d > 1) { f.tube([V(-.1, .73, z * .055), V(.24, .73, z * .055)], .005, BLK, 6); f.tube([V(-.06, .73, z * .055), V(.0, .35, z * .07)], .004, BLK, 6); } }
  f.tube([seat, V(.262, .95)], .0125, CHR, s, .2, 1); // 座管与坐垫
  { const n = 10, pts = [-.13, -.11, -.05, .0, .06, .12, .15], w = [.03, .075, .088, .07, .032, .02, .01]; const g = tube(pts.map((x, i) => V(B.saddle.x + .06 + x, .985 + (i < 2 ? .008 : 0), 0)), w, n); g.scale(1, .3, 1); g.translate(0, .985 * .7 - .004, 0); f.add(g, BLK, .55); }
  if (d > 1) { for (let i = 0; i < 4; i++) f.tube([V(-.1 + i * .11, .733, -.055), V(-.1 + i * .11, .733, .055)], .004, BLK, 5); f.box(-.13, .72, 0, .015, .04, .06, [.5, .02, .015], .2); f.tube([V(.3, .27, -.04), V(.18, .3, -.12)], .006, ALU, 6, .4, .8); }
  { const g = tube(arc(0, 0, 1, 0, Math.PI * 2, 1), 1, 3); void g; const cg = new THREE.BoxGeometry(.43, .085, .012); f.add(cg, BLK, .4, 0, new THREE.Matrix4().makeRotationZ(-.13).setPosition(.235, .335, .058)); }
  fender(f, .366, -.15, 2.9, d > 1 ? 22 : 7, d > 1 ? P : BLK); // 后挡泥板
  // 前叉、把立、车把、车筐（局部坐标：以前轴为原点，便于转向）
  const o = B.front, hb = B.headB.clone().sub(o), ht = B.headT.clone().sub(o), up = ht.clone().sub(hb).normalize();
  for (const z of [-1, 1]) k.tube([hb.clone().add(V(0, 0, z * .045)), hb.clone().multiplyScalar(.45).add(V(-.02, 0, z * .05)), V(0, 0, z * .055)], [.013, .012, .008], P, s, .28, .25);
  k.tube([hb.clone().add(V(0, 0, -.05)), hb.clone().add(V(0, 0, .05))], .014, P, s, .28, .25); const st = ht.clone().addScaledVector(up, .13); k.tube([ht, st], .012, CHR, s, .2, 1);
  const bar = [V(-.17, -.02, -.33), V(-.085, .002, -.27), V(.02, .035, -.19), V(.06, .03, -.1), V(.05, .02, 0), V(.06, .03, .1), V(.02, .035, .19), V(-.085, .002, .27), V(-.17, -.02, .33)].map(v => v.add(st)); k.tube(new THREE.CatmullRomCurve3(bar).getPoints(d > 1 ? 40 : 10), .011, CHR, s, .2, 1);
  for (const z of [0, 8]) k.tube([bar[z], bar[z].clone().lerp(bar[z ? 7 : 1], .95)], .0165, [.05, .035, .028], s, .8);
  if (d > 1) { for (const z of [2, 6]) k.tube([bar[z], bar[z].clone().add(V(-.1, -.035, z === 2 ? -.05 : .05))], .005, CHR, 5, .25, 1); k.add(new THREE.SphereGeometry(.026, 14, 8, 0, 6.3, 0, 1.6), CHR, .12, 1, new THREE.Matrix4().setPosition(st.x + .035, st.y + .045, -.13)); k.box(hb.x + .06, hb.y + .04, 0, .05, .05, .06, CHR, .2, .8); }
  { const m = new Parts(); fender(m, .366, .35, 2.75, d > 1 ? 18 : 6, d > 1 ? P : BLK); k.g.push(...m.g); }
  if (basket) { const x0 = st.x + .07, y0 = st.y - .2, w = .165, L0 = .25, H = .21, n = d > 1 ? 12 : 4; const rr = d > 1 ? .0022 : .004; const rim = (y: number, e: number) => { const a = [V(x0, y, -w - e), V(x0 + L0 + e, y, -w - e), V(x0 + L0 + e, y, w + e), V(x0, y, w + e)]; for (let i = 0; i < 4; i++) k.add(tube([a[i], a[(i + 1) % 4]], rr * 1.6, 4, false), BLK, .5, .4); }; for (let i = 0; i <= (d > 1 ? 5 : 2); i++) rim(y0 + H * i / (d > 1 ? 5 : 2), .02 * i / (d > 1 ? 5 : 2)); for (let i = 0; i <= n; i++) { const t = i / n; for (const z of [-1, 1]) k.add(tube([V(x0 + L0 * t, y0, z * w), V(x0 + (L0 + .02) * t, y0 + H, z * (w + .02))], rr, 3, false), BLK, .5, .4); for (const e of [0, 1]) k.add(tube([V(x0 + L0 * e, y0, -w + 2 * w * t), V(x0 + (L0 + .02) * e, y0 + H, (-w - .02) + 2 * (w + .02) * t)], rr, 3, false), BLK, .5, .4); if (d > 1) k.add(tube([V(x0 + L0 * t, y0, -w), V(x0 + L0 * t, y0, w)], rr, 3, false), BLK, .5, .4); } }
  // 曲柄
  cr.add(new THREE.TorusGeometry(.082, .006, 4, d > 1 ? 28 : 10), CHR, .25, 1, new THREE.Matrix4().setPosition(0, 0, .055)); cr.tube([V(0, 0, -.07), V(0, 0, .08)], .014, CHR, s, .3, 1); cr.tube([V(0, 0, .078), V(.168, 0, .085)], .009, ALU, s, .3, .9); cr.tube([V(0, 0, -.07), V(-.168, 0, -.085)], .009, ALU, s, .3, .9); if (d > 1) for (let i = 0; i < 5; i++) { const a = i / 5 * 6.283; cr.tube([V(0, 0, .055), V(Math.cos(a) * .078, Math.sin(a) * .078, .055)], .006, CHR, 5, .3, 1); }
  const ped = new Parts(); ped.box(0, 0, 0, .09, .022, .08, BLK, .7); return { frame: f, fork: k, crank: cr, pedal: ped };
}
export function wholeBike(d: number, basket: boolean) { const b = bikeParts(d, basket), B = BIKE; return b.frame.merge(b.fork.moved(B.front.x, B.front.y, 0), wheel(d).moved(0, B.rear.y, 0), wheel(d).moved(B.front.x, B.front.y, 0), b.crank.moved(B.bb.x, B.bb.y, 0), b.pedal.moved(B.bb.x + .17, B.bb.y, .13), b.pedal.moved(B.bb.x - .17, B.bb.y, -.13)); }
export function lamp(d: number) {
  const p = new Parts(), s = d > 1 ? 14 : 6, G: C3 = [.03, .045, .04]; p.tube([V(0, 0), V(0, .12), V(0, .14), V(0, .7), V(0, .75), V(0, 3.5), V(0, 3.6)], [.15, .15, .1, .085, .055, .042, .06], G, s, .45, .3);
  p.tube([V(0, 3.6), V(0, 3.7)], [.06, .15], G, s, .45, .3); p.add(new THREE.CylinderGeometry(.2, .14, .5, d > 1 ? 6 : 4, 1, true), [1, 2, .9], .3, 0, new THREE.Matrix4().setPosition(0, 3.95, 0)); for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; p.tube([V(Math.sin(a) * .142, 3.7, Math.cos(a) * .142), V(Math.sin(a) * .203, 4.2, Math.cos(a) * .203)], .011, G, 4, .45, .3); }
  p.tube([V(0, 4.2), V(0, 4.24), V(0, 4.4), V(0, 4.42), V(0, 4.52)], [.25, .25, .08, .03, .012], G, s, .45, .3); return p.merge();
}
export function bench() { const p = new Parts(), W: C3 = [.2, .1, .045], I: C3 = [.03, .035, .035]; for (let i = 0; i < 5; i++) p.box(0, .44, -.2 + i * .095, 1.6, .03, .075, W, .55); for (let i = 0; i < 4; i++) p.box(0, .56 + i * .1, .24 + i * .028, 1.6, .075, .028, W, .55); for (const x of [-.65, .65]) { p.tube([V(x, 0, -.2), V(x, .42, -.2), V(x, .42, .22), V(x, .9, .35)], .02, I, 6, .5, .5); p.tube([V(x, 0, .3), V(x, .42, .2)], .02, I, 6, .5, .5); p.tube([V(x, .42, -.2), V(x, .64, -.18), V(x, .66, .26)], .018, I, 6, .5, .5); } return p.merge(); }
export function acUnit() { const p = new Parts(); p.box(0, .3, 0, .82, .56, .3, [.68, .68, .65], .6); p.add(new THREE.CircleGeometry(.21, 14), [.09, .09, .09], .7, 0, new THREE.Matrix4().setPosition(-.12, .3, .156)); p.add(new THREE.TorusGeometry(.21, .01, 4, 14), [.5, .5, .48], .6, 0, new THREE.Matrix4().setPosition(-.12, .3, .158)); for (const x of [-.3, .3]) p.box(x, 0, -.03, .04, .04, .34, [.25, .24, .23], .7, .4); return p.merge(); }
export function bin() { const p = new Parts(); for (const [x, c] of [[-.24, [.03, .16, .08]], [.24, [.05, .09, .22]]] as [number, C3][]) { p.box(x, .5, 0, .44, .8, .4, c, .5); p.box(x, .93, 0, .46, .06, .42, [.3, .3, .3], .5); p.box(x, .76, .2, .26, .12, .01, [.01, .01, .01], .9); } p.box(0, .05, 0, .98, .1, .36, [.12, .12, .12], .6); return p.merge(); }
/** 按距离实例化：items=[x北东坐标,y,z,yaw,scale]，levels 由近到远 */
export class Scatter {
  grid = new Map<number, number[]>(); mesh: THREE.InstancedMesh[] = []; cell = 24; M = new THREE.Matrix4(); q = new THREE.Quaternion(); up = V(0, 1, 0);
  constructor(public it: number[][], public lv: { g: THREE.BufferGeometry; far: number; cap: number; shadow?: boolean; sc?: number }[], grp: THREE.Object3D, mat: THREE.Material = propMat) {
    it.forEach((p, i) => { const k = this.key(p[0], p[1]); let a = this.grid.get(k); if (!a) this.grid.set(k, a = []); a.push(i); });
    for (const l of lv) { const m = new THREE.InstancedMesh(l.g, mat, l.cap); m.count = 0; m.frustumCulled = false; m.castShadow = l.shadow !== false; m.receiveShadow = true; castIn(m, c => c < (l.sc ?? 2)); grp.add(m); this.mesh.push(m); }
  }
  key(x: number, y: number) { return Math.floor(x / this.cell) * 4096 + Math.floor(y / this.cell); }
  update(x: number, y: number, k = 1) {
    const F = this.lv[this.lv.length - 1].far * k, n = this.lv.map(() => 0), R = Math.ceil(F / this.cell), cx = Math.floor(x / this.cell), cy = Math.floor(y / this.cell), S = V(1, 1, 1), P = V(0, 0, 0);
    for (let i = -R; i <= R; i++) for (let j = -R; j <= R; j++) for (const id of this.grid.get((cx + i) * 4096 + cy + j) ?? []) { const p = this.it[id], d = Math.hypot(p[0] - x, p[1] - y); let l = 0; while (l < this.lv.length && d > this.lv[l].far * k) l++; if (l === this.lv.length || n[l] >= this.lv[l].cap) continue; this.q.setFromAxisAngle(this.up, p[3]); this.M.compose(P.set(p[0], p[2], -p[1]), this.q, p.length > 5 ? S.set(p[4] * p[5], p[4] * p[6], p[4]) : S.setScalar(p[4] ?? 1)); this.mesh[l].setMatrixAt(n[l]++, this.M); }
    this.mesh.forEach((m, i) => { m.count = n[i]; m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, n[i] * 16); m.instanceMatrix.needsUpdate = true; });
  }
}

/** 一簇荷叶。k=0 秋天枯荷（褐色卷边、折断的梗） 1 夏天绿荷 2 雪天残梗 */
export function lotus(k: number, far = false) {
  const p = new Parts(), R = rng(61 + k), n = far ? [6, 6, 4][k] : [13, 9, 9][k];
  for (let i = 0; i < n; i++) {
    const a = i * 2.4 + R(), d = .15 + Math.sqrt((i + R()) / n) * .95, x = Math.cos(a) * d, z = Math.sin(a) * d, h = k === 1 ? .1 + R() * .85 : .18 + R() * .62, ln = k === 1 ? .12 : .45, lx = (R() - .5) * ln, lz = (R() - .5) * ln, st: C3 = k === 1 ? [.10, .17, .05] : [.105, .07, .04], bent = k !== 1 && R() < .6;
    // 梗：枯荷多半在上部折断，叶子倒挂
    const m1 = V(x + lx * .5, h, z + lz * .5), top = bent ? V(m1.x + (R() - .5) * .34, h * (.25 + .45 * R()), m1.z + (R() - .5) * .34) : V(x + lx, h * 1.02, z + lz); if (far) p.tube([V(x, -.1, z), m1], .012, st, 3, .8); else { p.tube([V(x, -.15, z), V(x + lx * .2, h * .6, z + lz * .2), m1], .0065, st, 3, .8); p.tube([m1, top], .0055, st, 3, .8); }
    if (k === 0 && i % 6 === 5) { p.add(new THREE.CylinderGeometry(.045, .015, .05, 8).translate(top.x, top.y, top.z), [.085, .055, .03], .8); continue; }  // 莲蓬
    if (k === 2 && i % 3) continue;
    const r = (k === 1 ? .2 + R() * .15 : .10 + R() * .09) * (far ? 1.35 : 1), m = far ? 6 : 12, dr = k === 1 ? 0 : bent ? 1.5 + R() * .8 : .7 + R() * .7, g = new THREE.BufferGeometry(), pos: number[] = [top.x, top.y - (k === 1 ? .03 : 0), top.z], ix: number[] = [], tx = (R() - .5) * (k === 1 ? .45 : .8), tz = (R() - .5) * (k === 1 ? .45 : .8), ph = R() * 6;
    for (const f of far ? [1] : [.55, 1]) for (let j = 0; j < m; j++) { const t = j / m * 6.2832, w = k === 1 ? 1 + .05 * Math.sin(t * 5 + ph) : .72 + .28 * Math.sin(t * 3 + ph) * f + .16 * (R() - .5), q = r * f * w * (k === 1 ? 1 : 1 / (1 + dr * .7 * f)), c = Math.cos(t) * q, s = Math.sin(t) * q; pos.push(top.x + c, top.y + c * tx + s * tz + (k === 1 ? .025 * Math.sin(t * 6 + ph) * f : -r * dr * f * (.6 + .4 * Math.sin(t * 4 + ph)) + (j & 1 ? .025 : -.025) * f), top.z + s); }
    for (let j = 0; j < m; j++) { const e = (j + 1) % m; ix.push(0, 1 + e, 1 + j); if (!far) ix.push(1 + j, 1 + e, 1 + m + e, 1 + j, 1 + m + e, 1 + m + j); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); g.setIndex(ix); g.computeVertexNormals(); const f = .6 + .7 * R();
    p.add(g, k === 1 ? [.085 * f, .19 * f, .055 * f] : [.135 * f, .082 * f, .040 * f], k === 1 ? .55 : .85);
  }
  return p.merge();
}
