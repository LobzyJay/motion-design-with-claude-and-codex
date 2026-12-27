// The film itself. This demo: a tower is drawn in lines, turns solid, then six late floors drop on top.
// Replace the contents of buildScene; keep the shape: build once, return update(t).
import { LineSegments2 } from "three/addons/lines/LineSegments2.js";
import { LineSegmentsGeometry } from "three/addons/lines/LineSegmentsGeometry.js";
import { LineMaterial } from "three/addons/lines/LineMaterial.js";
import { path, smooth, easeOut, easeIn, rand } from "./engine.js";

const FLOOR = 3.5, PLANNED = 12;

export async function buildScene(engine, film, time) {
  const { THREE, scene, setCamera, look } = engine;
  const drops = time.events.late_floors;             // the same times the sound effects use
  const haze = new THREE.Color(0.075, 0.04, 0.058);   // sky and fog share one colour, so the horizon melts instead of cutting
  scene.background = haze; scene.fog = new THREE.Fog(haze, 140, 620);

  const sun = new THREE.DirectionalLight(new THREE.Color(1, 0.72, 0.48), 4.2);
  sun.position.set(90, 110, 80); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -110, right: 110, top: 110, bottom: -110, near: 1, far: 400 });
  sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.05;
  scene.add(sun, new THREE.HemisphereLight(new THREE.Color(0.35, 0.42, 0.75), new THREE.Color(0.12, 0.06, 0.05), 1.5));

  const ground = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.MeshStandardMaterial({ color: 0x2a1c22, roughness: 0.95 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  // city blocks, seeded so every run and every size gets the same city
  const N = 260, box = new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0);
  const city = new THREE.InstancedMesh(box, new THREE.MeshStandardMaterial({ color: 0x4a3a44, roughness: 0.9 }), N);
  const m = new THREE.Matrix4(), qn = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    const a = rand(i) * 6.283;
    const onCameraSide = Math.cos(a - 0.85) > 0.2;    // keep the camera's own path clear of buildings
    const d = (onCameraSide ? 210 : 75) + rand(i + 500) * 400;
    m.compose(P.set(Math.cos(a) * d, 0, Math.sin(a) * d), qn, S.set(12 + rand(i + 900) * 16, 5 + rand(i + 1300) ** 2 * 32, 12 + rand(i + 1700) * 16));
    city.setMatrixAt(i, m);
  }
  city.castShadow = city.receiveShadow = true; scene.add(city);

  // tower: slab plus set-back glass for every floor
  const total = PLANNED + drops.length;
  const slab = new THREE.MeshStandardMaterial({ roughness: 0.6 }), glass = new THREE.MeshStandardMaterial({ roughness: 0.25, metalness: 0.1 });
  const slabs = new THREE.InstancedMesh(new THREE.BoxGeometry(19, 0.7, 19).translate(0, 0.35, 0), slab, total);
  const rooms = new THREE.InstancedMesh(new THREE.BoxGeometry(17, FLOOR - 0.7, 17).translate(0, 0.7 + (FLOOR - 0.7) / 2, 0), glass, total);
  for (const x of [slabs, rooms]) { x.castShadow = x.receiveShadow = true; x.frustumCulled = false; scene.add(x); }
  const colour = new THREE.Color();
  for (let i = 0; i < total; i++) {
    const late = i >= PLANNED;
    slabs.setColorAt(i, colour.set(late ? 0xe0341c : 0xd9c8b4)); rooms.setColorAt(i, colour.set(late ? 0x9a1f12 : 0x5b6b86));
  }

  // the drawing: floor outlines and mullions as thick lines, cut off at a rising plane
  const pts = [];
  for (let i = 0; i <= PLANNED; i++) {
    const y = i * FLOOR, c = [[-9.5, -9.5], [9.5, -9.5], [9.5, 9.5], [-9.5, 9.5]];
    c.forEach(([x, z], k) => { const [X, Z] = c[(k + 1) % 4]; pts.push(x, y, z, X, y, Z); });
    if (i < PLANNED) for (let j = 0; j <= 4; j++) for (const s of [-8.5, 8.5]) {
      const a = -8.5 + j * 4.25; pts.push(a, y, s, a, y + FLOOR, s, s, y, a, s, y + FLOOR, a);
    }
  }
  const plane = new THREE.Plane(new THREE.Vector3(0, -1, 0), 0);
  const ink = new LineMaterial({ color: new THREE.Color(2.6, 1.5, 0.5), linewidth: 2.4 * (Math.min(engine.canvas.width, engine.canvas.height) / 1080), clippingPlanes: [plane], clipping: true, transparent: true });
  const lines = new LineSegments2(new LineSegmentsGeometry().setPositions(pts), ink);
  lines.frustumCulled = false; scene.add(lines);

  const cam = [
    [0.0, 34, 3, 62, 0, 10, 0, 50, -3],
    [2.2, 58, 14, 60, 0, 20, 0, 50, 1],
    [4.6, 74, 40, 42, 0, 26, 0, 48, 0],
    [6.6, 70, 66, 56, 0, 42, 0, 50, 0],
    [9.0, 52, 78, 92, 0, 44, 0, 46, 2],
  ];

  return function update(t) {
    const drawn = easeOut(t, 0.1, 1.7, 2) * (PLANNED * FLOOR + 1);
    plane.constant = drawn;
    ink.opacity = 1 - smooth(t, 3.0, 4.2);
    lines.visible = ink.opacity > 0.01;
    for (let i = 0; i < total; i++) {
      let y = i * FLOOR, size = 1;
      if (i < PLANNED) {                              // planned floors turn solid from the ground up
        const at = 1.7 + i * 0.09; size = t < at ? 0 : 1; y += (1 - easeOut(t, at, at + 0.35)) * 6;
      } else {                                        // late floors fall and land exactly on their event time
        const land = drops[i - PLANNED]; size = t < land - 0.4 ? 0 : 1; y += (1 - easeIn(t, land - 0.4, land, 2)) * 55;
      }
      m.makeScale(size, size, size).setPosition(0, y, 0);
      slabs.setMatrixAt(i, m); rooms.setMatrixAt(i, m);
    }
    slabs.instanceMatrix.needsUpdate = rooms.instanceMatrix.needsUpdate = true;

    const k = path(cam, t);
    let hit = 0; for (const d of drops) if (t > d) hit += Math.exp(-(t - d) * 11);
    k[5] += Math.sin(t * 97) * hit * 0.35;            // the camera feels every landing
    k[4] += Math.cos(t * 83) * hit * 0.22;
    setCamera(k);
    look.fade = smooth(t, 7.6, 8.1);
    look.foot = 0.75;
  };
}
