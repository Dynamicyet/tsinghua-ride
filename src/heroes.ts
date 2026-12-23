// 重点建筑：Blender 导出的 GLB + 烘焙 AO + 碰撞轮廓
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { uber } from './materials';
import { pixels } from './data';
import { Collider } from './rider';
const glb = import.meta.glob('../assets/hero/*.glb', { eager: true, query: '?url', import: 'default' }) as Record<string, string>, ao = import.meta.glob('../assets/hero/*.avif', { eager: true, query: '?url', import: 'default' }) as Record<string, string>, js = import.meta.glob('../assets/hero/*.json', { eager: true, import: 'default' }) as Record<string, { name: string; col: number[][][] }>;
export const HERO_NAMES: Record<string, string> = { auditorium: '大礼堂', xuetang: '清华学堂', science: '科学馆', tongfangbu: '同方部', gongzi: '工字厅', guyue: '古月堂', mainbuilding: '中央主楼', newhall: '新清华学堂', museum: '清华大学艺术博物馆', observatory: '清华天文台', gym: '综合体育馆' };
export const heroSet = () => new Set(Object.keys(glb).map(k => HERO_NAMES[k.split('/').pop()!.replace('.glb', '')]).filter(Boolean));
export async function heroes(grp: THREE.Object3D, col: Collider, prog: (f: number) => void) {
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const ks = Object.keys(glb); let n = 0;
  await Promise.all(ks.map(async k => {
    const a = k.replace('.glb', '.avif'), [im, buf] = await Promise.all([pixels(ao[a]), fetch(glb[k]).then(r => r.arrayBuffer())]), r = new Uint8Array(im.width * im.height); for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) r[(im.height - 1 - y) * im.width + x] = im.data[(y * im.width + x) * 4];
    const t = new THREE.DataTexture(r, im.width, im.height, THREE.RedFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; const g = await L.parseAsync(buf, '');
    g.scene.updateMatrixWorld(true); g.scene.traverse(o => { const m = o as THREE.Mesh; if (!m.isMesh) return; const q = m.geometry, A = q.attributes, z = new THREE.BufferGeometry(), F = (s: string, d: string, n: number, f = (v: number) => v) => { const c = A[s] as THREE.BufferAttribute, o = new Float32Array(c.count * n); for (let i = 0; i < c.count; i++) for (let j = 0; j < n; j++) o[i * n + j] = f(c.getComponent(i, j)); z.setAttribute(d, new THREE.BufferAttribute(o, n)); };
      F('position', 'position', 3); F('normal', 'normal', 3); F('uv', 'aUM', 2); F('uv1', 'aUV2', 2, v => v); { const u = z.attributes.aUV2.array as Float32Array, w = z.attributes.aUM.array as Float32Array; for (let i = 1; i < u.length; i += 2) { u[i] = 1 - u[i]; w[i] = 1 - w[i]; } } F('_l', 'aLay', 1); F('_t', 'aTint', 3); F('_f', 'aF', 4); F('_g', 'aG', 4); z.setAttribute('aAO', new THREE.BufferAttribute(new Float32Array(A.position.count).fill(1), 1)); z.setIndex(q.index); z.applyMatrix4(m.matrixWorld); z.computeBoundingSphere(); const mt = uber(false, { side: THREE.DoubleSide }, t); mt.shadowSide = THREE.DoubleSide; const e = new THREE.Mesh(z, mt); e.castShadow = e.receiveShadow = true; e.matrixAutoUpdate = false; e.name = k; grp.add(e); });
    for (const c of js[k.replace('.glb', '.json')].col) col.ring(c, 1); prog(++n / ks.length);
  }));
}
