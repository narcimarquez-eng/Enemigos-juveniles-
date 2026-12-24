import * as THREE from 'three';
import type { EnemyAppearance, EnemyArchetype } from '../types/enemy';
import { C, JUVENILE_BONES, JuvenileSculpt, carveMouth, fang, mouthDistance, sculptOnce, softGrain, toyClaws, v } from './juvenileSculpts';
import {
  EyeLook, PaintInput, PartBuffer, Prim, ReliefFn, SculptedBody, SkinPoint, V3,
  castOnPrims, cell3, eyeGeometry, eyeTexture, fbm3, mirrored, noise3, rng, smooth,
} from './sculptCore';

/**
 * Diez criaturas juveniles esculpidas. Zonas de color comunes:
 * 0 piel · 1 panza u hocico · 2 marcas oscuras · 3 brillo elemental · 4 interior de la boca · 5 acento.
 */
export interface Bufs { hard: PartBuffer; soft: PartBuffer; gloss: PartBuffer; glow: PartBuffer }
export type Joints = JuvenileSculpt['joints'];
export interface Eye { p: V3; r: number; yaw: number }

export interface ToonSpec {
  prims: Prim[]; joints: Joints; eyes: Eye[]; look: EyeLook; mouth: V3[]; mouthW?: number;
  voxel?: number; face: V3; faceR: number; relief?: ReliefFn;
  /** Centro de los coloretes (lado +x). */ blush?: V3; /** Color del interior iluminado; por defecto, el del elemento. */ hot?: string; blushC?: string;
  paint?: (p: PaintInput, out: THREE.Color) => void;
  parts: (b: Bufs, body: SculptedBody) => void;
  rough?: number; coat?: number;
  grip?: V3; height: number; wing?: JuvenileSculpt['wing']; armRestZ?: number; gear?: number;
}

export const both = (f: (s: 1 | -1) => void) => { f(1); f(-1); };
export const M = (p: V3, s: V3 | number = 1, r: V3 = [0, 0, 0]) =>
  new THREE.Matrix4().compose(v(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), typeof s === 'number' ? v(s, s, s) : v(...s));
export const facet = (g: THREE.BufferGeometry) => { const q = g.index ? g.toNonIndexed() : g; q.computeVertexNormals(); return q; };
export const ringPts = (c: V3, rx: number, rz: number, tilt = 0, n = 32) =>
  Array.from({ length: n + 1 }, (_, i) => { const a = (i / n) * 6.42; return v(c[0] + Math.sin(a) * rx, c[1] + Math.cos(a) * tilt, c[2] + Math.cos(a) * rz); });
export const lathe = (pts: Array<[number, number]>, segs = 32) => new THREE.LatheGeometry(new THREE.SplineCurve(pts.map((q) => new THREE.Vector2(...q))).getPoints(pts.length * 5), segs);

/** Manita de tres dedos y pulgar. */
export function hand(at: V3, s: number, bone: string, reg = 0): Prim[] {
  const q = (x: number, y: number, z: number): V3 => [at[0] + x * s, at[1] + y * s, at[2] + z * s];
  const f = (a: V3, b: V3, r: number): Prim => ({ a: q(...a), b: q(...b), ra: r * s, rb: r * s * 0.9, k: 0.016, bone, reg });
  return [
    { a: at, ra: [0.085 * s, 0.082 * s, 0.085 * s], k: 0.03, bone, reg },
    f([0.025, -0.04, 0.045], [0.01, -0.085, 0.085], 0.036), f([0.05, -0.045, -0.01], [0.043, -0.1, 0.015], 0.036),
    f([0.035, -0.04, -0.065], [0.033, -0.09, -0.06], 0.034), f([-0.05, 0.015, 0.045], [-0.055, -0.025, 0.1], 0.034),
  ];
}
export function foot(x: number, s: number, reg = 0, z = 0): Prim[] {
  const toe = (dx: number, dz: number): Prim => ({ a: [x + dx * s, 0.052 * s, z + dz * s], ra: 0.05 * s, k: 0.024, bone: 'leg_L', reg });
  return [{ a: [x, 0.08 * s, z + 0.07 * s], ra: [0.115 * s, 0.08 * s, 0.16 * s], k: 0.04, bone: 'leg_L', reg }, toe(-0.066, 0.19), toe(0, 0.215), toe(0.066, 0.19)];
}
/** Brazo colgante en S: hombro, codo y muñeca. */
export const arm = (a: V3, b: V3, c: V3, r: [number, number, number], reg = 0): Prim[] => [
  { a, b, ra: r[0], rb: r[1], k: 0.06, bone: 'arm_L', reg },
  { a: b, b: c, ra: r[1], rb: r[2], k: 0.03, bone: 'arm_L', reg },
];

/** Cuencas: apoya el globo ocular en la superficie, añade párpado y abre la mirada. */
export function eyesOn(prims: Prim[], x: number, y: number, r: number, o: { yaw?: number; tilt?: number; lid?: number; squint?: number; out?: number; brow?: [number, number, number, number] } = {}): Eye[] {
  const yaw = o.yaw ?? 0.1, s0 = castOnPrims(prims, [x, y, 1.6], [0, 0, -1]), E: V3 = [x, y, s0[2] + (o.out ?? 0.018) - r], q = o.squint ?? 1;
  for (const s of [1, -1]) {
    prims.push({ a: [s * E[0], E[1], E[2]], ra: r * 1.1, k: 0.02, bone: 'head', reg: o.lid ?? 0 });
    prims.push({ a: [s * (E[0] + Math.sin(yaw) * r * 0.9), E[1] - r * 0.1, E[2] + Math.cos(yaw) * r * 0.92], ra: [r * 0.83, r * 0.85 * q, r * 0.92], rot: [0, 0, s * (o.tilt ?? 0.16)], k: 0.007, bone: 'head', reg: 2, sub: true });
    if (o.brow) {
      const [a, b, w, reg] = o.brow, z = (bx: number, by: number) => Math.max(castOnPrims(prims.filter((p) => !p.sub), [bx, by, 1.6], [0, 0, -1])[2], E[2] - r * 0.1) + w * 0.2;
      const p0: V3 = [x - r * 0.75, y + r * a, 0], p1: V3 = [x + r * 0.85, y + r * b, 0];
      prims.push({ a: [s * p0[0], p0[1], z(p0[0], p0[1])], b: [s * p1[0], p1[1], z(p1[0], p1[1])], ra: w, rb: w * 0.75, k: 0.012, bone: 'head', reg });
    }
  }
  return [1, -1].map((s) => ({ p: [s * E[0], E[1], E[2]] as V3, r, yaw: yaw * s }));
}

/** Mechones suaves de juguete. */
export function tufts(buf: PartBuffer, body: SculptedBody, o: { d: number; len: number; w: number; a: THREE.Color; z: THREE.Color; on: (q: PaintInput) => boolean; flow?: (p: THREE.Vector3) => V3 }) {
  const rd = rng(11);
  for (const { p, n } of body.scatter(o.d, 5, o.on)) {
    const len = o.len * (0.75 + rd() * 0.5), f = v(...(o.flow?.(p) ?? [0, -1, 0])).add(v((rd() - 0.5) * 0.4, 0, (rd() - 0.5) * 0.4));
    f.addScaledVector(n, -f.dot(n)).normalize();
    const tip = o.a.clone().lerp(o.z, 0.35 + rd() * 0.65);
    buf.sweep({
      pts: [p.clone().addScaledVector(n, -0.008), p.clone().addScaledVector(n, len * 0.34).addScaledVector(f, len * 0.45), p.clone().addScaledVector(n, len * 0.24).addScaledVector(f, len * 1.05)],
      segs: 5, rings: 4, flat: 0.42, up: n, r: (t) => o.w * (t < 0.35 ? 0.75 + t * 0.7 : Math.pow((1 - t) / 0.65, 0.7)) + 0.0005, color: (t) => o.a.clone().lerp(tip, t), skin: body.skinAt(p.x, p.y, p.z),
    });
  }
}

/** Pañuelo o bufanda con pliegues; `tails` son las puntas al viento. */
export function scarf(b: Bufs, body: SculptedBody, col: THREE.Color, c: V3, rx: number, rz: number, w: number, tails: Array<[number, number, number]>) {
  const dark = col.clone().multiplyScalar(0.55), sk = body.rigid('body');
  const pts = Array.from({ length: 33 }, (_, i) => { const a = 2.7 + (i / 32) * Math.PI * 2.06; return v(c[0] + Math.sin(a) * rx, c[1] - Math.cos(a) * 0.03, c[2] + Math.cos(a) * rz); });
  b.soft.sweep({ pts, segs: 16, rings: 80, flat: 1.15, r: () => w, bump: (t, a) => 1 + 0.08 * Math.sin(a * 3 + t * 40), color: (t, a) => col.clone().lerp(dark, 0.28 + 0.28 * Math.sin(a * 3 + t * 40)), skin: sk });
  const k = v(c[0] + rx * 0.45, c[1] + 0.01, c[2] - rz * 0.95);
  b.soft.mesh(new THREE.SphereGeometry(w * 0.95, 16, 12), new THREE.Matrix4().setPosition(k), col.clone().multiplyScalar(0.85), sk);
  for (const [dx, len, dz] of tails)
    b.soft.sweep({
      pts: [k, v(k.x + dx * 0.5, k.y + 0.04, k.z + dz * 0.6), v(k.x + dx, k.y - len * 0.15, k.z + dz * 1.2), v(k.x + dx * 1.5, k.y - len * 0.25, k.z + dz * 1.2 - len * 0.5)],
      segs: 12, rings: 22, flat: 0.16, up: v(0.4, 1, 0.1), r: (t) => w * (0.65 + 0.95 * smooth(0, 0.75, t)) * (t > 0.94 ? 1 - (t - 0.94) * 12 : 1), color: (t) => col.clone().lerp(dark, 0.3 * (0.5 + 0.5 * Math.sin(t * 16))), skin: sk,
    });
}

export function gem(buf: PartBuffer, p: V3, dir: V3, r: number, h: number, col: THREE.Color, skin: SkinPoint) {
  const m = new THREE.Matrix4().compose(v(...p), new THREE.Quaternion().setFromUnitVectors(v(0, 1, 0), v(...dir).normalize()), v(1, 1, 1));
  buf.mesh(facet(new THREE.CylinderGeometry(r, r * 0.72, h * 0.68, 6, 1)), m.clone().multiply(M([0, h * 0.3, 0])), col, skin);
  buf.mesh(facet(new THREE.ConeGeometry(r, h * 0.36, 6, 1)), m.clone().multiply(M([0, h * 0.82, 0])), col.clone().multiplyScalar(1.25), skin);
}

