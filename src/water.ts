import * as THREE from 'three';
import { arr } from './data';
import { WATER_Y } from './ground';
import { SKYFN, SKY } from './sky';
import { PARS, U } from './materials';
export class Water {
  rt: THREE.WebGLRenderTarget; cam = new THREE.PerspectiveCamera(); mesh: THREE.Mesh; mat: THREE.ShaderMaterial; tm = new THREE.Matrix4(); pts: number[][] = []; on = true; active = false;
  constructor(grp: THREE.Object3D) {
    const v = arr('wv'), i = arr<Uint32Array>('wi'), n = v.length / 2, p = new Float32Array(n * 3); for (let k = 0; k < n; k++) { p[k * 3] = v[k * 2]; p[k * 3 + 1] = WATER_Y; p[k * 3 + 2] = -v[k * 2 + 1]; if (k % 3 === 0) this.pts.push([v[k * 2], v[k * 2 + 1]]); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setIndex(new THREE.BufferAttribute(i, 1));
    this.rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    this.mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { ...U, ...SKY, tR: { value: this.rt.texture }, tm: { value: this.tm }, ice: { value: 0 }, on: { value: 1 } }, vertexShader: 'out vec3 w; out vec4 c; uniform mat4 tm; void main() { w = position; c = tm * vec4( position, 1.0 ); gl_Position = projectionMatrix * viewMatrix * vec4( position, 1.0 ); }',
      fragmentShader: `precision highp float; in vec3 w; in vec4 c; out vec4 o; uniform sampler2D tR; uniform float ice, on; ${PARS} ${SKYFN}
      vec2 rip( vec2 p, float t ) { float e = 0.35; vec2 g = vec2( 0.0 ); for ( int i = 0; i < 4; i ++ ) { float f = 0.055 * pow( 2.1, float( i ) ), s = 0.9 / pow( 1.6, float( i ) ); mat2 m = mat2( cos( float( i ) * 1.3 ), sin( float( i ) * 1.3 ), - sin( float( i ) * 1.3 ), cos( float( i ) * 1.3 ) ); vec2 q = m * p * f + t * vec2( 0.011, 0.007 ) * float( i + 1 ); float d = 0.005 * float( i + 1 ), a = texture( uNoise, q ).r; g += transpose( m ) * vec2( texture( uNoise, q + vec2( d, 0.0 ) ).r - a, texture( uNoise, q + vec2( 0.0, d ) ).r - a ) / d * s * 0.0085; } return g; }
      void main() { vec3 V = normalize( cameraPosition - w ); float dist = length( cameraPosition - w ); vec2 g = rip( w.xz, uTime ) * ( 1.0 - ice ) * uWind * 2.0; g *= 1.0 / ( 1.0 + dist * 0.012 ); vec3 n = normalize( vec3( g.x, 1.0, g.y ) ); float nv = max( dot( n, V ), 0.02 ), F = 0.02 + 0.98 * pow( 1.0 - nv, 5.0 ); vec2 u = c.xy / c.w; vec3 r = reflect( - V, n ); r.y = abs( r.y );
        vec3 refl = on > 0.5 ? textureLod( tR, clamp( u + g * vec2( 0.55, 0.9 ) * 0.6, 0.001, 0.999 ), ice * 3.0 + 0.4 ).rgb : skyL( r );
        GI gi = sampleGI( vec3( w.x, 0.6, w.z ) ); vec3 amb = skyL( vec3( 0.0, 1.0, 0.0 ) ) * 1.2 * giOcc( gi, vec3( 0.0, 1.0, 0.0 ) ) + giBounce( gi, vec3( 0.0, 1.0, 0.0 ) ) + uSE * uSD.y * 0.12; vec3 deep = vec3( 0.035, 0.05, 0.032 ) * amb * 1.6;
        float sp = pow( max( dot( r, uSD ), 0.0 ), 900.0 ) * step( 0.1, uSE.x ); vec3 col = mix( deep, refl, F ) + uSE * sp * 1.2; vec3 ic = vec3( 0.72, 0.77, 0.8 ) * amb * ( 0.7 + 0.5 * texture( uNoise, w.xz * 0.06 ).r ); col = mix( col, mix( ic, refl, F * 0.7 ), ice * ( 0.55 + 0.45 * smoothstep( 0.35, 0.6, texture( uNoise, w.xz * 0.023 ).r ) ) ); o = vec4( col, 1.0 ); }` });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; grp.add(this.mesh);
  }
  render(r: THREE.WebGLRenderer, scene: THREE.Scene, cam: THREE.PerspectiveCamera, w: number, h: number, sun: any, hide: THREE.Object3D[]) {
    const near = this.pts.some(p => Math.hypot(p[0] - cam.position.x, p[1] + cam.position.z) < 160); this.active = this.on && near && cam.position.y > WATER_Y; this.mat.uniforms.on.value = this.active ? 1 : 0; if (!this.active) return; if (this.rt.width !== w || this.rt.height !== h) this.rt.setSize(w, h);
    const c = this.cam; c.copy(cam, false); c.matrixAutoUpdate = false; const M = new THREE.Matrix4().set(1, 0, 0, 0, 0, -1, 0, 2 * WATER_Y, 0, 0, 1, 0, 0, 0, 0, 1); cam.updateMatrixWorld(); c.matrixWorld.multiplyMatrices(M, cam.matrixWorld).multiply(new THREE.Matrix4().makeScale(1, -1, 1)); c.matrix.copy(c.matrixWorld); c.matrixWorldInverse.copy(c.matrixWorld).invert(); (c as any).matrixWorldAutoUpdate = false; c.projectionMatrix.copy(cam.projectionMatrix);
    // 斜近裁剪面，只保留水面以上
    const pl = new THREE.Plane(new THREE.Vector3(0, 1, 0), -WATER_Y + .02).applyMatrix4(c.matrixWorldInverse), cp = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), e = c.projectionMatrix.elements, q = new THREE.Vector4((Math.sign(cp.x) + e[8]) / e[0], (Math.sign(cp.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); cp.multiplyScalar(2 / cp.dot(q)); e[2] = cp.x; e[6] = cp.y; e[10] = cp.z + 1; e[14] = cp.w; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    this.tm.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    const vs = hide.map(o => o.visible); hide.forEach(o => o.visible = false); this.mesh.visible = false; const au = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.setRenderTarget(this.rt); r.clear(); r.render(scene, c); r.shadowMap.autoUpdate = au; this.mesh.visible = true; hide.forEach((o, i) => o.visible = vs[i]); void sun;
  }
}
