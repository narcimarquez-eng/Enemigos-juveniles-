// Página que abre cada GLB, saca sus fotos y completa la ficha con medidas reales. La maneja catalogar.cjs.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { SkillFx } from '../../src/engine/skillFx';
import { DEMONIOS, ficha } from './datos';

const N = 360, gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }), esc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, 0.05, 200);
gl.setSize(N, N); gl.toneMapping = THREE.ACESFilmicToneMapping; gl.shadowMap.enabled = true; document.body.append(gl.domElement); esc.background = new THREE.Color('#5d6673');
esc.environment = new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment()).texture; esc.environmentIntensity = 0.55;
const sol = new THREE.DirectionalLight('#fff2e0', 3); sol.position.set(4, 7, 6); sol.castShadow = true; sol.shadow.mapSize.set(1024, 1024); sol.shadow.bias = -0.0008; Object.assign(sol.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5 }); esc.add(sol);
const contra = new THREE.DirectionalLight('#8ab0ff', 1.6); contra.position.set(-5, 4, -6); esc.add(contra); const suelo = new THREE.Mesh(new THREE.CircleGeometry(30, 48).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#4a4c54', roughness: 0.95 })); suelo.receiveShadow = true; esc.add(suelo);
const foto = (p: number[], a: number[]) => { cam.position.set(p[0], p[1], p[2]); cam.lookAt(a[0], a[1], a[2]); gl.render(esc, cam); return gl.domElement.toDataURL('image/jpeg', 0.84).split(',')[1]; }, r2 = (n: number) => +n.toFixed(2);
const abre = (d: string) => new GLTFLoader().parseAsync(Uint8Array.from(atob(d), (c) => c.charCodeAt(0)).buffer, ''), tris = (o: THREE.Object3D) => { let t = 0, d = 0; o.traverse((m) => { if (m instanceof THREE.Mesh) { t += m.geometry.index!.count / 3; d++; } }); return [t, d]; };
Object.assign(window, { IDS: Object.keys(DEMONIOS), hacer: async (id: string, a: string, b: string, boca: number[]) => {
  const f = await abre(a), f2 = await abre(b), o = f.scene, mx = new THREE.AnimationMixer(o), clip = (n: string) => f.animations.find((x) => x.name === n)!, e = ficha(id); esc.add(o); o.traverse((m) => { if (m instanceof THREE.Mesh) { m.castShadow = !/fuego/.test(m.name); m.frustumCulled = false; } });
  const pon = (n: string, u: number) => { mx.stopAllAction(); mx.clipAction(clip(n)).play(); mx.setTime(clip(n).duration * u); o.updateMatrixWorld(true); };
  const caja = () => { const c = new THREE.Box3(); o.traverse((m) => { if (m instanceof THREE.SkinnedMesh) { m.computeBoundingBox(); c.union(m.boundingBox!.clone().applyMatrix4(m.matrixWorld)); } }); return c; };
  pon('Idle', 0.02); const c = caja(), s = c.getSize(new THREE.Vector3()), q = c.getCenter(new THREE.Vector3()), k = Math.max(s.y, Math.hypot(s.x, s.z) * 0.8), f1 = foto([q.x + k * 1.35, q.y + k * 0.35, q.z + k * 1.6], q.toArray());
  const problemas: string[] = []; for (const n of ['Idle', 'Walk', 'Run', 'Attack', 'Hit', 'Death', 'SpecialSkill']) for (const g of [f, f2]) if (!g.animations.some((x) => x.name === n)) problemas.push(`falta ${n}`);
  for (const n of ['Idle', 'Walk', 'Run', 'Attack', 'Hit', 'Death']) for (const u of [0.25, 0.6, 0.99]) { pon(n, u); const m = caja(); if (m.min.y < -0.12 * s.y || m.min.y > 0.35 * s.y || m.getSize(new THREE.Vector3()).length() > s.length() * 1.7) problemas.push(`${n}@${u} y=${r2(m.min.y)} t=${r2(m.getSize(new THREE.Vector3()).length() / s.length())}`); }
  const esca = r2(Math.max(0.7, Math.min(1.35, DEMONIOS[id][7].base[4] / 1.7))), fx = new SkillFx({ seconds: e.habilidad.segundos, layers: e.habilidad.capas } as never, new THREE.Vector3(...boca).divideScalar(esca)); fx.group.scale.setScalar(esca); o.add(fx.group); for (let u = 0; u < 0.6; u += 0.01) fx.update(u); pon('SpecialSkill', 0.6); const h = foto([5.6, 3.9, 7.4], [0, s.y * 0.4, 0.8]); fx.dispose(); o.removeFromParent();
  const alc = r2(esca * Math.max(...e.habilidad.capas.map((l) => (l.r ?? 3) + (l.k === 'disc' && l.h ? l.h : 0)))), [t1, d] = tris(o), [t2] = tris(f2.scene), { habilidad: { capas, ...hab }, ...resto } = e;
  return { problemas, foto: f1, hab: h, e: { ...resto, medidasM: { alto: r2(c.max.y), ancho: r2(s.x), fondo: r2(s.z) }, animaciones: f.animations.map((x) => x.name), archivos: { medio: `glb/${e.id}_LOD1.glb`, movil: `glb/${e.id}_LOD2.glb`, foto: `fotos/${e.id}.jpg`, kb: [(a.length * 0.75) >> 10, (b.length * 0.75) >> 10], triangulos: [t1, t2], dibujos: d }, habilidad: { ...hab, alcanceVisualM: alc, origen: boca, escala: esca, capas } } };
} });
document.title = 'listo';