export const LOOK = (iris: string, inner: string, o: Partial<EyeLook> = {}): EyeLook => ({ sclera: '#ffffff', scleraEdge: '#c9d4e6', iris, irisInner: inner, irisR: 0.52, pupil: 'round', pupilR: 0.5, sparkle: true, ...o });

/** Las zonas de color ignoran los huecos tallados: esto dice qué hueco pinta un punto (o -1). */
function cutFinder(prims: Prim[]) {
  const cuts = prims.filter((p) => p.sub && p.reg !== 2).map((p) => {
    const e = typeof p.ra === 'number' ? null : p.ra;
    const inv = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...(p.rot ?? [0, 0, 0]))).setPosition(...p.a).invert();
    return { p, e, inv, a: v(...p.a), b: v(...(p.b ?? p.a)), r: (e ? 0 : (p.ra as number)) + 0.006 };
  });
  const q = new THREE.Vector3(), seg = new THREE.Line3(), near = new THREE.Vector3();
  return (x: number, y: number, z: number): number => {
    for (const c of cuts) {
      q.set(x, y, z);
      if (c.e) { q.applyMatrix4(c.inv); if (Math.hypot(q.x / c.e[0], q.y / c.e[1], q.z / c.e[2]) < 1.06) return c.p.reg; }
      else { seg.set(c.a, c.b).closestPointToPoint(q, true, near); if (near.distanceTo(q) < c.r) return c.p.reg; }
    }
    return -1;
  };
}

export function toon(ap: EnemyAppearance, glowHex: string, o: ToonSpec): JuvenileSculpt {
  const body = sculptOnce(ap, { prims: o.prims, bones: [...JUVENILE_BONES], regions: 6, voxel: o.voxel ?? 0.017, skinSoftness: 0.045, uvScale: 3, relief: o.relief, fine: [{ c: o.face, r: o.faceR, voxel: 0.0088 }] });
  const base = C(ap.primaryColor), belly = C(ap.secondaryColor), acc = C(ap.accentColor), glow = C(glowHex);
  const deep = base.clone().multiplyScalar(0.4), lip = C('#3a1220'), blush = C(o.blushC ?? '#ff5a6e'), mw = o.mouthW ?? 0.018, cutAt = cutFinder(o.prims), hot = (o.hot ? C(o.hot) : glow).clone().multiplyScalar(1.45);
  const paint = (p: PaintInput, out: THREE.Color) => {
    out.copy(base).lerp(deep, 0.3 * smooth(0.35, -0.7, p.ny));
    out.lerp(belly, smooth(0.42, 0.58, p.reg[1]));
    out.lerp(acc, smooth(0.42, 0.58, p.reg[5]));
    o.paint?.(p, out);
    out.lerp(deep, smooth(0.4, 0.6, p.reg[2]) * 0.92);
    if (o.blush) out.lerp(blush, (1 - smooth(0.035, 0.1, Math.hypot(Math.abs(p.x) - o.blush[0], (p.y - o.blush[1]) * 1.25, p.z - o.blush[2]))) * 0.55);
    out.lerp(lip, smooth(0.4, 0.6, p.reg[4]));
    if (o.mouth.length) out.lerp(lip, 1 - smooth(mw * 0.8, mw * 1.2, mouthDistance(o.mouth, p.x, p.y, p.z)));
    const cut = cutAt(p.x, p.y, p.z);
    if (cut === 1 || cut === 5) out.copy(cut === 1 ? belly : acc);
    out.multiplyScalar(0.48 + 0.52 * p.ao);
    out.lerp(hot, cut === 3 ? 1 : smooth(0.35, 0.65, p.reg[3]));
  };
  const b: Bufs = { hard: new PartBuffer(), soft: new PartBuffer(), gloss: new PartBuffer(), glow: new PartBuffer() };
  o.parts(b, body);
  const eyes = new PartBuffer();
  for (const e of o.eyes) eyes.mesh(eyeGeometry(e.r), new THREE.Matrix4().makeRotationY(e.yaw).setPosition(...e.p), C('#ffffff'), body.rigid('head'));
  const eyeMap = eyeTexture(o.look), grain = softGrain();
  const mat = (p: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial({ vertexColors: true, ...p });
  const extras: JuvenileSculpt['extras'] = [];
  const add = (buf: PartBuffer, m: THREE.MeshPhysicalMaterial) => { if (buf.empty) m.dispose(); else extras.push({ geometry: buf.build(), material: m }); };
  add(b.hard, mat({ roughness: 0.42, clearcoat: 0.3, clearcoatRoughness: 0.3 }));
  add(b.soft, mat({ roughness: 0.8, sheen: 0.4, side: THREE.DoubleSide }));
  add(b.gloss, mat({ roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.08, side: THREE.DoubleSide }));
  add(b.glow, mat({ roughness: 0.25, clearcoat: 0.6 })); // brillo por color > 1: el destello de impacto pisa `emissive`
  add(eyes, new THREE.MeshPhysicalMaterial({ map: eyeMap, roughness: 0.1, clearcoat: 1, clearcoatRoughness: 0.03 }));
  return {
    body, extras, paint, joints: o.joints, armSculptZ: 0, armRestZ: o.armRestZ ?? -0.1, grip: o.grip ?? [0.31, -0.5, 0.17], gearScale: o.gear ?? 0.62, height: o.height,
    wing: o.wing ?? { y: 0.8, z: -0.2, scale: 0.7 },
    skin: new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: o.rough ?? 0.5, clearcoat: o.coat ?? 0.3, clearcoatRoughness: 0.4, normalMap: grain, normalScale: new THREE.Vector2(0.3, 0.3) }),
    textures: [grain, eyeMap],
  };
}

export const JOINTS = (o: Partial<Joints> = {}): Joints => ({
  root: [0, 0, 0], body: [0, 0, 0], head: [0, 0.98, 0], arm_L: [0.2, 0.84, 0], arm_R: [-0.2, 0.84, 0], leg_L: [0.15, 0.44, 0], leg_R: [-0.15, 0.44, 0], tail: [0, 0.45, -0.17], ...o,
});
export type Build = (ap: EnemyAppearance, glow: string) => JuvenileSculpt;

// ------------------------------------------------------------------ 1. Ardilla eléctrica
const chispin: Build = (ap, glow) => {
  const prims: Prim[] = [
    { a: [0, 0.5, 0], ra: [0.21, 0.19, 0.19], k: 0, bone: 'body', reg: 0 },
    { a: [0, 0.75, 0], ra: [0.185, 0.21, 0.165], k: 0.1, bone: 'body', reg: 0 },
    { a: [0, 0.62, 0.08], ra: [0.155, 0.23, 0.14], k: 0.05, bone: 'body', reg: 1 },
    { a: [0, 0.88, 0], b: [0, 1.04, 0], ra: 0.115, rb: 0.13, k: 0.06, bone: 'body', reg: 0 },
    { a: [0, 1.36, 0], ra: [0.375, 0.325, 0.335], k: 0.05, bone: 'head', reg: 0 },
    { a: [0, 1.225, 0.25], ra: [0.14, 0.095, 0.12], k: 0.07, bone: 'head', reg: 1 },
    { a: [0, 1.275, 0.375], ra: [0.036, 0.026, 0.026], k: 0.01, bone: 'head', reg: 2 },
    ...mirrored([
      { a: [0.19, 1.205, 0.16], ra: [0.165, 0.13, 0.15], k: 0.06, bone: 'head', reg: 1 },
      { a: [0.2, 1.6, -0.03], b: [0.29, 1.86, -0.06], ra: 0.115, rb: 0.05, k: 0.05, bone: 'head', reg: 0 },
      { a: [0.29, 1.86, -0.06], b: [0.36, 2.06, -0.12], ra: 0.052, rb: 0.008, k: 0.03, bone: 'head', reg: 2 },
      { a: [0.235, 1.7, 0.06], ra: [0.05, 0.12, 0.04], rot: [0, 0, -0.32], k: 0.02, bone: 'head', reg: 1, sub: true },
      ...arm([0.18, 0.84, 0], [0.33, 0.66, 0.04], [0.4, 0.52, 0.12], [0.07, 0.056, 0.06]), ...hand([0.41, 0.47, 0.14], 0.82, 'arm_L', 1),
      { a: [0.13, 0.44, 0], b: [0.17, 0.17, 0.01], ra: 0.145, rb: 0.08, k: 0.06, bone: 'leg_L', reg: 0 }, ...foot(0.18, 0.95, 1),
    ] as Prim[]),
  ];
  if (ap.hasTail) {
    // Cola en rayo: zigzag gordo que se afila
    const z: V3[] = [[0, 0.42, -0.14], [0, 0.42, -0.42], [0.3, 0.86, -0.52], [-0.12, 1.02, -0.56], [0.34, 1.62, -0.6], [0.02, 1.66, -0.62], [0.42, 2.3, -0.66]], r = [0.07, 0.09, 0.17, 0.13, 0.15, 0.11, 0.025];
    for (let i = 0; i < 6; i++) prims.push({ a: z[i], b: z[i + 1], ra: r[i], rb: r[i + 1], k: 0.035, bone: 'tail', reg: i > 3 ? 3 : 0 });
  }
  if (ap.hasCrest) for (const [z, h] of [[0.16, 0.13], [0.02, 0.2], [-0.14, 0.15]]) prims.push({ a: [0, 1.64, z], b: [0.02, 1.68 + h, z - 0.12], ra: 0.075, rb: 0.01, k: 0.04, bone: 'head', reg: 3 });
  const mouth = carveMouth(prims, (t) => [-0.1 + 0.2 * t, 1.195 - 0.035 * Math.sin(t * Math.PI)], 10, () => 0.012, 4);
  const eyes = eyesOn(prims, 0.162, 1.405, 0.125, { brow: [1.12, 1.2, 0.022, 2] });
  return toon(ap, glow, {
    prims, joints: JOINTS({ arm_L: [0.18, 0.84, 0], arm_R: [-0.18, 0.84, 0] }), eyes, mouth, look: LOOK('#1b4fd1', '#59d0ff'), face: [0, 1.33, 0.22], faceR: 0.33, height: 2.05,
    blush: [0.27, 1.22, 0.25], blushC: '#ff8a1c',
    paint: (p, out) => { // rayos en la espalda y anillos de la cola
      const st = Math.abs(((p.y * 7 + Math.abs(((p.x * 9 + 9) % 2) - 1) * 0.7) % 1) - 0.5);
      out.lerp(C('#4a2a10'), smooth(0.3, 0.38, st) * smooth(-0.1, -0.5, p.nz) * p.reg[0] * (p.y > 0.4 && p.y < 1.0 && p.z > -0.3 ? 0.9 : 0));
      out.lerp(C('#ffffff'), smooth(0.35, 0.8, p.ny) * (p.z < -0.35 ? 0.35 : 0));
    },
    parts: (b, body) => {
      const hd = body.rigid('head'), acc = C(ap.accentColor);
      both((s) => { const [x, y, z] = mouth[s > 0 ? 6 : 4]; b.hard.mesh(new THREE.CapsuleGeometry(0.018, 0.022, 4, 10), M([x * 0.85, y - 0.022, z + 0.004], [1.05, 1, 0.55]), C('#fff8e8'), hd); });
      // Gafas de aviador subidas a la frente
      const band = Array.from({ length: 41 }, (_, i) => { const a = 3.1 + (i / 40) * 6.42; return body.cast([Math.sin(a) * 0.8, 1.55 + Math.cos(a) * 0.035, Math.cos(a) * 0.8], [-Math.sin(a), 0, -Math.cos(a)]).add(v(Math.sin(a) * 0.008, 0, Math.cos(a) * 0.008)); });
      b.soft.sweep({ pts: band, segs: 8, rings: 72, flat: 2, r: () => 0.02, color: () => C('#5a3418'), skin: hd });
      both((s) => {
        const p = body.cast([s * 0.115, 1.6, 0.9], [0, 0, -1]), q: V3 = [p.x, p.y, p.z + 0.03], r: V3 = [-0.4, s * 0.3, 0];
        b.hard.mesh(new THREE.TorusGeometry(0.082, 0.024, 12, 28), M(q, 1, r), acc, hd);
        b.gloss.mesh(new THREE.SphereGeometry(0.08, 20, 10, 0, 6.2832, 0, 1.4), M(q, [1, 0.35, 1], [r[0] + 1.57, r[1], 0]), C('#7fe3ff'), hd);
      });
    },
  });
};

