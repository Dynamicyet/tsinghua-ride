// 全部受光材质共用的着色器补丁：光照探针(GI)、季节/积雪、风、叶片透光；以及纹理数组"通用材质"和参数化立面
import * as THREE from 'three';
import { pixels, world } from './data';
import { FR, SOFT } from './shadow';
import { uH, uHB, TERR } from './terrain';
import mask2Url from '../assets/mask2.avif?url';
import presets from '../assets/presets.json';
const texUrls = import.meta.glob('../assets/tex/*.avif', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;
const giUrls = import.meta.glob('../assets/gi/*.avif', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;
import maskUrl from '../assets/mask.avif?url';
import wearUrl from '../assets/tex/wear.avif?url';
export const LAY = ['brick_red', 'brick_grey', 'brick_modern', 'stone', 'plaster', 'concrete', 'roof_grey', 'roof_red', 'roof_tube', 'asphalt', 'paver', 'granite', 'paver_red', 'grass', 'leaves_gold', 'leaves_mix', 'bark', 'snow', 'rubber', 'slab', 'soil', 'blank'];
export const L = Object.fromEntries(LAY.map((n, i) => [n, i])) as Record<string, number>;
// 每层贴图覆盖的真实米数（砖：一皮约 6.5 cm）
const SIZE = [1.4, 1.4, 2.0, 2.4, 2.2, 2.7, 3.2, 2.0, 2.6, 4.0, 1.7, 1.8, 1.6, 2.2, 1.5, 1.25, 1.1, 2.4, 2.1, 2.6, 2.0, 2.1];
export const SEASON = { autumn: 0, green: 1, snow: 2 } as Record<string, number>;
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const U = {
  giA: { value: null as any }, giL: { value: null as any }, giD: { value: null as any }, giScale: { value: 1 }, giBox: { value: new THREE.Vector4() }, giGain: { value: 1 },
  uTime: { value: 0 }, uWind: { value: 0.5 }, uSnow: { value: 0 }, uLit: { value: 0.2 }, uSunDir: { value: v3(0, 1, 0) }, uNoise: { value: null as any }, uFade: { value: 1 }, uFr: FR, uSoft: SOFT, uH, uHB, uMask2: { value: null as any },
  uWear: { value: null as any }, uWk: { value: 1 }, tC: { value: null as any }, tN: { value: null as any }, uLS: { value: SIZE }, uMask: { value: null as any }, uSeason: { value: 0 },
  uLeafTint: { value: Array.from({ length: 8 }, () => v3(1, 1, 1)) }, uGrassTint: { value: v3(1, 1, 1) },
};
export const PARS = /* glsl */`
uniform highp sampler3D giA, giL, giD; uniform float giScale, giGain, uTime, uWind, uSnow, uLit, uSeason; uniform vec4 giBox; uniform vec3 uSunDir; uniform sampler2D uNoise;
${TERR}vec3 giUV( vec3 p ) { return vec3( ( p.x - giBox.x ) / giBox.z, ( - p.z - giBox.y ) / giBox.w, ( ( log2( 1.0 + max( p.y, 0.0 ) / 1.5 ) - 0.5 ) / 0.9 + 0.5 ) / 6.0 ); }
struct GI { vec4 a; vec3 l; vec3 d; };
GI sampleGI( vec3 p ) { p.y -= terr( p.xz ); vec3 u = giUV( p ); GI g; vec4 a = texture( giA, u ); g.a = vec4( ( a.xyz - 0.5 ) * 3.0, a.w * 0.5 ); vec3 l = texture( giL, u ).rgb; g.l = l * l * giScale; g.d = ( texture( giD, u ).rgb - 0.5 ) * 4.0; g.a.xyz = vec3( g.a.x, g.a.z, - g.a.y ); g.d = vec3( g.d.x, g.d.z, - g.d.y ); return g; }
float giOcc( GI g, vec3 n ) { return clamp( ( g.a.w + 0.6667 * dot( g.a.xyz, n ) ) / ( 0.52 + 0.5 * n.y ), 0.0, 1.0 ); }
float giSpec( GI g, vec3 r ) { return smoothstep( 0.12, 0.8, g.a.w + dot( g.a.xyz, r ) * 0.9 ); }
vec3 giBounce( GI g, vec3 n ) { return g.l * max( 0.12, 1.0 + 0.6667 * dot( g.d, n ) ) * giGain; }
`;
const VPARS = 'varying vec3 vWP; varying vec3 vIO;\nuniform float uTime, uWind, uSnow, uSeason;\n' + TERR;
export interface PatchOpts { key: string; vpars?: string; vbegin?: string; vnormal?: string; fpars?: string; fcolor?: string; frough?: string; fnormal?: string; fphys?: string; femis?: string; flight?: string; trans?: string; giOff?: string; fspec?: string; fao?: string; uniforms?: Record<string, any> }
/** 给 MeshStandardMaterial 打补丁 */
export function patch<T extends THREE.Material>(m: T, o: PatchOpts): T {
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U, o.uniforms ?? {}); const depth = !s.fragmentShader.includes('#include <lights_physical_fragment>');
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VPARS + (o.vpars ?? ''))
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n#ifdef USE_INSTANCING\nvIO = vec3(instanceMatrix[3].xyz);\n#else\nvIO = vec3(0.);\n#endif\n${o.vbegin ?? ''}`)
      .replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 w4 = vec4( transformed, 1.0 );\n#ifdef USE_INSTANCING\nw4 = instanceMatrix * w4;\n#endif\nvWP = ( modelMatrix * w4 ).xyz; }');
    if (o.vnormal) s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n' + o.vnormal);
    let f = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec3 vIO;\n' + PARS + (o.fpars ?? ''));
    if (o.fcolor) f = f.replace('#include <map_fragment>', o.fcolor);
    if (!depth) {
      if (o.frough) f = f.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + o.frough);
      if (o.fnormal) f = f.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + o.fnormal);
      if (o.fphys) f = f.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n' + o.fphys);
      if (o.femis) f = f.replace('#include <emissivemap_fragment>', o.femis);
      f = f.replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace(/(RE_Direct\( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight \);\s*\}\s*#pragma unroll_loop_end\s*#endif\s*#if \( NUM_DIR_LIGHTS)/, (o.flight ?? '') + '\n$1') + (o.trans ?? ''))
        .replace('#include <aomap_fragment>', o.fao ?? '')
        .replace('#include <lights_fragment_maps>', /* glsl */`
        vec3 gwN = inverseTransformDirection( geometryNormal, viewMatrix ), gwR = inverseTransformDirection( reflect( - geometryViewDir, geometryNormal ), viewMatrix );
        GI gi = sampleGI( ${o.giOff ?? 'vWP + gwN * 1.3'} );
        irradiance += getIBLIrradiance( geometryNormal ) * giOcc( gi, gwN ) + PI * giBounce( gi, gwN );
        float gso = giSpec( gi, gwR ); ${o.fspec ?? ''} radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness ) * gso + giBounce( gi, gwR ) * ( 1.0 - gso * 0.7 );`);
      f = f.replace('#include <opaque_fragment>', 'if ( ! ( dot( outgoingLight, vec3( 1.0 ) ) < 1e4 ) ) outgoingLight = vec3( 0.02 ); outgoingLight = clamp( outgoingLight, vec3( 0.0 ), vec3( 80.0 ) );\n#include <opaque_fragment>');
    }
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => o.key + ((m as any).isMeshDepthMaterial ? 'D' : ''); return m;
}
// ---------------- 通用材质 ----------------
const UBER_F = /* glsl */`
precision highp sampler2DArray;
uniform sampler2DArray tC, tN; uniform float uLS[22]; uniform sampler2D uMask, uMask2, uWear; uniform float uWk; uniform vec3 uGrassTint;
varying vec2 vUM; varying vec3 vTint; flat varying vec4 vF, vG; flat varying float vLay; varying float vAO; flat varying float vGround;
float h11( float n ) { return fract( sin( n * 12.9898 ) * 43758.5453 ); }
float h21( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
float ns( vec2 p ) { return texture( uNoise, p ).r; }
bool organic( float l ) { return l > 12.5 && l < 15.5 || l > 16.5 && l < 17.5 || l > 19.5 && l < 20.5 || l > 8.5 && l < 9.5; }
void lay( float l, vec2 uv, out vec3 c, out vec3 n ) {
  uv /= uLS[ int( l + 0.5 ) ]; vec2 dx = dFdx( uv ), dy = dFdy( uv );
  if ( organic( l ) ) { // 去重复：按低频噪声在两个随机偏移之间混合
    float k = ns( uv * 0.043 ) * 8.0, i = floor( k ), f = k - i; vec2 a = sin( vec2( 3.0, 7.0 ) * i ), b = sin( vec2( 3.0, 7.0 ) * ( i + 1.0 ) );
    vec3 ca = textureGrad( tC, vec3( uv + a, l ), dx, dy ).rgb, cb = textureGrad( tC, vec3( uv + b, l ), dx, dy ).rgb; f = smoothstep( 0.2, 0.8, f - 0.1 * dot( ca - cb, vec3( 1.0 ) ) );
    c = mix( ca, cb, f ); n = mix( textureGrad( tN, vec3( uv + a, l ), dx, dy ).rgb, textureGrad( tN, vec3( uv + b, l ), dx, dy ).rgb, f );
  } else { c = textureGrad( tC, vec3( uv, l ), dx, dy ).rgb; n = textureGrad( tN, vec3( uv, l ), dx, dy ).rgb; }
}
float gGlass = 0.0, gWet = 0.0, gSun = 1.0; vec3 gEm = vec3( 0.0 ); vec3 gN = vec3( 0.0, 0.0, 1.0 ); vec3 gT, gB, gNw; float gRough = 0.8, gA = 1.0, gSnowK = 1.0;
// 窗：宽 高 窗台高 洞深 | 竖分格 横分格 窗框灰度 窗台突出
const vec4 WA[13] = vec4[13]( vec4( 1.45, 2.15, 0.95, 0.22 ), vec4( 1.25, 1.5, 0.95, 0.16 ), vec4( 2.5, 1.95, 0.95, 0.2 ), vec4( 1.5, 2.5, 0.75, 0.3 ), vec4( 9.0, 9.0, 0.0, 0.05 ), vec4( 1.7, 1.75, 0.9, 0.14 ), vec4( 1.65, 1.5, 0.95, 0.12 ), vec4( 9.0, 9.0, 0.0, 0.04 ), vec4( 9.0, 9.0, 0.0, 0.04 ), vec4( 1.35, 2.6, 0.8, 0.26 ), vec4( 2.3, 2.1, 1.0, 0.22 ), vec4( 9.0, 9.0, 0.0, 0.04 ), vec4( 9.0, 9.0, 0.0, 0.03 ) );
const vec4 WB[13] = vec4[13]( vec4( 3.0, 4.0, 0.12, 1.0 ), vec4( 2.0, 2.0, 0.3, 1.0 ), vec4( 3.0, 2.0, 0.16, 0.6 ), vec4( 2.0, 3.0, 0.12, 0.0 ), vec4( 2.0, 2.0, 0.3, 0.0 ), vec4( 2.0, 1.0, 0.75, 0.5 ), vec4( 2.0, 1.0, 0.7, 0.4 ), vec4( 2.0, 2.0, 0.07, 0.0 ), vec4( 2.0, 2.0, 0.6, 0.0 ), vec4( 2.0, 4.0, 0.08, 0.0 ), vec4( 4.0, 3.0, 0.1, 1.0 ), vec4( 2.0, 2.0, 0.22, 0.0 ), vec4( 2.0, 2.0, 0.1, 0.0 ) );
// 流痕：h=离上沿(墙根返潮则为离地)的米数，len=最长米数，k=0 檐下 1 窗台下 2 墙根
float leak( float x, float h, float len, int k ) { float v = clamp( h / len, 0.0, 1.0 ); if ( h < 0.0 || v >= 1.0 ) return 0.0; vec2 u = k == 2 ? vec2( x / ( len * 4.0 ), mix( 0.998, 0.755, v ) ) : vec2( x / ( len * 2.0 ), ( float( k ) + mix( 0.01, 0.99, v ) ) * 0.375 ); float dx = fwidth( x ); return textureGrad( uWear, u, vec2( dx / ( len * 2.0 ), 0.0 ), vec2( 0.0, dx / ( len * 2.6 ) ) ).r; }
void facade( inout vec3 alb ) {
  if ( vF.z < 0.5 ) return; vec2 p = vUM; float bx = ( p.x - vF.x ) / vF.y, fy = ( p.y - vF.w ) / vG.y; if ( bx < 0.0 || bx >= vF.z || fy < 0.0 || fy >= vG.x ) return;
  int s = int( vG.z + 0.5 ); vec2 cell = floor( vec2( bx, fy ) ), q = fract( vec2( bx, fy ) ) * vec2( vF.y, vG.y ); vec4 A = WA[ s ], B = WB[ s ];
  if ( s == 4 ) { A.x = vF.y - 0.001; A.y = vG.y - 0.95; A.z = 0.0; }
  bool pn = s == 7 || s == 8 || s >= 11; A.x = min( A.x, vF.y - 0.5 * step( float( s ), 3.5 ) ); A.y = min( A.y, vG.y - A.z - ( pn ? 0.0 : 0.35 ) ); vec2 hf = A.xy * 0.5, d = q - vec2( vF.y * 0.5, A.z + hf.y ); float seed = h21( cell * vec2( 1.7, 3.1 ) + vG.w * 7.13 ), px = fwidth( p.x ) + fwidth( p.y );
  vec3 V = normalize( cameraPosition - vWP ), v = vec3( dot( V, gT ), V.y, max( dot( V, gNw ), 0.03 ) ), l = vec3( dot( uSunDir, gT ), uSunDir.y, dot( uSunDir, gNw ) );
  if ( s == 0 && abs( d.x ) < hf.x + 0.12 && d.y > hf.y && d.y < hf.y + 0.24 ) { alb *= 0.78 + 0.2 * step( 0.5, fract( p.x * 7.7 ) ); } // 砖过梁
  if ( B.w > 0.0 && abs( d.x ) < hf.x + 0.1 && d.y < - hf.y && d.y > - hf.y - 0.11 ) { alb = vec3( 0.52, 0.5, 0.47 ) * ( 0.9 + 0.2 * seed ); gN = normalize( vec3( 0.0, smoothstep( -0.09, 0.0, d.y + hf.y ) * 1.2, 1.0 ) ); gRough = 0.8; return; } // 窗台
  { float h = - hf.y - 0.10 - d.y, ex = smoothstep( hf.x + 0.30, hf.x + 0.02, abs( d.x ) ), on = smoothstep( 0.25, 0.8, seed ); if ( h > 0.0 && ex > 0.0 ) { alb *= mix( 0.66, 1.0, max( smoothstep( 0.0, 0.14, h ), 1.0 - ex ) ); alb = mix( alb, alb * vec3( 0.50, 0.475, 0.43 ), leak( p.x + seed * 9.0, h, 0.9 + 0.7 * seed, 1 ) * ex * ( 0.25 + 0.65 * on ) ); } } // 窗台下的影与水痕
  if ( abs( d.x ) > hf.x || abs( d.y ) > hf.y ) return;
  float D = A.w; vec2 k = - v.xy / v.z * D, g = d + k; float z = D;
  bvec2 o = greaterThan( abs( g ), hf );
  if ( any( o ) ) { vec2 t = ( sign( k ) * hf - d ) / ( k + 1e-5 * sign( k ) ); float m = min( o.x ? t.x : 9.0, o.y ? t.y : 9.0 ); g = d + k * m; z = D * m; bool sd = ( o.x ? t.x : 9.0 ) < ( o.y ? t.y : 9.0 );
    gN = sd ? vec3( - sign( k.x ), 0.0, 0.05 ) : vec3( 0.0, - sign( k.y ), 0.05 ); if ( s == 3 || s == 5 || s == 6 ) alb = vec3( 0.55, 0.53, 0.5 ); alb *= mix( 0.95, 0.5, z / D ); gA = mix( 1.0, 0.55, z / D ); gRough = 0.85; }
  else {
    vec2 mc = B.xy; if ( s == 4 ) mc = vec2( max( 1.0, floor( vF.y / 1.5 ) ), 2.0 ); if ( pn ) mc = max( vec2( 1.0 ), floor( 2.0 * hf / ( s == 12 ? vec2( 0.17, 0.27 ) : vec2( 0.55, 0.62 ) ) + 0.5 ) ); vec2 u = ( g + hf ) / ( 2.0 * hf ) * mc, fu = abs( fract( u - 0.5 ) - 0.5 ) / mc * 2.0 * hf; vec2 ed = hf - abs( g ); float fr = min( min( fu.x, fu.y ) - ( s == 12 ? 0.011 : 0.022 ), min( ed.x, ed.y ) - 0.055 );
    float w = 1.0 - smoothstep( - px * 0.6, px * 0.6 + 0.002, fr ); w = mix( w, 0.3, smoothstep( 0.05, 0.25, px ) );
    // 室内：带进深的假房间、窗帘、少量亮灯
    float lit = step( 1.0 - uLit, h11( seed * 91.7 + vG.w ) ), cur = h11( seed * 37.1 ); vec2 rm = g + ( - v.xy / v.z ) * 3.0; float ceil_ = smoothstep( 0.2, 1.6, rm.y ), dp = exp( - length( max( abs( rm ) - hf * 1.6, 0.0 ) ) * 0.5 );
    vec3 inn = vec3( 0.022, 0.024, 0.026 ) * ( 0.5 + dp ); float cw = cur < 0.45 ? 0.0 : ( cur - 0.4 ) * 1.35; float cu = smoothstep( 0.0, 0.03, cw - ( 1.0 - abs( g.x ) / hf.x ) );
    vec3 cc = mix( vec3( 0.42, 0.4, 0.36 ), vec3( 0.3, 0.34, 0.36 ), h11( seed * 7.7 ) ) * ( 0.75 + 0.25 * sin( g.x * 70.0 ) ) * 0.5; inn = mix( inn, cc, cu );
    vec3 warm = mix( vec3( 1.0, 0.60, 0.27 ), vec3( 1.0, 0.80, 0.55 ), step( 0.7, h11( seed * 17.3 ) ) );
    alb = mix( inn, s == 11 ? vec3( 0.13, 0.2, 0.25 ) : s == 12 ? vec3( 0.24, 0.035, 0.022 ) : vec3( B.z ), w ); gGlass = 1.0 - w; gRough = mix( 0.05, 0.5, w ); gN = normalize( vec3( ( h21( cell + floor( u ) * 3.7 + 0.5 ) - 0.5 ) * 0.035, ( h21( cell + floor( u ) * 5.1 + 9.0 ) - 0.5 ) * 0.03, 1.0 ) );
    gEm = warm * lit * ( 1.0 - w ) * ( 0.22 + 0.5 * dp + 0.8 * ceil_ * dp ) * ( cu > 0.5 ? 0.55 : 1.0 ) * 0.9 * ( 1.0 - 0.9 * smoothstep( 0.02, 0.3, l.z ) ); gA = 0.8;
  }
  vec2 e = g + l.xy / max( l.z, 0.02 ) * z, sf = hf - abs( e ); gSun = smoothstep( -0.015, 0.015, min( sf.x, sf.y ) ); gSnowK = 0.0;
}
void surface( inout vec4 dc ) {
  float hY = vWP.y - terr( vWP.xz );
  vec3 c, n; float l = vLay; vec2 um = vUM; vec3 mq = vec3( 0.0, 1.0, 0.5 ); float pomS = 0.0;
  if ( vGround > 0.5 ) { mq = texture( uMask2, ( vec2( vWP.x, - vWP.z ) - giBox.xy ) / giBox.zw ).rgb;
    if ( l > 9.5 && l < 12.5 || l > 18.5 && l < 19.5 ) { // 铺装：砖缝视差（近处）
      vec3 Vv = cameraPosition - vWP; float dd = length( Vv ), kf = 1.0 - smoothstep( 9.0, 16.0, dd ); if ( kf > 0.0 ) { vec2 vd = vec2( Vv.x, - Vv.z ) / max( Vv.y, 0.25 * dd ), st = - vd * 0.016 * kf / 7.0 / uLS[ int( l + 0.5 ) ], u = um / uLS[ int( l + 0.5 ) ], dx = dFdx( u ), dy = dFdy( u ); float t0 = l < 10.5 ? 0.16 : l < 11.5 ? 0.12 : l < 12.5 ? 0.10 : 0.10, z = 0.0, hh = 0.0; for ( int i = 0; i < 7; i ++ ) { hh = 1.0 - smoothstep( t0 * 0.5, t0 * 1.5, dot( textureGrad( tC, vec3( u, l ), dx, dy ).rgb, vec3( 0.3, 0.59, 0.11 ) ) ); if ( hh <= z ) break; z += 1.0 / 7.0; u += st; } um = u * uLS[ int( l + 0.5 ) ]; pomS = hh * kf; } } }
  lay( l, um, c, n ); gNw = normalize( vGround > 0.5 ? vec3( 0.0, 1.0, 0.0 ) : cross( dFdx( vWP ), dFdy( vWP ) ) );
  gN = vec3( ( n.xy * 2.0 - 1.0 ), 0.0 ); gN.z = sqrt( max( 0.05, 1.0 - dot( gN.xy, gN.xy ) ) ); gRough = n.z; if ( l > 10.5 && l < 11.5 ) c = mix( vec3( 0.315, 0.29, 0.265 ), c, 0.45 ); if ( l > 17.5 && l < 18.5 && vTint.b > 1.2 ) c = vec3( dot( c, vec3( 0.4 ) ) ); c *= vTint; { float mx_ = max( c.r, max( c.g, c.b ) ); c *= mx_ > 0.40 ? ( 0.40 + 0.22 * ( 1.0 - exp( - ( mx_ - 0.40 ) / 0.26 ) ) ) / mx_ : 1.0; if ( l > 2.5 && l < 5.5 ) c *= vec3( 1.0, 0.975, 0.92 ); } // 白石白墙反照率不超过真实范围，避免过曝成一片
  float m1 = ns( ( vWP.xz + vWP.y * vec2( 0.6, 0.9 ) ) * 0.021 ), m2 = ns( ( vWP.xz - vWP.y * 0.8 ) * 0.0047 + 0.3 ); c *= 0.8 + 0.28 * m1 + 0.16 * m2;
  if ( vGround > 0.5 ) {
    vec2 wp = vec2( vWP.x, - vWP.z ); vec3 mk = texture( uMask, ( wp - giBox.xy ) / giBox.zw ).rgb;
    if ( l > 12.5 && l < 13.5 ) { // 草：斑驳的枯黄与修剪条纹
      float br = ns( vWP.xz * 0.012 + 0.7 ), b2 = ns( vWP.xz * 0.083 ); vec3 dry = vec3( 1.32, 1.05, 0.62 ); c *= uGrassTint * mix( vec3( 1.0 ), dry, smoothstep( 0.42, 0.85, br * 0.65 + b2 * 0.4 ) * ( uSeason < 0.5 ? 0.85 : 0.2 ) );
      if ( vTint.g > 1.01 ) { float st = smoothstep( -0.15, 0.15, sin( ( vWP.x * 0.9976 + vWP.z * 0.0698 ) * 2.1 ) ); c *= 0.93 + 0.13 * st; } // 大草坪
      float g1 = ns( vWP.xz * 0.31 ), g2 = ns( vWP.xz * 1.7 + 0.2 ), g3 = ns( vWP.xz * 0.027 + 0.4 ); c *= 0.62 + 0.42 * g1 + 0.34 * g2; c = mix( c, c * vec3( 1.22, 1.06, 0.60 ), smoothstep( 0.45, 0.8, g3 * 0.7 + g1 * 0.35 ) * ( uSeason < 0.5 ? 0.8 : 0.3 ) ); gN.xy = gN.xy * 0.9 + ( vec2( ns( mat2( 0.8, 0.6, -0.6, 0.8 ) * vWP.xz * 0.37 + 0.1 ), ns( mat2( 0.6, -0.8, 0.8, 0.6 ) * vWP.xz * 0.29 + 0.6 ) ) - 0.5 ) * 0.45; if ( vTint.r < 0.8 && vTint.g < 0.99 ) { float s_ = smoothstep( -0.04, 0.04, sin( ( vWP.z * 0.997 + vWP.x * 0.07 ) * 0.571 ) ); c *= mix( 0.80, 1.22, s_ ); }  }
    else { float stn = ns( vWP.xz * 0.11 + 0.2 ); c *= 0.86 + 0.24 * stn; if ( l < 9.5 && l > 8.5 ) { gRough = mix( gRough, 0.62, 0.4 * smoothstep( 0.4, 0.7, m1 ) ); float cr = abs( ns( vWP.xz * 0.035 ) - 0.5 ); c *= 1.0 - 0.14 * ( 1.0 - smoothstep( 0.0, 0.004 + fwidth( cr ), cr ) ) * smoothstep( 0.45, 0.6, m2 ); } }
    float de = ( mq.r - 0.5 ) * 8.0, dg = ( mq.b - 0.5 ) * 6.0, dw = mq.g * 6.0, w1 = ns( vWP.xz * 0.43 + 0.1 ), w3 = texture( uWear, vWP.xz * 0.13 ).g, px2 = fwidth( vWP.x ) + fwidth( vWP.z ); vec2 wq2 = vec2( vWP.x, - vWP.z );
    if ( l > 8.5 && l < 9.5 ) { // 沥青：骨料、轮迹、修补块、裂缝、排水沟边的灰泥、未干的湿痕
      gN.xy *= 1.7; float gut = 1.0 - smoothstep( 0.05, 0.75 + 0.5 * w1, de ), whl = smoothstep( 0.8, 1.5, de ) * ( 1.0 - smoothstep( 2.0, 2.8, de ) ); c *= 0.86 + 0.30 * w3; c *= 1.0 + 0.10 * whl; c = mix( c, c * vec3( 0.66, 0.60, 0.50 ) + vec3( 0.012, 0.010, 0.006 ), gut * ( 0.45 + 0.4 * w1 ) );
      vec2 pc = wq2 / vec2( 4.3, 3.1 ), pi_ = floor( pc ), pf = fract( pc ); float ph = h21( pi_ + 5.1 ); if ( ph > 0.86 && de > 0.35 ) { vec2 hs = vec2( 0.20, 0.17 ) + 0.18 * vec2( h21( pi_ + 1.7 ), h21( pi_ + 8.3 ) ), dq = ( abs( pf - 0.5 ) - hs ) * vec2( 4.3, 3.1 ); float in_ = max( dq.x, dq.y ); c *= mix( 1.0, ph > 0.94 ? 0.70 : 0.82, 1.0 - smoothstep( -0.02, 0.01, in_ ) ); c *= 1.0 - 0.45 * ( 1.0 - smoothstep( 0.0, 0.035 + px2, abs( in_ ) ) ); }
      float ck = texture( uWear, wq2 * 0.105 ).b * smoothstep( 0.10, 0.02, px2 ); c *= 1.0 - 0.55 * ck; gN.xy += ck * 0.3;
      float wet = smoothstep( 0.60, 0.74, ns( vWP.xz * 0.043 + 0.31 ) * 0.75 + w1 * 0.25 + 0.20 * gut ) * ( uSeason < 0.5 ? 1.0 : 0.0 ); c *= mix( 1.0, 0.55, wet ); gRough = mix( gRough, 0.16 + 0.25 * w3, wet * 0.85 ); gN.xy *= 1.0 - 0.75 * wet; gSnowK = 1.0; gWet = wet; }
    else if ( l > 9.5 && l < 12.5 || l > 18.5 && l < 19.5 ) { gN.xy *= l > 10.5 && l < 11.5 ? 0.6 : 1.5; c *= 0.78 + 0.42 * w3; c *= 1.0 - 0.5 * pomS; c = mix( c, c * vec3( 0.60, 0.66, 0.42 ), 0.65 * smoothstep( 0.45, 0.75, w1 * 0.5 + w3 * 0.6 ) * ( 0.35 + 0.65 * ( 1.0 - smoothstep( 0.0, 0.7, max( - dg, 0.0 ) ) ) ) * ( 0.3 + 0.7 * pomS ) ); c *= mix( 0.62, 1.0, smoothstep( 0.0, 0.45, - dg + 0.25 * w1 ) ); }
    else if ( l > 12.5 && l < 13.5 ) { float ed = 1.0 - smoothstep( 0.0, 0.55, dg + 0.35 * ( w1 - 0.5 ) ); c = mix( c, vec3( 0.105, 0.078, 0.05 ) * ( 0.7 + 0.6 * w3 ), ed * 0.55 ); }
    c *= mix( 0.60, 1.0, smoothstep( 0.0, 1.1, dw + 0.3 * ( w1 - 0.5 ) ) ); // 墙根的遮蔽与灰
    // 落叶：远处用贴图比例，近处一片片
    if ( uSeason < 1.5 ) { float amt = ( mk.r + mk.g * 0.75 ) * ( uSeason < 0.5 ? 1.0 : 0.14 ) * ( l < 9.5 ? 0.6 : 1.0 ), gd = mk.r / ( mk.r + mk.g + 1e-3 ); amt *= 1.0 + 1.6 * ( l > 8.5 && l < 9.5 ? 1.0 - smoothstep( 0.1, 0.9, de ) : 0.0 ) + 0.8 * ( 1.0 - smoothstep( 0.0, 1.2, dw ) ); amt = clamp( amt * ( 0.35 + 1.4 * ns( vWP.xz * 0.06 + 0.5 ) ), 0.0, 0.93 );
      if ( amt > 0.01 ) { vec2 gp = vWP.xz / 0.085; vec2 ci = floor( gp ); float cov = 0.0, id = 0.0, shd = 0.0, vein = 1.0; for ( int j = 0; j < 4; j ++ ) { vec2 cc = ci + vec2( float( j & 1 ), float( j >> 1 ) ) - 0.5 + step( 0.5, fract( gp ) ) - 0.5; vec2 ce = floor( cc + 0.5 ); float h = h21( ce ); vec2 of = vec2( h21( ce + 7.7 ), h21( ce + 3.3 ) ); vec2 r = gp - ce - of; float a = h * 6.28; r = mat2( cos( a ), sin( a ), - sin( a ), cos( a ) ) * r; float sd, vn; if ( h21( ce + 5.5 ) < gd ) { vec2 q = r + vec2( 0.0, 0.36 ); float th = atan( q.x, q.y ), ln = length( q ), rim = 0.74 + 0.025 * sin( th * 19.0 + h * 40.0 ) - 0.2 * exp( - th * th * 70.0 ); sd = max( ln - rim, ( abs( th ) - 1.02 ) * max( ln, 0.08 ) ); sd = min( sd, max( abs( q.x ) - 0.018, abs( q.y + 0.16 ) - 0.17 ) ); vn = 0.86 + 0.14 * sin( th * 46.0 ); } else { float yy = r.y / 0.50, wd = 0.27 * ( 1.0 - yy * yy ) * ( 1.0 - 0.35 * yy ); sd = max( abs( r.x ) - wd, abs( r.y ) - 0.5 ); vn = 0.88 + 0.16 * smoothstep( 0.0, 0.05, abs( r.x ) ) * ( 0.9 + 0.1 * sin( ( r.y - abs( r.x ) ) * 60.0 ) ); }
        float hv = step( h21( ce + 1.1 ), amt ), aa = fwidth( gp.x ) + fwidth( gp.y ), on = hv * ( 1.0 - smoothstep( -0.35 * aa, 0.35 * aa, sd ) ); shd = max( shd, hv * ( 1.0 - smoothstep( -0.05, 0.16, sd ) ) ); if ( on > cov ) { cov = on; id = h; vein = vn; } }
        float far = smoothstep( 0.02, 0.09, fwidth( vWP.x ) + fwidth( vWP.z ) ); vec3 lc, ln; lay( gd > h21( ci + 0.5 ) ? 14.0 : 15.0, vWP.xz, lc, ln ); vec3 one = mix( vec3( 0.36, 0.2, 0.08 ), vec3( 0.72, 0.46, 0.09 ), id ); one = mix( one, vec3( 0.80, 0.55, 0.08 ) * ( 0.75 + 0.4 * id ), step( id * 0.6 + 0.2, gd ) ); lc = mix( one * vein, lc * 1.05, 0.25 ); c *= 1.0 - 0.45 * shd * ( 1.0 - far );
        float fk = ns( vWP.xz * 1.9 + 0.3 ) * 0.6 + ns( vWP.xz * 4.7 ) * 0.4, k = mix( cov, smoothstep( 1.02 - amt * 0.75, 1.12 - amt * 0.55, fk + 0.30 ) * 0.85, far ); if ( uSeason > 0.5 ) lc *= vec3( 0.7, 0.75, 0.6 ); c = mix( c * ( 1.0 - 0.25 * amt ), lc, k ); gRough = mix( gRough, 0.75, k ); gN.xy = mix( gN.xy, ( vec2( id, fract( id * 7.0 ) ) - 0.5 ) * 0.8, k * ( 1.0 - far ) ); } }
    gT = vec3( 1.0, 0.0, 0.0 ); gB = vec3( 0.0, 0.0, -1.0 );
  } else { gT = normalize( cross( vec3( 0.0, 1.0, 0.0 ), gNw ) + vec3( 1e-5, 0.0, 0.0 ) ); gB = cross( gNw, gT );
    if ( vF.w > -0.5 ) { // 墙面旧痕：竖向雨痕、返碱泛白、墙根潮渍
      vec3 c0_ = c * 1.12;
      float hq = dot( vWP.xz, vec2( gT.x, gT.z ) ), st = ns( vec2( hq * 0.21, vWP.y * 0.012 + 0.3 ) ), s2 = ns( vec2( hq * 0.77 + 0.4, vWP.y * 0.03 ) ), bl = ns( vec2( hq * 0.045, vWP.y * 0.06 ) + 0.17 ), lu = dot( c, vec3( 0.3, 0.59, 0.11 ) );
      if ( l < 0.5 || l > 1.5 && l < 2.5 ) { c = mix( vec3( lu ), c, 0.80 ) * vec3( 1.10, 1.08, 1.02 ); c = mix( c, c * 0.7 + vec3( 0.13, 0.115, 0.10 ), 0.42 * smoothstep( 0.56, 0.85, bl ) ); }
      vec2 wq = vec2( hq, vWP.y ); float gs = texture( uWear, wq * 0.21 + 0.13 ).g, g2 = texture( uWear, wq * 0.067 + 0.4 ).g, px = fwidth( hq ) + fwidth( vWP.y ); bool pl = l > 2.5 && l < 5.5;
      // 大面积深浅不匀 + 斑渍
      c *= 0.90 + 0.20 * st; c *= mix( 1.07, pl ? 0.80 : 0.86, smoothstep( 0.18, 0.75, gs * 0.55 + g2 * 0.55 ) );
      // 檐下长流痕（立面知道墙顶高度；其余石作按 3.4 m 一段随机出现）
      float top = vF.z > 0.5 ? vF.w + vG.x * vG.y + 0.1 - vUM.y : mod( - vWP.y, 3.4 ), wet = smoothstep( 0.42, 0.72, ns( vec2( hq * 0.031, 0.37 + floor( vF.z > 0.5 ? 0.0 : - vWP.y / 3.4 ) * 0.31 ) ) ) * ( vF.z > 0.5 ? 1.0 : 0.55 ); c = mix( c, c * vec3( 0.46, 0.44, 0.40 ), leak( hq, top, 3.2, 0 ) * ( 0.22 + 0.62 * wet ) * ( pl ? 0.9 : 0.75 ) );
      // 墙根返潮：深色潮线、青苔、泛白
      float dm = leak( hq, max( hY, 0.0 ), 0.9 + 0.7 * s2, 2 ); c = mix( c, c * vec3( 0.50, 0.50, 0.43 ), clamp( dm * 1.25, 0.0, 0.85 ) ); c = mix( c, c * 0.75 + vec3( 0.10, 0.095, 0.085 ), 0.30 * smoothstep( 0.5, 1.0, hY ) * ( 1.0 - smoothstep( 1.0, 1.9, hY + s2 ) ) * smoothstep( 0.4, 0.7, bl ) );
      if ( pl && gNw.y < 0.5 ) { // 抹灰、石材：裂纹、修补块
        float ck = texture( uWear, wq * 0.27 ).b * smoothstep( 0.06, 0.012, px ); c *= 1.0 - 0.42 * ck; vec2 pc = wq / vec2( 2.7, 1.9 ), pi_ = floor( pc ), pf = fract( pc ); float ph = h21( pi_ + 3.1 ); if ( l > 3.5 && l < 4.5 && ph > 0.86 ) { vec2 hs = vec2( 0.22, 0.20 ) + 0.16 * vec2( h21( pi_ + 1.7 ), h21( pi_ + 8.3 ) ), dq = abs( pf - 0.5 ) - hs + 0.05 * ( s2 - 0.5 ); float in_ = max( dq.x * 2.7, dq.y * 1.9 ); c *= 1.0 + ( ph > 0.93 ? 0.10 : -0.10 ) * ( 1.0 - smoothstep( -0.03, 0.0, in_ ) ) - 0.18 * ( 1.0 - smoothstep( 0.0, 0.02 + px, abs( in_ ) ) ); }
        gRough = min( 1.0, gRough + 0.1 ); }
      if ( gNw.y > 0.6 ) c *= mix( vec3( 1.0 ), vec3( 0.62, 0.62, 0.54 ), smoothstep( 0.3, 0.7, gs * 0.6 + s2 * 0.4 ) ); // 台面积灰发暗
      c = mix( c0_, c, uWk );
      // 墙面微微不平：低角度阳光扫过时明暗有起伏
      if ( l > 10.5 && l < 11.5 ) gN.xy *= 0.4;
      { float e_ = 0.35; vec2 wu = wq * 0.19; float a0 = ns( wu ), a1 = ns( wu * 3.7 + 0.3 ); gN.xy += vec2( ns( wu + vec2( 0.02, 0.0 ) ) - a0, ns( wu + vec2( 0.0, 0.02 ) ) - a0 ) * ( pl ? 2.4 : 1.7 ) + ( vec2( ns( wu * 3.7 + vec2( 0.32, 0.3 ) ), ns( wu * 3.7 + vec2( 0.3, 0.32 ) ) ) - a1 ) * ( pl ? 1.3 : 0.7 ); }
      facade( c ); } }
  if ( vGround < 0.5 && l > 5.5 && l < 8.5 ) { vec2 rq = vUM; float rs = texture( uWear, rq * 0.11 ).g, r2 = texture( uWear, rq * 0.031 + 0.3 ).g; if ( l > 6.5 && l < 7.5 ) c = mix( vec3( dot( c, vec3( 0.3, 0.59, 0.11 ) ) ), c, 0.72 ) * vec3( 0.86, 0.84, 0.82 ); c *= mix( 1.10, 0.62, smoothstep( 0.2, 0.8, rs * 0.55 + r2 * 0.55 ) ); c = mix( c, c * vec3( 0.72, 0.80, 0.52 ), 0.7 * smoothstep( 0.55, 0.8, ns( rq * 0.06 ) * 0.6 + rs * 0.5 ) ); }
  if ( uSnow > 0.0 && gSnowK > 0.0 ) { float up = gNw.y, a = smoothstep( 0.35, 0.75, up + 0.25 * ( ns( vWP.xz * 0.09 ) - 0.5 ) + 0.15 * gN.y ) * uSnow; if ( vGround > 0.5 && l < 12.5 && l > 8.5 ) { float t = ns( vWP.xz * 0.05 + 0.1 ), f = ns( vWP.xz * 0.6 ); a *= l < 9.5 ? smoothstep( 0.42, 0.62, t * 0.7 + f * 0.35 ) * 0.8 : 0.35 + 0.65 * smoothstep( 0.25, 0.5, t * 0.6 + f * 0.4 ); }
    vec3 sc, sn; lay( 17.0, vWP.xz, sc, sn ); c = mix( c * mix( 1.0, 0.75, uSnow * step( 0.5, vGround ) ), sc * 1.02, a ); gN = mix( gN, vec3( sn.xy * 2.0 - 1.0, 1.0 ), a ); gRough = mix( gRough, 0.7, a ); }
  dc.rgb = c;
}`;
const V_UBER = 'attribute float aLay, aAO; attribute vec2 aUM; attribute vec4 aF, aG; attribute vec3 aTint; varying vec2 vUM; varying vec3 vTint; flat varying vec4 vF, vG; flat varying float vLay; varying float vAO; flat varying float vGround;\n';
export function uber(ground: boolean, extra: THREE.MeshStandardMaterialParameters = {}, ao?: THREE.Texture, wear = 1) {
  const X = (c: string) => ao ? c.replace(/\bvAO\b/g, 'gAO') : c;
  return patch(new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, ...extra }), {
    key: 'uber' + ground + !!ao, fspec: 'gso = mix( gso, max( gso, smoothstep( -0.15, 0.25, gwR.y ) * 0.85 ), gGlass );', uniforms: { uWk: { value: wear }, ...(ao ? { tAO: { value: ao } } : {}) }, vpars: V_UBER + (ao ? 'attribute vec2 aUV2; varying vec2 vU2;\n' : ''), vbegin: `vUM = aUM; vTint = aTint; vF = aF; vG = aG; vLay = aLay; vAO = aAO; vGround = ${ground ? '1.0' : '0.0'};${ao ? 'vU2 = aUV2;' : ''}`, fpars: UBER_F + (ao ? 'uniform sampler2D tAO; varying vec2 vU2; float gAO = 1.0;\n' : ''), fcolor: ao ? 'gAO = pow( texture( tAO, vU2 ).r, 0.72 ); surface( diffuseColor ); diffuseColor.rgb *= mix( 0.82, 1.0, gAO );' : 'surface( diffuseColor );',
    frough: 'roughnessFactor = gRough;', fnormal: `{ vec3 wn = normalize( gT * gN.x + gB * gN.y + inverseTransformDirection( normal, viewMatrix ) * gN.z ); normal = normalize( ( viewMatrix * vec4( wn, 0.0 ) ).xyz ); }`,
    fphys: 'if ( vGround > 0.5 ) { float k = mix( vLay > 12.5 && vLay < 13.5 ? 0.03 : organic( vLay ) && vLay > 9.5 ? 0.18 : 0.55, 1.0, gWet ); material.specularF90 = k; material.specularColor = material.specularColorBlended = vec3( 0.04 * k ); } if ( gGlass > 0.01 ) { material.specularColor = material.specularColorBlended = vec3( mix( 0.04, 0.16, gGlass ) ); material.roughness = mix( material.roughness, 0.06, gGlass ); }',
    femis: 'totalEmissiveRadiance = gEm;', flight: X('directLight.color *= gSun * mix( 1.0, vAO, 0.35 );'),
    giOff: 'vWP + gwN * 1.5', fao: X('reflectedLight.indirectDiffuse *= vAO * gA; reflectedLight.indirectSpecular *= mix( 1.0, vAO, 0.8 );'),
  });
}
// ---------------- 载入 ----------------
export async function loadTextures(aniso: number, half: boolean, prog: (f: number) => void) {
  const n = LAY.length, S = half ? 512 : 1024; const names = Object.keys(texUrls).sort(), A = new Uint8Array(S * S * 4 * n), B = new Uint8Array(S * S * 4 * n); let k = 0;
  for (let i = 0; i < n; i++) {
    const c = names.find(x => x.includes(`/${String(i).padStart(2, '0')}_`) && x.endsWith('_c.avif'))!, m = c.replace('_c.avif', '_n.avif');
    const [pc, pm] = await Promise.all([pixels(texUrls[c], S, S), pixels(texUrls[m], S, S)]); A.set(pc.data, i * S * S * 4); B.set(pm.data, i * S * S * 4); prog(++k / n);
  }
  const mk = (d: Uint8Array, srgb: boolean) => { const t = new THREE.DataArrayTexture(d as any, S, S, n); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.onUpdate = () => { (t.image as any).data = null; t.onUpdate = null as any; }; t.needsUpdate = true; return t; };
  U.tC.value = mk(A, true); U.tN.value = mk(B, false);
  // 平铺值噪声（多倍频），供各处的大尺度变化
  const N = 256, a = new Float32Array(N * N); let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (const [f, w] of [[4, .45], [8, .28], [16, .17], [32, .1], [64, .06]]) { const g = Array.from({ length: f * f }, rnd); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = x / N * f, v = y / N * f, i = u | 0, j = v | 0, s = (t: number) => t * t * (3 - 2 * t), fu = s(u - i), fv = s(v - j), q = (p: number, r: number) => g[(r % f) * f + (p % f)]; a[y * N + x] += w * ((q(i, j) * (1 - fu) + q(i + 1, j) * fu) * (1 - fv) + (q(i, j + 1) * (1 - fu) + q(i + 1, j + 1) * fu) * fv); } }
  let lo = 9, hi = 0; for (const x of a) { lo = Math.min(lo, x); hi = Math.max(hi, x); } const d = new Uint8Array(N * N * 4); for (let i = 0; i < N * N; i++) d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = (a[i] - lo) / (hi - lo) * 255;
  const t = new THREE.DataTexture(d, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; U.uNoise.value = t;
  { const w = await pixels(mask2Url), q = new THREE.DataTexture(w.data as any, w.width, w.height); q.minFilter = q.magFilter = THREE.LinearFilter; q.needsUpdate = true; U.uMask2.value = q; }
  { const w = await pixels(wearUrl), q = new THREE.DataTexture(w.data as any, w.width, w.height); q.wrapS = q.wrapT = THREE.RepeatWrapping; q.minFilter = THREE.LinearMipmapLinearFilter; q.magFilter = THREE.LinearFilter; q.generateMipmaps = true; q.anisotropy = 4; q.needsUpdate = true; U.uWear.value = q; }
  const im = await pixels(maskUrl), mt = new THREE.DataTexture(im.data as any, im.width, im.height); mt.magFilter = mt.minFilter = THREE.LinearFilter; mt.needsUpdate = true; U.uMask.value = mt;
  const [x0, y0, w, h] = world.mask; U.giBox.value.set(x0, y0, w, h);
}
export async function loadGI(k: keyof typeof presets) {
  const g = (s: string) => pixels(giUrls[`../assets/gi/${k}_${s}.avif`]); const [v, a, l, d] = await Promise.all([g('v'), g('a'), g('l'), g('d')]);
  const nx = v.width / 3, ny = v.height / 2, nz = 6; const un = (p: ImageData, q?: ImageData) => { const o = new Uint8Array(nx * ny * nz * 4); for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) { const r = (((z / 3) | 0) * ny + (ny - 1 - y)) * v.width + (z % 3) * nx; for (let x = 0; x < nx; x++) { const s = (r + x) * 4, t = ((z * ny + y) * nx + x) * 4; o[t] = p.data[s]; o[t + 1] = p.data[s + 1]; o[t + 2] = p.data[s + 2]; o[t + 3] = q ? q.data[s] : 255; } } const t = new THREE.Data3DTexture(o, nx, ny, nz); t.format = THREE.RGBAFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
  for (const u of [U.giA, U.giL, U.giD]) u.value?.dispose(); U.giA.value = un(v, a); U.giL.value = un(l); U.giD.value = un(d); const gs = (presets as any)[k].giScale; if (!(gs > 0)) throw new Error('缺少 giScale：换过天空后要重跑 scripts/bake_gi.py ' + k); U.giScale.value = gs;
}
