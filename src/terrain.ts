// 地形：12 m 网格高程面。CPU 与着色器用同一种三角形插值，地面、草、车、相机才能严丝合缝
import * as THREE from 'three';
import { arr, world } from './data';
let g: Float32Array, x0 = 0, y0 = 0, s = 12, nx = 2, ny = 2;
export const uH = { value: null as THREE.DataTexture | null }, uHB = { value: new THREE.Vector3() };
export const ROAD = .10; // 路面比两侧低这么多
export function loadTerrain() { const c = arr('hg'); [x0, y0, s, nx, ny] = (world as any).terrain; g = c.map(v => v / 100) as Float32Array; const t = new THREE.DataTexture(g as any, nx, ny, THREE.RedFormat, THREE.FloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; uH.value = t; uHB.value.set(x0, y0, s); }
export function H(x: number, y: number) { const a = Math.min(nx - 1.0001, Math.max(0, (x - x0) / s)), b = Math.min(ny - 1.0001, Math.max(0, (y - y0) / s)), i = a | 0, j = b | 0, u = a - i, v = b - j, k = j * nx + i, p = g[k], q = g[k + 1], r = g[k + nx], w = g[k + nx + 1]; return u > v ? p + (q - p) * u + (w - q) * v : p + (w - r) * u + (r - p) * v; }
export function grad(x: number, y: number) { const e = 7; return [(H(x + e, y) - H(x - e, y)) / (2 * e), (H(x, y + e) - H(x, y - e)) / (2 * e)]; }
/** 一圈轮廓的落脚高度：取偏高的一侧，低的一侧露出更多勒脚 */
export function base(o: number[][]) { const v: number[] = []; for (let i = 0; i < o.length; i++) { const a = o[i], b = o[(i + 1) % o.length], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 6)); for (let k = 0; k < n; k++) v.push(H(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)); } v.sort((a, b) => a - b); return v[Math.min(v.length - 1, v.length * .8 | 0)]; }
/** terr(世界 xz) → 地面高 */
export const TERR = /* glsl */`uniform highp sampler2D uH; uniform vec3 uHB;
float terr( vec2 w ) { ivec2 z = textureSize( uH, 0 ); vec2 a = clamp( ( vec2( w.x, - w.y ) - uHB.xy ) / uHB.z, vec2( 0.0 ), vec2( z ) - 1.0001 ); ivec2 i = ivec2( a ); vec2 f = a - vec2( i ); float p = texelFetch( uH, i, 0 ).r, q = texelFetch( uH, i + ivec2( 1, 0 ), 0 ).r, r = texelFetch( uH, i + ivec2( 0, 1 ), 0 ).r, o = texelFetch( uH, i + 1, 0 ).r; return f.x > f.y ? p + ( q - p ) * f.x + ( o - q ) * f.y : p + ( o - r ) * f.x + ( r - p ) * f.y; }
`;