// ------------------------------------------------------------------ 2. Mamut bebé
const tundrin: Build = (ap, glow) => {
  const leg = (bone: string, x: number, z: number): Prim[] => [
    { a: [x, 0.56, z], b: [x + 0.02, 0.16, z], ra: 0.17, rb: 0.135, k: 0.08, bone, reg: 0 }, { a: [x + 0.02, 0.085, z + 0.01], ra: [0.15, 0.085, 0.155], k: 0.04, bone, reg: 0 },
    ...[-0.07, 0, 0.07].map((d): Prim => ({ a: [x + 0.02 + d, 0.055, z + 0.135 - Math.abs(d) * 0.35], ra: [0.038, 0.045, 0.03], k: 0.008, bone, reg: 1 })),
  ];
  const T: V3[] = [[0, 1.05, 0.62], [0, 0.82, 0.8], [0, 0.6, 0.86], [0, 0.5, 1.0], [0, 0.62, 1.13], [0, 0.77, 1.12]], tr = [0.125, 0.105, 0.088, 0.076, 0.066, 0.062];
  const prims: Prim[] = [
    { a: [0, 0.78, -0.08], ra: [0.43, 0.4, 0.5], k: 0, bone: 'body', reg: 0 },
    { a: [0, 0.98, 0.05], ra: [0.34, 0.3, 0.32], k: 0.12, bone: 'body', reg: 0 },
    { a: [0, 1.2, 0.36], ra: [0.37, 0.36, 0.33], k: 0.07, bone: 'head', reg: 0 },
    { a: [0, 1.47, 0.3], ra: [0.25, 0.16, 0.23], k: 0.09, bone: 'head', reg: 0 },
    { a: [0, 0.95, 0.52], ra: [0.17, 0.09, 0.13], k: 0.05, bone: 'head', reg: 0 },
    ...T.slice(0, -1).map((a, i): Prim => ({ a, b: T[i + 1], ra: tr[i], rb: tr[i + 1], k: i ? 0.03 : 0.07, bone: 'head', reg: 0 })),
    { a: [0, 0.82, 1.12], ra: [0.032, 0.03, 0.032], k: 0.008, bone: 'head', reg: 4, sub: true },
    ...mirrored([
      ...leg('arm_L', 0.23, 0.24), ...leg('leg_L', 0.23, -0.34),
      { a: [0.45, 1.24, 0.24], ra: [0.2, 0.235, 0.06], rot: [0, 0.55, -0.15], k: 0.04, bone: 'head', reg: 0 },
      { a: [0.47, 1.22, 0.29], ra: [0.14, 0.17, 0.035], rot: [0, 0.55, -0.15], k: 0.012, bone: 'head', reg: 5 },
    ]),
  ];
  if (ap.hasTail) prims.push({ a: [0, 0.9, -0.52], b: [0, 0.62, -0.72], ra: 0.05, rb: 0.03, k: 0.05, bone: 'tail', reg: 0 }, { a: [0, 0.6, -0.73], ra: [0.055, 0.08, 0.05], k: 0.02, bone: 'tail', reg: 2 });
  const eyes = eyesOn(prims, 0.2, 1.26, 0.088, { yaw: 0.3, brow: [1.35, 1.1, 0.02, 2] });
  return toon(ap, glow, {
    prims, joints: JOINTS({ head: [0, 1.05, 0.12], arm_L: [0.23, 0.6, 0.24], arm_R: [-0.23, 0.6, 0.24], leg_L: [0.23, 0.55, -0.34], leg_R: [-0.23, 0.55, -0.34], tail: [0, 0.92, -0.48] }),
    eyes, mouth: [], look: LOOK('#2a63b8', '#8fe4ff'), face: [0, 1.15, 0.5], faceR: 0.36, height: 1.95, armRestZ: 0, voxel: 0.019, grip: [0.05, -0.45, 0.2], blush: [0.29, 1.14, 0.55],
    paint: (p, out) => {
      if (p.z > 0.62 && Math.abs(p.x) < 0.14 && p.y < 1.05) out.multiplyScalar(0.86 + 0.14 * smooth(-0.3, 0.3, Math.sin((p.z * 0.9 - p.y) * 62))); // anillos de la trompa
      out.lerp(C('#f4fbff'), smooth(0.35, 0.75, p.ny + (noise3(p.x * 9, p.y * 9, p.z * 9) - 0.5) * 0.7) * (p.z < 0.2 && p.y > 0.8 ? 0.95 : 0)); // nieve en el lomo
    },
    parts: (b, body) => {
      const hd = body.rigid('head'), a = C(ap.primaryColor), acc = C(ap.accentColor), ice = C(glow).lerp(C('#ffffff'), 0.35).multiplyScalar(1.25);
      tufts(b.soft, body, { d: 0.062, len: 0.15, w: 0.036, a: a.clone().multiplyScalar(0.42), z: a.clone().lerp(C('#ffffff'), 0.22), on: (q) => q.reg[0] > 0.8 && q.y > 0.55 && q.y < 0.98 && q.z < 0.2 && Math.abs(q.nz) < 0.98 });
      tufts(b.soft, body, { d: 0.05, len: 0.17, w: 0.032, a: a.clone().multiplyScalar(0.4), z: a.clone().lerp(C('#ffffff'), 0.25), on: (q) => q.y > 1.42 && q.y < 1.54 && q.z > 0.12, flow: (p) => [p.x * 2, -0.5, p.z > 0.4 ? 0.7 : 0] });
      both((s) => b.hard.sweep({ pts: [v(s * 0.15, 0.98, 0.58), v(s * 0.25, 0.85, 0.74), v(s * 0.27, 0.86, 0.92), v(s * 0.2, 0.97, 1.02)], segs: 14, rings: 18, r: (t) => 0.048 * Math.sqrt(1 - t * t * 0.96), color: (t) => C('#e6cf9e').lerp(C('#fffaf0'), t), skin: hd }));
      for (const [x, z, h, l] of [[0, -0.36, 0.3, 0], [0.14, -0.2, 0.2, 0.35], [-0.15, -0.24, 0.23, -0.35], [0.06, -0.5, 0.18, 0.1]]) { const p = body.cast([x, 1.9, z], [0, -1, 0]); gem(b.glow, [p.x, p.y - 0.04, p.z], [l, 1, -0.3], h * 0.27, h, ice, body.rigid('body')); }
      if (ap.hasCrest) { // Gorro de lana
        const m = M([0, 1.53, 0.27], 1, [-0.16, 0, -0.1]), dk = acc.clone().multiplyScalar(0.6);
        b.soft.mesh(lathe([[0.001, 0.2], [0.09, 0.185], [0.17, 0.12], [0.215, 0.02], [0.225, -0.03]]), m, acc, hd);
        b.soft.sweep({ pts: ringPts([0, 0, 0], 0.225, 0.225).map((p) => p.applyMatrix4(m)), segs: 10, rings: 120, flat: 1.25, r: () => 0.044, bump: (t) => 1 + 0.1 * Math.sin(t * 6.2832 * 26), color: (t) => C('#fff4e0').lerp(dk, 0.12 + 0.12 * Math.sin(t * 6.2832 * 26)), skin: hd });
        const rd = rng(3), c = v(0, 0.24, 0).applyMatrix4(m);
        for (let i = 0; i < 70; i++) { const d = v(rd() - 0.5, rd() - 0.45, rd() - 0.5).normalize(); b.soft.sweep({ pts: [c, c.clone().addScaledVector(d, 0.095)], segs: 5, rings: 3, r: (t) => 0.024 * (1 - t * 0.5), color: (t) => C('#fff4e0').multiplyScalar(0.6 + 0.4 * t), skin: hd }); }
      }
    },
  });
};

