// 重点建筑：Blender 导出的 GLB + 烘焙 AO + 碰撞轮廓
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { uber } from './materials';
import { pixels } from './data';
import { Collider } from './rider';
import { castRange } from './shadow';
const glb = import.meta.glob('../assets/hero/*.glb', { eager: true, query: '?url', import: 'default' }) as Record<string, string>, ao = import.meta.glob('../assets/hero/*.avif', { eager: true, query: '?url', import: 'default' }) as Record<string, string>, js = import.meta.glob('../assets/hero/*.json', { eager: true, import: 'default' }) as Record<string, { name: string; col: number[][][] }>;
export const HERO_NAMES: Record<string, string> = { library: '老馆', auditorium: '大礼堂', xuetang: '清华学堂', science: '科学馆', tongfangbu: '同方部', gongzi: '工字厅', guyue: '古月堂', mainbuilding: '中央主楼', newhall: '新清华学堂', museum: '清华大学艺术博物馆', observatory: '清华天文台', gym: '综合体育馆' };
export const heroSet = () => new Set(Object.keys(glb).map(k => HERO_NAMES[k.split('/').pop()!.replace('.glb', '')]).filter(Boolean));
export async function heroes(grp: THREE.Object3D, col: Collider, prog: (f: number) => void) {
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const ks = Object.keys(glb); let n = 0;
  await Promise.all(ks.map(async k => {
    const a = k.replace('.glb', '.avif'), [im, buf] = await Promise.all([pixels(ao[a]), fetch(glb[k]).then(r => r.arrayBuffer())]), r = new Uint8Array(im.width * im.height); for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) r[(im.height - 1 - y) * im.width + x] = im.data[(y * im.width + x) * 4];
    const t = new THREE.DataTexture(r, im.width, im.height, THREE.RedFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; const g = await L.parseAsync(buf, '');
    g.scene.updateMatrixWorld(true); g.scene.traverse(o => { const m = o as THREE.Mesh; if (!m.isMesh) return; const q = m.geometry, A = q.attributes, z = new THREE.BufferGeometry(), F = (s: string, d: string, n: number, f = (v: number) => v) => { const c = A[s] as THREE.BufferAttribute, o = new Float32Array(c.count * n); for (let i = 0; i < c.count; i++) for (let j = 0; j < n; j++) o[i * n + j] = f(c.getComponent(i, j)); z.setAttribute(d, new THREE.BufferAttribute(o, n)); };
      F('position', 'position', 3); F('normal', 'normal', 3); F('uv', 'aUM', 2); F('uv1', 'aUV2', 2, v => v); { const u = z.attributes.aUV2.array as Float32Array, w = z.attributes.aUM.array as Float32Array; for (let i = 1; i < u.length; i += 2) { u[i] = 1 - u[i]; w[i] = 1 - w[i]; } } F('_l', 'aLay', 1); F('_t', 'aTint', 3); F('_f', 'aF', 4); F('_g', 'aG', 4); z.setAttribute('aAO', new THREE.BufferAttribute(new Float32Array(A.position.count).fill(1), 1)); z.setIndex(q.index); z.applyMatrix4(m.matrixWorld); const mt = uber(false, { side: THREE.DoubleSide }, t); mt.shadowSide = THREE.DoubleSide;
      for (const c of lods(z, r, im.width)) { const e = new THREE.Mesh(c.g, mt), sp = c.g.boundingSphere!; e.castShadow = e.receiveShadow = true; e.matrixAutoUpdate = false; e.name = k; e.onBeforeRender = (_r, _s, cam) => { const far = cam.position.distanceTo(sp.center) - sp.radius > 70; c.g.setDrawRange(far ? c.n : 0, far ? c.f : c.n); }; castRange(e, i => i < 2 ? [0, c.n] : [c.n, c.f]); grp.add(e); } });
    for (const c of js[k.replace('.glb', '.json')].col) col.ring(c, 1); prog(++n / ks.length);
  }));
}

