import * as THREE from 'three';
import { EnemyAppearance } from '../types/enemy';
import { buildJuvenileCrew } from './juvenileCrew';
import { HORDE_A } from './juvenileHordeA';
import { HORDE_B } from './juvenileHordeB';
import { HORDE_C } from './juvenileHordeC';
import { HORDE_D } from './juvenileHordeD';
import { HORDE_E } from './juvenileHordeE';
import { HORDE_F } from './juvenileHordeF';
import {
  PaintFn, PartBuffer, Prim, SculptSpec, SculptedBody, SkinPoint, V3,
  castOnPrims, clamp01, detailNormalMap, eyeGeometry, eyeTexture, fbm3, mirrored, noise3, rng, smooth, tiledCells,
} from './sculptCore';

/** `root` queda fijo al suelo; el resto coincide con los grupos articulados de EnemyRig. */
export const JUVENILE_BONES = ['root', 'body', 'head', 'arm_L', 'arm_R', 'leg_L', 'leg_R', 'tail'] as const;
export type JuvenileBone = (typeof JUVENILE_BONES)[number];

export interface JuvenileSculpt {
  body: SculptedBody;
  extras: Array<{ geometry: THREE.BufferGeometry; material: THREE.MeshPhysicalMaterial }>;
  skin: THREE.MeshPhysicalMaterial;
  paint: PaintFn;
  joints: Record<JuvenileBone, V3>;
  /** Giro Z de los brazos en la pose esculpida y en reposo. */
  armSculptZ: number;
  armRestZ: number;
  /** Punto de agarre respecto al hombro, en la pose esculpida. */
  grip: V3;
  gearScale: number;
  height: number;
  wing: { y: number; z: number; scale: number };
  textures: THREE.Texture[];
}

export const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
export const C = (h: string) => new THREE.Color(h);

const sculpted = new Map<string, SculptedBody>();
/** Esculpir es lo caro y solo depende de la silueta: al cambiar colores o equipo se reutiliza la piel y se repinta. */
export function sculptOnce(ap: EnemyAppearance, spec: SculptSpec): SculptedBody {
  const key = `${ap.archetype}|${ap.hasCrest}|${ap.hasTail}`;
  let body = sculpted.get(key);
  if (!body) {
    if (sculpted.size >= 4) sculpted.delete(sculpted.keys().next().value!);
    body = new SculptedBody(spec);
    sculpted.set(key, body);
  }
  return body;
}

/** Surco de boca trazado sobre la superficie ya esculpida, a partir de una curva en el plano frontal. */
export function carveMouth(prims: Prim[], curve: (t: number) => [number, number], n: number, r: (t: number) => number, reg: number): V3[] {
  const pts: V3[] = [];
  for (let i = 0; i <= n; i++) {
    const [x, y] = curve(i / n);
    pts.push(castOnPrims(prims, [x * 1.35, y, 1.4], [-x * 0.35, 0, -1.4]));
  }
  for (let i = 0; i < n; i++)
    prims.push({ a: pts[i], b: pts[i + 1], ra: r(i / n), rb: r((i + 1) / n), k: 0.014, bone: 'head', reg, sub: true });
  return pts;
}

export function mouthDistance(pts: V3[], x: number, y: number, z: number): number {
  let best = 9;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    const bx = b[0] - a[0], by = b[1] - a[1], bz = b[2] - a[2];
    const h = clamp01(((x - a[0]) * bx + (y - a[1]) * by + (z - a[2]) * bz) / (bx * bx + by * by + bz * bz));
    best = Math.min(best, Math.hypot(x - a[0] - bx * h, y - a[1] - by * h, z - a[2] - bz * h));
  }
  return best;
}

export function fang(buf: PartBuffer, base: V3, len: number, r: number, skin: SkinPoint, lean = 0) {
  buf.sweep({
    pts: [v(base[0], base[1], base[2] - 0.012), v(base[0] + lean * 0.4, base[1] + len * 0.55, base[2] + 0.012), v(base[0] + lean, base[1] + len, base[2] + 0.004)],
    segs: 12, rings: 10, r: (t) => r * Math.sqrt(1 - t * t * 0.985), color: () => C('#fff6e2'), skin,
  });
}

export function toyClaws(buf: PartBuffer, body: SculptedBody, list: Array<{ p: V3; d: V3; r: number; l: number; bone: string }>, col: THREE.Color) {
  for (const c of list)
    for (const s of [1, -1]) {
      const p = v(c.p[0] * s, c.p[1], c.p[2]), d = v(c.d[0] * s, c.d[1], c.d[2]).normalize();
      buf.sweep({
        pts: [p.clone().addScaledVector(d, -c.r), p.clone().addScaledVector(d, c.l * 0.5).add(v(0, c.l * 0.08, 0)), p.clone().addScaledVector(d, c.l)],
        segs: 10, rings: 8, r: (t) => c.r * Math.sqrt(1 - t * t * 0.97), color: () => col, skin: body.rigid(s > 0 ? c.bone : c.bone.replace('_L', '_R')),
      });
    }
}