// ------------------------------------------------------------------ 3. Pez globo
const pufo: Build = (ap, glow) => {
  const prims: Prim[] = [
    { a: [0, 1.05, 0], ra: [0.56, 0.52, 0.54], k: 0, bone: 'head', reg: 0 },
    { a: [0, 0.99, 0.5], ra: [0.12, 0.09, 0.09], k: 0.06, bone: 'head', reg: 5 },
    { a: [0, 1.0, -0.48], b: [0, 1.02, -0.72], ra: 0.17, rb: 0.075, k: 0.1, bone: 'tail', reg: 0 },
    ...mirrored([
      { a: [0.68, 1.02, 0.04], ra: [0.17, 0.12, 0.035], rot: [0.2, 0.35, 0.25], k: 0.05, bone: 'arm_L', reg: 5 },
      { a: [0.8, 1.08, 0.0], ra: [0.09, 0.05, 0.026], rot: [0.2, 0.35, 0.5], k: 0.03, bone: 'arm_L', reg: 5 },
      { a: [0.79, 0.97, 0.0], ra: [0.09, 0.05, 0.026], rot: [0.2, 0.35, -0.15], k: 0.03, bone: 'arm_L', reg: 5 },
      { a: [0.17, 0.56, 0.12], ra: [0.075, 0.09, 0.03], rot: [0.5, 0, 0.3], k: 0.04, bone: 'body', reg: 5 },
    ]),
  ];
  if (ap.hasTail) for (const [y, l] of [[0.2, 0.17], [0, 0.13], [-0.2, 0.17]]) prims.push({ a: [0, 1.02 + y * 0.35, -0.75], b: [0, 1.02 + y * 1.2, -0.8 - l], ra: 0.07, rb: 0.05, k: 0.05, bone: 'tail', reg: 5 });
  if (ap.hasCrest) for (const [z, h] of [[0.12, 0.13], [-0.04, 0.21], [-0.2, 0.15]]) prims.push({ a: [0, 1.5, z], b: [0, 1.56 + h, z - 0.13], ra: 0.06, rb: 0.035, k: 0.06, bone: 'head', reg: 5 });
  prims.push({ a: [0, 0.985, 0.6], ra: [0.062, 0.036, 0.07], k: 0.02, bone: 'head', reg: 4, sub: true });
  const eyes = eyesOn(prims, 0.25, 1.2, 0.155, { yaw: 0.3, tilt: 0.1, out: 0.035, brow: [1.05, 1.2, 0.026, 2] });
  return toon(ap, glow, {
    prims, joints: JOINTS({ head: [0, 1.0, 0], arm_L: [0.53, 1.02, 0.05], arm_R: [-0.53, 1.02, 0.05], tail: [0, 1.0, -0.5] }), eyes, mouth: [], look: LOOK('#b02a7a', '#ff9ad0', { irisR: 0.56 }),
    face: [0, 1.1, 0.4], faceR: 0.38, height: 1.85, coat: 0.7, rough: 0.32, armRestZ: 0, blush: [0.33, 1.0, 0.42], grip: [0.3, -0.1, 0.1],
    paint: (p, out) => {
      const n = noise3(p.x * 4, p.y * 4, p.z * 4) * 0.12;
      if (p.reg[5] < 0.5) out.lerp(C(ap.secondaryColor), smooth(1.02, 0.94, p.y + n));
      const c = cell3(p.x * 6.5, p.y * 6.5, p.z * 6.5);
      if (p.reg[0] > 0.6 && p.y > 1.12) out.lerp(C(ap.primaryColor).multiplyScalar(0.45), (1 - smooth(0.26, 0.32, c[0])) * 0.85);
      if (p.reg[5] > 0.5 && Math.abs(p.x) > 0.55) out.multiplyScalar(0.8 + 0.2 * Math.sin(Math.atan2(p.y - 1.02, Math.abs(p.x) - 0.5) * 22));
    },
    parts: (b, body) => {
      const base = C(ap.primaryColor), tip = C('#fff6dc');
      for (const { p, n } of body.scatter(0.17, 8, (q) => q.reg[5] < 0.2 && q.reg[4] < 0.2 && !(q.z > 0.33 && q.y > 0.86 && Math.abs(q.x) < 0.46) && q.z > -0.5))
        b.hard.sweep({ pts: [p.clone().addScaledVector(n, -0.02), p.clone().addScaledVector(n, 0.055), p.clone().addScaledVector(n, 0.13).add(v(0, 0, -0.02))], segs: 10, rings: 7, r: (t) => 0.036 * Math.pow(1 - t, 0.75), color: (t) => (p.y < 1 ? C(ap.secondaryColor) : base).clone().lerp(tip, smooth(0.15, 0.7, t)), skin: body.rigid('head') });
      const rd = rng(2);
      for (let i = 0; i < 7; i++) b.gloss.mesh(new THREE.SphereGeometry(0.025 + rd() * 0.035, 14, 10), M([(rd() - 0.5) * 0.5 + 0.1, 1.72 + i * 0.05, 0.35 + rd() * 0.25]), C('#bff4ff').multiplyScalar(1.1), body.rigid('body'));
    },
  });
};

// ------------------------------------------------------------------ 4. Murciélago travieso
const noctul: Build = (ap, glow) => {
  const F: V3[] = [[1.12, 1.5, -0.14], [1.2, 1.08, -0.16], [0.88, 0.72, -0.14], [0.46, 0.68, -0.08]], W: V3 = [0.68, 1.34, -0.1];
  const prims: Prim[] = [
    { a: [0, 0.96, 0], ra: [0.4, 0.4, 0.35], k: 0, bone: 'head', reg: 0 },
    { a: [0, 0.78, 0.1], ra: [0.28, 0.24, 0.26], k: 0.06, bone: 'head', reg: 1 },
    { a: [0, 0.99, 0.35], ra: [0.042, 0.03, 0.035], k: 0.012, bone: 'head', reg: 5 },
    ...mirrored([
      { a: [0.27, 1.48, -0.04], ra: [0.17, 0.35, 0.075], rot: [0, 0.2, -0.38], k: 0.06, bone: 'head', reg: 0 },
      { a: [0.285, 1.49, 0.035], ra: [0.105, 0.26, 0.05], rot: [0, 0.2, -0.38], k: 0.015, bone: 'head', reg: 5, sub: true },
      { a: [0.3, 1.02, -0.06], b: W, ra: 0.062, rb: 0.045, k: 0.05, bone: 'arm_L', reg: 0 },
      ...F.map((f): Prim => ({ a: W, b: f, ra: 0.04, rb: 0.014, k: 0.02, bone: 'arm_L', reg: 0 })),
      { a: W, b: [W[0] + 0.03, W[1] + 0.13, -0.05], ra: 0.036, rb: 0.018, k: 0.02, bone: 'arm_L', reg: 1 },
      { a: [0.13, 0.62, 0.04], b: [0.14, 0.5, 0.06], ra: 0.07, rb: 0.055, k: 0.04, bone: 'leg_L', reg: 0 },
      ...[-0.04, 0, 0.04].map((d): Prim => ({ a: [0.14 + d, 0.47, 0.1], b: [0.14 + d * 1.5, 0.43, 0.15], ra: 0.028, rb: 0.02, k: 0.014, bone: 'leg_L', reg: 5 })),
    ]),
  ];
  if (ap.hasTail) prims.push({ a: [0, 0.68, -0.28], b: [0, 0.55, -0.55], ra: 0.05, rb: 0.03, k: 0.05, bone: 'tail', reg: 0 }, { a: [0, 0.55, -0.55], b: [0, 0.68, -0.75], ra: 0.03, rb: 0.02, k: 0.02, bone: 'tail', reg: 0 }, { a: [0, 0.74, -0.8], ra: [0.075, 0.075, 0.03], rot: [0.6, 0, 0.78], k: 0.02, bone: 'tail', reg: 5 });
  const mouth = carveMouth(prims, (t) => [-0.17 + 0.36 * t, 0.86 - 0.05 * Math.sin(t * Math.PI) + 0.05 * t * t], 12, (t) => 0.01 + 0.013 * Math.sin(Math.PI * t), 4);
  const eyes = eyesOn(prims, 0.155, 1.08, 0.125, { tilt: 0.3, squint: 0.88, yaw: 0.15, brow: [0.8, 1.35, 0.026, 2] });
  return toon(ap, glow, {
    prims, joints: JOINTS({ head: [0, 0.75, 0], arm_L: [0.3, 1.02, -0.05], arm_R: [-0.3, 1.02, -0.05], leg_L: [0.13, 0.62, 0.04], leg_R: [-0.13, 0.62, 0.04], tail: [0, 0.68, -0.28] }), eyes, mouth, mouthW: 0.021,
    look: LOOK('#d88a00', '#fff07a', { pupil: 'slit', pupilR: 0.42, irisR: 0.62 }), face: [0, 1.0, 0.24], faceR: 0.32, height: 1.85, armRestZ: 0, blush: [0.26, 0.95, 0.26], blushC: '#ff5ac8', grip: [0.36, 0.2, 0.05],
    parts: (b, body) => {
      const hd = body.rigid('head'), a = C(ap.primaryColor), acc = C(ap.accentColor);
      fang(b.hard, [mouth[3][0], mouth[3][1] + 0.01, mouth[3][2]], -0.065, 0.02, hd); fang(b.hard, [mouth[9][0], mouth[9][1] + 0.01, mouth[9][2]], -0.065, 0.02, hd);
      tufts(b.soft, body, { d: 0.06, len: 0.1, w: 0.03, a: C(ap.secondaryColor).multiplyScalar(0.7), z: C(ap.secondaryColor), on: (q) => q.reg[1] > 0.6 && q.z > 0.1 && q.y < 0.8 && q.y > 0.6 });
      tufts(b.soft, body, { d: 0.055, len: 0.14, w: 0.032, a: a.clone().multiplyScalar(0.55), z: a.clone().lerp(C('#ffffff'), 0.25), on: (q) => q.y > 1.27 && q.y < 1.42 && Math.abs(q.x) < 0.1 && q.z > -0.1, flow: () => [0.2, 0.6, 1] });
      both((s) => {
        const P = (p: V3) => v(p[0] * s, p[1], p[2]), O = P(W), tips = [...F.map(P), P([0.26, 0.86, -0.06])], pos: number[] = [], ix: number[] = [], N = 12, R = 8;
        tips.slice(0, -1).forEach((_, k) => { for (let i = 0; i <= N; i++) for (let j = 0; j <= R; j++) {
          const t = i / N, q = j / R, e = tips[k].clone().lerp(tips[k + 1], t).lerp(O, 0.22 * Math.sin(Math.PI * t)), p = O.clone().lerp(e, q);
          p.z -= 0.05 * Math.sin(Math.PI * t) * q; pos.push(p.x, p.y, p.z);
          if (i < N && j < R) { const c = (k * (N + 1) + i) * (R + 1) + j; ix.push(c, c + 1, c + R + 1, c + 1, c + R + 2, c + R + 1); }
        } });
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(ix); g.computeVertexNormals();
        b.soft.mesh(g, new THREE.Matrix4(), acc, body.rigid(s > 0 ? 'arm_L' : 'arm_R'));
      });
      if (ap.hasCrest) b.glow.mesh(new THREE.TorusGeometry(0.055, 0.016, 10, 24), M([0.44, 1.52, 0.0], 1, [0, 0.9, 0]), C('#ffd23a').multiplyScalar(1.2), hd); // pendiente de aro
    },
  });
};