/** 按 32 m 分块并生成远景索引：细碎三角形按 0.3 m 网格合并，大面保持原样。索引 = [近景 n | 远景 f] */
function lods(z: THREE.BufferGeometry, ao: Uint8Array, aw: number) {
  const P = z.attributes.position.array as Float32Array, N = z.attributes.normal.array as Float32Array, La = z.attributes.aLay.array as Float32Array, ix = z.index!.array, nv = P.length / 3, C = 32, tiles = new Map<number, number[]>(), split = ix.length > 60000;
  for (let i = 0; i < ix.length; i += 3) { const a = ix[i] * 3, k = split ? Math.floor(P[a] / C) * 4096 + Math.floor(P[a + 2] / C) : 0; let q = tiles.get(k); if (!q) tiles.set(k, q = []); q.push(ix[i], ix[i + 1], ix[i + 2]); }
  let x0 = 1e9, z0 = 1e9; for (let i = 0; i < P.length; i += 3) { x0 = Math.min(x0, P[i]); z0 = Math.min(z0, P[i + 2]); } const S = .3, rep = new Map<number, number>(), src: number[] = [], small = (a: number, b: number, c: number) => { const d = (i: number, j: number) => Math.hypot(P[i * 3] - P[j * 3], P[i * 3 + 1] - P[j * 3 + 1], P[i * 3 + 2] - P[j * 3 + 2]); return Math.max(d(a, b), d(b, c), d(c, a)) < .62; };
  const V = (i: number) => { const o = i * 3, k = ((((Math.floor((P[o] - x0) / S) * 4096 + Math.floor((P[o + 2] - z0) / S)) * 512 + Math.floor((P[o + 1] + 2) / S)) * 32 + (La[i] & 31)) * 9) + (Math.round(N[o]) + 1) * 3 + Math.round(N[o + 2]) + 1; let r = rep.get(k); if (r === undefined) { r = nv + src.length; src.push(i); rep.set(k, r); } return r; };
  const out: { n: number; f: number; ix: number[] }[] = []; for (const t of tiles.values()) { const f: number[] = [], seen = new Set<number>(); for (let i = 0; i < t.length; i += 3) { if (!small(t[i], t[i + 1], t[i + 2])) { f.push(t[i], t[i + 1], t[i + 2]); continue; } const a = V(t[i]), b = V(t[i + 1]), c = V(t[i + 2]); if (a === b || b === c || a === c) continue; const s = [a - nv, b - nv, c - nv].sort((x, y) => x - y), k = (s[0] * 131071 + s[1]) * 131071 + s[2]; if (seen.has(k)) continue; seen.add(k); f.push(a, b, c); } out.push({ n: t.length, f: f.length, ix: t.concat(f) }); }
  let bi = 0, bd = 999; for (let i = 0; i < ao.length; i += 7) { const d = Math.abs(ao[i] - 214); if (d < bd) { bd = d; bi = i; } } const u = (bi % aw + .5) / aw, v = (Math.floor(bi / aw) + .5) / (ao.length / aw); // 合并后的顶点统一取一个中性遮蔽值
  const at: Record<string, THREE.BufferAttribute> = {}; for (const k in z.attributes) { const A = z.attributes[k] as THREE.BufferAttribute, n = A.itemSize, o = new Float32Array((nv + src.length) * n); o.set(A.array as Float32Array); src.forEach((s, j) => { for (let q = 0; q < n; q++) o[(nv + j) * n + q] = k === 'aUV2' ? (q ? v : u) : (A.array as Float32Array)[s * n + q]; }); at[k] = new THREE.BufferAttribute(o, n); }
  return out.map(o => { const g = new THREE.BufferGeometry(); for (const k in at) g.setAttribute(k, at[k]); g.setIndex(new THREE.BufferAttribute(new Uint32Array(o.ix), 1)); const b = new THREE.Box3(), p = new THREE.Vector3(); for (let i = 0; i < o.n; i++) b.expandByPoint(p.fromArray(P, o.ix[i] * 3)); g.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); g.boundingBox = b; g.setDrawRange(0, o.n); return { g, n: o.n, f: o.f }; });
}
