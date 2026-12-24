import * as THREE from 'three';
import { pixels } from './data';
import presets from '../assets/presets.json';
import { U, loadGI, SEASON } from './materials';
import { Sun } from './shadow';
const urls = import.meta.glob('../assets/sky/*.avif', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;
export type PK = keyof typeof presets; export const PRE = presets as Record<PK, any>;
export const SKY = { tSky: { value: null as THREE.Texture | null }, uScale: { value: 1 }, uLo: { value: -8 }, uSD: { value: new THREE.Vector3() }, uSE: { value: new THREE.Vector3() }, tLow: { value: null as THREE.Texture | null } };
export const SKYFN = /* glsl */`uniform sampler2D tSky, tLow; uniform float uScale, uLo; uniform vec3 uSD, uSE;
vec2 skyUV( vec3 d ) { return vec2( fract( atan( d.x, - d.z ) / 6.2831853 ), ( degrees( asin( clamp( d.y, -1.0, 1.0 ) ) ) - uLo ) / ( 90.0 - uLo ) ); }
vec3 skyC( vec3 d ) { vec2 u = skyUV( d ); u.y = clamp( u.y, 0.002, 0.998 ); vec3 c = textureLod( tSky, u, 0.0 ).rgb; c = max( c + ( fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) - 0.5 ) / 255.0, 0.0 ); return c * c * c * uScale; }
vec3 skyL( vec3 d ) { vec2 u = skyUV( d ); u.y = clamp( u.y, 0.05, 0.98 ); vec3 c = textureLod( tLow, u, 0.0 ).rgb; return c; }`;
export class Sky {
  mesh: THREE.Mesh; sun = new Sun(); pm: THREE.PMREMGenerator; cur: PK = 'dusk'; env?: THREE.WebGLRenderTarget;
  constructor(public scene: THREE.Scene, r: THREE.WebGLRenderer) {
    this.pm = new THREE.PMREMGenerator(r); this.mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), new THREE.ShaderMaterial({ uniforms: SKY, side: THREE.BackSide, depthWrite: false, vertexShader: 'varying vec3 d; void main() { d = position; vec4 p = projectionMatrix * mat4( mat3( viewMatrix ) ) * vec4( position * 100.0, 1.0 ); gl_Position = p.xyww; }', fragmentShader: `varying vec3 d; ${SKYFN}\nvoid main() { vec3 v = normalize( d ); vec3 c = skyC( v ); float a = acos( clamp( dot( v, uSD ), -1.0, 1.0 ) ); c += uSE * ( 40.0 * ( 1.0 - smoothstep( 0.0085, 0.0105, a ) ) + 0.55 * exp( - a * 22.0 ) + 0.085 * exp( - a * 5.0 ) ) * smoothstep( 0.0, 0.05, v.y ); gl_FragColor = vec4( c, 1.0 ); }` })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 5; scene.add(this.mesh); scene.add(this.sun as any);
  }
  async set(k: PK) {
    this.cur = k; const p = PRE[k], im = await pixels(urls[`../assets/sky/${k}.avif`]), W = im.width, H = im.height; const fl = new Uint8Array(im.data.length); for (let y = 0; y < H; y++) fl.set(im.data.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4);
    const t = new THREE.DataTexture(fl, W, H); t.wrapS = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; SKY.tSky.value?.dispose(); SKY.tSky.value = t; SKY.uScale.value = p.scale; SKY.uLo.value = p.lo; const s = p.sunDir; SKY.uSD.value.set(s[0], s[2], -s[1]); SKY.uSE.value.set(p.sunE[0], p.sunE[1], p.sunE[2]);
    // 低分辨率天空：雾色与环境光；上半球=天空，下半球=黑（地面反弹由探针给）
    const lw = 128, lh = 64, low = new Float32Array(lw * lh * 4), sx = W / lw, dec = new Float32Array(256).map((_, i) => (i / 255) ** 3 * p.scale); for (let y = 0; y < lh; y++) for (let x = 0; x < lw; x++) { let a = 0, b = 0, c = 0, n = 0; const y0 = y * H / lh | 0, y1 = Math.max(y0 + 1, (y + 1) * H / lh | 0); for (let j = y0; j < y1; j += 4) for (let i = x * sx | 0; i < (x + 1) * sx; i += 4) { const o = (j * W + i) * 4; a += dec[fl[o]]; b += dec[fl[o + 1]]; c += dec[fl[o + 2]]; n++; } low.set([a / n, b / n, c / n, 1], (y * lw + x) * 4); }
    const lt = new THREE.DataTexture(low, lw, lh, THREE.RGBAFormat, THREE.FloatType); lt.wrapS = THREE.RepeatWrapping; lt.minFilter = lt.magFilter = THREE.LinearFilter; lt.needsUpdate = true; SKY.tLow.value?.dispose(); SKY.tLow.value = lt;
    const ew = 256, eh = 128, e = new Uint16Array(ew * eh * 4), h = THREE.DataUtils.toHalfFloat; for (let y = 0; y < eh; y++) { const el = ((y + .5) / eh - .5) * 180; for (let x = 0; x < ew; x++) { const az = Math.atan2(Math.cos((x + .5) / ew * 6.2832 - Math.PI), -Math.sin((x + .5) / ew * 6.2832 - Math.PI)); const u = ((az / 6.2832) % 1 + 1) % 1 * lw | 0, v = (el - p.lo) / (90 - p.lo) * lh; const o = (y * ew + x) * 4, f = THREE.MathUtils.clamp((el + 3) / 4, 0, 1); const q = (Math.max(0, Math.min(lh - 1, v | 0)) * lw + u) * 4; for (let c = 0; c < 3; c++) e[o + c] = h(low[q + c] * f); e[o + 3] = h(1); } }
    const et = new THREE.DataTexture(e as any, ew, eh, THREE.RGBAFormat, THREE.HalfFloatType); et.mapping = THREE.EquirectangularReflectionMapping; et.minFilter = et.magFilter = THREE.LinearFilter; et.needsUpdate = true; const rt = this.pm.fromEquirectangular(et); this.env?.dispose(); this.env = rt; this.scene.environment = rt.texture; et.dispose();
    this.sun.position.copy(SKY.uSD.value).multiplyScalar(100); const E = p.sunE, m = Math.max(...E, 1e-3); this.sun.color.setRGB(E[0] / m, E[1] / m, E[2] / m); this.sun.intensity = m; const sh = (this.sun as any).shadow; this.sun.visible = m > .1; this.sun.castShadow = m > .1; sh.radius = k === 'dusk' ? 1.15 : .8; sh.bias = -.0002;
    U.uSunDir.value.copy(SKY.uSD.value); U.uSnow.value = p.season === 'snow' ? 1 : 0; U.uSeason.value = SEASON[p.season]; U.uLit.value = { dusk: .32, morning: .04, snow: .2 }[k]; U.uWind.value = { dusk: .55, morning: .7, snow: .2 }[k]; const g = { autumn: [.86, .84, .60], green: [.80, .78, .56], snow: [.9, .85, .7] }[p.season as 'autumn']; U.uGrassTint.value.set(g[0], g[1], g[2]); await loadGI(k);
  }
}