// ------------------------------------------------------------------ 5. Gólem de roca
const petrin: Build = (ap, glow) => {
  const prims: Prim[] = [
    { a: [0, 0.62, 0], ra: [0.32, 0.24, 0.27], k: 0, bone: 'body', reg: 0 },
    { a: [0, 0.95, -0.02], ra: [0.46, 0.31, 0.34], k: 0.06, bone: 'body', reg: 0 },
    { a: [0, 1.36, 0.1], ra: [0.32, 0.26, 0.28], k: 0.04, bone: 'head', reg: 0 },
    { a: [0, 1.2, 0.2], ra: [0.24, 0.1, 0.2], k: 0.03, bone: 'head', reg: 1 },
    { a: [0, 0.93, 0.3], ra: [0.085, 0.085, 0.05], k: 0.012, bone: 'body', reg: 5 },
    ...mirrored([
      { a: [0.52, 1.1, 0], ra: [0.21, 0.2, 0.21], k: 0.03, bone: 'arm_L', reg: 0 },
      { a: [0.6, 0.95, 0.01], b: [0.7, 0.72, 0.05], ra: 0.1, rb: 0.09, k: 0.03, bone: 'arm_L', reg: 1 },
      { a: [0.75, 0.48, 0.1], ra: [0.21, 0.215, 0.22], k: 0.03, bone: 'arm_L', reg: 0 },
      ...[0.2, 0.1, 0].map((z, i): Prim => ({ a: [0.83 - i * 0.005, 0.32, z + 0.06], b: [0.74, 0.27, z + 0.07], ra: 0.068, rb: 0.06, k: 0.014, bone: 'arm_L', reg: 0 })),
      { a: [0.62, 0.42, 0.26], b: [0.66, 0.33, 0.31], ra: 0.06, rb: 0.055, k: 0.016, bone: 'arm_L', reg: 0 },
      { a: [0.2, 0.42, 0], b: [0.23, 0.2, 0.01], ra: 0.14, rb: 0.13, k: 0.04, bone: 'leg_L', reg: 1 },
      { a: [0.24, 0.12, 0.05], ra: [0.18, 0.13, 0.22], k: 0.03, bone: 'leg_L', reg: 0 },
    ]),
  ];
  const mouth = carveMouth(prims, (t) => [-0.14 + 0.28 * t, 1.2 + 0.012 * Math.sin(t * 22)], 12, () => 0.013, 4);
  const eyes = eyesOn(prims, 0.13, 1.37, 0.085, { squint: 0.85, brow: [0.95, 1.2, 0.05, 0] });
  return toon(ap, glow, {
    prims, joints: JOINTS({ head: [0, 1.15, 0.05], arm_L: [0.46, 1.08, 0], arm_R: [-0.46, 1.08, 0], leg_L: [0.2, 0.42, 0], leg_R: [-0.2, 0.42, 0] }), eyes, mouth, look: LOOK('#0a8f8a', '#7affea', { irisR: 0.6 }),
    face: [0, 1.33, 0.24], faceR: 0.29, height: 2.0, rough: 0.85, coat: 0, voxel: 0.0185, grip: [0.3, -0.75, 0.2], gear: 0.85,
    relief: (x, y, z, reg) => {
      const face = 1 - smooth(0.2, 0.36, Math.hypot(x, y - 1.33, z - 0.24)), c = cell3(x * 4.6, y * 4.6, z * 4.6);
      return ((smooth(0, 0.3, c[1] - c[0]) - 0.6) * 0.022 * (1 - face * 0.85) + (noise3(x * 26, y * 26, z * 26) - 0.5) * 0.005) * (1 - reg[4]) * (1 - reg[2]) * (1 - reg[3]);
    },
    paint: (p, out) => {
      const id = cell3(p.x * 4.6, p.y * 4.6, p.z * 4.6);
      out.multiplyScalar(0.78 + 0.42 * id[2]).multiplyScalar(0.55 + 0.45 * smooth(0, 0.12, id[1] - id[0]));
      out.lerp(C('#6aa83c'), smooth(0.45, 0.75, p.ny + (fbm3(p.x * 6, p.y * 6, p.z * 6) - 0.5) * 1.1) * 0.95);
    },
    parts: (b, body) => {
      const g = C(ap.accentColor).multiplyScalar(1.35), g2 = g.clone().lerp(C('#ffffff'), 0.3);
      both((s) => {
        const k = body.rigid(s > 0 ? 'arm_L' : 'arm_R');
        for (const [x, y, z, r, h, l] of [[0.52, 1.24, 0, 0.065, 0.36, 0.25], [0.62, 1.2, -0.06, 0.045, 0.24, 0.9], [0.44, 1.24, -0.08, 0.045, 0.25, -0.2]]) gem(b.glow, [s * x, y, z], [s * l, 1, -0.25], r, h, r > 0.05 ? g : g2, k);
        gem(b.glow, [s * 0.9, 0.52, 0.06], [s * 1, 0.5, -0.1], 0.04, 0.2, g2, k);
      });
      if (ap.hasCrest) for (const [x, z, h, l] of [[0, 0.02, 0.34, 0], [0.11, 0, 0.23, 0.4], [-0.11, 0.02, 0.25, -0.4], [0.03, -0.13, 0.26, 0.1]]) gem(b.glow, [x, 1.56, z], [l, 1, -0.3], h * 0.19, h, h > 0.3 ? g : g2, body.rigid('head'));
    },
  });
};

