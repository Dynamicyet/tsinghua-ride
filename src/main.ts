// 阶段 0 的工具链测试：把 OSM 楼块按真实坐标拉起来，只渲染一帧。阶段 1 会替换。
import * as THREE from 'three';
import campus from '../data/campus.json';
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
r.setSize(innerWidth, innerHeight); r.shadowMap.enabled = true; r.toneMapping = THREE.AgXToneMapping;
document.body.append(r.domElement);
const s = new THREE.Scene(); s.background = new THREE.Color(0xbfd3e6);
const cam = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 1, 5000);
cam.position.set(60, 190, 260); cam.lookAt(0, 0, -190); // 从二校门南面上空向北看
s.add(new THREE.HemisphereLight(0xffffff, 0x887766, 1.5));
const sun = new THREE.DirectionalLight(0xffe0b0, 3); sun.position.set(-300, 250, 150); sun.target.position.set(0, 0, -200);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -350, right: 350, top: 350, bottom: -350, far: 1200 }); s.add(sun, sun.target);
const g = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x9aa58a }));
g.receiveShadow = true; s.add(g);
const m = new THREE.MeshStandardMaterial({ color: 0xc9c2b8 }), hi = new THREE.MeshStandardMaterial({ color: 0xb5452f });
for (const b of campus.buildings) {
  const sh = new THREE.Shape(b.outer.map(([x, y]) => new THREE.Vector2(x, y)));
  for (const h of b.holes as number[][][]) sh.holes.push(new THREE.Path(h.map(([x, y]) => new THREE.Vector2(x, y))));
  // Shape 在 xy 平面、沿 z 拉伸；绕 x 转 -90° 后 (x,y,z)→(x,z,-y)，正好是 东/上/南
  const geo = new THREE.ExtrudeGeometry(sh, { depth: b.h, bevelEnabled: false }).rotateX(-Math.PI / 2);
  const me = new THREE.Mesh(geo, b.name === '大礼堂' ? hi : m); me.castShadow = me.receiveShadow = true; s.add(me);
}
r.render(s, cam);
(window as any).__ready = { calls: r.info.render.calls, triangles: r.info.render.triangles };
