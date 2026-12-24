// 后期：抖动采样 → HDR 多重采样 → GTAO + 光束(半分辨率) → 空气透视 → 泛光 → 自动曝光 → 胶片曲线与调色 → 时间性抗锯齿 → 轻锐化/暗角/颗粒
import * as THREE from 'three';
import { SKY, SKYFN } from './sky';
import { N as CN, SunShadow, FR } from './shadow';
const VS = 'out vec2 uv0; void main() { uv0 = position.xy * 0.5 + 0.5; gl_Position = vec4( position.xy, 0.0, 1.0 ); }';
const REC = /* glsl */`precision highp sampler2D; uniform highp sampler2D tD; uniform mat4 iP, iV; uniform vec2 nf; uniform float frame; in vec2 uv0;
float lz( float d ) { return nf.x * nf.y / ( nf.y - d * ( nf.y - nf.x ) ); }
vec3 vpos( vec2 u, float d ) { vec4 p = iP * vec4( u * 2.0 - 1.0, d * 2.0 - 1.0, 1.0 ); return p.xyz / p.w; }
float ign( vec2 p ) { p += 5.588238 * mod( frame, 64.0 ); return fract( 52.9829189 * fract( dot( p, vec2( 0.06711056, 0.00583715 ) ) ) ); }`;
const HAL = Array.from({ length: 16 }, (_, i) => { const h = (n: number, b: number) => { let f = 1, r = 0; while (n) { f /= b; r += f * (n % b); n = n / b | 0; } return r; }; return [h(i + 1, 2) - .5, h(i + 1, 3) - .5]; });
export class Post {
  main!: THREE.WebGLRenderTarget; ao: THREE.WebGLRenderTarget[] = []; bl: THREE.WebGLRenderTarget[] = []; ldr!: THREE.WebGLRenderTarget; his: THREE.WebGLRenderTarget[] = []; ex: THREE.WebGLRenderTarget[] = [];
  cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); q: THREE.Mesh; sc = new THREE.Scene(); u: any; m: Record<string, THREE.ShaderMaterial> = {}; w = 1; h = 1; opt = { ao: true, vol: true, msaa: 4, taa: true }; first = true; n = 0; pv = new THREE.Matrix4(); near1 = false;
  constructor(public r: THREE.WebGLRenderer) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); this.q = new THREE.Mesh(g); this.q.frustumCulled = false; this.sc.add(this.q);
    const T = () => ({ value: null as any }), V = (...a: number[]) => ({ value: a.length === 4 ? new THREE.Vector4(...a) : a.length === 3 ? new THREE.Vector3(...a) : new THREE.Vector2(...a) });
    this.u = { tD: T(), tC: T(), tA: T(), tB: T(), tE: T(), tH: T(), tS: T(), iP: { value: new THREE.Matrix4() }, iV: { value: new THREE.Matrix4() }, P: { value: new THREE.Matrix4() }, pVP: { value: new THREE.Matrix4() }, nf: V(0, 0), px: V(0, 0), jit: V(0, 0), sM: { value: Array.from({ length: CN }, () => new THREE.Matrix4()) }, cD: { value: Array.from({ length: CN }, () => new THREE.Vector4()) },
      fog: V(.00055, .02, 1, .7), // 密度 高度衰减 光束强度 天空散射
      air: V(25, 160, .01, .8), // 雾起点 雾完全展开 黑位 天空曝光
      shaft: V(.004, .74), // 近处光束密度、前向性
      expo: { value: 1 }, dt: { value: .016 }, frame: { value: 0 }, dirB: V(0, 0), wb: V(1, 1, 1), look: V(1.1, 1, .7, .72), // 反差 饱和 暗部饱和 蓝色饱和
      glow: { value: .06 }, toneS: V(1, 1, 1), toneH: V(1, 1, 1), lift: { value: 0 }, reset: { value: 1 }, near1: { value: 0 }, ...SKY };
    const M = (k: string, f: string, d: any = {}) => { this.m[k] = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: this.u, vertexShader: VS, fragmentShader: 'precision highp float; precision highp sampler2DShadow; out vec4 o;\n' + f, depthTest: false, depthWrite: false, defines: d }); };
    M('ao', `${REC} uniform mat4 P; uniform vec2 px, shaft; uniform sampler2DShadow tS; uniform mat4 sM[${CN}]; uniform vec4 cD[${CN}]; uniform vec4 fog, air; ${SKYFN.split('\n')[0]}
      float sh( vec3 w, float z ) { for ( int i = 0; i < ${CN}; i ++ ) if ( z < cD[ i ].y ) { vec4 c = sM[ i ] * vec4( w, 1.0 ); return texture( tS, c.xyz ); } return 1.0; }
      void main() { vec2 uvS = ( floor( uv0 / px ) + 0.5 ) * px;
      #define uv0 uvS
 float d = texture( tD, uv0 ).r; vec3 p = vpos( uv0, d ); float nz = ign( gl_FragCoord.xy ); float a = 1.0;
        #ifdef AO
        if ( d < 1.0 && - p.z < 260.0 ) { vec2 e = px; vec3 r = vpos( uv0 + vec2( e.x, 0.0 ), texture( tD, uv0 + vec2( e.x, 0.0 ) ).r ) - p, l = p - vpos( uv0 - vec2( e.x, 0.0 ), texture( tD, uv0 - vec2( e.x, 0.0 ) ).r ), t = vpos( uv0 + vec2( 0.0, e.y ), texture( tD, uv0 + vec2( 0.0, e.y ) ).r ) - p, b = p - vpos( uv0 - vec2( 0.0, e.y ), texture( tD, uv0 - vec2( 0.0, e.y ) ).r );
          vec3 n = normalize( cross( abs( r.z ) < abs( l.z ) ? r : l, abs( t.z ) < abs( b.z ) ? t : b ) ), v = normalize( - p ); p += n * 0.002 * - p.z; float vis = 0.0, R = 0.9 + 0.02 * - p.z, sr = min( R * P[ 1 ][ 1 ] / - p.z * 0.5, 0.25 ); vec2 asp = vec2( px.x / px.y, 1.0 );
          for ( int s = 0; s < 3; s ++ ) { float f = ( float( s ) + nz ) * 1.0471976; vec2 om = vec2( cos( f ), sin( f ) ); vec3 dv = vec3( om, 0.0 ), od = dv - dot( dv, v ) * v, ax = normalize( cross( dv, v ) ), pn = n - ax * dot( n, ax ); float pl = length( pn ), sg = sign( dot( od, pn ) ), cn = clamp( dot( pn, v ) / pl, -1.0, 1.0 ), nn = sg * acos( cn ); 
            for ( int k = 0; k < 2; k ++ ) { float sd = k == 0 ? -1.0 : 1.0, hc = cos( nn + sd * 1.5707963 ); for ( int j = 0; j < 5; j ++ ) { float st = ( float( j ) + fract( nz * 7.31 + float( s ) * 0.37 ) ) / 5.0; st = st * st + 0.012; vec2 su = ( floor( ( uv0 + sd * om * asp * st * sr ) / px ) + 0.5 ) * px; vec3 sp = vpos( su, texture( tD, su ).r ) - p; float L = length( sp ), c = dot( sp / L, v ); hc = max( hc, mix( c, cos( nn + sd * 1.5707963 ), smoothstep( 0.4 * R, R, L ) ) ); }
              float h = nn + clamp( sd * acos( clamp( hc, -1.0, 1.0 ) ) - nn, -1.5707963, 1.5707963 ); vis += pl * ( cn + 2.0 * h * sin( nn ) - cos( 2.0 * h - nn ) ) * 0.25; } }
          a = mix( clamp( vis / 3.0, 0.0, 1.0 ), 1.0, smoothstep( 160.0, 260.0, - p.z ) ); }
        #endif
        float vo = 0.0;
        #ifdef VOL
        // 光束：远处薄雾 + 近处只在迎光方向显形的浮尘。阴影贴图逐步采样，树冠缝隙和楼角会切出一束束光
        vec3 w1 = ( iV * vec4( p, 1.0 ) ).xyz, w0 = iV[ 3 ].xyz; float len = min( length( w1 - w0 ), 300.0 ); vec3 dr = normalize( w1 - w0 ); float cz = - normalize( p ).z, cs = dot( dr, uSD ), G = shaft.y, hg = 0.0796 * ( 1.0 - G * G ) / pow( 1.0 + G * G - 2.0 * G * cs, 1.5 ), h0 = 0.042 + 0.0459 / pow( 1.4225 - 1.3 * cs, 1.5 ), pv = 0.0, tau = 0.0;
        const int K = 20; for ( int i = 0; i < K; i ++ ) { float t = ( float( i ) + nz ) / float( K ); t = len * mix( t * t, t, 0.35 ); float ds = t - pv; pv = t; vec3 q = w0 + dr * t; float hh = exp( - max( q.y, 0.0 ) * fog.y ), sg = fog.x * smoothstep( air.x, air.y, t ) * hh * ds; tau += sg; float ns = shaft.x * exp( - max( q.y, 0.0 ) * 0.045 ) * smoothstep( 2.0, 14.0, t ) * exp( - t * 0.011 ) * ds; float s = sh( q, t * cz ); vo += s * ( sg * exp( - tau ) * min( h0, 0.14 ) + ns * min( hg, 0.8 ) ); }
        #endif
        o = vec4( a, vo, clamp( lz( d ) / 300.0, 0.0, 1.0 ), 1.0 ); }`);
    M('blur', `uniform sampler2D tA; uniform vec2 dirB; in vec2 uv0; void main() { vec3 c = texture( tA, uv0 ).rgb; vec2 s = c.rg; float w = 1.0, z = c.b * 300.0; for ( int i = 1; i < 5; i ++ ) for ( int k = -1; k < 2; k += 2 ) { vec3 t = texture( tA, uv0 + dirB * float( i * k ) ).rgb; float g = exp( - float( i * i ) * 0.1 - abs( t.b * 300.0 - z ) / ( 0.02 * z + 0.05 ) ); s += t.rg * g; w += g; } o = vec4( s / w, c.b, 1.0 ); }`);
    M('down', `uniform sampler2D tC; uniform vec2 px; in vec2 uv0; vec3 k( vec2 a ) { return min( texture( tC, uv0 + a * px ).rgb, vec3( 40.0 ) ); }
      void main() { vec3 a = k( vec2( -1 ) ), b = k( vec2( 1, -1 ) ), c = k( vec2( -1, 1 ) ), d = k( vec2( 1 ) );
      #ifdef FIRST
      vec4 w = 1.0 / ( 1.0 + vec4( max( a.r, max( a.g, a.b ) ), max( b.r, max( b.g, b.b ) ), max( c.r, max( c.g, c.b ) ), max( d.r, max( d.g, d.b ) ) ) ); o = vec4( ( a * w.x + b * w.y + c * w.z + d * w.w ) / dot( w, vec4( 1.0 ) ), 1.0 );
      #else
      o = vec4( ( a + b + c + d ) * 0.125 + ( k( vec2( -2, 0 ) ) + k( vec2( 2, 0 ) ) + k( vec2( 0, 2 ) ) + k( vec2( 0, -2 ) ) ) * 0.125, 1.0 );
      #endif
      }`); this.m.down1 = this.m.down.clone(); this.m.down1.uniforms = this.u; this.m.down1.defines = { FIRST: 1 };
    M('up', `uniform sampler2D tC, tB; uniform vec2 px; in vec2 uv0; void main() { vec3 s = vec3( 0.0 ); for ( int x = -1; x < 2; x ++ ) for ( int y = -1; y < 2; y ++ ) s += texture( tC, uv0 + vec2( x, y ) * px ).rgb * ( x == 0 ? 2.0 : 1.0 ) * ( y == 0 ? 2.0 : 1.0 ); o = vec4( texture( tB, uv0 ).rgb + s / 16.0 * 0.92, 1.0 ); }`);
    M('expo', `uniform sampler2D tC, tE; uniform float dt; in vec2 uv0; void main() { float s = 0.0, w = 0.0; for ( int x = 0; x < 9; x ++ ) for ( int y = 0; y < 7; y ++ ) { vec2 u = ( vec2( x, y ) + 0.5 ) / vec2( 9.0, 7.0 ); float k = 1.0 - 0.7 * length( u - vec2( 0.5, 0.42 ) ) * 1.4; s += log( dot( texture( tC, u ).rgb, vec3( 0.2126, 0.7152, 0.0722 ) ) + 1e-3 ) * k; w += k; } float v = exp( s / w ), p = texelFetch( tE, ivec2( 0 ), 0 ).r; o = vec4( dt > 0.9 || !( p > 0.0 ) ? v : mix( p, v, 1.0 - exp( - dt * 1.3 ) ), 0.0, 0.0, 1.0 ); }`);
    M('comp', `${REC} uniform sampler2D tC, tA, tB, tE; uniform vec4 fog, air, look; uniform float expo, glow, lift; uniform vec3 toneS, toneH, wb; uniform vec2 px; ${SKYFN}
      const vec3 LW = vec3( 0.2126, 0.7152, 0.0722 );
      // 胶片曲线（AgX 基底）：高光柔和收进奶油色、不串色；look 控制反差
      vec3 film( vec3 c, float k ) { const mat3 A = mat3( 0.842479062253094, 0.0423282422610123, 0.0423756549057051, 0.0784335999999992, 0.878468636469772, 0.0784336, 0.0792237451477643, 0.0791661274605434, 0.879142973793104 ), I = mat3( 1.19687900512017, -0.0528968517574562, -0.0529716355144438, -0.0980208811401368, 1.15190312990417, -0.0980434501171241, -0.0990297440797205, -0.0989611768448433, 1.15107367264116 );
        c = A * max( c, vec3( 1e-6 ) ); c = clamp( ( log2( c ) + 12.47393 ) / 16.5, 0.0, 1.0 ); vec3 x2 = c * c, x4 = x2 * x2; c = 15.5 * x4 * x2 - 40.14 * x4 * c + 31.96 * x4 - 6.868 * x2 * c + 0.4298 * x2 + 0.1191 * c - 0.00232; c = max( c, vec3( 0.0 ) ); float l = dot( c, LW ); c = pow( c, vec3( k ) ); return clamp( I * c, 0.0, 1.0 ); }
      void main() { vec3 c = texture( tC, uv0 ).rgb; float d = texture( tD, uv0 ).r; vec3 p = vpos( uv0, d ), w = ( iV * vec4( p, 1.0 ) ).xyz, e = iV[ 3 ].xyz, r = w - e; float L = length( r ); r /= L; vec4 av = vec4( 1.0, 0.0, 0.0, 1.0 );
        #ifdef HALF
        { float z = lz( d ), wt = 0.0; av = vec4( 0.0 ); vec2 hp = px * 2.0, b = ( floor( uv0 / hp - 0.5 ) + 0.5 ) * hp, f = ( uv0 - b ) / hp; for ( int i = 0; i < 4; i ++ ) { vec2 k = vec2( i & 1, i >> 1 ); vec4 t = texture( tA, b + k * hp ); float g = ( k.x > 0.5 ? f.x : 1.0 - f.x ) * ( k.y > 0.5 ? f.y : 1.0 - f.y ) / ( 0.02 + abs( min( z, 300.0 ) - t.b * 300.0 ) / z ) + 1e-4; av += t * g; wt += g; } av /= wt; }
        #endif
        float cz = dot( r, uSD ), ph = 0.042 + 0.0459 / pow( 1.4225 - 1.3 * cz, 1.5 ); bool sk = d >= 1.0; float w1_ = air.y - air.x, xa = clamp( ( L - air.x ) / w1_, 0.0, 1.0 ), Le = ( xa * xa * xa - 0.5 * xa * xa * xa * xa ) * w1_ + max( L - air.y, 0.0 ), hd = min( Le, 3000.0 ); { float k = fog.y * r.y * hd; hd *= exp( - fog.y * e.y ) * ( abs( k ) > 1e-3 ? ( 1.0 - exp( - k ) ) / k : 1.0 ); } float T = exp( - hd * fog.x );
        if ( ! sk ) { float a = av.r, l = dot( c, LW ); vec3 al = clamp( c / ( l * 2.2 + 0.02 ), 0.1, 0.75 ); c *= max( vec3( a ), ( ( ( 2.0404 * al - 0.3324 ) * a - 4.7951 * al + 0.6417 ) * a + 2.7552 * al + 0.6903 ) * a ); // 多次反弹的遮蔽：暗角带物体自身颜色
          vec3 fc = skyL( normalize( vec3( r.x, 0.12, r.z ) ) ); c = mix( fc * fog.w, c, vec3( T, pow( T, 1.1 ), pow( T, 1.28 ) ) ); }
        #ifdef VOL
        float bd = min( hd, 300.0 - 0.5 * ( air.x + air.y ) ); vec3 inS = uSE * ( av.g + max( exp( - bd * fog.x ) - T, 0.0 ) * 0.8 * min( ph, 0.14 ) );
        #else
        vec3 inS = uSE * ( 1.0 - T ) * 0.72 * min( ph, 0.14 );
        #endif
        c += inS * fog.z * ( sk ? vec3( 0.22, 0.17, 0.10 ) : vec3( 1.0, 0.94, 0.82 ) );
        float L0 = texelFetch( tE, ivec2( 0 ), 0 ).r, ex = expo * clamp( pow( 0.42 / max( L0, 0.01 ), 0.5 ), 0.45, 2.6 ); c *= sk ? vec3( air.w ) : wb; c *= ex;
        vec3 bm = texture( tB, uv0 ).rgb * 0.17 * ex; { float bl = dot( bm, LW ); c += bm * smoothstep( 0.35, 1.6, bl ) * vec3( 1.06, 1.0, 0.86 ) * glow; } // 光晕只取高光
        c = film( c, look.x ); // 之后为显示域
        { float l = dot( c, LW ), mx = max( c.r, max( c.g, c.b ) ), s = look.y * mix( look.z, 1.0, smoothstep( 0.04, 0.38, l ) ); float bl = clamp( ( c.b - max( c.r, c.g * 0.92 ) ) / ( mx + 0.02 ) * 4.0, 0.0, 1.0 ), gr = clamp( ( c.g - max( c.r, c.b ) ) / ( mx + 0.02 ) * 5.0, 0.0, 1.0 ); s *= mix( 1.0, look.w, bl ) * mix( 1.0, 0.72, gr ); c = max( l + s * ( c - l ), 0.0 ); c = mix( c, c.grb * vec3( 1.12, 0.9, 1.0 ), gr * 0.10 ); // 蓝、绿收敛，绿略偏橄榄
          c *= mix( toneS, toneH, smoothstep( 0.05, 0.75, l ) ); c = ( c - air.z ) / ( 1.0 - air.z ); c = clamp( c + lift * vec3( 1.0, 0.92, 0.82 ) * ( 1.0 - c ) * ( 1.0 - c ), 0.0, 1.0 ); }
        o = vec4( c, dot( c, vec3( 0.299, 0.587, 0.114 ) ) ); }`, { HALF: 1 });
    // 时间性抗锯齿：显示域里做，历史颜色按邻域均值±方差裁剪
    M('taa', `${REC} uniform sampler2D tC, tH; uniform mat4 pVP; uniform vec2 px, jit; uniform float reset, near1;
      vec3 yc( vec3 c ) { return vec3( dot( c, vec3( 0.25, 0.5, 0.25 ) ), dot( c, vec3( 0.5, 0.0, -0.5 ) ), dot( c, vec3( -0.25, 0.5, -0.25 ) ) ); } vec3 cy( vec3 c ) { return vec3( c.x + c.y - c.z, c.x + c.z, c.x - c.y - c.z ); }
      vec3 cat( vec2 u ) { vec2 s = u / px, t1 = floor( s - 0.5 ) + 0.5, f = s - t1, w0 = f * ( -0.5 + f * ( 1.0 - 0.5 * f ) ), w1 = 1.0 + f * f * ( -2.5 + 1.5 * f ), w2 = f * ( 0.5 + f * ( 2.0 - 1.5 * f ) ), w3 = f * f * ( -0.5 + 0.5 * f ), w12 = w1 + w2, p0 = ( t1 - 1.0 ) * px, p3 = ( t1 + 2.0 ) * px, p12 = ( t1 + w2 / w12 ) * px; vec4 r = vec4( texture( tH, vec2( p12.x, p0.y ) ).rgb, 1.0 ) * w12.x * w0.y + vec4( texture( tH, vec2( p0.x, p12.y ) ).rgb, 1.0 ) * w0.x * w12.y + vec4( texture( tH, p12 ).rgb, 1.0 ) * w12.x * w12.y + vec4( texture( tH, vec2( p3.x, p12.y ) ).rgb, 1.0 ) * w3.x * w12.y + vec4( texture( tH, vec2( p12.x, p3.y ) ).rgb, 1.0 ) * w12.x * w3.y; return max( r.rgb / r.a, 0.0 ); }
      void main() { ivec2 ic = ivec2( gl_FragCoord.xy ), mxI = textureSize( tC, 0 ) - 1; vec3 m1 = vec3( 0.0 ), m2 = vec3( 0.0 ), cur = vec3( 0.0 ); float ws = 0.0, dm = 2.0; ivec2 bi = ivec2( 0 );
        for ( int y = -1; y < 2; y ++ ) for ( int x = -1; x < 2; x ++ ) { ivec2 q = clamp( ic + ivec2( x, y ), ivec2( 0 ), mxI ); vec3 c = yc( texelFetch( tC, q, 0 ).rgb ); m1 += c; m2 += c * c; vec2 dl = vec2( x, y ) - jit; float g = exp( -2.29 * dot( dl, dl ) ); cur += c * g; ws += g; float d = texelFetch( tD, q, 0 ).r; if ( d < dm ) { dm = d; bi = ivec2( x, y ); } }
        cur /= ws; m1 /= 9.0; vec3 sg = sqrt( max( m2 / 9.0 - m1 * m1, 0.0 ) ); vec2 bu = uv0 + vec2( bi ) * px; vec4 wp = iV * vec4( vpos( bu, dm ), 1.0 ), pc = pVP * wp; vec2 hu = uv0 + ( pc.xy / pc.w * 0.5 + 0.5 - ( bu - jit * px ) ); if ( near1 > 0.0 && lz( dm ) < near1 ) hu = uv0;
        float a = 0.07; if ( reset > 0.5 || hu.x < 0.0 || hu.y < 0.0 || hu.x > 1.0 || hu.y > 1.0 ) { o = vec4( cy( cur ), 1.0 ); return; }
        vec3 h = yc( cat( hu ) ), e = sg * 1.25 + 0.004, k = abs( h - m1 ) / e; float mk = max( k.x, max( k.y, k.z ) ); if ( mk > 1.0 ) h = m1 + ( h - m1 ) / mk; a = mix( a, 0.16, clamp( length( ( hu - uv0 ) / px ) / 24.0, 0.0, 1.0 ) ); o = vec4( max( cy( mix( h, cur, a ) ), 0.0 ), 1.0 ); }`);
    M('acc', `uniform sampler2D tC, tH; uniform float reset; in vec2 uv0; void main() { ivec2 i = ivec2( gl_FragCoord.xy ); o = vec4( mix( texelFetch( tH, i, 0 ).rgb, texelFetch( tC, i, 0 ).rgb, reset ), 1.0 ); }`);
    M('out', `uniform sampler2D tC; uniform vec2 px; uniform float frame; in vec2 uv0;
      void main() { vec3 m = texture( tC, uv0 ).rgb, n = texture( tC, uv0 + vec2( 0.0, px.y ) ).rgb, s = texture( tC, uv0 - vec2( 0.0, px.y ) ).rgb, e = texture( tC, uv0 + vec2( px.x, 0.0 ) ).rgb, w = texture( tC, uv0 - vec2( px.x, 0.0 ) ).rgb, lo = min( m, min( min( n, s ), min( e, w ) ) ), hi = max( m, max( max( n, s ), max( e, w ) ) );
        vec3 c = clamp( m + ( m * 4.0 - n - s - e - w ) * SHARP, lo, hi ); vec2 q = uv0 - 0.5; float v = 1.0 - 0.30 * smoothstep( 0.12, 0.85, dot( q, q ) * 1.6 ); c *= mix( vec3( v ), vec3( 1.0 ), 0.25 * c ); vec2 g = gl_FragCoord.xy + 17.0 * mod( frame, 61.0 ); float z = fract( 52.98 * fract( dot( g, vec2( 0.0671, 0.00584 ) ) ) ) + fract( 52.98 * fract( dot( g.yx + 41.0, vec2( 0.0671, 0.00584 ) ) ) ) - 1.0; c += z * ( 1.0 / 255.0 + 0.010 * ( 1.0 - c ) * smoothstep( 0.0, 0.2, c ) ); o = vec4( c, 1.0 ); }`, { SHARP: '0.10' });
    for (let i = 0; i < 2; i++) this.ex.push(new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false }));
  }
  size(w: number, h: number) {
    this.w = w; this.h = h; for (const t of [this.main, ...this.ao, ...this.bl, this.ldr, ...this.his]) { t?.depthTexture?.dispose(); t?.dispose(); } const hf = { type: THREE.HalfFloatType, depthBuffer: false } as THREE.RenderTargetOptions;
    this.main = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: this.opt.msaa }); this.main.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); const a = Math.ceil(w / 2), b = Math.ceil(h / 2); this.ao = [0, 1].map(() => new THREE.WebGLRenderTarget(a, b, { ...hf, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter })); this.bl = []; let x = a, y = b; for (let i = 0; i < 7 && y > 5; i++) { this.bl.push(new THREE.WebGLRenderTarget(x, y, hf), new THREE.WebGLRenderTarget(x, y, hf)); x = Math.ceil(x / 2); y = Math.ceil(y / 2); } this.ldr = new THREE.WebGLRenderTarget(w, h, hf); this.his = [0, 1].map(() => new THREE.WebGLRenderTarget(w, h, hf)); this.first = true;
    this.m.ao.defines = { ...(this.opt.ao ? { AO: 1 } : {}), ...(this.opt.vol ? { VOL: 1 } : {}) }; this.m.comp.defines = { ...(this.opt.ao || this.opt.vol ? { HALF: 1 } : {}), ...(this.opt.vol ? { VOL: 1 } : {}) }; this.m.ao.needsUpdate = this.m.comp.needsUpdate = true;
  }
  pass(k: string, t: THREE.WebGLRenderTarget | null) { this.q.material = this.m[k]; this.r.setRenderTarget(t); this.r.render(this.sc, this.cam); }
  /** acc>0：静止画面逐帧平均（截图用），值为已累积的帧数+1 */
  render(scene: THREE.Scene, cam: THREE.PerspectiveCamera, sh: SunShadow, dt: number, acc = 0) {
    const u = this.u, r = this.r, taa = this.opt.taa, P0 = cam.projectionMatrix, e = P0.elements, j = taa ? HAL[this.n++ % 16] : [0, 0], e8 = e[8], e9 = e[9]; FR.value = taa ? this.n % 64 : 0;
    const vp = new THREE.Matrix4().multiplyMatrices(P0, cam.matrixWorldInverse); // 不含抖动的观察投影，供下一帧重投影
    e[8] += 2 * j[0] / this.w; e[9] += 2 * j[1] / this.h; cam.projectionMatrixInverse.copy(P0).invert(); u.jit.value.set(-j[0], -j[1]);
    r.setRenderTarget(this.main); r.clear(); r.render(scene, cam); const info = { calls: r.info.render.calls, tris: r.info.render.triangles };
    const sm = (sh as any).map?.depthTexture; u.tS.value = sm ?? null; sh.mats.forEach((m, i) => { u.sM.value[i].copy(m); u.cD.value[i].copy(sh._cascadeData[i]); }); u.tD.value = this.main.depthTexture; u.iP.value.copy(cam.projectionMatrixInverse); u.P.value.copy(P0); u.iV.value.copy(cam.matrixWorld); u.nf.value.set(cam.near, cam.far); u.dt.value = this.first ? 1 : dt; u.frame.value = taa ? this.n : 0;
    e[8] = e8; e[9] = e9; cam.projectionMatrixInverse.copy(P0).invert();
    if (this.opt.ao || this.opt.vol) { const vol = this.opt.vol && !!sm; if (!!this.m.ao.defines.VOL !== vol) { vol ? this.m.ao.defines.VOL = 1 : delete this.m.ao.defines.VOL; this.m.ao.needsUpdate = true; vol ? this.m.comp.defines.VOL = 1 : delete this.m.comp.defines.VOL; this.m.comp.needsUpdate = true; } u.px.value.set(1 / this.w, 1 / this.h); this.pass('ao', this.ao[0]); const a = this.ao[0]; for (let i = 0; i < 2; i++) { u.tA.value = this.ao[i].texture; u.dirB.value.set(i ? 0 : 1 / a.width, i ? 1 / a.height : 0); this.pass('blur', this.ao[1 - i]); } u.tA.value = this.ao[0].texture; }
    const B = this.bl, n = B.length / 2; let s: THREE.WebGLRenderTarget = this.main; for (let i = 0; i < n; i++) { u.tC.value = s.texture; u.px.value.set((i ? 1 : .5) / s.width, (i ? 1 : .5) / s.height); this.pass(i ? 'down' : 'down1', B[i * 2]); s = B[i * 2]; }
    u.tC.value = B[Math.min(4, n * 1) * 2 - 2].texture; u.tE.value = this.ex[1].texture; this.pass('expo', this.ex[0]); this.ex.reverse(); u.tE.value = this.ex[1].texture;
    s = B[(n - 1) * 2]; for (let i = n - 2; i >= 0; i--) { u.tC.value = s.texture; u.tB.value = B[i * 2].texture; u.px.value.set(1 / s.width, 1 / s.height); this.pass('up', B[i * 2 + 1]); s = B[i * 2 + 1]; }
    u.tC.value = this.main.texture; u.tB.value = s.texture; u.px.value.set(1 / this.w, 1 / this.h); this.pass('comp', this.ldr); let fin = this.ldr;
    if (taa) { u.tC.value = this.ldr.texture; u.tH.value = this.his[1].texture; u.pVP.value.copy(this.pv); u.near1.value = this.near1 ? 1.9 : 0; u.reset.value = acc ? 1 / acc : this.first ? 1 : 0; this.pass(acc ? 'acc' : 'taa', this.his[0]); this.his.reverse(); fin = this.his[1]; }
    this.pv.copy(vp); u.tC.value = fin.texture; this.pass('out', null); this.first = false; return info;
  }
}