// ------------------------------------------------------------------ 6. Slime coronado
const gelino: Build = (ap, glow) => {
  const drip = (a: number, r: number): Prim => ({ a: [Math.sin(a) * 0.62, 0.075, Math.cos(a) * 0.58], ra: [r, 0.075, r], k: 0.06, bone: 'body', reg: 0 });
  const prims: Prim[] = [
    { a: [0, 0.12, 0], ra: [0.62, 0.12, 0.58], k: 0, bone: 'body', reg: 0 },
    { a: [0, 0.5, 0], ra: [0.55, 0.42, 0.51], k: 0.1, bone: 'body', reg: 0 },
    { a: [0, 0.84, 0], ra: [0.47, 0.38, 0.44], k: 0.12, bone: 'head', reg: 0 },
    { a: [0, 1.1, -0.01], b: [0.02, 1.34, -0.04], ra: 0.27, rb: 0.12, k: 0.1, bone: 'head', reg: 0 },
    ...[0.3, 1.3, 2.4, 3.4, 4.2, 5.4].map((a, i) => drip(a, 0.13 + (i % 3) * 0.03)),
    ...mirrored([
      { a: [0.44, 0.62, 0.08], b: [0.66, 0.5, 0.2], ra: 0.13, rb: 0.1, k: 0.08, bone: 'arm_L', reg: 0 }, { a: [0.7, 0.47, 0.23], ra: 0.115, k: 0.04, bone: 'arm_L', reg: 0 },
    ]),
  ];
  const mouth = carveMouth(prims, (t) => [-0.17 + 0.34 * t, 0.69 - 0.075 * Math.sin(t * Math.PI)], 12, (t) => 0.012 + 0.03 * Math.sin(Math.PI * t), 4);
  const eyes = eyesOn(prims, 0.17, 0.9, 0.115, { tilt: 0, brow: [1.3, 1.4, 0.022, 2] });
  return toon(ap, glow, {
    prims, joints: JOINTS({ head: [0, 0.55, 0], arm_L: [0.42, 0.62, 0.06], arm_R: [-0.42, 0.62, 0.06] }), eyes, mouth, mouthW: 0.03, look: LOOK('#5a1fae', '#ffb0ff', { irisR: 0.6, pupilR: 0.55 }), face: [0, 0.8, 0.3], faceR: 0.33, height: 1.75,
    rough: 0.08, coat: 1, blush: [0.31, 0.78, 0.36], blushC: '#ff4fa0', armRestZ: 0, grip: [0.3, -0.15, 0.2],
    paint: (p, out) => {
      // Gelatina falsa: luz que atraviesa los bordes finos y núcleo oscuro
      const thin = 1 - smooth(0.02, 0.45, p.y) * 0.75, L = C(ap.secondaryColor);
      out.lerp(L, thin * 0.6 + smooth(0.55, 1, Math.abs(p.nx)) * 0.3);
      out.lerp(C(ap.primaryColor).multiplyScalar(0.55), smooth(0.4, 0.95, p.nz) * 0.35 * (1 - thin));
      const c = cell3(p.x * 5 + 3, p.y * 5, p.z * 5);
      out.lerp(L.clone().multiplyScalar(1.2), (1 - smooth(0.12, 0.17, c[0])) * (c[2] > 0.5 ? 0.75 : 0));
      if (p.reg[4] > 0.4 && p.y < 0.66) out.lerp(C('#ff7ab8'), smooth(0.655, 0.63, p.y));
    },
    parts: (b, body) => {
      const hd = body.rigid('head'), gold = C('#ffc02e'), dk = C('#b87410');
      if (!ap.hasCrest) return;
      const m = M([0.03, 1.27, -0.02], 1, [-0.1, 0, -0.16]);
      const pos: number[] = [], ix: number[] = [], N = 60;
      for (let i = 0; i <= N; i++) { const a = (i / N) * 6.2832, w = Math.abs(((i / N) * 5) % 1 - 0.5) * 2, h = 0.1 + 0.16 * Math.pow(w, 1.2), r = 0.215; for (const [y, q] of [[-0.05, r], [h, r * 1.2]]) pos.push(Math.sin(a) * q, y, Math.cos(a) * q); if (i < N) ix.push(i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(ix); g.computeVertexNormals();
      const inner = g.clone(); { const I = inner.index!; for (let i = 0; i < I.count; i += 3) { const q = I.getX(i); I.setX(i, I.getX(i + 1)); I.setX(i + 1, q); } inner.scale(0.97, 1, 0.97); inner.computeVertexNormals(); }
      b.gloss.mesh(g, m, gold, hd); b.gloss.mesh(inner, m, dk, hd);
      b.gloss.sweep({ pts: ringPts([0, -0.045, 0], 0.222, 0.222).map((p) => p.applyMatrix4(m)), segs: 10, rings: 60, r: () => 0.026, color: () => gold, skin: hd });
      for (let i = 0; i < 5; i++) {
        const a = (i / 5) * 6.2832, up = v(Math.sin(a) * 0.258, 0.27, Math.cos(a) * 0.258).applyMatrix4(m), mid = v(Math.sin(a + 0.628) * 0.23, 0.02, Math.cos(a + 0.628) * 0.23).applyMatrix4(m);
        b.gloss.mesh(new THREE.SphereGeometry(0.028, 14, 10), M(up.toArray() as V3), gold, hd);
        b.glow.mesh(facet(new THREE.OctahedronGeometry(0.036)), M(mid.toArray() as V3, [1, 1.3, 1]), C(i % 2 ? '#ff3a6e' : ap.accentColor).multiplyScalar(1.3), hd);
      }
    },
  });
};

// ------------------------------------------------------------------ 7. Tortuga boxeadora
const tortugo: Build = (ap, glow) => {
  const prims: Prim[] = [
    { a: [0, 0.62, 0.03], ra: [0.27, 0.27, 0.2], k: 0, bone: 'body', reg: 0 },
    { a: [0, 0.68, 0.1], ra: [0.25, 0.29, 0.16], k: 0.03, bone: 'body', reg: 1 },
    { a: [0, 0.72, -0.12], ra: [0.41, 0.42, 0.27], k: 0.02, bone: 'body', reg: 5 },
    { a: [0, 0.88, 0.03], b: [0, 1.1, 0.05], ra: 0.12, rb: 0.13, k: 0.05, bone: 'body', reg: 0 },
    { a: [0, 1.38, 0.06], ra: [0.345, 0.325, 0.33], k: 0.05, bone: 'head', reg: 0 },
    { a: [0, 1.24, 0.28], ra: [0.21, 0.12, 0.165], k: 0.07, bone: 'head', reg: 0 },
    ...mirrored([
      ...arm([0.25, 0.86, 0.05], [0.42, 0.72, 0.12], [0.43, 0.82, 0.28], [0.085, 0.07, 0.068]),
      { a: [0.15, 0.42, 0.02], b: [0.2, 0.18, 0.03], ra: 0.13, rb: 0.1, k: 0.05, bone: 'leg_L', reg: 0 }, ...foot(0.21, 1.05),
      { a: [0.05, 1.31, 0.445], ra: [0.014, 0.012, 0.02], k: 0.008, bone: 'head', reg: 4, sub: true },
    ] as Prim[]),
  ];
  if (ap.hasTail) prims.push({ a: [0, 0.42, -0.3], b: [0, 0.34, -0.5], ra: 0.075, rb: 0.015, k: 0.05, bone: 'tail', reg: 0 });
  const mouth = carveMouth(prims, (t) => [-0.17 + 0.34 * t, 1.205 - 0.02 * Math.sin(t * Math.PI) + 0.03 * t], 12, () => 0.012, 4);
  const eyes = eyesOn(prims, 0.145, 1.43, 0.11, { tilt: 0.26, squint: 0.88, brow: [0.82, 1.3, 0.03, 2] });
  return toon(ap, glow, {
    prims, joints: JOINTS({ head: [0, 1.08, 0.04], arm_L: [0.25, 0.86, 0.05], arm_R: [-0.25, 0.86, 0.05], tail: [0, 0.42, -0.3] }), eyes, mouth, look: LOOK('#7a3d10', '#ffb04a'), face: [0, 1.36, 0.26], faceR: 0.32, height: 1.85,
    blush: [0.27, 1.28, 0.26], grip: [0.2, 0, 0.3], armRestZ: 0,
    relief: (x, y, z, reg) => { if (reg[5] < 0.5) return 0; const c = cell3(x * 4.2 + 0.5, y * 4.2, 0.5 + z * 0.8); return ((1 - c[0]) * 0.03 - (1 - smooth(0, 0.12, c[1] - c[0])) * 0.022) * reg[5]; },
    paint: (p, out) => {
      if (p.reg[5] > 0.5) { const c = cell3(p.x * 4.2 + 0.5, p.y * 4.2, 0.5 + p.z * 0.8); out.multiplyScalar(0.8 + 0.5 * (1 - c[0])).lerp(C('#3a2412'), (1 - smooth(0.04, 0.12, c[1] - c[0])) * 0.85); }
      if (p.reg[1] > 0.5) out.multiplyScalar(0.82 + 0.18 * smooth(-0.4, 0.1, Math.sin(p.y * 42)));
      out.lerp(C(ap.primaryColor).multiplyScalar(0.55), p.reg[0] * smooth(0.7, 0.75, noise3(p.x * 14, p.y * 14, p.z * 14)) * 0.6 * (p.z < 0.2 ? 1 : 0));
    },
    parts: (b, body) => {
      const hd = body.rigid('head'), red = C('#e0262e'), rd = C('#8a0f16'), white = C('#fff3df');
      b.hard.sweep({ pts: Array.from({ length: 41 }, (_, i) => { const a = (i / 40) * 6.2832; return v(Math.sin(a) * 0.4, 0.72 + Math.cos(a) * 0.41, -0.06 - 0.04 * Math.abs(Math.cos(a))); }), segs: 12, rings: 70, r: () => 0.042, color: () => C('#e9c987'), skin: body.rigid('body') });
      both((s) => { // guantes de boxeo
        const k = body.rigid(s > 0 ? 'arm_L' : 'arm_R');
        b.gloss.mesh(new THREE.SphereGeometry(0.17, 28, 20), M([s * 0.42, 0.93, 0.42], [1, 1.02, 1.12], [0.3, 0, 0]), red, k);
        b.gloss.mesh(new THREE.CapsuleGeometry(0.062, 0.09, 8, 16), M([s * 0.3, 1.0, 0.44], 1, [0.5, 0, s * 0.45]), red.clone().multiplyScalar(0.85), k);
        const c = v(s * 0.43, 0.83, 0.3), ax = v(0, 0.6, 0.8).normalize(), u = v(1, 0, 0), w = new THREE.Vector3().crossVectors(ax, u);
        for (const [o, r, col] of [[0, 0.1, white], [0.045, 0.112, rd]] as Array<[number, number, THREE.Color]>) b.soft.sweep({ pts: Array.from({ length: 25 }, (_, i) => c.clone().addScaledVector(ax, o).addScaledVector(u, Math.cos((i / 24) * 6.2832) * r).addScaledVector(w, Math.sin((i / 24) * 6.2832) * r)), segs: 10, rings: 44, r: () => 0.03, color: () => col, skin: k });
      });
      if (ap.hasCrest) { // cinta de campeón
        const col = C(glow).lerp(C('#e0262e'), 0.75), pts = Array.from({ length: 45 }, (_, i) => { const a = 3.1 + (i / 44) * 6.42; return body.cast([Math.sin(a) * 0.8, 1.6 - Math.cos(a) * 0.01, 0.06 + Math.cos(a) * 0.8], [-Math.sin(a), 0, -Math.cos(a)]).add(v(Math.sin(a) * 0.008, 0, Math.cos(a) * 0.008)); });
        b.soft.sweep({ pts, segs: 10, rings: 90, flat: 2.4, r: () => 0.022, color: (t) => col.clone().multiplyScalar(0.85 + 0.15 * Math.sin(t * 90)), skin: hd });
        for (const [dx, l] of [[0.14, 0.4], [-0.05, 0.32]]) b.soft.sweep({ pts: [v(0.03, 1.6, -0.24), v(0.03 + dx * 0.6, 1.63, -0.4), v(0.03 + dx * 1.3, 1.55, -0.32 - l)], segs: 10, rings: 18, flat: 0.16, up: v(0.3, 1, 0), r: (t) => 0.032 + 0.03 * t, color: () => col, skin: hd });
      }
      fang(b.hard, [mouth[9][0], mouth[9][1] - 0.01, mouth[9][2]], 0.045, 0.018, hd);
    },
  });
};

// ------------------------------------------------------------------ 8. Tigre ninja
const kuro: Build = (ap, glow) => {
  const prims: Prim[] = [
    { a: [0, 0.5, 0], ra: [0.205, 0.19, 0.18], k: 0, bone: 'body', reg: 5 },
    { a: [0, 0.76, 0], ra: [0.21, 0.21, 0.175], k: 0.1, bone: 'body', reg: 5 },
    { a: [0, 0.88, 0], b: [0, 1.04, 0.01], ra: 0.12, rb: 0.135, k: 0.06, bone: 'body', reg: 0 },
    { a: [0, 1.36, 0], ra: [0.4, 0.335, 0.345], k: 0.05, bone: 'head', reg: 0 },
    { a: [0, 1.21, 0.27], ra: [0.17, 0.1, 0.13], k: 0.07, bone: 'head', reg: 1 },
    { a: [0, 1.285, 0.385], ra: [0.042, 0.028, 0.028], k: 0.01, bone: 'head', reg: 3 },
    ...mirrored([
      { a: [0.33, 1.22, 0.1], b: [0.45, 1.13, 0.02], ra: 0.11, rb: 0.02, k: 0.06, bone: 'head', reg: 1 },
      { a: [0.27, 1.6, -0.02], ra: [0.13, 0.14, 0.07], rot: [0, 0.2, -0.4], k: 0.05, bone: 'head', reg: 0 },
      { a: [0.28, 1.61, 0.05], ra: [0.075, 0.085, 0.045], rot: [0, 0.2, -0.4], k: 0.015, bone: 'head', reg: 1, sub: true },
      ...arm([0.2, 0.84, 0], [0.38, 0.66, 0.03], [0.46, 0.5, 0.1], [0.085, 0.068, 0.076], 0), ...hand([0.48, 0.43, 0.125], 0.95, 'arm_L', 0),
      { a: [0.14, 0.43, 0], b: [0.18, 0.18, 0.01], ra: 0.135, rb: 0.1, k: 0.06, bone: 'leg_L', reg: 5 }, ...foot(0.19, 1.02, 0),
    ] as Prim[]),
  ];
  if (ap.hasTail) { const T: V3[] = [[0, 0.44, -0.13], [0.02, 0.36, -0.42], [0.1, 0.52, -0.68], [0.12, 0.86, -0.74], [0.02, 1.08, -0.68]]; for (let i = 0; i < 4; i++) prims.push({ a: T[i], b: T[i + 1], ra: 0.066, rb: 0.062, k: 0.03, bone: 'tail', reg: 0 }); }
  const mouth = carveMouth(prims, (t) => [-0.13 + 0.28 * t, 1.185 - 0.03 * Math.sin(t * 6.2832) * (t < 0.5 ? 1 : -1) + 0.03 * t * t], 14, () => 0.011, 4);
  const eyes = eyesOn(prims, 0.17, 1.4, 0.118, { tilt: 0.34, squint: 0.8, brow: [0.72, 1.42, 0.028, 1] });
  return toon(ap, glow, {
    prims, joints: JOINTS(), eyes, mouth, look: LOOK('#1f8a3a', '#d8ff5a', { pupil: 'slit', pupilR: 0.5, irisR: 0.6 }), face: [0, 1.34, 0.22], faceR: 0.34, height: 1.85,
    paint: (p, out) => {
      const dark = C('#1b1420'), head = p.y > 1.08;
      if (p.reg[0] > 0.5) {
        const w = noise3(p.x * 8, p.y * 8, p.z * 8) * 1.3;
        const st = head ? Math.sin(Math.atan2(p.y - 1.33, Math.abs(p.x)) * 9 + w) : Math.sin((p.z < -0.2 ? (p.z - p.y) * 30 : p.y * 42) + w);
        const zone = head ? smooth(0.23, 0.32, Math.hypot(p.x, (p.y - 1.3) * 1.1)) * (p.y > 1.18 ? 1 : 0.4) : 1;
        out.lerp(dark, smooth(0.45, 0.6, st) * zone);
        if (head && Math.abs(p.x) < 0.09 && p.y > 1.53) out.lerp(dark, smooth(0.2, 0.5, Math.sin(p.y * 62)) * (1 - smooth(0.05, 0.09, Math.abs(p.x))));
      }
      // Antifaz ninja
      const band = smooth(1.29, 1.31, p.y) * (1 - smooth(1.5, 1.52, p.y));
      if (head && ap.hasCrest) out.lerp(C(ap.accentColor), band * (p.reg[1] < 0.6 ? 1 : 0));
      if (p.reg[5] > 0.5) out.lerp(C('#0c0a12'), smooth(0.02, 0.0, Math.abs(p.x - (p.y - 0.62) * 0.55)) * (p.z > 0 ? 0.8 : 0)); // solapa del kimono
    },
    parts: (b, body) => {
      const red = C(glow).lerp(C('#d8202c'), 0.6), sk = body.rigid('body'), hd = body.rigid('head'), acc = C(ap.accentColor);
      scarf(b, body, red, [0, 0.96, 0], 0.18, 0.17, 0.056, [[0.18, 0.55, -0.24], [0, 0.42, -0.32]]);
      if (ap.hasCrest) for (const [dx, l] of [[0.16, 0.34], [-0.06, 0.28]]) b.soft.sweep({ pts: [v(0.02, 1.4, -0.33), v(0.02 + dx * 0.6, 1.45, -0.46), v(0.02 + dx * 1.3, 1.36, -0.4 - l)], segs: 10, rings: 18, flat: 0.18, up: v(0.3, 1, 0), r: (t) => 0.035 + 0.035 * t, color: () => acc, skin: hd });
      b.soft.sweep({ pts: ringPts([0, 0.56, 0], 0.222, 0.2), segs: 10, rings: 60, flat: 1.6, r: () => 0.032, color: () => red, skin: sk });
      // Katana a la espalda
      const A = v(0.34, 0.5, -0.22), B = v(-0.3, 1.16, -0.24), at = (t: number) => A.clone().lerp(B, t).add(v(0, 0, -0.03 * Math.sin(t * 3.1)));
      b.gloss.sweep({ pts: [at(0), at(0.4), at(0.76)], segs: 14, rings: 20, flat: 0.6, r: () => 0.034, color: () => C('#7a1420'), skin: sk });
      b.gloss.mesh(new THREE.CylinderGeometry(0.066, 0.066, 0.016, 20), new THREE.Matrix4().compose(at(0.77), new THREE.Quaternion().setFromUnitVectors(v(0, 1, 0), B.clone().sub(A).normalize()), v(1, 1, 1)), C('#f0b93a'), sk);
      b.soft.sweep({ pts: [at(0.78), at(1.02)], segs: 12, rings: 30, r: () => 0.026, bump: (t, a) => 1 + 0.1 * Math.sin(t * 40 + a * 2), color: (t) => C('#1b1420').lerp(C('#e8dcc8'), Math.sin(t * 40) > 0.6 ? 0.8 : 0), skin: sk });
      both((s) => { const m = mouth[s > 0 ? 10 : 4]; fang(b.hard, [m[0], m[1] + 0.006, m[2]], -0.042, 0.014, hd); });
      toyClaws(b.hard, body, [{ p: [0.122, 0.05, 0.24], d: [-0.05, -0.1, 1], r: 0.02, l: 0.036, bone: 'leg_L' }, { p: [0.19, 0.05, 0.266], d: [0, -0.1, 1], r: 0.02, l: 0.038, bone: 'leg_L' }, { p: [0.258, 0.05, 0.24], d: [0.1, -0.1, 1], r: 0.02, l: 0.036, bone: 'leg_L' }], C('#fff1d6'));
    },
  });
};

// ------------------------------------------------------------------ 9. Cangrejo pirata
const tenazas: Build = (ap, glow) => {
  const claw = (s: 1 | -1, S: number): Prim[] => {
    const bone = s > 0 ? 'arm_L' : 'arm_R', c: V3 = [s * (0.72 + 0.12 * S), 0.78 + 0.16 * S, 0.34], q = (x: number, y: number, z: number): V3 => [c[0] + s * x * S, c[1] + y * S, c[2] + z * S];
    return [
      { a: [s * 0.5, 0.66, 0.16], b: [s * 0.72, 0.62, 0.28], ra: 0.085, rb: 0.08, k: 0.04, bone, reg: 0 }, { a: [s * 0.72, 0.62, 0.28], b: q(0, -0.13, 0), ra: 0.075, rb: 0.085 * S, k: 0.03, bone, reg: 0 },
      { a: q(0, 0.02, 0), ra: [0.19 * S, 0.2 * S, 0.14 * S], k: 0.03, bone, reg: 0 },
      { a: q(0.09, 0.12, 0), b: q(0.05, 0.4, 0.02), ra: 0.115 * S, rb: 0.03 * S, k: 0.03, bone, reg: 0 }, { a: q(-0.12, 0.12, 0.02), b: q(-0.1, 0.32, 0.04), ra: 0.075 * S, rb: 0.022 * S, k: 0.03, bone, reg: 0 },
      { a: q(-0.035, 0.16, 0), b: q(-0.03, 0.44, 0.02), ra: 0.018 * S, rb: 0.05 * S, k: 0.01, bone, reg: 1, sub: true },
    ];
  };
  const prims: Prim[] = [
    { a: [0, 0.6, 0], ra: [0.58, 0.31, 0.4], k: 0, bone: 'head', reg: 0 },
    { a: [0, 0.48, 0.1], ra: [0.48, 0.2, 0.33], k: 0.04, bone: 'head', reg: 1 },
    ...mirrored([
      { a: [0.19, 0.82, 0.24], b: [0.22, 1.04, 0.28], ra: 0.06, rb: 0.055, k: 0.05, bone: 'head', reg: 0 }, { a: [0.225, 1.12, 0.28], ra: 0.128, k: 0.03, bone: 'head', reg: 0 },
      ...[-0.24, -0.02, 0.2].flatMap((z): Prim[] => [
        { a: [0.42, 0.48, z], b: [0.76, 0.52, z * 1.5], ra: 0.07, rb: 0.058, k: 0.04, bone: 'leg_L', reg: 0 }, { a: [0.76, 0.52, z * 1.5], b: [0.92, 0.03, z * 2], ra: 0.056, rb: 0.018, k: 0.02, bone: 'leg_L', reg: 0 },
      ]),
    ]),
    ...claw(1, 0.85), ...claw(-1, 1.65),
  ];
  const mouth = carveMouth(prims, (t) => [-0.2 + 0.42 * t, 0.56 - 0.055 * Math.sin(t * Math.PI) + 0.04 * t * t], 14, (t) => 0.01 + 0.014 * Math.sin(Math.PI * t), 4);
  const eyes = eyesOn(prims, 0.225, 1.12, 0.115, { tilt: 0.24, squint: 0.9, yaw: 0.05, out: 0.012 }).slice(1); // el otro va bajo el parche
  return toon(ap, glow, {
    prims, joints: JOINTS({ head: [0, 0.45, 0], arm_L: [0.5, 0.66, 0.16], arm_R: [-0.5, 0.66, 0.16], leg_L: [0.42, 0.48, 0], leg_R: [-0.42, 0.48, 0] }), eyes, mouth, mouthW: 0.021, look: LOOK('#176a9c', '#7fe0ff'), face: [0, 0.8, 0.3], faceR: 0.36, height: 1.6,
    coat: 0.8, rough: 0.35, armRestZ: 0, blush: [0.35, 0.64, 0.29], grip: [0.35, 0.3, 0.2],
    paint: (p, out) => { const c = cell3(p.x * 8, p.y * 8, p.z * 8); if (p.reg[0] > 0.6 && (p.y > 0.68 || Math.abs(p.x) > 0.6)) out.lerp(C('#ffd2a0'), (1 - smooth(0.1, 0.17, c[0])) * (c[2] > 0.45 ? 0.7 : 0)); if (Math.abs(p.x) > 0.6 && p.y > 0.9) out.lerp(C(ap.primaryColor).multiplyScalar(0.45), smooth(1.05, 1.45, p.y) * 0.5); },
    parts: (b, body) => {
      const hd = body.rigid('head'), navy = C(ap.accentColor), gold = C('#ffc23a'), white = C('#fff6e4');
      // Parche con cinta
      b.soft.mesh(new THREE.SphereGeometry(0.108, 22, 12, 0, 6.2832, 0, 1.25), M([0.228, 1.112, 0.325], [1, 0.75, 0.95], [1.57, 0, 0]), C('#17131c'), hd);
      b.soft.sweep({ pts: Array.from({ length: 25 }, (_, i) => { const a = (i / 24) * 6.2832; return v(0.225 + Math.sin(a) * 0.145, 1.13 + Math.sin(a) * 0.075, 0.28 + Math.cos(a) * 0.145); }), segs: 7, rings: 44, r: () => 0.012, color: () => C('#17131c'), skin: hd });
      if (ap.hasCrest) { // Bicornio con calavera
        const m = M([0, 0.9, -0.03], 1, [-0.18, 0, 0.08]);
        b.soft.mesh(lathe([[0.001, 0.36], [0.12, 0.34], [0.2, 0.24], [0.235, 0.08], [0.25, 0]]), m, navy, hd);
        const pos: number[] = [], ix: number[] = [], N = 48, R = 7;
        for (let i = 0; i <= N; i++) for (let j = 0; j <= R; j++) { const a = (i / N) * 6.2832, t = j / R, side = Math.abs(Math.sin(a)), r = 0.235 + t * (0.11 + 0.21 * side ** 3); pos.push(Math.sin(a) * r, 0.02 + t * t * (0.34 * Math.abs(Math.cos(a)) ** 0.7 + 0.03), Math.cos(a) * r * 0.92 - Math.cos(a) * t * 0.11); if (i < N && j < R) { const c = i * (R + 1) + j; ix.push(c, c + R + 1, c + 1, c + 1, c + R + 1, c + R + 2); } }
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(ix); g.computeVertexNormals();
        const edge = Array.from({ length: N + 1 }, (_, i) => v(pos[(i * (R + 1) + R) * 3], pos[(i * (R + 1) + R) * 3 + 1], pos[(i * (R + 1) + R) * 3 + 2]).applyMatrix4(m));
        b.soft.mesh(g, m, navy.clone().multiplyScalar(1.1), hd);
        b.gloss.sweep({ pts: edge, segs: 8, rings: 110, r: () => 0.016, color: () => gold, skin: hd });
        const S = (x: number, y: number, z: number, s: V3, c: THREE.Color) => b.hard.mesh(new THREE.SphereGeometry(1, 18, 12), m.clone().multiply(M([x, y, z], s)), c, hd);
        S(0, 0.225, 0.245, [0.072, 0.064, 0.022], white); S(0, 0.165, 0.245, [0.042, 0.032, 0.02], white);
        for (const s of [1, -1]) S(s * 0.028, 0.222, 0.264, [0.018, 0.021, 0.008], C('#17131c'));
        for (const s of [1, -1]) b.hard.sweep({ pts: [v(s * 0.11, 0.12, 0.25).applyMatrix4(m), v(-s * 0.11, 0.28, 0.225).applyMatrix4(m)], segs: 8, rings: 10, r: (t) => 0.012 + 0.012 * smooth(0.35, 0.5, Math.abs(t - 0.5)), color: () => white, skin: hd });
      }
      const m = mouth[10]; b.gloss.mesh(new THREE.CapsuleGeometry(0.02, 0.022, 4, 10), M([m[0], m[1] - 0.004, m[2] - 0.002], [1, 1, 0.6]), gold, hd); // diente de oro
      for (const i of [4, 6]) b.hard.mesh(new THREE.CapsuleGeometry(0.018, 0.018, 4, 10), M([mouth[i][0], mouth[i][1], mouth[i][2] - 0.004], [1, 1, 0.6]), white, hd);
    },
  });
};

// ------------------------------------------------------------------ 10. Calabaza hechicera
const calabrujo: Build = (ap, glow) => {
  const prims: Prim[] = [
    { a: [0, 0.76, 0], ra: [0.2, 0.22, 0.175], k: 0, bone: 'body', reg: 5 },
    { a: [0, 0.6, 0], b: [0, 0.3, 0], ra: 0.23, rb: 0.33, k: 0.08, bone: 'body', reg: 5 },
    { a: [0, 0.16, 0], ra: [0.4, 0.07, 0.37], k: 0.08, bone: 'body', reg: 5 },
    { a: [0, 0.96, 0], b: [0, 1.06, 0], ra: 0.09, rb: 0.1, k: 0.04, bone: 'body', reg: 1 },
    { a: [0, 1.36, 0.02], ra: [0.45, 0.345, 0.42], k: 0.03, bone: 'head', reg: 0 },
    ...mirrored([
      { a: [0.18, 0.88, 0], b: [0.38, 0.7, 0.05], ra: 0.08, rb: 0.09, k: 0.05, bone: 'arm_L', reg: 5 }, { a: [0.38, 0.7, 0.05], b: [0.47, 0.57, 0.13], ra: 0.092, rb: 0.125, k: 0.03, bone: 'arm_L', reg: 5 },
      { a: [0.48, 0.55, 0.14], b: [0.51, 0.49, 0.18], ra: 0.045, rb: 0.045, k: 0.01, bone: 'arm_L', reg: 1 }, ...hand([0.52, 0.45, 0.2], 0.72, 'arm_L', 1),
      { a: [0.15, 0.08, 0.14], ra: [0.1, 0.08, 0.17], k: 0.03, bone: 'leg_L', reg: 2 }, { a: [0.15, 0.13, 0.32], ra: 0.045, k: 0.05, bone: 'leg_L', reg: 2 },
    ] as Prim[]),
  ];
  // Cara tallada: ojos y sonrisa dejan ver la luz de dentro
  const surf = (x: number, y: number): V3 => castOnPrims(prims, [x, y, 1.6], [0, 0, -1]);
  const cut: Prim[] = [];
  for (const s of [1, -1]) {
    const a = surf(s * 0.09, 1.37), c = surf(s * 0.24, 1.47), d = surf(s * 0.245, 1.37);
    for (const [p, q, r] of [[a, c, 0.03], [a, d, 0.036], [c, d, 0.036]] as Array<[V3, V3, number]>) cut.push({ a: p, b: q, ra: r, rb: r, k: 0.012, bone: 'head', reg: 3, sub: true });
  }
  const mp = Array.from({ length: 15 }, (_, i): V3 => { const t = i / 14, x = -0.25 + 0.5 * t; return surf(x, 1.2 - 0.05 * Math.sin(Math.PI * t) + 0.035 * Math.abs(t - 0.5) * 2 + (i % 2 ? 0.032 : -0.012)); });
  for (let i = 0; i < 14; i++) { const w = 0.017 + 0.022 * Math.sin((Math.PI * (i + 0.5)) / 14); cut.push({ a: mp[i], b: mp[i + 1], ra: w, rb: w, k: 0.008, bone: 'head', reg: 3, sub: true }); }
  prims.push(...cut);
  const rib = (x: number, z: number) => Math.abs(Math.sin(Math.atan2(x, z - 0.02) * 5));
  return toon(ap, glow, {
    prims, joints: JOINTS({ head: [0, 1.06, 0], arm_L: [0.18, 0.88, 0], arm_R: [-0.18, 0.88, 0], leg_L: [0.15, 0.25, 0.08], leg_R: [-0.15, 0.25, 0.08] }), eyes: [], mouth: [], look: LOOK('#000000', '#000000'), hot: '#ffd21a', face: [0, 1.32, 0.28], faceR: 0.36, height: 2.2, grip: [0.34, -0.42, 0.22], gear: 0.7,
    relief: (x, y, z, reg) => (reg[0] > 0.5 && y > 1.02 ? -(1 - smooth(0, 0.55, rib(x, z))) * 0.036 * smooth(0.05, 0.25, Math.hypot(x, z)) * (z > 0.2 && Math.abs(x) < 0.3 ? 0.55 : 1) : reg[5] > 0.5 && y < 0.6 ? Math.sin(Math.atan2(x, z) * 11) * 0.012 * smooth(0.6, 0.25, y) : 0),
    paint: (p, out) => {
      if (p.reg[0] > 0.5) out.multiplyScalar(0.62 + 0.42 * smooth(0, 0.6, rib(p.x, p.z)));
      if (p.reg[5] > 0.5) { const c = cell3(p.x * 9, p.y * 9, p.z * 9); out.multiplyScalar(0.75 + 0.25 * smooth(0.1, 0.5, p.y)); if (c[2] > 0.62) out.lerp(C('#ffd85a'), (1 - smooth(0.07, 0.11, c[0])) * 0.95); out.lerp(C('#ffd85a'), smooth(0.02, 0.012, Math.abs(p.y - 0.2)) * 0.9); }
    },
    parts: (b, body) => {
      const hd = body.rigid('head'), pur = C(ap.accentColor), dk = pur.clone().multiplyScalar(0.55), leaf = C(ap.secondaryColor), fire = C(glow).multiplyScalar(1.6);
      // Cuello de hojas
      for (let i = 0; i < 11; i++) { const a = (i / 11) * 6.2832, s = Math.sin(a), c = Math.cos(a); b.soft.sweep({ pts: [v(s * 0.08, 0.99, c * 0.08), v(s * 0.2, 0.99, c * 0.18), v(s * 0.3, 0.9, c * 0.27)], segs: 12, rings: 12, flat: 0.16, up: v(s * 0.3, 1, c * 0.3), r: (t) => 0.066 * Math.sin(Math.PI * Math.min(0.99, 0.15 + t * 0.85)), color: (t) => leaf.clone().lerp(C('#e4ff8a'), t * 0.4), skin: body.rigid('body') }); }
      if (ap.hasCrest) { // Sombrero de punta caída
        const m = M([0, 1.62, -0.01], 1, [-0.14, 0, -0.1]);
        b.soft.mesh(lathe([[0.2, 0.05], [0.3, 0.015], [0.43, -0.02], [0.53, 0.0], [0.555, 0.02], [0.53, 0.035], [0.4, 0.025], [0.28, 0.06]], 40), m, pur, hd);
        b.soft.sweep({ pts: [v(0, 0, 0), v(0, 0.2, 0), v(0.02, 0.42, -0.04), v(0.14, 0.6, -0.1), v(0.32, 0.6, -0.12)].map((p) => p.applyMatrix4(m)), segs: 26, rings: 40, r: (t) => 0.285 * Math.pow(1 - t, 0.85) + 0.012, bump: (t, a) => 1 + 0.05 * Math.sin(t * 26 + a) * smooth(0.2, 0.5, t), color: (t) => pur.clone().lerp(dk, 0.25 + 0.25 * Math.sin(t * 26)), skin: hd });
        b.soft.sweep({ pts: ringPts([0, 0.075, 0], 0.278, 0.278).map((p) => p.applyMatrix4(m)), segs: 10, rings: 50, flat: 1.8, r: () => 0.026, color: () => C('#e08a1c'), skin: hd });
        b.gloss.mesh(new THREE.TorusGeometry(0.046, 0.013, 8, 4), m.clone().multiply(M([0, 0.075, 0.305], [1.1, 1, 1], [0, 0, 0.785])), C('#ffd24a'), hd);
        b.gloss.mesh(facet(new THREE.OctahedronGeometry(0.05)), m.clone().multiply(M([0.37, 0.59, -0.125], [1, 1.2, 0.6])), C('#ffd24a'), hd);
      } else b.hard.sweep({ pts: [v(0, 1.66, 0), v(0.02, 1.78, -0.01), v(0.1, 1.86, 0)], segs: 10, rings: 12, r: (t) => 0.06 - 0.02 * t, bump: (_, a) => 1 + 0.12 * Math.sin(a * 5), color: () => leaf.clone().multiplyScalar(0.7), skin: hd });
      // Báculo-farol
      const k = body.rigid('arm_R'), wood = C('#6a4424');
      b.hard.sweep({ pts: [v(-0.56, 0.06, 0.3), v(-0.53, 0.45, 0.26), v(-0.55, 0.95, 0.24), v(-0.56, 1.2, 0.24)], segs: 10, rings: 26, r: () => 0.026, bump: (t, a) => 1 + 0.14 * Math.sin(a * 3 + t * 22), color: (t) => wood.clone().multiplyScalar(0.75 + 0.3 * Math.sin(t * 30)), skin: k });
      for (const [dx, dz] of [[0.1, 0], [-0.1, 0], [0, 0.1], [0, -0.1]]) b.hard.sweep({ pts: [v(-0.56, 1.17, 0.24), v(-0.56 + dx, 1.25, 0.24 + dz), v(-0.56 + dx * 1.05, 1.38, 0.24 + dz), v(-0.56 + dx * 0.4, 1.47, 0.24 + dz * 0.4)], segs: 8, rings: 14, r: (t) => 0.02 * (1 - t * 0.7), color: () => wood, skin: k });
      b.glow.mesh(facet(new THREE.IcosahedronGeometry(0.075, 1)), M([-0.56, 1.32, 0.24]), fire, k);
      for (let i = 0; i < 3; i++) b.glow.sweep({ pts: [v(0, 1.02, 0.02), v((i - 1) * 0.06, 1.2, 0.12), v((i - 1) * 0.1, 1.34, 0.14)], segs: 8, rings: 8, r: (t) => 0.07 * (1 - t), color: () => fire, skin: hd });
    },
  });
};

const CREW: Partial<Record<EnemyArchetype, Build>> = {
  chispin_v2: chispin, tundrin_v2: tundrin, pufo_v2: pufo, noctul_v2: noctul, petrin_v2: petrin,
  gelino_v2: gelino, tortugo_v2: tortugo, kuro_v2: kuro, tenazas_v2: tenazas, calabrujo_v2: calabrujo,
};

export const buildJuvenileCrew: (ap: EnemyAppearance, glow: string) => JuvenileSculpt | null = (ap, glow) => CREW[ap.archetype]?.(ap, glow) ?? null;