export const softGrain = () => detailNormalMap((a, b) => smooth(0, 0.4, tiledCells(a, b, 40)[0]) * 0.35, 1.2);

// ============================================================ BRASKO, el dragonzuelo de brasa

function buildBrasko(ap: EnemyAppearance, glow: string): JuvenileSculpt {
  // Zonas: 0 piel · 1 panza/hocico · 2 cejas y marcas · 3 llama · 4 boca
  const joints: JuvenileSculpt['joints'] = {
    root: [0, 0, 0], body: [0, 0, 0], head: [0, 0.98, 0], arm_L: [0.2, 0.84, 0], arm_R: [-0.2, 0.84, 0],
    leg_L: [0.15, 0.44, 0], leg_R: [-0.15, 0.44, 0], tail: [0, 0.45, -0.17],
  };
  const side: Prim[] = [
    { a: [0.215, 1.24, 0.14], ra: [0.19, 0.155, 0.19], k: 0.1, bone: 'head', reg: 0 },
    // Brazos cortos con antebrazo ancho y puño
    { a: [0.2, 0.83, 0], b: [0.4, 0.62, 0.03], ra: 0.08, rb: 0.066, k: 0.06, bone: 'arm_L', reg: 0 },
    { a: [0.4, 0.62, 0.03], b: [0.485, 0.46, 0.1], ra: 0.066, rb: 0.088, k: 0.03, bone: 'arm_L', reg: 0 },
    { a: [0.505, 0.4, 0.125], ra: [0.085, 0.082, 0.085], k: 0.03, bone: 'arm_L', reg: 0 },
    { a: [0.53, 0.36, 0.17], b: [0.515, 0.315, 0.21], ra: 0.036, rb: 0.032, k: 0.016, bone: 'arm_L', reg: 0 },
    { a: [0.555, 0.355, 0.115], b: [0.548, 0.3, 0.14], ra: 0.036, rb: 0.032, k: 0.016, bone: 'arm_L', reg: 0 },
    { a: [0.54, 0.36, 0.06], b: [0.538, 0.31, 0.065], ra: 0.034, rb: 0.03, k: 0.016, bone: 'arm_L', reg: 0 },
    { a: [0.455, 0.415, 0.17], b: [0.45, 0.375, 0.225], ra: 0.034, rb: 0.03, k: 0.018, bone: 'arm_L', reg: 0 },
    // Piernas y pies grandes
    { a: [0.14, 0.43, 0], b: [0.18, 0.17, 0.01], ra: 0.145, rb: 0.105, k: 0.07, bone: 'leg_L', reg: 0 },
    { a: [0.19, 0.085, 0.07], ra: [0.115, 0.085, 0.165], k: 0.05, bone: 'leg_L', reg: 0 },
    { a: [0.125, 0.055, 0.2], ra: 0.05, k: 0.025, bone: 'leg_L', reg: 0 },
    { a: [0.192, 0.057, 0.225], ra: 0.052, k: 0.025, bone: 'leg_L', reg: 0 },
    { a: [0.257, 0.055, 0.195], ra: 0.048, k: 0.025, bone: 'leg_L', reg: 0 },
    // Aletas-llama a los lados de la cabeza
    { a: [0.33, 1.4, -0.05], b: [0.52, 1.5, -0.15], ra: 0.085, rb: 0.05, k: 0.05, bone: 'head', reg: 0 },
    { a: [0.5, 1.5, -0.14], b: [0.63, 1.63, -0.24], ra: 0.052, rb: 0.012, k: 0.03, bone: 'head', reg: 3 },
    { a: [0.46, 1.44, -0.13], b: [0.62, 1.45, -0.25], ra: 0.045, rb: 0.01, k: 0.03, bone: 'head', reg: 3 },
  ];
  const prims: Prim[] = [
    { a: [0, 0.5, -0.01], ra: [0.235, 0.2, 0.21], k: 0, bone: 'body', reg: 0 },
    { a: [0, 0.74, 0], ra: [0.215, 0.215, 0.185], k: 0.12, bone: 'body', reg: 0 },
    { a: [0, 0.59, 0.09], ra: [0.19, 0.235, 0.165], k: 0.05, bone: 'body', reg: 1 },
    { a: [0, 0.88, 0], b: [0, 1.04, 0.01], ra: 0.125, rb: 0.14, k: 0.06, bone: 'body', reg: 0 },
    { a: [0, 1.37, 0], ra: [0.395, 0.35, 0.365], k: 0.05, bone: 'head', reg: 0 },
    { a: [0, 1.2, 0.27], ra: [0.205, 0.115, 0.19], k: 0.09, bone: 'head', reg: 1 },
    { a: [0, 1.115, 0.2], ra: [0.19, 0.085, 0.18], k: 0.05, bone: 'head', reg: 1 },
    ...mirrored(side),
  ];
  if (ap.hasTail)
    prims.push(
      { a: [0, 0.42, -0.14], b: [0, 0.24, -0.44], ra: 0.145, rb: 0.105, k: 0.08, bone: 'tail', reg: 0 },
      { a: [0, 0.24, -0.44], b: [0, 0.27, -0.72], ra: 0.105, rb: 0.07, k: 0.04, bone: 'tail', reg: 0 },
      { a: [0, 0.27, -0.72], b: [0, 0.47, -0.88], ra: 0.07, rb: 0.05, k: 0.04, bone: 'tail', reg: 0 },
      { a: [0, 0.55, -0.9], ra: [0.095, 0.12, 0.095], k: 0.04, bone: 'tail', reg: 3 },
      { a: [0, 0.6, -0.9], b: [0.02, 0.86, -0.93], ra: 0.075, rb: 0.01, k: 0.04, bone: 'tail', reg: 3 },
      { a: [0.05, 0.57, -0.9], b: [0.13, 0.74, -0.87], ra: 0.05, rb: 0.01, k: 0.03, bone: 'tail', reg: 3 },
      { a: [-0.05, 0.57, -0.9], b: [-0.12, 0.7, -0.94], ra: 0.05, rb: 0.01, k: 0.03, bone: 'tail', reg: 3 }
    );
  if (ap.hasCrest) {
    // Cresta de llamas: lenguas en S, la mayor en el centro
    const tongues: Array<[number, number, number, number]> = [[0.25, 0.17, 0.2, 0.07], [0.12, 0.27, 0.24, 0.09], [-0.04, 0.36, 0.3, 0.1], [-0.19, 0.27, 0.3, 0.09], [-0.31, 0.14, 0.26, 0.075]];
    for (const [z, h, back, r] of tongues) {
      const y = 1.37 + 0.35 * Math.sqrt(Math.max(0, 1 - (z / 0.37) ** 2)) - 0.03;
      const m: V3 = [0, y + h * 0.55, z - back * 0.35];
      prims.push({ a: [0, y, z], b: m, ra: r, rb: r * 0.72, k: 0.05, bone: 'head', reg: 3 });
      prims.push({ a: m, b: [0, y + h, z - back], ra: r * 0.72, rb: 0.008, k: 0.03, bone: 'head', reg: 3 });
    }
    for (const s of [1, -1]) prims.push({ a: [s * 0.1, 1.68, 0.06], b: [s * 0.17, 1.86, -0.08], ra: 0.065, rb: 0.01, k: 0.05, bone: 'head', reg: 3 });
  }
  // Rasgos: fosas, sonrisa ladeada, cuencas y cejas decididas
  for (const s of [1, -1]) prims.push({ a: [s * 0.05, 1.262, 0.45], ra: [0.016, 0.011, 0.02], k: 0.012, bone: 'head', reg: 4, sub: true });
  const mouth = carveMouth(prims, (t) => [-0.19 + 0.4 * t, 1.185 - 0.045 * Math.sin(t * Math.PI) + 0.055 * t * t], 14, (t) => 0.008 + 0.011 * Math.sin(Math.PI * Math.min(1, t * 1.05)), 4);
  const E: V3 = [0.168, 1.395, 0.2], eyeR = 0.145;
  for (const s of [1, -1]) {
    prims.push({ a: [s * E[0], E[1], E[2]], ra: eyeR + 0.013, k: 0.02, bone: 'head', reg: 0 });
    prims.push({ a: [s * (E[0] + 0.012), E[1] - 0.012, E[2] + 0.13], ra: [0.118, 0.122, 0.13], rot: [0, 0, s * 0.18], k: 0.008, bone: 'head', reg: 2, sub: true });
    prims.push({ a: [s * 0.065, 1.505, 0.352], b: [s * 0.285, 1.6, 0.225], ra: 0.032, rb: 0.024, k: 0.014, bone: 'head', reg: 2 });
  }

  const body = sculptOnce(ap, {
    prims, bones: [...JUVENILE_BONES], regions: 5, voxel: 0.0165, skinSoftness: 0.045, uvScale: 3,
    fine: [{ c: [0, 1.33, 0.22], r: 0.37, voxel: 0.0085 }],
  });

  const base = C(ap.primaryColor), belly = C(ap.secondaryColor), hot = C(glow);
  const deep = base.clone().multiplyScalar(0.42).lerp(C('#3b0b18'), 0.35);
  const lip = C('#4a0f16'), blush = C('#ff5a6e'), yellow = C('#ffe95e');
  const paint: PaintFn = (p, out) => {
    out.copy(base).lerp(deep, 0.35 * smooth(0.35, -0.7, p.ny));
    // Panza y hocico con borde limpio
    out.lerp(belly, smooth(0.42, 0.58, p.reg[1]));
    // Rayas en lomo, cola y patas
    const back = smooth(0.1, -0.35, p.nz) * p.reg[0];
    const st = Math.sin(p.y * 34 + Math.cos(p.x * 9) * 1.4 + Math.min(0, p.z + 0.3) * 16);
    out.lerp(deep, back * smooth(0.45, 0.62, st) * (1 - smooth(0.08, 0.2, Math.abs(p.x))) * 0.85);
    out.lerp(deep, p.reg[0] * smooth(0.79, 0.84, noise3(p.x * 13, p.y * 13, p.z * 13)) * 0.45 * (p.z < 0.12 ? 1 : 0));
    out.lerp(deep, smooth(0.4, 0.6, p.reg[2]));
    const cheek = Math.hypot(Math.abs(p.x) - 0.3, (p.y - 1.225) * 1.25, p.z - 0.25);
    out.lerp(blush, (1 - smooth(0.04, 0.11, cheek)) * 0.5);
    const md = mouthDistance(mouth, p.x, p.y, p.z);
    out.lerp(lip, 1 - smooth(0.014, 0.021, md));
    out.multiplyScalar(0.5 + 0.5 * p.ao);
    // Llama: rojo en la raíz, amarillo en la punta, algo por encima de 1 para que brille
    const f = smooth(0.35, 0.65, p.reg[3]);
    if (f > 0) {
      const root = p.y > 1.2 ? (Math.abs(p.x) > 0.3 ? smooth(0.42, 0.62, Math.abs(p.x)) : smooth(1.62, 2.02, p.y + Math.max(0, -p.z - 0.1) * 0.7)) : smooth(0.48, 0.8, p.y);
      const fl = hot.clone().lerp(yellow, root).multiplyScalar(1.15 + root * 0.35);
      out.lerp(fl, f);
    }
  };

  const hard = new PartBuffer();
  const nail = C('#fff1d6');
  toyClaws(hard, body, [
    { p: [0.125, 0.05, 0.245], d: [-0.05, -0.1, 1], r: 0.024, l: 0.045, bone: 'leg_L' },
    { p: [0.194, 0.052, 0.272], d: [0, -0.1, 1], r: 0.025, l: 0.048, bone: 'leg_L' },
    { p: [0.262, 0.05, 0.238], d: [0.1, -0.1, 1], r: 0.023, l: 0.043, bone: 'leg_L' },
    { p: [0.508, 0.298, 0.226], d: [-0.2, -0.8, 0.5], r: 0.018, l: 0.036, bone: 'arm_L' },
    { p: [0.545, 0.28, 0.15], d: [-0.1, -1, 0.3], r: 0.018, l: 0.036, bone: 'arm_L' },
    { p: [0.537, 0.292, 0.067], d: [-0.05, -1, 0.05], r: 0.017, l: 0.034, bone: 'arm_L' },
  ], nail);
  const m = mouth[10];
  fang(hard, [m[0], m[1] + 0.008, m[2]], -0.052, 0.018, body.rigid('head'), 0.004);

  // Pañuelo al cuello con nudo y dos puntas al viento
  const cloth = new PartBuffer();
  const scarf = C(ap.accentColor), scarfD = scarf.clone().multiplyScalar(0.55);
  const ring = Array.from({ length: 33 }, (_, i) => {
    const a = 2.68 + (i / 32) * Math.PI * 2.06; // empieza y acaba bajo el nudo
    return v(Math.sin(a) * 0.185, 0.945 - Math.cos(a) * 0.03, Math.cos(a) * 0.175 + 0.005);
  });
  const fold = (t: number, a: number) => 1 + 0.07 * Math.sin(a * 3 + t * 40) + 0.05 * Math.sin(t * 70);
  cloth.sweep({ pts: ring, segs: 16, rings: 90, flat: 1.15, r: () => 0.058, bump: fold, color: (t, a) => scarf.clone().lerp(scarfD, 0.28 + 0.28 * Math.sin(a * 3 + t * 40)), skin: body.rigid('body') });
  for (const [dx, len, dz] of [[0.16, 0.46, -0.2], [-0.02, 0.36, -0.3]])
    cloth.sweep({
      pts: [v(0.09, 0.95, -0.17), v(0.09 + dx * 0.4, 0.98, -0.17 + dz * 0.6), v(0.09 + dx * 0.8, 0.9 - len * 0.1, -0.17 + dz * 1.2), v(0.09 + dx * 1.3, 0.95 - len * 0.25, -0.17 + dz * 1.2 - len * 0.45)],
      segs: 14, rings: 24, flat: 0.16, up: v(0.4, 1, 0.1), r: (t) => 0.04 + 0.055 * smooth(0, 0.75, t) - (t > 0.94 ? (t - 0.94) * 1.5 : 0),
      color: (t) => scarf.clone().lerp(scarfD, 0.3 * (0.5 + 0.5 * Math.sin(t * 16))), skin: body.rigid('body'),
    });
  cloth.mesh(new THREE.SphereGeometry(0.052, 18, 14), new THREE.Matrix4().makeScale(1, 0.85, 0.9).setPosition(0.09, 0.955, -0.185), scarf.clone().multiplyScalar(0.85), body.rigid('body'));
  // Muñequeras a juego
  for (const s of [1, -1]) {
    const c = v(s * 0.462, 0.505, 0.08), ax = v(s * 0.085, -0.16, 0.07).normalize();
    const u = new THREE.Vector3().crossVectors(ax, v(0, 0, 1)).normalize(), w = new THREE.Vector3().crossVectors(ax, u);
    cloth.sweep({
      pts: Array.from({ length: 21 }, (_, i) => c.clone().addScaledVector(u, Math.cos((i / 20) * 6.2832) * 0.088).addScaledVector(w, Math.sin((i / 20) * 6.2832) * 0.088)),
      segs: 10, rings: 40, r: () => 0.026, color: () => scarf, skin: body.rigid(s > 0 ? 'arm_L' : 'arm_R'),
    });
  }

  const eyeMap = eyeTexture({ sclera: '#ffffff', scleraEdge: '#c9d4e6', iris: '#0c6d62', irisInner: '#3ff0c4', irisR: 0.5, pupil: 'round', pupilR: 0.5, sparkle: true });
  const eyes = new PartBuffer();
  for (const s of [1, -1])
    eyes.mesh(eyeGeometry(eyeR), new THREE.Matrix4().makeRotationY(s * 0.1).setPosition(s * E[0], E[1], E[2]), C('#ffffff'), body.rigid('head'));

  const grain = softGrain();
  return {
    body, paint, joints, armSculptZ: 0, armRestZ: -0.12, grip: [0.31, -0.5, 0.17], gearScale: 0.62, height: 2.0,
    wing: { y: 0.8, z: -0.18, scale: 0.7 },
    skin: new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.48, clearcoat: 0.35, clearcoatRoughness: 0.4, normalMap: grain, normalScale: new THREE.Vector2(0.3, 0.3) }),
    extras: [
      { geometry: hard.build(), material: new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.28, clearcoat: 0.6 }) },
      { geometry: cloth.build(), material: new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.82, sheen: 0.5, side: THREE.DoubleSide }) },
      { geometry: eyes.build(), material: new THREE.MeshPhysicalMaterial({ map: eyeMap, roughness: 0.1, clearcoat: 1, clearcoatRoughness: 0.03 }) },
    ],
    textures: [grain, eyeMap],
  };
}

