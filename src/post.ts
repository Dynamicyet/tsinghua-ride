// 后期：HDR 多重采样 → GTAO + 体积光(半分辨率) → 雾与空气透视 → 泛光 → 自动曝光 → ACES → FXAA
import * as THREE from 'three';
import { SKY, SKYFN } from './sky';
import { N as CN, SunShadow } from './shadow';
const VS = 'out vec2 uv0; void main() { uv0 = position.xy * 0.5 + 0.5; gl_Position = vec4( position.xy, 0.0, 1.0 ); }';
const REC = /* glsl */`precision highp sampler2D; uniform highp sampler2D tD; uniform mat4 iP, iV; uniform vec2 nf; in vec2 uv0;
float lz( float d ) { return nf.x * nf.y / ( nf.y - d * ( nf.y - nf.x ) ); }
vec3 vpos( vec2 u, float d ) { vec4 p = iP * vec4( u * 2.0 - 1.0, d * 2.0 - 1.0, 1.0 ); return p.xyz / p.w; }
float ign( vec2 p ) { return fract( 52.9829189 * fract( dot( p, vec2( 0.06711056, 0.00583715 ) ) ) ); }`;
export class Post {
  main!: THREE.WebGLRenderTarget; ao: THREE.WebGLRenderTarget[] = []; bl: THREE.WebGLRenderTarget[] = []; ldr!: THREE.WebGLRenderTarget; ex: THREE.WebGLRenderTarget[] = [];
  cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); q: THREE.Mesh; sc = new THREE.Scene(); u: any; m: Record<string, THREE.ShaderMaterial> = {}; w = 1; h = 1; opt = { ao: true, vol: true, msaa: 4, bloom: true }; first = true;
  constructor(public r: THREE.WebGLRenderer) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); this.q = new THREE.Mesh(g); this.q.frustumCulled = false; this.sc.add(this.q);
    const T = () => ({ value: null as any });
    this.u = { tD: T(), tC: T(), tA: T(), tB: T(), tE: T(), iP: { value: new THREE.Matrix4() }, iV: { value: new THREE.Matrix4() }, P: { value: new THREE.Matrix4() }, nf: { value: new THREE.Vector2() }, px: { value: new THREE.Vector2() }, tS: T(), sM: { value: Array.from({ length: CN }, () => new THREE.Matrix4()) }, cD: { value: Array.from({ length: CN }, () => new THREE.Vector4()) }, fog: { value: new THREE.Vector4(.00055, .02, 1, .7) }, air: { value: new THREE.Vector4(25, 160, .01, .8) }, // 雾起点 雾完全展开 黑位 天空曝光
      expo: { value: 1 }, dt: { value: .016 }, frame: { value: 0 }, dirB: { value: new THREE.Vector2() }, warm: { value: new THREE.Vector3(1, 1, 1) }, sat: { value: 1.2 }, con: { value: 1.3 }, glow: { value: .06 }, toneS: { value: new THREE.Vector3(1, 1, 1) }, toneH: { value: new THREE.Vector3(1, 1, 1) }, ...SKY };
    const M = (k: string, f: string, d: any = {}) => { this.m[k] = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: this.u, vertexShader: VS, fragmentShader: 'precision highp float; precision highp sampler2DShadow; out vec4 o;\n' + f, depthTest: false, depthWrite: false, defines: d }); };
    M('ao', `${REC} uniform mat4 P; uniform vec2 px; uniform float frame; uniform sampler2DShadow tS; uniform mat4 sM[${CN}]; uniform vec4 cD[${CN}]; uniform vec4 fog, air;
      float sh( vec3 w, float z ) { for ( int i = 0; i < ${CN}; i ++ ) if ( z < cD[ i ].y ) { vec4 c = sM[ i ] * vec4( w, 1.0 ); return texture( tS, c.xyz ); } return 1.0; }
      void main() { vec2 uvS = ( floor( uv0 / px ) + 0.5 ) * px;
      #define uv0 uvS
 float d = texture( tD, uv0 ).r; vec3 p = vpos( uv0, d ); float nz = ign( gl_FragCoord.xy ); float a = 1.0;
        #ifdef AO
        if ( d < 1.0 && - p.z < 220.0 ) { vec2 e = px; vec3 r = vpos( uv0 + vec2( e.x, 0.0 ), texture( tD, uv0 + vec2( e.x, 0.0 ) ).r ) - p, l = p - vpos( uv0 - vec2( e.x, 0.0 ), texture( tD, uv0 - vec2( e.x, 0.0 ) ).r ), t = vpos( uv0 + vec2( 0.0, e.y ), texture( tD, uv0 + vec2( 0.0, e.y ) ).r ) - p, b = p - vpos( uv0 - vec2( 0.0, e.y ), texture( tD, uv0 - vec2( 0.0, e.y ) ).r );
          vec3 n = normalize( cross( abs( r.z ) < abs( l.z ) ? r : l, abs( t.z ) < abs( b.z ) ? t : b ) ), v = normalize( - p ); p += n * 0.002 * - p.z; float R = 1.1, sr = min( R * P[ 1 ][ 1 ] / - p.z * 0.5, 0.22 ), vis = 0.0; vec2 asp = vec2( px.x / px.y, 1.0 );
          for ( int s = 0; s < 3; s ++ ) { float f = ( float( s ) + nz ) * 1.0471976; vec2 om = vec2( cos( f ), sin( f ) ); vec3 dv = vec3( om, 0.0 ), od = dv - dot( dv, v ) * v, ax = normalize( cross( dv, v ) ), pn = n - ax * dot( n, ax ); float pl = length( pn ), sg = sign( dot( od, pn ) ), cn = clamp( dot( pn, v ) / pl, -1.0, 1.0 ), nn = sg * acos( cn ); 
            for ( int k = 0; k < 2; k ++ ) { float sd = k == 0 ? -1.0 : 1.0, hc = cos( nn + sd * 1.5707963 ); for ( int j = 0; j < 5; j ++ ) { float st = ( float( j ) + fract( nz * 7.31 + float( s ) * 0.37 ) ) / 5.0; st = st * st + 0.012; vec2 su = ( floor( ( uv0 + sd * om * asp * st * sr ) / px ) + 0.5 ) * px; vec3 sp = vpos( su, texture( tD, su ).r ) - p; float L = length( sp ), c = dot( sp / L, v ); hc = max( hc, mix( c, cos( nn + sd * 1.5707963 ), smoothstep( 0.5 * R, R, L ) ) ); }
              float h = nn + clamp( sd * acos( clamp( hc, -1.0, 1.0 ) ) - nn, -1.5707963, 1.5707963 ); vis += pl * ( cn + 2.0 * h * sin( nn ) - cos( 2.0 * h - nn ) ) * 0.25; } }
          a = mix( clamp( vis / 3.0, 0.0, 1.0 ), 1.0, smoothstep( 120.0, 220.0, - p.z ) ); }
        #endif
        float vo = 0.0;
        #ifdef VOL
        vec3 w1 = ( iV * vec4( p, 1.0 ) ).xyz, w0 = iV[ 3 ].xyz; float len = min( length( w1 - w0 ), 260.0 ); vec3 dr = normalize( w1 - w0 ); float cz = - normalize( p ).z, pv = 0.0, tau = 0.0; const int K = 14; for ( int i = 0; i < K; i ++ ) { float t = ( float( i ) + nz ) / float( K ); t = len * mix( t * t, t, 0.6 ); float ds = t - pv; pv = t; float sg = fog.x * smoothstep( air.x, air.y, t ) * exp( - max( w0.y + dr.y * t, 0.0 ) * fog.y ) * ds; tau += sg; vo += sh( w0 + dr * t, t * cz ) * sg * exp( - tau ); }
        #endif
        o = vec4( a, vo, clamp( lz( d ) / 300.0, 0.0, 1.0 ), 1.0 ); }`);
    M('blur', `uniform sampler2D tA; uniform vec2 dirB; in vec2 uv0; void main() { vec3 c = texture( tA, uv0 ).rgb; vec2 s = c.rg; float w = 1.0, z = c.b * 300.0; for ( int i = 1; i < 5; i ++ ) for ( int k = -1; k < 2; k += 2 ) { vec3 t = texture( tA, uv0 + dirB * float( i * k ) ).rgb; float g = exp( - float( i * i ) * 0.1 - abs( t.b * 300.0 - z ) / ( 0.02 * z + 0.05 ) ); s += t.rg * g; w += g; } o = vec4( s / w, c.b, 1.0 ); }`);
    M('down', `uniform sampler2D tC; uniform vec2 px; in vec2 uv0; vec3 k( vec2 a ) { vec3 c = min( texture( tC, uv0 + a * px ).rgb, vec3( 60.0 ) ); return c; }
      void main() { vec3 a = k( vec2( -1 ) ), b = k( vec2( 1, -1 ) ), c = k( vec2( -1, 1 ) ), d = k( vec2( 1 ) );
      #ifdef FIRST
      vec4 w = 1.0 / ( 1.0 + vec4( max( a.r, max( a.g, a.b ) ), max( b.r, max( b.g, b.b ) ), max( c.r, max( c.g, c.b ) ), max( d.r, max( d.g, d.b ) ) ) ); o = vec4( ( a * w.x + b * w.y + c * w.z + d * w.w ) / dot( w, vec4( 1.0 ) ), 1.0 );
      #else
      o = vec4( ( a + b + c + d ) * 0.125 + ( k( vec2( -2, 0 ) ) + k( vec2( 2, 0 ) ) + k( vec2( 0, 2 ) ) + k( vec2( 0, -2 ) ) ) * 0.125, 1.0 );
      #endif
      }`); this.m.down1 = this.m.down.clone(); this.m.down1.uniforms = this.u; this.m.down1.defines = { FIRST: 1 };
    M('up', `uniform sampler2D tC, tB; uniform vec2 px; in vec2 uv0; void main() { vec3 s = vec3( 0.0 ); for ( int x = -1; x < 2; x ++ ) for ( int y = -1; y < 2; y ++ ) s += texture( tC, uv0 + vec2( x, y ) * px ).rgb * ( x == 0 ? 2.0 : 1.0 ) * ( y == 0 ? 2.0 : 1.0 ); o = vec4( texture( tB, uv0 ).rgb + s / 16.0 * 0.85, 1.0 ); }`);
    M('expo', `uniform sampler2D tC, tE; uniform float dt; in vec2 uv0; void main() { float s = 0.0, w = 0.0; for ( int x = 0; x < 9; x ++ ) for ( int y = 0; y < 7; y ++ ) { vec2 u = ( vec2( x, y ) + 0.5 ) / vec2( 9.0, 7.0 ); float k = 1.0 - 0.7 * length( u - vec2( 0.5, 0.42 ) ) * 1.4; s += log( dot( texture( tC, u ).rgb, vec3( 0.2126, 0.7152, 0.0722 ) ) + 1e-3 ) * k; w += k; } float v = exp( s / w ), p = texelFetch( tE, ivec2( 0 ), 0 ).r; o = vec4( dt > 0.9 || !( p > 0.0 ) ? v : mix( p, v, 1.0 - exp( - dt * 1.3 ) ), 0.0, 0.0, 1.0 ); }`);
    M('comp', `${REC} uniform sampler2D tC, tA, tB, tE; uniform vec4 fog, air; uniform float expo, sat, con, glow; uniform vec3 toneS, toneH; uniform vec2 px; uniform vec3 warm; ${SKYFN}
      vec3 aces( vec3 c ) { const mat3 a = mat3( 0.59719, 0.07600, 0.02840, 0.35458, 0.90834, 0.13383, 0.04823, 0.01566, 0.83777 ), b = mat3( 1.60475, -0.10208, -0.00327, -0.53108, 1.10813, -0.07276, -0.07367, -0.00605, 1.07602 ); c = a * c; c = ( c * ( c + 0.0245786 ) - 0.000090537 ) / ( c * ( 0.983729 * c + 0.4329510 ) + 0.238081 ); return clamp( b * c, 0.0, 1.0 ); }
      void main() { vec3 c = texture( tC, uv0 ).rgb; float d = texture( tD, uv0 ).r; vec3 p = vpos( uv0, d ), w = ( iV * vec4( p, 1.0 ) ).xyz, e = iV[ 3 ].xyz, r = w - e; float L = length( r ); r /= L; vec4 av = vec4( 1.0, 0.0, 0.0, 1.0 );
        #ifdef HALF
        { float z = lz( d ), wt = 0.0; av = vec4( 0.0 ); vec2 hp = px * 2.0, b = ( floor( uv0 / hp - 0.5 ) + 0.5 ) * hp, f = ( uv0 - b ) / hp; for ( int i = 0; i < 4; i ++ ) { vec2 k = vec2( i & 1, i >> 1 ); vec4 t = texture( tA, b + k * hp ); float g = ( k.x > 0.5 ? f.x : 1.0 - f.x ) * ( k.y > 0.5 ? f.y : 1.0 - f.y ) / ( 0.02 + abs( min( z, 300.0 ) - t.b * 300.0 ) / z ) + 1e-4; av += t * g; wt += g; } av /= wt; }
        #endif
        // 空气透视：天空光 + 太阳直射的内散射（前向 HG 相函数），有体积光时乘以沿途受光比例
        float cz = dot( r, uSD ), ph = 0.042 + 0.0459 / pow( 1.4225 - 1.3 * cz, 1.5 ); bool sk = d >= 1.0; float w1_ = air.y - air.x, xa = clamp( ( L - air.x ) / w1_, 0.0, 1.0 ), Le = ( xa * xa * xa - 0.5 * xa * xa * xa * xa ) * w1_ + max( L - air.y, 0.0 ), hd = min( Le, 3000.0 ); { float k = fog.y * r.y * hd; hd *= exp( - fog.y * e.y ) * ( abs( k ) > 1e-3 ? ( 1.0 - exp( - k ) ) / k : 1.0 ); } float T = exp( - hd * fog.x );
        if ( ! sk ) { c *= mix( 1.0, av.r, 0.95 ); vec3 fc = skyL( normalize( vec3( r.x, 0.10, r.z ) ) ); c = mix( fc * fog.w, c, vec3( T, pow( T, 1.1 ), pow( T, 1.28 ) ) ); }
        #ifdef VOL
        float bd = min( hd, 260.0 - 0.5 * ( air.x + air.y ) ), vs = av.g + max( exp( - bd * fog.x ) - T, 0.0 ) * 0.8;
        #else
        float vs = ( 1.0 - T ) * 0.72;
        #endif
        c += uSE * min( ph, 0.6 ) * vs * fog.z * ( sk ? 0.10 : 1.0 );
        float L0 = texelFetch( tE, ivec2( 0 ), 0 ).r, ex = expo * clamp( pow( 0.42 / max( L0, 0.01 ), 0.45 ), 0.5, 2.4 ); if ( sk ) { float l = dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ); c = max( mix( vec3( l ), c, 1.0 + 0.35 * clamp( ( c.b - c.r ) / ( l + 0.05 ), 0.0, 1.0 ) ), 0.0 ) * air.w; } else c *= warm; c *= ex;
        // 光晕只取高光，不抬暗部
        vec3 bm = texture( tB, uv0 ).rgb * 0.2 * ex; c += max( bm - 0.7, 0.0 ) * vec3( 1.05, 1.0, 0.88 ) * glow;
        { float l = dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ); c = max( l + sat * ( c - l ), 0.0 ); c *= pow( max( l, 1e-4 ) / 0.18, con - 1.0 ); }
        c = aces( c ); c = mix( 12.92 * c, 1.055 * pow( c, vec3( 0.41666 ) ) - 0.055, step( 0.0031308, c ) ); { float l = dot( c, vec3( 0.299, 0.587, 0.114 ) ); c = c * mix( toneS, toneH, smoothstep( 0.05, 0.75, l ) ); c = clamp( ( c - air.z ) / ( 1.0 - air.z ), 0.0, 1.0 ); } o = vec4( c, dot( c, vec3( 0.299, 0.587, 0.114 ) ) ); }`, { HALF: 1 });
    M('out', `uniform sampler2D tC; uniform vec2 px; uniform float frame; in vec2 uv0; float L( vec2 k ) { return texture( tC, uv0 + k * px ).a; }
      void main() { vec4 m = texture( tC, uv0 ); float n = L( vec2( 0, 1 ) ), s = L( vec2( 0, -1 ) ), e = L( vec2( 1, 0 ) ), w = L( vec2( -1, 0 ) ), hi = max( m.a, max( max( n, s ), max( e, w ) ) ), lo = min( m.a, min( min( n, s ), min( e, w ) ) ), rg = hi - lo; vec3 c = m.rgb;
        if ( rg > max( 0.05, hi * 0.11 ) ) { float nw = L( vec2( -1, 1 ) ), ne = L( vec2( 1 ) ), sw = L( vec2( -1 ) ), se = L( vec2( 1, -1 ) ); vec2 d = vec2( - ( ( nw + ne ) - ( sw + se ) ), ( nw + sw ) - ( ne + se ) ); float rd = max( ( nw + ne + sw + se ) * 0.03125, 0.0078 ), k = 1.0 / ( min( abs( d.x ), abs( d.y ) ) + rd ); d = clamp( d * k, -8.0, 8.0 ) * px; vec3 a = 0.5 * ( texture( tC, uv0 - d / 6.0 ).rgb + texture( tC, uv0 + d / 6.0 ).rgb ), b = a * 0.5 + 0.25 * ( texture( tC, uv0 - d * 0.5 ).rgb + texture( tC, uv0 + d * 0.5 ).rgb ); float lb = dot( b, vec3( 0.299, 0.587, 0.114 ) ); c = lb < lo || lb > hi ? a : b; }
        else c += ( m.a * 4.0 - n - s - e - w ) * 0.15;
        vec2 q = uv0 - 0.5; c *= 1.0 - 0.24 * smoothstep( 0.15, 0.8, dot( q, q ) * 1.5 ); c += ( fract( 52.98 * fract( dot( gl_FragCoord.xy, vec2( 0.0671, 0.00584 ) ) ) ) - 0.5 ) / 255.0; o = vec4( c, 1.0 ); }`);
    for (let i = 0; i < 2; i++) this.ex.push(new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false }));
  }
  size(w: number, h: number) {
    this.w = w; this.h = h; for (const t of [this.main, ...this.ao, ...this.bl, this.ldr]) { t?.depthTexture?.dispose(); t?.dispose(); } const hf = { type: THREE.HalfFloatType, depthBuffer: false } as THREE.RenderTargetOptions;
    this.main = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: this.opt.msaa }); this.main.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); const a = Math.ceil(w / 2), b = Math.ceil(h / 2); this.ao = [0, 1].map(() => new THREE.WebGLRenderTarget(a, b, { ...hf, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter })); this.bl = []; let x = a, y = b; for (let i = 0; i < 6 && y > 6; i++) { this.bl.push(new THREE.WebGLRenderTarget(x, y, hf), new THREE.WebGLRenderTarget(x, y, hf)); x = Math.ceil(x / 2); y = Math.ceil(y / 2); } this.ldr = new THREE.WebGLRenderTarget(w, h, { depthBuffer: false }); this.first = true;
    this.m.ao.defines = { ...(this.opt.ao ? { AO: 1 } : {}), ...(this.opt.vol ? { VOL: 1 } : {}) }; this.m.comp.defines = { ...(this.opt.ao || this.opt.vol ? { HALF: 1 } : {}), ...(this.opt.vol ? { VOL: 1 } : {}) }; this.m.ao.needsUpdate = this.m.comp.needsUpdate = true;
  }
  pass(k: string, t: THREE.WebGLRenderTarget | null) { this.q.material = this.m[k]; this.r.setRenderTarget(t); this.r.render(this.sc, this.cam); }
  render(scene: THREE.Scene, cam: THREE.PerspectiveCamera, sh: SunShadow, dt: number) {
    const u = this.u, r = this.r; r.setRenderTarget(this.main); r.clear(); r.render(scene, cam); const info = { calls: r.info.render.calls, tris: r.info.render.triangles };
    const sm = (sh as any).map?.depthTexture; u.tS.value = sm ?? null; sh.mats.forEach((m, i) => { u.sM.value[i].copy(m); u.cD.value[i].copy(sh._cascadeData[i]); }); u.tD.value = this.main.depthTexture; u.iP.value.copy(cam.projectionMatrixInverse); u.P.value.copy(cam.projectionMatrix); u.iV.value.copy(cam.matrixWorld); u.nf.value.set(cam.near, cam.far); u.dt.value = this.first ? 1 : dt; u.frame.value++;
    if (this.opt.ao || this.opt.vol) { const vol = this.opt.vol && !!sm; if (!!this.m.ao.defines.VOL !== vol) { vol ? this.m.ao.defines.VOL = 1 : delete this.m.ao.defines.VOL; this.m.ao.needsUpdate = true; vol ? this.m.comp.defines.VOL = 1 : delete this.m.comp.defines.VOL; this.m.comp.needsUpdate = true; } u.px.value.set(1 / this.w, 1 / this.h); this.pass('ao', this.ao[0]); const a = this.ao[0]; for (let i = 0; i < 2; i++) { u.tA.value = this.ao[i].texture; u.dirB.value.set(i ? 0 : 1 / a.width, i ? 1 / a.height : 0); this.pass('blur', this.ao[1 - i]); } u.tA.value = this.ao[0].texture; }
    const B = this.bl, n = B.length / 2; let s: THREE.WebGLRenderTarget = this.main; for (let i = 0; i < n; i++) { u.tC.value = s.texture; u.px.value.set((i ? 1 : .5) / s.width, (i ? 1 : .5) / s.height); this.pass(i ? 'down' : 'down1', B[i * 2]); s = B[i * 2]; }
    u.tC.value = B[Math.min(4, n * 1) * 2 - 2].texture; u.tE.value = this.ex[1].texture; this.pass('expo', this.ex[0]); this.ex.reverse(); u.tE.value = this.ex[1].texture;
    s = B[(n - 1) * 2]; for (let i = n - 2; i >= 0; i--) { u.tC.value = s.texture; u.tB.value = B[i * 2].texture; u.px.value.set(1 / s.width, 1 / s.height); this.pass('up', B[i * 2 + 1]); s = B[i * 2 + 1]; }
    u.tC.value = this.main.texture; u.tB.value = s.texture; u.px.value.set(1 / this.w, 1 / this.h); this.pass('comp', this.ldr); u.tC.value = this.ldr.texture; this.pass('out', null); this.first = false; return info;
  }
}
