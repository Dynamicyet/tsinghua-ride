// 4 级级联阴影：沿用 three 的 SunLight 着色器路径，把级数、按米计的半影和偏移换成自己的实现
import * as THREE from 'three';
export const N = 4;
export const FR = { value: 0 }, SOFT = { value: 1 }; // 帧号（抖动采样用）、是否按遮挡距离变软
const C = THREE.ShaderChunk as any;
C.shadowmap_pars_fragment = C.shadowmap_pars_fragment
  .replace('#define SUN_LIGHT_CASCADES 2', `#define SUN_LIGHT_CASCADES ${N}`)
  .replace('vec4( vSunShadowWorldPosition.xyz + vSunShadowWorldNormal * sunLightShadow.shadowNormalBias, 1.0 )', 'vec4( vSunShadowWorldPosition.xyz, 1.0 )')
  .replace(/float cascadeShadow = getShadow\([\s\S]*?\);\s*shadow = mix/, `
    // cascade.w = 该级一个像素对应的米数；半影按米给，近处柔、远处不糊
    vec4 sp = shadowWorldPosition; sp.xyz += vSunShadowWorldNormal * cascade.w * 1.6;
    float cascadeShadow = sunPCF( shadowMap, sunShadowMatrix[ cascadeOffset + i ] * sp, sunLightShadow.shadowRadius, cascade.w, sunLightShadow.shadowMapSize.x, sunLightShadow.shadowBias );
    shadow = mix`)
  .replace(/#if NUM_SUN_LIGHT_SHADOWS > 0\s*float getSunShadow\(/, `#if NUM_SUN_LIGHT_SHADOWS > 0
uniform float uFr, uSoft;
    // 半影随遮挡物距离变宽：先探两档距离(>2 m、>8 m)上有没有遮挡，再决定模糊半径（米）
    float sunPCF( sampler2DShadow m, vec4 c, float rs, float mpt, float ms, float bias ) {
      if ( c.z >= 1.0 || c.z <= 0.0 ) return 1.0; float size = ms * 2.0, zm = 1.0 / ( mpt * ms + 319.0 ), phi = fract( 52.9829189 * fract( dot( gl_FragCoord.xy + 5.588238 * uFr, vec2( 0.06711056, 0.00583715 ) ) ) ) * PI2, s = 0.0, r = 0.032 * rs;
      #ifdef CHEAP_SH
      r = clamp( 0.09 * rs / mpt, 1.1, 14.0 ) / size; for ( int j = 0; j < 4; j ++ ) s += texture( m, vec3( c.xy + vogelDiskSample( j, 4, phi ) * r, c.z + bias ) ); return s * 0.25;
      #endif
      if ( uSoft > 0.5 && mpt < 0.12 ) { float a = 0.0, b = 0.0, R = min( 0.45 / mpt, 40.0 ) / size; for ( int j = 0; j < 5; j ++ ) { vec2 q = c.xy + vogelDiskSample( j, 5, phi + 1.3 ) * R; a += 1.0 - texture( m, vec3( q, c.z - 2.0 * zm ) ); b += 1.0 - texture( m, vec3( q, c.z - 8.0 * zm ) ); } r = rs * ( 0.022 + 0.055 * a * 0.2 + 0.13 * b * 0.2 ); }
      r = clamp( r / mpt, 1.1, 26.0 ) / size;
      const int K = 10; for ( int j = 0; j < K; j ++ ) s += texture( m, vec3( c.xy + vogelDiskSample( j, K, phi ) * r, c.z + bias ) );
      return s / float( K );
    }
    float getSunShadow(`);
if (!C.shadowmap_pars_fragment.includes('sunPCF( shadowMap') || !C.shadowmap_pars_fragment.includes('float sunPCF')) throw new Error('阴影着色器补丁失效：three 版本变了');

const c = new THREE.Vector3(), R = new THREE.Matrix4(), Ri = new THREE.Matrix4(), up = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3();
export class SunShadow extends (THREE as any).LightShadow {
  splits = [0.1, 11, 42, 150, 620]; cams: THREE.OrthographicCamera[] = []; mats: THREE.Matrix4[] = []; frs: THREE.Frustum[] = []; _cascadeData: THREE.Vector4[] = []; isSunLightShadow = true;
  constructor() {
    super(new THREE.OrthographicCamera(-5, 5, 5, -5, 0.5, 500)); const t = this as any; t._viewportCount = N; t._frameExtents.set(2, 2); t._viewports.length = 0;
    for (let i = 0; i < N; i++) { this.cams.push(new THREE.OrthographicCamera()); this.cams[i].userData.i = i; this.mats.push(new THREE.Matrix4()); this.frs.push(new THREE.Frustum()); this._cascadeData.push(new THREE.Vector4()); t._viewports.push(new THREE.Vector4(i % 2, i >> 1, 1, 1)); }
  }
  getCamera(i = 0) { return this.cams[i]; } getMatrix(i = 0) { return this.mats[i]; } getFrustum(i = 0) { return this.frs[i]; }
  updateMatrices(light: THREE.Object3D, cam: THREE.PerspectiveCamera) {
    if (!cam) return; const t = this as any, size = t.mapSize.x; d.copy(light.position).normalize();
    R.lookAt(d, c.set(0, 0, 0), up); Ri.copy(R).transpose(); const th = Math.tan(cam.fov * Math.PI / 360) / cam.zoom, tw = th * cam.aspect;
    for (let i = 0; i < N; i++) {
      const n = i ? this.splits[i] * 0.9 : 0.05, f = this.splits[i + 1];
      // 视锥切片的外接球：半径只取决于切片，相机转动时阴影不闪
      const k = 1 + tw * tw + th * th, zc = Math.min(f, 0.5 * (n + f) * k), rad = Math.ceil(Math.sqrt((f - zc) ** 2 + (tw * tw + th * th) * f * f) * 8) / 8;
      c.set(0, 0, -zc).applyMatrix4(cam.matrixWorld).applyMatrix4(Ri); const tx = 2 * rad / size;
      c.x = Math.round(c.x / tx) * tx; c.y = Math.round(c.y / tx) * tx; const back = 260; c.z += rad + back; c.applyMatrix4(R);
      const o = this.cams[i]; o.position.copy(c); o.quaternion.setFromRotationMatrix(R); const inset = 1 - 2 * 16 / size;
      o.left = -rad / inset; o.right = rad / inset; o.top = rad / inset; o.bottom = -rad / inset; o.near = 0.5; o.far = 2 * rad + back + 60; o.updateProjectionMatrix(); o.updateMatrixWorld();
      this._cascadeData[i].set(i ? n : -1e10, f, f * (i === N - 1 ? 0.9 : 0.92), 2 * rad / inset / size);
      t._updateMatrix(o, this.mats[i], this.frs[i], t._viewports[i]);
    }
  }
}
export class Sun extends THREE.Light {
  isSunLight = true; constructor() { super(0xffffff, 1); (this as any).type = 'SunLight'; (this as any).shadow = new SunShadow(); }
}
/** 只在部分级联里投影，减少重复绘制 */
export function castIn(m: THREE.InstancedMesh, ok: (c: number) => boolean) { let n = 0; m.onBeforeShadow = ((_r: any, _o: any, _c: any, s: any) => { n = m.count; if (!ok(s.userData.i ?? 0)) m.count = 0; }) as any; m.onAfterShadow = (() => { m.count = n; }) as any; }

/** 普通网格按级联换索引范围：f(级联) 返回 [起点,数量]，数量 0 = 不投影 */
export function castRange(m: THREE.Mesh, f: (c: number) => [number, number]) { const d = m.geometry.drawRange; let a = 0, b = 0; m.onBeforeShadow = ((_r: any, _o: any, _c: any, s: any) => { a = d.start; b = d.count; const q = f(s.userData.i ?? 0); d.start = q[0]; d.count = q[1]; }) as any; m.onAfterShadow = (() => { d.start = a; d.count = b; }) as any; }
