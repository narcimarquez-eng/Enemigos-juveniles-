import * as THREE from 'three';
import type { EnemyAppearance } from '../types/enemy';
import { C, JuvenileSculpt, carveMouth, fang, v } from './juvenileSculpts';
import { Build, Bufs, Eye, JOINTS, Joints, M, ToonSpec, arm, both, eyesOn, foot, hand, lathe, ringPts, toon } from './juvenileCrew';
import { PartBuffer, Prim, SculptedBody, SkinPoint, V3, castOnPrims, mirrored, smooth } from './sculptCore';

/** Segunda caja de juguetes de los juveniles V2: cuerpo rechoncho configurable, caras, gorros, herramientas y ropa. */
type Col = string | THREE.Color;
const col = (c: Col) => (typeof c === 'string' ? C(c) : c);
export const V = (p: V3) => v(p[0], p[1], p[2]);
export const X = (s: number, p: V3): V3 => [s * p[0], p[1], p[2]];
export const E = (a: V3, ra: V3 | number, bone: string, reg = 0, k = 0.05, rot?: V3, sub = false): Prim => ({ a, ra, bone, reg, k, rot, sub });
export const K = (a: V3, b: V3, ra: number, rb: number, bone: string, reg = 0, k = 0.04, sub = false): Prim => ({ a, b, ra, rb, bone, reg, k, sub });
export const chain = (pts: V3[], r: number[], bone: string, reg = 0, k = 0.04): Prim[] => pts.slice(0, -1).map((p, i) => K(p, pts[i + 1], r[i], r[i + 1], bone, reg, k));

export interface ChibiOptions { w?: number; head?: V3; hy?: number; belly?: boolean; arm?: number; hand?: number; handReg?: number; foot?: number; footReg?: number; armReg?: number; legReg?: number; fat?: number }
/** Cuerpo de cabezón a dos patas, con sus articulaciones. */
export function chibi(o: ChibiOptions = {}): { prims: Prim[]; joints: Joints } {
  const w = o.w ?? 1, f = o.fat ?? 1, d = (w - 1) * 0.2, hy = o.hy ?? 1.34, h = o.head ?? [0.375, 0.325, 0.335], a = o.arm ?? 1;
  const prims: Prim[] = [
    E([0, 0.5, 0], [0.21 * w * f, 0.19, 0.19 * w * f], 'body', 0, 0), E([0, 0.75, 0], [0.185 * w, 0.21, 0.165 * w], 'body', 0, 0.1),
    ...(o.belly === false ? [] : [E([0, 0.61, 0.08 * w], [0.155 * w * f, 0.22, 0.14 * w * f], 'body', 1, 0.05)]),
    K([0, 0.88, 0], [0, 1.04, 0], 0.115 * w, 0.13 * w, 'body', 0, 0.06), E([0, hy, 0], h, 'head', 0, 0.05),
    ...mirrored([
      ...arm([0.18 + d, 0.84, 0], [0.33 + d, 0.66, 0.04], [0.4 + d, 0.52, 0.12], [0.07 * a, 0.058 * a, 0.062 * a], o.armReg ?? 0), ...hand([0.41 + d, 0.47, 0.14], o.hand ?? 0.85, 'arm_L', o.handReg ?? 0),
      K([0.13 * w, 0.44, 0], [0.17 * w, 0.17, 0.01], 0.145 * f, 0.08 * f, 'leg_L', o.legReg ?? 0, 0.06), ...foot(0.18 * w, o.foot ?? 0.98, o.footReg ?? 0),
    ]),
  ];
  return { prims, joints: JOINTS({ arm_L: [0.18 + d, 0.84, 0], arm_R: [-0.18 - d, 0.84, 0] }) };
}
/** Patas de cuadrúpedo rechoncho. */
export const paws4 = (x: number, zf: number, zr: number, y: number, r: number, reg = 0, footReg = 0): Prim[] => mirrored([['arm_L', zf], ['leg_L', zr]].flatMap(([b, z]) => [K([x, y, z as number], [x + 0.02, 0.15, z as number], r, r * 0.8, b as string, reg, 0.07), E([x + 0.02, 0.08, (z as number) + 0.03], [r * 0.95, 0.08, r * 1.1], b as string, footReg, 0.035)]));