// ============================================================ MUSGO, el gruñón del bosque

function buildMusgo(ap: EnemyAppearance): JuvenileSculpt {
  // Zonas: 0 musgo · 1 cara, manos y pies · 2 nariz · 3 ceja · 4 boca
  const joints: JuvenileSculpt['joints'] = {
    root: [0, 0, 0], body: [0, 0, 0], head: [0, 1.02, 0], arm_L: [0.4, 1.04, 0], arm_R: [-0.4, 1.04, 0],
    leg_L: [0.2, 0.36, 0], leg_R: [-0.2, 0.36, 0], tail: [0, 0.45, -0.38],
  };
  const side: Prim[] = [
    // Brazos de gorila y puños enormes
    { a: [0.4, 1.02, 0], b: [0.68, 0.72, 0.03], ra: 0.15, rb: 0.12, k: 0.1, bone: 'arm_L', reg: 0 },
    { a: [0.68, 0.72, 0.03], b: [0.76, 0.44, 0.1], ra: 0.125, rb: 0.165, k: 0.05, bone: 'arm_L', reg: 0 },
    { a: [0.775, 0.3, 0.13], ra: [0.135, 0.13, 0.15], k: 0.03, bone: 'arm_L', reg: 1 },
    { a: [0.83, 0.255, 0.23], b: [0.775, 0.185, 0.25], ra: 0.062, rb: 0.054, k: 0.02, bone: 'arm_L', reg: 1 },
    { a: [0.86, 0.245, 0.135], b: [0.8, 0.165, 0.15], ra: 0.064, rb: 0.056, k: 0.02, bone: 'arm_L', reg: 1 },
    { a: [0.85, 0.25, 0.04], b: [0.795, 0.18, 0.05], ra: 0.06, rb: 0.052, k: 0.02, bone: 'arm_L', reg: 1 },
    { a: [0.69, 0.3, 0.22], b: [0.695, 0.22, 0.285], ra: 0.058, rb: 0.05, k: 0.022, bone: 'arm_L', reg: 1 },
    // Patas cortas
    { a: [0.2, 0.38, 0], b: [0.225, 0.17, 0.02], ra: 0.18, rb: 0.15, k: 0.08, bone: 'leg_L', reg: 0 },
    { a: [0.235, 0.085, 0.1], ra: [0.15, 0.085, 0.19], k: 0.03, bone: 'leg_L', reg: 1 },
    { a: [0.15, 0.065, 0.255], ra: 0.062, k: 0.022, bone: 'leg_L', reg: 1 },
    { a: [0.238, 0.066, 0.285], ra: 0.063, k: 0.022, bone: 'leg_L', reg: 1 },
    { a: [0.322, 0.062, 0.25], ra: 0.058, k: 0.022, bone: 'leg_L', reg: 1 },
    // Orejas
    { a: [0.4, 1.42, -0.03], b: [0.58, 1.46, -0.09], ra: 0.07, rb: 0.035, k: 0.04, bone: 'head', reg: 1 },
    { a: [0.13, 1.26, 0.33], ra: [0.14, 0.13, 0.1], k: 0.06, bone: 'head', reg: 1 },
  ];
  const prims: Prim[] = [
    { a: [0, 0.6, 0], ra: [0.44, 0.38, 0.38], k: 0, bone: 'body', reg: 0 },
    { a: [0, 0.98, -0.02], ra: [0.43, 0.32, 0.35], k: 0.14, bone: 'body', reg: 0 },
    { a: [0, 1.4, 0.03], ra: [0.41, 0.35, 0.34], k: 0.12, bone: 'head', reg: 0 },
    { a: [0, 1.3, 0.24], ra: [0.31, 0.215, 0.18], k: 0.02, bone: 'head', reg: 1 },
    ...mirrored(side),
    { a: [0, 1.125, 0.31], ra: [0.2, 0.075, 0.115], k: 0.05, bone: 'head', reg: 1 },
    { a: [0, 1.335, 0.475], ra: [0.1, 0.078, 0.078], k: 0.025, bone: 'head', reg: 2 },
  ];
  if (ap.hasTail) prims.push({ a: [0, 0.45, -0.34], b: [0, 0.6, -0.62], ra: 0.13, rb: 0.09, k: 0.08, bone: 'tail', reg: 0 });
  const mouth = carveMouth(prims, (t) => [-0.17 + 0.34 * t, 1.165 + 0.045 * Math.sin(t * Math.PI)], 12, (t) => 0.009 + 0.008 * Math.sin(Math.PI * t), 4);
  const E: V3 = [0.148, 1.425, 0.325], eyeR = 0.082;
  for (const s of [1, -1]) {
    prims.push({ a: [s * E[0], E[1], E[2]], ra: eyeR + 0.012, k: 0.02, bone: 'head', reg: 1 });
    prims.push({ a: [s * (E[0] + 0.004), E[1] - 0.016, E[2] + 0.08], ra: [0.07, 0.062, 0.08], rot: [0, 0, s * 0.12], k: 0.006, bone: 'head', reg: 3, sub: true });
    // Cejas pobladas en V
    prims.push({ a: [s * 0.045, 1.478, 0.412], b: [s * 0.25, 1.545, 0.32], ra: 0.05, rb: 0.036, k: 0.018, bone: 'head', reg: 3 });
  }

  const body = sculptOnce(ap, {
    prims, bones: [...JUVENILE_BONES], regions: 5, voxel: 0.0185, skinSoftness: 0.05, uvScale: 3,
    fine: [{ c: [0, 1.32, 0.33], r: 0.33, voxel: 0.0085 }],
  });

  const moss = C(ap.primaryColor), face = C(ap.secondaryColor), acc = C(ap.accentColor);
  const mossD = moss.clone().multiplyScalar(0.32).lerp(C('#0d2b22'), 0.3), mossL = moss.clone().lerp(C('#e6f27a'), 0.42);
  const lip = C('#3a1a22'), noseC = C('#c8645a'), blush = C('#e8735f');
  const paint: PaintFn = (p, out) => {
    out.copy(mossD).lerp(moss, 0.45);
    const f = smooth(0.42, 0.58, p.reg[1]);
    out.lerp(face, f);
    out.lerp(noseC, smooth(0.4, 0.6, p.reg[2]) * 0.8);
    out.lerp(mossD, smooth(0.4, 0.6, p.reg[3]));
    const cheek = Math.hypot(Math.abs(p.x) - 0.235, p.y - 1.275, p.z - 0.37);
    out.lerp(blush, (1 - smooth(0.03, 0.1, cheek)) * 0.55);
    const fre = noise3(p.x * 40, p.y * 40, p.z * 40);
    out.lerp(noseC, f * smooth(0.72, 0.78, fre) * 0.35);
    out.lerp(noseC, f * (1 - smooth(0.1, 0.35, p.y)) * 0.22);
    out.lerp(lip, 1 - smooth(0.012, 0.019, mouthDistance(mouth, p.x, p.y, p.z)));
    out.multiplyScalar(0.45 + 0.55 * p.ao);
  };

  // Pelaje de musgo: mechones-hoja en capas que caen y envuelven la silueta
  const fur = new PartBuffer();
  const rnd = rng(7);
  for (const { p, n } of body.scatter(0.056, 3, (q) => (q.reg[0] > 0.72 && !(q.z > 0.26 && Math.abs(q.x) < 0.25 && q.y > 1.3 && q.y < 1.57)) || (q.reg[3] > 0.7 && q.z > 0.3 && q.y > 1.49 && Math.abs(q.x) > 0.05))) {
    const brow = p.z > 0.33 && p.y > 1.45 && p.y < 1.6;
    const fringe = !brow && p.z > 0.2 && p.y >= 1.5;
    const len = (brow ? 0.075 : fringe ? 0.1 : 0.13) * (0.8 + rnd() * 0.55), wid = brow ? 0.02 : 0.033 + rnd() * 0.012;
    const down = v((rnd() - 0.5) * 0.5 + (brow ? Math.sign(p.x) * 1.2 : 0), brow ? 0.35 : -1, 0);
    const flow = down.sub(n.clone().multiplyScalar(down.dot(n))).normalize();
    const tone = clamp01(fbm3(p.x * 4, p.y * 4, p.z * 4) * 1.5 - 0.35 + (rnd() - 0.5) * 0.5 + n.y * 0.25);
    const root = mossD.clone().lerp(moss, 0.35), tip = moss.clone().lerp(mossL, tone);
    fur.sweep({
      pts: [p.clone().addScaledVector(n, -0.008), p.clone().addScaledVector(n, len * 0.36).addScaledVector(flow, len * 0.45), p.clone().addScaledVector(n, len * 0.3).addScaledVector(flow, len * 1.1)],
      segs: 5, rings: 4, flat: 0.42, up: n, r: (t) => wid * (t < 0.35 ? 0.75 + t * 0.7 : Math.pow((1 - t) / 0.65, 0.7)) + 0.0005,
      color: (t) => root.clone().lerp(tip, smooth(0, 0.75, t)), skin: body.skinAt(p.x, p.y, p.z),
    });
  }

  const hard = new PartBuffer();
  const headSkin = body.rigid('head');
  fang(hard, [mouth[2][0], mouth[2][1] - 0.012, mouth[2][2]], 0.1, 0.029, headSkin, -0.012);
  fang(hard, [mouth[10][0], mouth[10][1] - 0.012, mouth[10][2]], 0.082, 0.027, headSkin, 0.012);
  toyClaws(hard, body, [
    { p: [0.15, 0.06, 0.312], d: [-0.05, 0, 1], r: 0.032, l: 0.03, bone: 'leg_L' },
    { p: [0.24, 0.062, 0.343], d: [0, 0, 1], r: 0.033, l: 0.032, bone: 'leg_L' },
    { p: [0.328, 0.058, 0.303], d: [0.12, 0, 1], r: 0.03, l: 0.029, bone: 'leg_L' },
  ], C('#5a4232'));

  // Cuernos de rama, setas y brote
  const barkA = C('#4a3021'), barkB = C('#a97c4d');
  const branch = (pts: V3[], r: number, s: number) =>
    hard.sweep({
      pts: pts.map((q) => v(q[0] * s, q[1], q[2])), segs: 12, rings: 22, r: (t) => r * (1 - t * 0.62) * (t > 0.95 ? 1 - (t - 0.95) * 14 : 1),
      bump: (t, a) => 1 + 0.09 * Math.sin(a * 5 + t * 4) + 0.05 * Math.sin(t * 30),
      color: (t, a) => barkA.clone().lerp(barkB, clamp01(0.35 + 0.5 * t + 0.25 * Math.sin(a * 5 + t * 4))), skin: headSkin,
    });
  if (ap.hasCrest)
    for (const s of [1, -1]) {
      branch([[0.22, 1.62, 0], [0.35, 1.8, -0.02], [0.4, 1.98, 0.02], [0.35, 2.16, 0.06]], 0.066, s);
      branch([[0.37, 1.87, -0.01], [0.48, 1.94, 0.03], [0.55, 2.05, 0.05]], 0.038, s);
    }
  const capC = acc, dot = C('#fff7e6'), stem = C('#f1e2c4');
  const shroom = (at: V3, dir: V3, size: number, skin: SkinPoint) => {
    const d = v(...dir).normalize();
    const m = new THREE.Matrix4().compose(v(...at), new THREE.Quaternion().setFromUnitVectors(v(0, 1, 0), d), v(size, size, size));
    const prof = [[0.001, 0], [0.24, 0], [0.19, 0.3], [0.17, 0.62], [0.001, 0.64]].map((q) => new THREE.Vector2(q[0], q[1]));
    hard.mesh(new THREE.LatheGeometry(prof, 16), m, stem, skin);
    const cap = [[0.12, 0.58], [0.4, 0.55], [0.55, 0.58], [0.58, 0.66], [0.5, 0.83], [0.32, 0.98], [0.12, 1.05], [0.001, 1.06]].map((q) => new THREE.Vector2(q[0], q[1]));
    hard.mesh(new THREE.LatheGeometry(new THREE.SplineCurve(cap).getPoints(22), 24), m, capC, skin);
    for (const [a, q] of [[0.3, 0.42], [1.7, 0.36], [2.9, 0.46], [4.1, 0.34], [5.3, 0.45], [0, 0.02]])
      hard.mesh(new THREE.SphereGeometry(0.085 * (0.7 + 0.5 * Math.abs(Math.sin(a * 7))), 12, 8), m.clone().multiply(new THREE.Matrix4().makeTranslation(Math.cos(a) * q, 1.055 - q * q * 1.12, Math.sin(a) * q).scale(v(1, 0.5, 1))), dot, skin);
  };
  shroom([-0.3, 1.2, -0.13], [-0.5, 1, -0.25], 0.24, body.rigid('body'));
  shroom([-0.44, 1.12, -0.02], [-0.95, 0.8, 0.15], 0.16, body.rigid('body'));
  shroom([0.09, 1.7, -0.06], [0.25, 1, -0.15], 0.17, headSkin);
  // Brote de dos hojas
  const leafA = C('#5fae3a'), leafB = C('#c9ee6a');
  hard.sweep({ pts: [v(-0.06, 1.72, 0.04), v(-0.07, 1.82, 0.05), v(-0.05, 1.9, 0.06)], segs: 8, rings: 8, r: () => 0.012, color: () => leafA, skin: headSkin });
  for (const s of [1, -1])
    hard.sweep({
      pts: [v(-0.05, 1.89, 0.06), v(-0.05 + s * 0.09, 1.96, 0.075), v(-0.05 + s * 0.19, 1.94, 0.09)], segs: 14, rings: 14, flat: 0.16, up: v(0, 1, 0.5),
      r: (t) => 0.056 * Math.sin(Math.PI * Math.pow(t, 0.75)) + 0.003, color: (t, a) => leafA.clone().lerp(leafB, 0.3 + 0.5 * t + 0.2 * Math.abs(Math.cos(a))), skin: headSkin,
    });

  const eyeMap = eyeTexture({ sclera: '#fffdf2', scleraEdge: '#d9cfae', iris: '#b05a08', irisInner: '#ffc83a', irisR: 0.52, pupil: 'round', pupilR: 0.48, sparkle: true });
  const eyes = new PartBuffer();
  for (const s of [1, -1])
    eyes.mesh(eyeGeometry(eyeR), new THREE.Matrix4().makeRotationY(s * 0.08).setPosition(s * E[0], E[1], E[2]), C('#ffffff'), headSkin);

  const grain = softGrain();
  return {
    body, paint, joints, armSculptZ: 0, armRestZ: -0.1, grip: [0.38, -0.8, 0.17], gearScale: 0.85, height: 2.05,
    wing: { y: 1.0, z: -0.32, scale: 0.8 },
    skin: new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.6, clearcoat: 0.15, clearcoatRoughness: 0.5, normalMap: grain, normalScale: new THREE.Vector2(0.35, 0.35) }),
    extras: [
      { geometry: fur.build(), material: new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.72 }) },
      { geometry: hard.build(), material: new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.42, clearcoat: 0.3, clearcoatRoughness: 0.3 }) },
      { geometry: eyes.build(), material: new THREE.MeshPhysicalMaterial({ map: eyeMap, roughness: 0.1, clearcoat: 1, clearcoatRoughness: 0.03 }) },
    ],
    textures: [grain, eyeMap],
  };
}

export function buildJuvenileSculpt(ap: EnemyAppearance, elementHex: string): JuvenileSculpt | null {
  const s = ap.archetype === 'brasko_v2' ? buildBrasko(ap, elementHex) : ap.archetype === 'musgo_v2' ? buildMusgo(ap) : buildJuvenileCrew(ap, elementHex) ?? HORDE_A[ap.archetype]?.(ap, elementHex) ?? ({ ...HORDE_B, ...HORDE_C, ...HORDE_D, ...HORDE_E, ...HORDE_F })[ap.archetype]?.(ap, elementHex) ?? null;
  s?.body.paint(s.paint);
  return s;
}
