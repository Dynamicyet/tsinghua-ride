import worldUrl from '../assets/world.bin?url';
export interface Bld { id: string; n: string; s: number; h: number; fl: number; fh: number; o: number[][]; i: number[][][]; seed: number; roof?: { a: number; r: number[][] }; custom?: number; cn?: number }
export interface World {
  arrays: Record<string, [string, number, number]>; tiles: number[][]; buildings: Bld[]; roadnames: { n: string; p: number[][] }[];
  landmarks: { name: string; x: number; y: number; building: string }[]; gates: { name: string; x: number; y: number }[]; mask: number[];
  map: { roads: [number, number[][]][]; water: any[]; wl: number[][][]; green: any[]; sport: any[]; boundary: number[][] };
}
const T: Record<string, any> = { float32: Float32Array, uint32: Uint32Array, uint8: Uint8Array };
export let world: World; let buf: ArrayBuffer, base = 0;
export async function inflate(url: string) {
  const r = await fetch(url); return new Response(r.body!.pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer();
}
export async function loadWorld() {
  buf = await inflate(worldUrl); const n = new Uint32Array(buf, 0, 1)[0];
  world = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))); base = 4 + n + ((4 - (n % 4)) % 4);
}
export function arr<A = Float32Array>(k: string): A { const [t, o, n] = world.arrays[k]; const C = T[t]; return new C(buf.slice(base + o, base + o + n * C.BYTES_PER_ELEMENT)); }
/** 折线组：kc=每条点数，k=坐标 */
export function lines(k: string): number[][][] {
  const c = arr<Uint32Array>(k + 'c'), p = arr(k), o: number[][][] = []; let i = 0;
  for (const n of c) { const l: number[][] = []; for (let j = 0; j < n; j++, i++) l.push([p[i * 2], p[i * 2 + 1]]); o.push(l); } return o;
}
export async function pixels(url: string, w = 0, h = 0) {
  const im = new Image(); im.src = url; await im.decode(); w ||= im.width; h ||= im.height;
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true })!;
  x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, w, h); return x.getImageData(0, 0, w, h);
}
export function rng(s: number) { return () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