export interface FaceOptions {
  eye?: [x: number, y: number, r: number]; eo?: Parameters<typeof eyesOn>[4];
  /** Ancho, altura, caída, apertura y ladeo de la sonrisa. */ smile?: [w: number, y: number, dip: number, open: number, side?: number];
  muzzle?: { y: number; z: number; r: V3; reg?: number }; nose?: { y: number; r: V3; reg?: number };
}
export function face(prims: Prim[], o: FaceOptions): { eyes: Eye[]; mouth: V3[] } {
  if (o.muzzle) prims.push(E([0, o.muzzle.y, o.muzzle.z], o.muzzle.r, 'head', o.muzzle.reg ?? 1, 0.06));
  if (o.nose) { const p = castOnPrims(prims, [0, o.nose.y, 1.8], [0, 0, -1]); prims.push(E([0, o.nose.y, p[2] + 0.005], o.nose.r, 'head', o.nose.reg ?? 2, 0.012)); }
  let mouth: V3[] = [];
  if (o.smile) { const [w, y, dip, open, side = 0] = o.smile; mouth = carveMouth(prims, (t) => [-w + 2 * w * t, y - dip * Math.sin(t * Math.PI) + side * (t - 0.5)], 12, (t) => 0.011 + open * Math.sin(Math.PI * t), 4); }
  return { eyes: o.eye ? eyesOn(prims, ...o.eye, o.eo) : [], mouth };
}
/** Colmillos en los puntos dados de la boca (índices 0..11). */
export const fangs = (b: Bufs, body: SculptedBody, mouth: V3[], at: number[], len = 0.06, r = 0.019, on = 'head') => at.forEach((i) => { const p = mouth[i]; if (p) fang(b.hard, [p[0], p[1] - Math.sign(len) * -0.012, p[2]], -len, r, body.rigid(on)); });

// ------------------------------------------------------------------ geometría suelta
export const ball = (buf: PartBuffer, p: V3, s: V3 | number, c: Col, sk: SkinPoint, r: V3 = [0, 0, 0]) => buf.mesh(new THREE.SphereGeometry(1, 22, 14), M(p, s, r), col(c), sk);
export const cyl = (buf: PartBuffer, p: V3, r0: number, r1: number, h: number, c: Col, sk: SkinPoint, r: V3 = [0, 0, 0], n = 28) => buf.mesh(new THREE.CylinderGeometry(r0, r1, h, n), M(p, 1, r), col(c), sk);
export const tube = (buf: PartBuffer, pts: V3[], r: number | ((t: number) => number), c: Col | ((t: number) => THREE.Color), sk: SkinPoint | ((p: THREE.Vector3) => SkinPoint), o: { flat?: number; up?: V3; rings?: number; segs?: number } = {}) =>
  buf.sweep({ pts: pts.map(V), segs: o.segs ?? 12, rings: o.rings ?? 26, flat: o.flat, up: o.up && V(o.up), r: typeof r === 'number' ? () => r : r, color: typeof c === 'function' ? c : () => col(c).clone(), skin: sk });
/** Pluma, hoja o pétalo plano. */
export const petal = (buf: PartBuffer, pts: V3[], w: number, a: Col, z: Col, sk: SkinPoint, up: V3 = [0, 0, 1], flat = 0.22) => { const A = col(a), Z = col(z); tube(buf, pts, (t) => w * Math.sin(Math.PI * Math.min(0.97, 0.16 + t * 0.81)), (t) => A.clone().lerp(Z, t), sk, { flat, up, rings: 12, segs: 8 }); };
/** Malla de rejilla para telas. */
export function cloth(buf: PartBuffer, nx: number, ny: number, at: (u: number, w: number) => THREE.Vector3, c: Col, sk: SkinPoint | ((p: THREE.Vector3) => SkinPoint)) {
  const pos: number[] = [], uv: number[] = [], ix: number[] = [];
  for (let i = 0; i <= nx; i++) for (let j = 0; j <= ny; j++) { const p = at(i / nx, j / ny); pos.push(p.x, p.y, p.z); uv.push(i / nx, j / ny); if (i < nx && j < ny) { const a = i * (ny + 1) + j; ix.push(a, a + 1, a + ny + 1, a + 1, a + ny + 2, a + ny + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals();
  buf.mesh(g, new THREE.Matrix4(), col(c), sk);
}
export const strip = (buf: PartBuffer, m: THREE.Matrix4, pts: V3[], r: number | ((t: number) => number), c: Col | ((t: number) => THREE.Color), sk: SkinPoint, o: Parameters<typeof tube>[5] = {}) => tube(buf, pts.map((p) => V(p).applyMatrix4(m).toArray() as V3), r, c, sk, o);

// ------------------------------------------------------------------ gorros
export type Hat = 'chef' | 'sombrero' | 'crown' | 'top' | 'wizard' | 'knight' | 'viking' | 'nightcap' | 'pot' | 'cap';
export function hat(b: Bufs, sk: SkinPoint, kind: Hat, m: THREE.Matrix4, c1: Col, c2: Col, R = 0.3) {
  const A = col(c1), Z = col(c2), rim = (y: number, r: number, t: number, c: THREE.Color, buf = b.soft, flat = 1) => buf.sweep({ pts: ringPts([0, y, 0], r, r).map((p) => p.applyMatrix4(m)), segs: 10, rings: 64, flat, r: () => t, color: () => c.clone(), skin: sk });
  const turn = (buf: PartBuffer, p: Array<[number, number]>, c: THREE.Color) => buf.mesh(lathe(p.map(([r, y]) => [Math.max(0.001, r * R), y * R]), 44), m, c, sk);
  if (kind === 'chef') { rim(0.06 * R, R, 0.045, A, b.soft, 1.7); for (let i = 0; i < 8; i++) { const a = i * 0.785; b.soft.mesh(new THREE.SphereGeometry(0.52 * R, 16, 12), m.clone().multiply(M([Math.sin(a) * 0.72 * R, 0.95 * R, Math.cos(a) * 0.72 * R], [1, 1.05, 1])), A, sk); } b.soft.mesh(new THREE.SphereGeometry(0.75 * R, 18, 12), m.clone().multiply(M([0, 1.15 * R, 0], [1, 0.7, 1])), A, sk); turn(b.soft, [[0.95, 0.9], [0.98, 0]], A); }
  if (kind === 'sombrero') { turn(b.soft, [[0, 1.5], [0.35, 1.42], [0.6, 0.9], [0.95, 0.16], [1.3, 0.02], [1.9, 0.08], [2.3, 0.36], [2.34, 0.42], [2.24, 0.4], [1.8, 0], [1, -0.05]], A); rim(0.4 * R, 2.3 * R, 0.022, Z); rim(0.3 * R, 0.92 * R, 0.03, Z, b.soft, 1.5); for (let i = 0; i < 12; i++) { const a = i * 0.5236; b.soft.mesh(new THREE.SphereGeometry(0.03, 10, 8), m.clone().multiply(M([Math.sin(a) * 1.75 * R, 0.09 * R, Math.cos(a) * 1.75 * R])), i % 2 ? Z : C('#ffffff'), sk); } }
  if (kind === 'crown') { rim(0.02, R, 0.03, A, b.gloss, 1.6); for (let i = 0; i < 7; i++) { const a = i * 0.8976, s = Math.sin(a), c = Math.cos(a); strip(b.gloss, m, [[s * R, 0, c * R], [s * R * 1.08, 0.5 * R, c * R * 1.08], [s * R * 1.14, 0.95 * R, c * R * 1.14]], (t) => 0.34 * R * (1 - t) + 0.004, A, sk, { flat: 0.2, up: [s, 0, c], rings: 8 }); b.gloss.mesh(new THREE.SphereGeometry(0.1 * R, 12, 10), m.clone().multiply(M([s * R * 1.15, 1 * R, c * R * 1.15])), Z, sk); } }
  if (kind === 'top') { turn(b.soft, [[0, 1.7], [0.95, 1.7], [1.02, 1.6], [0.88, 0.9], [0.92, 0.12], [1.5, 0.08], [1.58, 0.02], [1.5, -0.04], [0.9, 0]], A); rim(0.26 * R, 0.9 * R, 0.035, Z, b.soft, 1.7); }
  if (kind === 'wizard') { turn(b.soft, [[0.9, 0.12], [1.35, 0.02], [1.8, 0.0], [1.86, 0.05], [1.78, 0.1], [1.2, 0.12]], A); strip(b.soft, m, [[0, 0, 0], [0, 0.8 * R, -0.05 * R], [0.1 * R, 1.6 * R, -0.2 * R], [0.55 * R, 2.1 * R, -0.4 * R]], (t) => R * 0.98 * Math.pow(1 - t, 0.85) + 0.012, (t) => A.clone().multiplyScalar(0.8 + 0.25 * Math.sin(t * 24)), sk, { segs: 26, rings: 36 }); rim(0.26 * R, 0.9 * R, 0.03, Z, b.soft, 1.6); }
  if (kind === 'knight') { turn(b.gloss, [[0, 1.12], [0.4, 1.06], [0.8, 0.78], [1.04, 0.3], [1.08, -0.15], [1.02, -0.18]], A); rim(-0.12 * R, 1.08 * R, 0.022, Z, b.gloss); for (let i = 0; i < 9; i++) { const a = -0.5 + i * 0.26; strip(b.soft, m, [[0, Math.cos(a) * 1.08 * R, -Math.sin(a) * 0.95 * R], [0, Math.cos(a) * 1.5 * R, -Math.sin(a) * 1.5 * R - 0.06]], (t) => 0.05 * (1 - t * 0.5), Z, sk, { rings: 6, flat: 0.6 }); } }
  if (kind === 'viking') { turn(b.gloss, [[0, 1.05], [0.45, 0.98], [0.85, 0.66], [1.05, 0.1], [1.05, 0]], A); rim(0.04 * R, 1.05 * R, 0.032, Z, b.gloss, 1.4); both((s) => { strip(b.hard, m, [[s * 0.95 * R, 0.3 * R, 0], [s * 1.6 * R, 0.5 * R, 0], [s * 1.75 * R, 1.15 * R, 0.05]], (t) => 0.075 * (1 - t) + 0.004, (t) => C('#d8b878').lerp(C('#fff8e4'), t), sk); }); }
  if (kind === 'nightcap') { strip(b.soft, m, [[0, 0, 0], [0.05 * R, 0.8 * R, 0], [0.7 * R, 1.5 * R, -0.1 * R], [1.5 * R, 0.9 * R, -0.1 * R], [1.65 * R, 0.1 * R, 0]], (t) => R * 1.02 * Math.pow(1 - t, 0.8) + 0.02, (t) => (Math.sin(t * 34) > 0 ? A : Z).clone(), sk, { segs: 24, rings: 46 }); rim(0.02, 1.02 * R, 0.05, C('#ffffff')); b.soft.mesh(new THREE.SphereGeometry(0.27 * R, 16, 12), m.clone().multiply(M([1.66 * R, 0, 0])), C('#ffffff'), sk); }
  if (kind === 'pot') { turn(b.gloss, [[0, 1.25], [0.8, 1.22], [1.0, 1.05], [1.12, 0.6], [1.0, 0.16], [1.06, 0]], A); rim(0, 1.06 * R, 0.045, Z, b.gloss); }
  if (kind === 'cap') { turn(b.soft, [[0, 0.85], [0.5, 0.78], [0.9, 0.42], [1.02, 0]], A); b.soft.mesh(new THREE.SphereGeometry(1, 32, 12), m.clone().multiply(M([0, 0.02 * R, 0.92 * R], [0.78 * R, 0.07 * R, 0.78 * R], [0.12, 0, 0])), Z, sk); }
}

// ------------------------------------------------------------------ herramientas (en la mano; +Y hacia la punta)
export type Tool = 'sword' | 'hammer' | 'staff' | 'maraca' | 'pan' | 'axe' | 'trident' | 'carrot' | 'bone' | 'dipper' | 'wand' | 'spear' | 'bamboo' | 'lolly' | 'wrench' | 'club';
export function tool(b: Bufs, body: SculptedBody, kind: Tool, o: { at?: V3; dir?: V3; k?: number; a?: Col; z?: Col; s?: 1 | -1 } = {}) {
  const s = o.s ?? -1, sk = body.rigid(s > 0 ? 'arm_L' : 'arm_R'), at = o.at ?? [0.42, 0.44, 0.17], q = o.k ?? 1, Y = V(o.dir ?? [0.12, 0.62, 0.78]).normalize(), Z = v(1, 0, 0).addScaledVector(Y, -Y.x).normalize();
  Y.x *= s; Z.set(1, 0, 0).addScaledVector(Y, -Y.x).normalize();
  const m = new THREE.Matrix4().makeBasis(new THREE.Vector3().crossVectors(Y, Z), Y, Z).setPosition(s * at[0], at[1], at[2]).scale(v(q, q, q)), A = col(o.a ?? '#c8d0da'), B = col(o.z ?? '#8a5a30');
  const rod = (y0: number, y1: number, r: number, c: Col = B, buf = b.hard) => strip(buf, m, [[0, y0, 0], [0, (y0 + y1) / 2, 0], [0, y1, 0]], r * q, c, sk, { rings: 8 });
  const mesh = (buf: PartBuffer, g: THREE.BufferGeometry, p: V3, c: Col, sc: V3 | number = 1, r: V3 = [0, 0, 0]) => buf.mesh(g, m.clone().multiply(M(p, sc, r)), col(c), sk);
  const plate = (pts: Array<[number, number]>, y: number, c: Col, d = 0.03, buf = b.gloss) => { const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map((p) => new THREE.Vector2(...p))), { depth: d, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.014, bevelSegments: 3 }).translate(0, y, -d / 2); mesh(buf, g, [0, 0, 0], c); };
  if (kind === 'sword') { rod(-0.09, 0.1, 0.026); mesh(b.gloss, new THREE.SphereGeometry(0.04, 14, 10), [0, -0.11, 0], '#ffc83a'); plate([[-0.12, 0], [0.12, 0], [0.12, 0.04], [-0.12, 0.04]], 0.09, '#ffc83a', 0.05); plate([[-0.06, 0], [0.06, 0], [0.065, 0.42], [0, 0.54], [-0.065, 0.42]], 0.14, A); }
  if (kind === 'hammer') { rod(-0.12, 0.42, 0.028); mesh(b.gloss, new THREE.CylinderGeometry(0.13, 0.13, 0.3, 28), [0, 0.46, 0], A, 1, [0, 0, 1.571]); both((e) => mesh(b.gloss, new THREE.CylinderGeometry(0.15, 0.15, 0.05, 28), [e * 0.15, 0.46, 0], '#ffc83a', 1, [0, 0, 1.571])); }
  if (kind === 'staff' || kind === 'wand') { const h = kind === 'wand' ? 0.34 : 0.62; rod(kind === 'wand' ? -0.08 : -0.38, h, 0.024); strip(b.hard, m, [[0, h - 0.02, 0], [0.1, h + 0.06, 0], [0.08, h + 0.2, 0], [-0.04, h + 0.22, 0]], (t) => 0.026 * (1 - t * 0.6), B, sk); mesh(b.glow, new THREE.IcosahedronGeometry(0.075, 2), [0.0, h + 0.1, 0], A.clone().multiplyScalar(1.4)); }
  if (kind === 'maraca') { rod(-0.12, 0.16, 0.024); mesh(b.gloss, new THREE.SphereGeometry(0.13, 22, 16), [0, 0.27, 0], A, [1, 1.2, 1]); for (const y of [0.22, 0.32]) strip(b.soft, m, Array.from({ length: 21 }, (_, i): V3 => [Math.sin(i * 0.32) * 0.128, y, Math.cos(i * 0.32) * 0.128]), 0.014, '#fff0c0', sk, { rings: 40 }); }
  if (kind === 'pan') { rod(-0.12, 0.2, 0.026); mesh(b.gloss, lathe([[0.001, 0], [0.19, 0], [0.22, 0.06], [0.24, 0.06], [0.21, -0.03], [0.001, -0.03]], 36), [0, 0.42, 0], A, 1, [1.571, 0, 0]); mesh(b.soft, new THREE.SphereGeometry(0.12, 20, 10), [0.02, 0.42, 0.015], '#ffffff', [1, 0.85, 0.16]); mesh(b.gloss, new THREE.SphereGeometry(0.055, 16, 12), [0.02, 0.43, 0.035], '#ffb81a', [1, 1, 0.6]); }
  if (kind === 'axe') { rod(-0.14, 0.48, 0.028); plate([[0, -0.05], [0.1, -0.05], [0.24, -0.16], [0.28, 0], [0.24, 0.16], [0.1, 0.05], [0, 0.05]], 0.4, A, 0.045); plate([[0, -0.05], [-0.1, -0.05], [-0.13, 0], [-0.1, 0.05], [0, 0.05]], 0.4, A, 0.045); }
  if (kind === 'trident') { rod(-0.4, 0.52, 0.024); plate([[-0.14, 0], [0.14, 0], [0.15, 0.24], [0.1, 0.07], [0.03, 0.06], [0, 0.3], [-0.03, 0.06], [-0.1, 0.07], [-0.15, 0.24]], 0.5, A); }
  if (kind === 'spear') { rod(-0.42, 0.5, 0.024); plate([[-0.03, 0], [0.03, 0], [0.08, 0.1], [0, 0.32], [-0.08, 0.1]], 0.48, A); }
  if (kind === 'carrot') { strip(b.hard, m, [[0, -0.08, 0], [0, 0.25, 0], [0.02, 0.66, 0]], (t) => q * 0.09 * Math.pow(1 - t, 0.6) + 0.006, (t) => C('#ff7a1a').lerp(C('#ffa84a'), 0.5 + 0.5 * Math.sin(t * 50)), sk); for (const a of [-0.5, 0, 0.5]) strip(b.soft, m, [[0, -0.07, 0], [a * 0.12, -0.16, a * 0.05], [a * 0.24, -0.28, 0]], (t) => 0.035 * q * Math.sin(Math.PI * (0.2 + t * 0.75)), '#3aa83a', sk, { flat: 0.4 }); }
  if (kind === 'bone' || kind === 'club') { if (kind === 'bone') { rod(-0.06, 0.4, 0.042, A); for (const y of [-0.08, 0.42]) both((e) => mesh(b.hard, new THREE.SphereGeometry(0.062, 16, 12), [e * 0.045, y, 0], A)); } else { strip(b.hard, m, [[0, -0.12, 0], [0, 0.2, 0], [0, 0.56, 0]], (t) => q * (0.03 + 0.09 * Math.sin(Math.PI * Math.min(0.9, 0.05 + t * 0.7))), (t) => B.clone().multiplyScalar(0.8 + 0.2 * Math.sin(t * 40)), sk); for (let i = 0; i < 8; i++) { const a = i * 2.4; mesh(b.hard, new THREE.ConeGeometry(0.026, 0.09, 10), [Math.cos(a) * 0.12, 0.3 + (i % 4) * 0.06, Math.sin(a) * 0.12], '#fff4d8', 1, [Math.sin(a) * 1.57, 0, -Math.cos(a) * 1.57]); } } }
  if (kind === 'dipper') { rod(-0.14, 0.3, 0.024); for (let i = 0; i < 5; i++) mesh(b.hard, new THREE.TorusGeometry(0.075 - Math.abs(i - 2) * 0.012, 0.028, 10, 24), [0, 0.32 + i * 0.045, 0], B, 1, [1.571, 0, 0]); mesh(b.gloss, new THREE.SphereGeometry(0.1, 18, 14), [0, 0.42, 0], A, [1, 1.15, 1]); strip(b.gloss, m, [[0.06, 0.4, 0], [0.09, 0.28, 0], [0.1, 0.16, 0]], (t) => 0.024 * q * (1 - t * 0.3), A, sk); }
  if (kind === 'bamboo') { rod(-0.55, 0.65, 0.032, A); for (let i = 0; i < 6; i++) mesh(b.hard, new THREE.TorusGeometry(0.034, 0.012, 8, 20), [0, -0.5 + i * 0.22, 0], B, 1, [1.571, 0, 0]); for (const [y, d] of [[0.56, 1], [0.42, -1], [0.62, -1]]) petal(b.soft, [[0, y, 0], [d * 0.1, y + 0.07, 0], [d * 0.22, y + 0.02, 0]].map((p) => V(p as V3).applyMatrix4(m).toArray() as V3), 0.04 * q, '#3a9a3a', '#8ad84a', sk); }
  if (kind === 'lolly') { rod(-0.14, 0.32, 0.018, '#ffffff'); mesh(b.gloss, new THREE.CylinderGeometry(0.17, 0.17, 0.06, 36), [0, 0.46, 0], A, 1, [1.571, 0, 0]); both((e) => strip(b.gloss, m, Array.from({ length: 30 }, (_, i): V3 => { const a = i * 0.45, r = 0.01 + i * 0.005; return [Math.cos(a) * r, 0.46 + Math.sin(a) * r, e * 0.032]; }), 0.014, B, sk, { rings: 70, segs: 7 })); }
  if (kind === 'wrench') { rod(-0.14, 0.34, 0.034, A, b.gloss); plate([[-0.05, 0], [0.05, 0], [0.13, 0.08], [0.12, 0.22], [0.05, 0.24], [0.05, 0.12], [-0.05, 0.12], [-0.05, 0.24], [-0.12, 0.22], [-0.13, 0.08]], 0.32, A, 0.05); }
}
/** Escudo redondo en la mano izquierda. */
export function buckler(b: Bufs, body: SculptedBody, R: number, a: Col, z: Col, at: V3 = [0.47, 0.56, 0.24], flat = 0.28) {
  const n = v(0.45, 0.05, 0.9).normalize(), m = new THREE.Matrix4().compose(V(at), new THREE.Quaternion().setFromUnitVectors(v(0, 1, 0), n), v(1, 1, 1)), sk = body.rigid('arm_L');
  b.gloss.mesh(new THREE.SphereGeometry(R, 32, 12, 0, 6.2832, 0, 1.45), m.clone().multiply(M([0, 0, 0], [1, flat, 1])), col(a), sk); b.gloss.mesh(new THREE.TorusGeometry(R, 0.03, 12, 40), m.clone().multiply(M([0, 0.01, 0], 1, [1.571, 0, 0])), col(z), sk); b.gloss.mesh(new THREE.SphereGeometry(R * 0.28, 18, 12), m.clone().multiply(M([0, R * flat, 0], [1, 0.6, 1])), col(z), sk);
}

// ------------------------------------------------------------------ ropa
/** Tela pegada al tronco entre dos alturas; `a` = arco (0 = frente). */
export function wrapJ(buf: PartBuffer, body: SculptedBody, prims: Prim[], o: { y: [number, number]; a?: [number, number]; off?: number; c: Col; flare?: number }) {
  const list = prims.filter((p) => p.bone === 'body' && !p.sub), [y0, y1] = o.y, [a0, a1] = o.a ?? [0, 6.2832];
  cloth(buf, 40, 10, (u, w) => { const a = a0 + (a1 - a0) * u, y = y1 + (y0 - y1) * w, s = Math.sin(a), c = Math.cos(a), k = (o.off ?? 0.018) + (o.flare ?? 0) * w * w + (o.flare ? 0.012 * Math.sin(a * 9) * w : 0); return V(castOnPrims(list, [s * 1.2, Math.max(y, 0.4), c * 1.2], [-s, 0, -c])).add(v(s * k, y - Math.max(y, 0.4), c * k)); }, o.c, body.rigid('body'));
}
export const belt = (b: Bufs, body: SculptedBody, prims: Prim[], y: number, c: Col, buckle?: Col, r = 0.032) => {
  const list = prims.filter((p) => p.bone === 'body' && !p.sub), on = (a: number) => { const s = Math.sin(a), k = Math.cos(a); return V(castOnPrims(list, [s * 1.2, y, k * 1.2], [-s, 0, -k])).add(v(s * 0.024, 0, k * 0.024)); };
  b.soft.sweep({ pts: Array.from({ length: 33 }, (_, i) => on(i * 0.1995)), segs: 8, rings: 60, flat: 1.8, r: () => r, color: () => col(c).clone(), skin: body.rigid('body') });
  if (buckle) { const p = on(0); b.gloss.mesh(new THREE.BoxGeometry(0.11, 0.095, 0.03, 2, 2, 1), M([0, p.y, p.z + 0.02]), col(buckle), body.rigid('body')); }
};
export function capeJ(b: Bufs, body: SculptedBody, c: Col, o: { y1?: number; w?: number; collar?: number; z?: number } = {}) {
  const w0 = o.w ?? 1;
  cloth(b.soft, 26, 14, (u, w) => { const k = u * 2 - 1, y = 0.98 - 0.05 * k * k + ((o.y1 ?? 0.16) + 0.03 * Math.sin(k * 9) - 0.98) * w; return v(k * (0.17 + 0.27 * w) * w0, y, -0.12 - (o.z ?? 0) - 0.26 * Math.pow(w, 0.8) + 0.1 * Math.abs(k) ** 2.5 + 0.025 * w * Math.sin(k * 10)); }, c, body.rigid('body'));
  if (o.collar) cloth(b.soft, 24, 4, (u, w) => { const a = 0.95 + 4.38 * u, r = 0.17 + 0.16 * w; return v(Math.sin(a) * r * 1.15 * w0, 0.95 + o.collar! * w * (0.6 + 0.4 * Math.abs(Math.cos(a / 2))), Math.cos(a) * r); }, c, body.rigid('body'));
}
export function bow(buf: PartBuffer, p: V3, s: number, c: Col, sk: SkinPoint) { both((k) => ball(buf, [p[0] + k * 0.09 * s, p[1], p[2]], [0.09 * s, 0.065 * s, 0.035 * s], c, sk, [0, 0, k * 0.25])); ball(buf, [p[0], p[1], p[2] + 0.015 * s], 0.036 * s, c, sk); }
/** Cono apuntando en `d`. */
export function cone(buf: PartBuffer, p: V3, d: V3, r: number, h: number, c: Col, sk: SkinPoint) { const D = V(d).normalize(); buf.mesh(new THREE.ConeGeometry(r, h, 18), new THREE.Matrix4().compose(V(p).addScaledVector(D, h * 0.45), new THREE.Quaternion().setFromUnitVectors(v(0, 1, 0), D), v(1, 1, 1)), col(c), sk); }

/** Ficha corta: rellena lo habitual de `toon`. */
export type Toy = Partial<ToonSpec> & Pick<ToonSpec, 'prims' | 'look'>;
export const toy = (make: (ap: EnemyAppearance, glow: string) => Toy): Build => (ap, glow): JuvenileSculpt => {
  const o = make(ap, glow);
  return toon(ap, glow, { joints: JOINTS(), eyes: [], mouth: [], face: [0, 1.32, 0.22], faceR: 0.33, height: 1.85, parts: () => undefined, ...o });
};
export { smooth };
