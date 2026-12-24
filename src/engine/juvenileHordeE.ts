import * as THREE from 'three';
import type { EnemyAppearance } from '../types/enemy';
import { C } from './juvenileSculpts';
import { Build, JOINTS, LOOK, M, both, lathe } from './juvenileCrew';
import { E, K, Toy, V, ball, chain, cloth, cyl, face, fangs, petal, toy, tube } from './juvenileGear';
import { Prim, SculptedBody, V3, fbm3, mirrored, noise3, rng, smooth } from './sculptCore';

/**
 * Quinta tanda: juveniles pisables para juegos de plataformas. Son bajos y anchos, y la parte de arriba es redonda o
 * plana, sin pinchos, para que se entienda a simple vista que se les puede saltar encima.
 */
export type Low = Omit<Toy, 'prims'> & { arms?: [number, number]; hip?: number };
/** Casi todo el muñeco es cabeza: el cuerpo gira y se aplasta de una pieza sobre los pies. */
export const low = (make: (ap: EnemyAppearance, prims: Prim[], glow: string) => Low): Build => toy((ap, glow) => {
  const prims: Prim[] = [], { arms = [0.44, 0.55], hip = 0.19, ...o } = make(ap, prims, glow);
  return { prims, joints: JOINTS({ head: [0, 0.3, 0], arm_L: [arms[0], arms[1], 0], arm_R: [-arms[0], arms[1], 0], leg_L: [hip, 0.24, 0], leg_R: [-hip, 0.24, 0], tail: [0, 0.4, -0.35] }), face: [0, 0.65, 0.3], faceR: 0.36, height: 1.25, armRestZ: 0, ...o };
});
export const feet = (x: number, r: number, reg = 5): Prim[] => mirrored([K([x, 0.27, 0], [x + 0.02, 0.12, 0.01], r, r * 0.9, 'leg_L', reg, 0.04), E([x + 0.03, 0.075, 0.07], [r * 1.4, 0.075, r * 1.9], 'leg_L', reg, 0.03)]);
export const mitts = (x: number, y: number, r: number, reg = 5): Prim[] => mirrored([K([x, y, 0], [x + 0.13, y - 0.1, 0.08], r * 0.6, r * 0.6, 'arm_L', reg, 0.03), E([x + 0.16, y - 0.12, 0.13], [r * 1.15, r * 1.1, r * 1.2], 'arm_L', reg, 0.03), E([x + 0.11, y - 0.07, 0.2], r * 0.5, 'arm_L', reg, 0.02)]);
/** Pastilla redonda de cantos suaves entre dos alturas. */
export const puck = (y0: number, y1: number, r: number, round = 0.1, reg = 0, o: Partial<Prim> = {}): Prim => ({ a: [0, (y0 + y1) / 2, 0], ra: [r, (y1 - y0) / 2, r], k: 0.02, bone: 'head', reg, form: 'cyl', round, ...o });
/** Caja de cantos redondos. */
export const crate = (y0: number, y1: number, w: number, d: number, round: number, reg = 0, o: Partial<Prim> = {}): Prim => ({ a: [0, (y0 + y1) / 2, 0], ra: [w, (y1 - y0) / 2, d], k: 0.02, bone: 'head', reg, form: 'box', round, ...o });
/** Punto de la superficie visto desde arriba o desde fuera. */
export const top = (body: SculptedBody, x: number, z: number) => body.cast([x, 2, z], [0, -1, 0]);
export const side = (body: SculptedBody, a: number, y: number) => body.cast([Math.sin(a) * 1.2, y, Math.cos(a) * 1.2], [-Math.sin(a), 0, -Math.cos(a)]);
export const loop = (n: number, f: (a: number) => V3): V3[] => Array.from({ length: n + 1 }, (_, i) => f((i / n) * Math.PI * 2));

const ladybug = low((ap, prims) => {
  prims.push(E([0, 0.6, -0.1], [0.5, 0.42, 0.5], 'head', 0, 0), E([0, 0.52, 0.34], [0.3, 0.27, 0.22], 'head', 5, 0.02), ...feet(0.24, 0.075), ...mirrored([K([0.36, 0.32, -0.3], [0.44, 0.08, -0.34], 0.06, 0.06, 'leg_L', 5, 0.03)]), ...mitts(0.34, 0.42, 0.07));
  const f = face(prims, { eye: [0.13, 0.58, 0.115], eo: { yaw: 0.15, lid: 5 }, smile: [0.1, 0.4, 0.035, 0.022] });
  return { ...f, arms: [0.34, 0.42], hip: 0.24, look: LOOK('#2a1a2a', '#8a5a7a', { irisR: 0.66 }), rough: 0.15, coat: 1, blushC: '#ff8a9a', blush: [0.22, 0.45, 0.5],
    paint: (p, o) => { if (p.reg[5] > 0.3 || p.y < 0.3) return; const K1 = C(ap.accentColor); let k = 1 - smooth(0.012, 0.02, Math.abs(p.x)); for (const [x, z] of [[0.22, 0.1], [0.36, -0.2], [0.18, -0.3], [0.34, -0.47]]) k = Math.max(k, 1 - smooth(0.075, 0.09, Math.hypot(Math.abs(p.x) - x, p.z - z))); o.lerp(K1, k); },
    parts: (b, body) => { const hd = body.rigid('head'); both((s) => { tube(b.hard, [[s * 0.09, 0.74, 0.42], [s * 0.14, 0.88, 0.54], [s * 0.24, 0.9, 0.62]], 0.016, ap.accentColor, hd); ball(b.gloss, [s * 0.25, 0.9, 0.63], 0.04, ap.accentColor, hd); ball(b.gloss, [s * 0.17, 0.72, 0.4], [0.06, 0.045, 0.03], '#fff4e8', hd); ball(b.gloss, [s * 0.2, 0.93, 0.1], [0.09, 0.02, 0.05], '#ffffff', hd, [0.3, 0, -s * 0.4]); }); } };
});

const acorn = low((ap, prims) => {
  prims.push(E([0, 0.56, 0], [0.4, 0.4, 0.38], 'head', 0, 0), E([0, 0.88, -0.02], [0.49, 0.24, 0.48], 'head', 5, 0.015), ...feet(0.17, 0.08), ...mitts(0.37, 0.52, 0.075));
  const f = face(prims, { eye: [0.145, 0.62, 0.11], eo: { yaw: 0.2, tilt: 0.25, squint: 0.85, brow: [1.05, 1.1, 0.03, 5] }, smile: [0.12, 0.44, 0.05, 0.03] });
  return { ...f, arms: [0.37, 0.52], hip: 0.17, look: LOOK('#6a3a12', '#ffc86a'), rough: 0.22, coat: 0.8, blush: [0.26, 0.5, 0.28],
    relief: (x, y, z) => { if (y < 0.78) return 0; const a = Math.atan2(x, z), r = Math.floor((y - 0.7) * 16); return 0.018 * Math.abs(Math.cos(a * 9 + (r % 2) * 1.57)) * Math.abs(Math.sin((y - 0.7) * 50)); },
    paint: (p, o) => { if (p.y < 0.75) o.lerp(C(ap.secondaryColor), smooth(0.34, 0.24, p.y) * 0.6); }, parts: (b, body) => { const hd = body.rigid('head'); fangs(b, body, f.mouth, [4, 7], 0.045, 0.018); tube(b.hard, [[0, 1.08, -0.02], [0.02, 1.16, -0.04], [0.08, 1.2, -0.05]], (t) => 0.04 - t * 0.008, '#6a4424', hd); petal(b.soft, [[0.05, 1.13, -0.05], [0.22, 1.2, -0.1], [0.4, 1.1, -0.12]], 0.09, '#5aa82a', '#c8e85a', hd, [0, 1, 0]); } };
});

const walnut = low((ap, prims) => {
  prims.push(E([0, 0.62, 0], [0.45, 0.42, 0.42], 'head', 0, 0), ...feet(0.19, 0.09), ...mitts(0.41, 0.55, 0.1, 0));
  const f = face(prims, { eye: [0.15, 0.7, 0.1], eo: { yaw: 0.2, tilt: 0.35, squint: 0.7, brow: [1.35, 0.9, 0.045, 5] }, smile: [0.13, 0.47, -0.03, 0.025] });
  return { ...f, look: LOOK('#8a5a1a', '#ffe08a'), rough: 0.55, coat: 0.15, blush: [0.28, 0.55, 0.3], relief: (x, y, z) => (Math.abs(z - 0.42) < 0.13 && y > 0.4 && y < 0.85 && Math.abs(x) < 0.28 ? 0 : 0.03 * (1 - Math.abs(fbm3(x * 5 + 3, y * 7, z * 5) * 2 - 1) * 2)),
    paint: (p, o) => { o.lerp(C(ap.accentColor), 0.75 * smooth(0.12, 0, Math.abs(fbm3(p.x * 5 + 3, p.y * 7, p.z * 5) * 2 - 1)) * (p.z > 0.3 ? 0.35 : 1)); }, parts: (b, body) => { const hd = body.rigid('head'); fangs(b, body, f.mouth, [3, 8], -0.05, 0.022); tube(b.hard, Array.from({ length: 19 }, (_, i): V3 => { const a = -1.15 - (i / 18) * 1.7, y = 0.62 + Math.sin(-a) * 0.435, z = Math.cos(a) * 0.435; return [0, y, z * 0.98]; }), 0.032, ap.secondaryColor, hd, { rings: 40 }); both((s) => { b.soft.mesh(new THREE.BoxGeometry(0.13, 0.05, 0.02), M([s * 0.3, 0.83, 0.27], 1, [-0.5, s * 0.75, s * 0.6]), C('#ffe4c0'), hd); }); } };
});

const donut = low((ap, prims) => {
  const R = 0.29; for (let i = 0; i < 18; i++) { const a = (i / 18) * 6.2832, n = ((i + 1) / 18) * 6.2832; prims.push(K([Math.sin(a) * R, 0.6, Math.cos(a) * R], [Math.sin(n) * R, 0.6, Math.cos(n) * R], 0.235, 0.235, 'head', 0, i ? 0.02 : 0)); }
  prims.push(...feet(0.25, 0.085), ...mirrored([K([0.25, 0.42, 0], [0.25, 0.25, 0], 0.09, 0.08, 'leg_L', 5, 0.03)]), ...mitts(0.45, 0.55, 0.075, 5));
  const f = face(prims, { eye: [0.14, 0.68, 0.11], eo: { yaw: 0.15 }, smile: [0.11, 0.5, 0.05, 0.035] });
  return { ...f, arms: [0.45, 0.55], look: LOOK('#8a3a6a', '#ffc0e8', { irisR: 0.6 }), rough: 0.2, coat: 1, blush: [0.27, 0.55, 0.42],
    paint: (p, o) => { if (p.y < 0.3) return; const a = Math.atan2(p.x, p.z), e = 0.62 + 0.05 * Math.sin(a * 7) + 0.03 * Math.sin(a * 11 + 1) + (p.z > 0 ? 0.2 * Math.exp(-Math.pow(p.x / 0.25, 4)) : 0); o.lerp(C(ap.secondaryColor), smooth(e - 0.012, e + 0.012, p.y)); },
    parts: (b, body) => { const hd = body.rigid('head'), rd = rng(5), cs = ['#ffe04a', '#5ad8ff', '#ffffff', '#8ae05a', '#ff7a3a']; for (let i = 0; i < 46; i++) { const a = rd() * 6.283, r = 0.16 + rd() * 0.28, p = top(body, Math.sin(a) * r, Math.cos(a) * r); if (p.y < 0.72 || (p.z > 0.38 && Math.abs(p.x) < 0.25)) continue; b.gloss.mesh(new THREE.CapsuleGeometry(0.014, 0.04, 4, 8), M([p.x, p.y - 0.004, p.z], 1, [1.4, rd() * 6, rd()]), C(cs[i % 5]), hd); } } };
});

const burger = low((ap, prims) => {
  prims.push(puck(0.22, 0.44, 0.45, 0.1), E([0, 0.5, 0], [0.49, 0.075, 0.48], 'head', 2, 0.01), E([0, 0.74, 0], [0.5, 0.33, 0.48], 'head', 0, 0.01), E([0, 0.5, 0], [0.42, 0.1, 0.42], 'head', 2, 0.02), ...feet(0.2, 0.08), ...mitts(0.45, 0.42, 0.075));
  const f = face(prims, { eye: [0.155, 0.84, 0.115], eo: { yaw: 0.2, tilt: 0.2, brow: [1.25, 1.3, 0.026, 5] }, smile: [0.14, 0.66, 0.045, 0.028] });
  return { ...f, arms: [0.45, 0.42], look: LOOK('#8a4a1a', '#ffd08a'), face: [0, 0.76, 0.3], rough: 0.3, coat: 0.7, blush: [0.29, 0.72, 0.36], paint: (p, o) => { if (p.reg[0] > 0.5 && p.y > 0.55) o.lerp(C(ap.secondaryColor), smooth(0.62, 0.55, p.y)); }, parts: (b, body) => {
    const hd = body.rigid('head'), rd = rng(9); fangs(b, body, f.mouth, [3, 8], 0.045, 0.018);
    cloth(b.soft, 90, 4, (u, w) => { const a = u * 6.2832, r = 0.4 + 0.17 * w; return V([Math.sin(a) * r, 0.565 + 0.03 * w * Math.sin(a * 13) - 0.02 * w, Math.cos(a) * r]); }, '#7ad03a', hd); b.gloss.mesh(new THREE.CylinderGeometry(0.62, 0.66, 0.025, 4), M([0, 0.545, 0], [0.98, 1, 0.98], [0, 0.785, 0]), C('#ffc42a'), hd); both((s) => cyl(b.gloss, [s * 0.2, 0.47, -0.04], 0.32, 0.32, 0.05, '#e83a2a', hd));
    for (let i = 0; i < 40; i++) { const a = i * 2.4, r = 0.42 * Math.sqrt(i / 40) , p = top(body, Math.sin(a) * r, Math.cos(a) * r); if (p.z > 0.3 && Math.abs(p.x) < 0.32) continue; ball(b.hard, [p.x, p.y, p.z], [0.016, 0.01, 0.026], '#fff4d0', hd, [p.z * 1.2, rd() * 6, -p.x * 1.2]); } } };
});

const cheese = low((ap, prims) => {
  prims.push(puck(0.22, 1.0, 0.45, 0.09), ...feet(0.19, 0.08), ...mitts(0.42, 0.55, 0.075));
  for (const [a, y, r] of [[0.95, 0.8, 0.08], [1.35, 0.45, 0.1], [-1.1, 0.5, 0.07], [-1.5, 0.78, 0.1], [2.3, 0.6, 0.11], [-2.5, 0.72, 0.09], [3.1, 0.4, 0.07], [0.62, 0.38, 0.05]]) prims.push(E([Math.sin(a) * 0.46, y, Math.cos(a) * 0.46], r, 'head', 5, 0.012, undefined, true));
  for (const [x, z, r] of [[0.2, -0.12, 0.08], [-0.18, 0.1, 0.06], [-0.1, -0.25, 0.09], [0.12, 0.2, 0.05]]) prims.push(E([x, 1.02, z], r, 'head', 5, 0.012, undefined, true));
  const f = face(prims, { eye: [0.15, 0.7, 0.115], eo: { yaw: 0.18, brow: [1.3, 1.2, 0.028, 5] }, smile: [0.13, 0.48, 0.05, 0.035, 0.03] });
  return { ...f, look: LOOK('#c8701a', '#fff0a0'), rough: 0.35, coat: 0.5, blush: [0.28, 0.55, 0.33], paint: (p, o) => { if (p.y > 0.24 && p.reg[5] < 0.4) o.lerp(C(ap.secondaryColor), 0.55 * smooth(0.93, 1, p.y)); }, parts: (b, body) => { const hd = body.rigid('head'); fangs(b, body, f.mouth, [5, 6], 0.045, 0.026); // orejas y cola de ratón: va disfrazado
    both((s) => { b.soft.mesh(new THREE.SphereGeometry(0.13, 22, 14), M([s * 0.35, 1.02, -0.06], [1, 1, 0.35], [0, s * 0.3, s * -0.4]), C('#b8b0c8'), hd); b.soft.mesh(new THREE.SphereGeometry(0.09, 18, 12), M([s * 0.355, 1.02, -0.02], [1, 1, 0.3], [0, s * 0.3, s * -0.4]), C('#ffb0c4'), hd); }); if (ap.hasTail) tube(b.soft, [[0, 0.36, -0.4], [0.05, 0.22, -0.62], [0.24, 0.24, -0.76], [0.3, 0.44, -0.8]], (t) => 0.035 * (1 - t * 0.7), '#ffb0c4', body.rigid('tail')); } };
});

const drum = low((ap, prims) => {
  prims.push(puck(0.24, 0.98, 0.44, 0.04), ...feet(0.2, 0.08), ...mitts(0.44, 0.62, 0.085));
  const f = face(prims, { eye: [0.15, 0.68, 0.115], eo: { yaw: 0.18, brow: [1.25, 1.4, 0.026, 5] }, smile: [0.14, 0.48, 0.06, 0.04] });
  return { ...f, arms: [0.44, 0.62], look: LOOK('#1a5ac8', '#a8e0ff'), rough: 0.2, coat: 0.9, blush: [0.28, 0.55, 0.33], paint: (p, o) => { if (p.y > 0.9) o.copy(C(ap.secondaryColor)); }, parts: (b, body) => {
    const hd = body.rigid('head'), G = '#ffc83a'; for (const y of [0.3, 0.92]) tube(b.gloss, loop(40, (a) => [Math.sin(a) * 0.455, y, Math.cos(a) * 0.455]), 0.038, G, hd, { rings: 70 });
    for (let i = 0; i < 16; i++) { const a = 0.75 + (i / 15) * 4.8, n = 0.75 + ((i + 1) / 15) * 4.8; if (i < 15) tube(b.soft, [[Math.sin(a) * 0.462, i % 2 ? 0.33 : 0.89, Math.cos(a) * 0.462], [Math.sin((a + n) / 2) * 0.47, 0.61, Math.cos((a + n) / 2) * 0.47], [Math.sin(n) * 0.462, i % 2 ? 0.89 : 0.33, Math.cos(n) * 0.462]], 0.013, '#fff8e8', hd, { rings: 8, segs: 7 }); }
    b.soft.mesh(lathe([[0.001, 0.985], [0.36, 0.985], [0.42, 0.965]], 44), M([0, 0, 0]), C('#fff4dc'), hd); both((s) => { const q = body.rigid(s > 0 ? 'arm_L' : 'arm_R'); tube(b.hard, [[s * 0.62, 0.44, 0.06], [s * 0.56, 0.62, 0.3], [s * 0.5, 0.76, 0.5]], 0.02, '#c88a4a', q); ball(b.gloss, [s * 0.49, 0.78, 0.53], 0.05, '#ff5a4a', q); }); } };
});

const cushion = low((ap, prims) => {
  prims.push(E([0, 0.56, 0], [0.5, 0.31, 0.42], 'head', 0, 0), ...mirrored([K([0.2, 0.56, 0.15], [0.47, 0.56, 0.36], 0.2, 0.07, 'head', 0, 0.12), K([0.2, 0.56, -0.15], [0.47, 0.56, -0.36], 0.2, 0.07, 'head', 0, 0.12)]), ...feet(0.2, 0.08, 1));
  const f = face(prims, { eye: [0.15, 0.62, 0.105], eo: { yaw: 0.15, tilt: -0.15, squint: 0.62 }, smile: [0.08, 0.45, 0.025, 0.016] });
  return { ...f, arms: [0.5, 0.5], look: LOOK('#5a3ac8', '#e0c8ff'), rough: 0.9, coat: 0, height: 1, face: [0, 0.58, 0.32], blush: [0.27, 0.5, 0.36],
    paint: (p, o) => { if (p.y < 0.3 || (p.z > 0.3 && Math.abs(p.x) < 0.3)) return; const u = p.x * 5.2, v = p.z * 5.2, a = Math.abs(((u + v) % 1 + 1) % 1 - 0.5), c = Math.abs(((u - v) % 1 + 1) % 1 - 0.5); o.lerp(C(ap.secondaryColor), smooth(0.43, 0.47, Math.max(a, c)) * 0.8); }, parts: (b, body) => {
      const hd = body.rigid('head'), t = top(body, 0, 0), rim = loop(48, (a) => { const s = Math.sin(a), c = Math.cos(a), k = 1 / Math.pow(Math.abs(s) ** 3.4 + Math.abs(c) ** 3.4, 1 / 3.4); return [s * k * 0.505, 0.56, c * k * 0.415]; }); const cut = rim.slice(0, -1).filter((p) => !(p[2] > 0.3 && Math.abs(p[0]) < 0.42)).sort((p, q) => ((Math.atan2(p[0], p[2]) + 6.2832) % 6.2832) - ((Math.atan2(q[0], q[2]) + 6.2832) % 6.2832)); tube(b.gloss, cut, 0.03, ap.accentColor, hd, { rings: 90 }); ball(b.gloss, [0, t.y + 0.005, 0], [0.07, 0.03, 0.07], ap.accentColor, hd);
      for (const [x, z] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) { const p: V3 = [x * 0.52, 0.56, z * 0.41]; ball(b.gloss, p, 0.045, ap.accentColor, hd); for (let i = 0; i < 7; i++) { const a = i * 0.9; tube(b.soft, [p, [p[0] + x * 0.06 + Math.sin(a) * 0.02, 0.48, p[2] + z * 0.04 + Math.cos(a) * 0.02], [p[0] + x * 0.07 + Math.sin(a) * 0.04, 0.36, p[2] + z * 0.05 + Math.cos(a) * 0.04]], 0.014, i % 2 ? ap.accentColor : '#fff0c0', hd, { rings: 6, segs: 6 }); } }
      for (let i = 0; i < 3; i++) tube(b.glow, [[0.3 + i * 0.13, 0.98 + i * 0.13, 0], [0.38 + i * 0.13, 0.98 + i * 0.13, 0], [0.3 + i * 0.13, 0.9 + i * 0.13, 0], [0.38 + i * 0.13, 0.9 + i * 0.13, 0]], 0.012, '#c8b0ff', hd, { rings: 18, segs: 6 }); } };
});

const spring = low((ap, prims) => {
  prims.push(crate(0.18, 0.52, 0.37, 0.35, 0.05), K([0, 0.45, 0], [0, 0.72, 0], 0.13, 0.13, 'head', 2, 0.02), puck(0.66, 1.14, 0.36, 0.13, 1, { bulge: 0.14 }), ...feet(0.2, 0.07), ...mitts(0.36, 0.42, 0.075));
  const f = face(prims, { eye: [0.14, 0.95, 0.11], eo: { yaw: 0.18, lid: 1, brow: [1.2, 1.45, 0.026, 5], tilt: -0.1 }, smile: [0.16, 0.8, 0.05, 0.035] });
  return { ...f, arms: [0.36, 0.42], look: LOOK('#1a9a5a', '#c8ffb0'), face: [0, 0.9, 0.3], height: 1.4, rough: 0.25, coat: 0.8, blush: [0.26, 0.83, 0.3], paint: (p, o) => { if (p.y < 0.52 && p.y > 0.2) o.lerp(C(ap.accentColor), smooth(0.03, 0.015, Math.abs(Math.hypot(p.x, (p.y - 0.34) * 1.0) - 0.1)) * (p.z > 0.2 ? 1 : 0)); }, parts: (b, body) => {
    const hd = body.rigid('head'); tube(b.gloss, Array.from({ length: 41 }, (_, i): V3 => { const a = (i / 40) * 6.2832 * 3.2; return [Math.sin(a) * 0.24, 0.5 + (i / 40) * 0.2, Math.cos(a) * 0.24]; }), 0.028, '#c8d4e4', hd, { rings: 110 }); b.gloss.mesh(lathe([[0.001, 1.17], [0.38, 1.17], [0.43, 1.14], [0.43, 1.09], [0.36, 1.08]], 44), M([0, 0, 0]), C(ap.primaryColor), hd); b.gloss.mesh(new THREE.TorusGeometry(0.2, 0.02, 8, 40), M([0, 1.172, 0], 1, [1.571, 0, 0]), C('#ffffff'), hd);
    ball(b.gloss, [0, 0.87, 0.43], 0.055, '#ff4a4a', hd); both((s) => tube(b.gloss, [[s * 0.37, 0.24, 0.35], [s * 0.37, 0.46, 0.35]], 0.022, '#ffc83a', hd)); cyl(b.gloss, [0.4, 0.36, -0.12], 0.025, 0.025, 0.12, '#ffc83a', hd, [0, 0, 1.571]); tube(b.gloss, [[0.46, 0.36, -0.12], [0.46, 0.5, -0.12]], 0.02, '#ffc83a', hd); ball(b.gloss, [0.46, 0.53, -0.12], 0.045, '#ff4a4a', hd); } };
});

const box = low((ap, prims) => {
  prims.push(crate(0.2, 1.0, 0.41, 0.41, 0.03), ...feet(0.21, 0.08), ...mitts(0.42, 0.5, 0.08));
  const f = face(prims, { eye: [0.14, 0.68, 0.11], eo: { yaw: 0.12, tilt: 0.3, squint: 0.8, brow: [1.2, 0.95, 0.035, 5] }, smile: [0.13, 0.47, 0.035, 0.03] });
  return { ...f, look: LOOK('#3a7a1a', '#d8f08a'), rough: 0.7, coat: 0.1, paint: (p, o) => { o.multiplyScalar(0.88 + 0.2 * noise3(p.x * 4, p.y * 60, p.z * 4)); const y = ((p.y - 0.2) / 0.2) % 1; o.multiplyScalar(1 - 0.55 * smooth(0.07, 0.02, Math.min(y, 1 - y))); }, parts: (b, body) => {
    const hd = body.rigid('head'), F = C(ap.secondaryColor), bar = (p: V3, s: V3, r: V3 = [0, 0, 0]) => b.hard.mesh(new THREE.BoxGeometry(...s), M(p, 1, r), F, hd), nail = (p: V3) => ball(b.gloss, p, 0.02, '#8a94a4', hd); fangs(b, body, f.mouth, [3, 8], 0.05, 0.02);
    for (const x of [-1, 1]) for (const z of [-1, 1]) { bar([x * 0.4, 0.6, z * 0.4], [0.1, 0.82, 0.1]); nail([x * 0.4, 0.3, z * 0.455]); nail([x * 0.4, 0.92, z * 0.455]); nail([x * 0.455, 0.92, z * 0.4]); }
    for (const y of [0.24, 0.98]) for (const s of [-1, 1]) { bar([0, y, s * 0.4], [0.78, 0.09, 0.1]); bar([s * 0.4, y, 0], [0.1, 0.09, 0.78]); } both((s) => bar([s * 0.43, 0.6, 0], [0.04, 0.09, 0.95], [0.78, 0, 0])); bar([0, 0.6, -0.43], [0.95, 0.09, 0.04], [0, 0, 0.7]); bar([0, 1.01, 0], [0.95, 0.03, 0.09], [0, 0.78, 0]); } };
});

const barrel = low((ap, prims) => {
  prims.push(puck(0.2, 1.04, 0.37, 0.05, 0, { bulge: 0.2 }), ...feet(0.19, 0.08), ...mitts(0.44, 0.6, 0.085));
  const f = face(prims, { eye: [0.15, 0.73, 0.11], eo: { yaw: 0.2, tilt: 0.1, brow: [1.3, 1.15, 0.036, 5] }, smile: [0.13, 0.52, 0.05, 0.035, -0.03] });
  return { ...f, arms: [0.44, 0.6], look: LOOK('#2a6ab0', '#c8f0ff'), rough: 0.5, coat: 0.3, blush: [0.29, 0.6, 0.3], paint: (p, o) => { if (p.y < 0.22) return; const a = Math.atan2(p.x, p.z) * 2.546; const w = Math.abs(a - Math.round(a)); if (p.y < 0.98) o.multiplyScalar((0.6 + 0.4 * smooth(0.02, 0.07, w)) * (0.9 + 0.2 * noise3(p.x * 30, p.y * 3, p.z * 30))); else o.lerp(C(ap.secondaryColor), 0.7); }, parts: (b, body) => {
    const hd = body.rigid('head'); fangs(b, body, f.mouth, [4], 0.05, 0.024); for (const [y, r] of [[0.3, 0.412], [0.42, 0.44], [0.86, 0.436], [0.97, 0.408]]) { tube(b.gloss, loop(40, (a) => [Math.sin(a) * r, y, Math.cos(a) * r]), 0.028, '#7a8698', hd, { rings: 70, flat: 1.5 }); for (let i = 0; i < 5; i++) ball(b.gloss, [Math.sin(i * 1.257 + 0.63) * (r + 0.025), y, Math.cos(i * 1.257 + 0.63) * (r + 0.025)], 0.017, '#c8d4e2', hd); }
    b.hard.mesh(lathe([[0.001, 1.03], [0.33, 1.03], [0.34, 1.065], [0.385, 1.06], [0.39, 1.0]], 44), M([0, 0, 0]), C(ap.primaryColor).multiplyScalar(0.8), hd); // parche de corsario
    tube(b.soft, loop(30, (a) => { const p = side(body, a, 0.78 + 0.1 * Math.sin(a)); return [p.x * 1.02, p.y, p.z * 1.02]; }), 0.012, '#2a2430', hd, { rings: 60 }); const q = side(body, 0.36, 0.74); ball(b.soft, [0.165, 0.735, q.z + 0.035], [0.125, 0.125, 0.085], '#2a2430', hd, [0, 0.35, 0]); } };
});

const teapot = low((ap, prims) => {
  prims.push(E([0, 0.6, 0], [0.45, 0.37, 0.42], 'head', 0, 0), E([0, 0.94, 0], [0.27, 0.1, 0.26], 'head', 1, 0.015), E([0, 1.05, 0], [0.07, 0.055, 0.07], 'head', 5, 0.015), ...chain([[0.36, 0.5, 0], [0.58, 0.58, 0.02], [0.66, 0.78, 0.04], [0.78, 0.86, 0.06]], [0.13, 0.085, 0.06, 0.055], 'arm_L', 0, 0.05), ...feet(0.18, 0.075));
  const f = face(prims, { eye: [0.14, 0.7, 0.11], eo: { yaw: 0.2 }, smile: [0.09, 0.51, 0.045, 0.03] });
  return { ...f, arms: [0.38, 0.55], look: LOOK('#1a7a9a', '#b0fff0', { irisR: 0.6 }), rough: 0.08, coat: 1, blush: [0.27, 0.56, 0.32],
    paint: (p, o) => { if (p.y < 0.3) return; o.lerp(C(ap.secondaryColor), 0.9 * (1 - smooth(0.012, 0.022, Math.abs(p.y - 0.86)))); const a = Math.atan2(p.x, p.z); if (Math.abs(a) > 0.9 && Math.abs(p.x) < 0.55) { const k = a * 1.9, u = k - Math.round(k), v = (p.y - 0.58) * 4, r = Math.hypot(u, v), t = Math.atan2(u, v); o.lerp(C(ap.accentColor), 1 - smooth(0.2, 0.24, r - 0.09 * Math.cos(t * 5))); o.lerp(C('#ffe06a'), 1 - smooth(0.06, 0.08, r)); } },
    parts: (b, body) => { const hd = body.rigid('head'), r = body.rigid('arm_R'); tube(b.gloss, [[-0.38, 0.78, 0], [-0.62, 0.86, 0], [-0.72, 0.62, 0], [-0.58, 0.42, 0], [-0.38, 0.46, 0]], 0.045, ap.primaryColor, r); tube(b.gloss, loop(30, (a) => [Math.sin(a) * 0.29, 0.92, Math.cos(a) * 0.28]), 0.024, '#ffc83a', hd, { rings: 50 }); const l = body.rigid('arm_L'); for (let i = 0; i < 3; i++) ball(b.glow, [0.84 + (i % 2) * 0.07, 1.0 + i * 0.12, 0.07], 0.05 - i * 0.008, '#dff4ff', l); } };
});

const macaron = low((ap, prims) => {
  prims.push(E([0, 0.44, 0], [0.47, 0.17, 0.46], 'head', 0, 0), E([0, 0.6, 0], [0.43, 0.1, 0.42], 'head', 1, 0.015), E([0, 0.79, 0], [0.48, 0.27, 0.47], 'head', 0, 0.01), ...feet(0.2, 0.08), ...mitts(0.44, 0.48, 0.07));
  const f = face(prims, { eye: [0.15, 0.87, 0.11], eo: { yaw: 0.18 }, smile: [0.07, 0.73, 0.035, 0.022] });
  return { ...f, arms: [0.44, 0.48], look: LOOK('#7a2a8a', '#ffc0f8', { irisR: 0.66 }), face: [0, 0.82, 0.3], rough: 0.5, coat: 0.25, blush: [0.25, 0.77, 0.37], relief: (x, y, z) => ((y > 0.6 && y < 0.72) || (y > 0.44 && y < 0.55) ? (z > 0.35 && Math.abs(x) < 0.12 ? 0 : 0.03 * noise3(x * 26, y * 18, z * 26)) : 0), parts: (b, body) => {
    const hd = body.rigid('head'); bowTop(b, body, ap.accentColor); both((s) => { for (let i = 0; i < 3; i++) tube(b.hard, [[s * 0.19, 0.94, 0.38], [s * (0.24 + i * 0.03), 0.99 - i * 0.03, 0.42], [s * (0.27 + i * 0.03), 1.0 - i * 0.045, 0.43]], 0.007, '#3a1a2a', hd, { rings: 5, segs: 5 }); }); } };
});
const bowTop = (b: Parameters<NonNullable<Toy['parts']>>[0], body: SculptedBody, col: string) => { const p = top(body, 0.24, 0.05), hd = body.rigid('head'); both((s) => ball(b.gloss, [p.x + s * 0.08, p.y + 0.03, p.z], [0.08, 0.055, 0.04], col, hd, [0, 0, -0.5 + s * 0.2])); ball(b.gloss, [p.x, p.y + 0.03, p.z + 0.02], 0.035, '#ffe06a', hd); };

const flan = low((ap, prims) => {
  prims.push(puck(0.16, 0.92, 0.41, 0.09, 0, { taper: 0.17 }), ...feet(0.2, 0.07, 0), ...mitts(0.42, 0.46, 0.07, 0));
  const f = face(prims, { eye: [0.13, 0.66, 0.105], eo: { yaw: 0.12, tilt: -0.05 }, smile: [0.1, 0.46, 0.05, 0.035] });
  return { ...f, arms: [0.42, 0.46], look: LOOK('#a85a1a', '#ffe8a0', { irisR: 0.62 }), face: [0, 0.6, 0.3], rough: 0.1, coat: 1, blush: [0.24, 0.53, 0.34], blushC: '#ff8a4a',
    paint: (p, o) => { if (p.y < 0.2) return; const a = Math.atan2(p.x, p.z), e = 0.82 - 0.09 * Math.max(0, Math.sin(a * 5 + 0.6)) - 0.06 * Math.max(0, Math.sin(a * 8 + 2)); o.lerp(C(ap.accentColor), smooth(e - 0.01, e + 0.015, p.y)); }, parts: (b, body) => {
      const hd = body.rigid('head'); b.gloss.mesh(lathe([[0.001, 0.11], [0.3, 0.11], [0.5, 0.13], [0.62, 0.19], [0.63, 0.17], [0.5, 0.09], [0.2, 0.06], [0.001, 0.06]], 48), M([0, 0.06, -0.02]), C('#f4f8ff'), hd); // la nata y la guinda, a un lado
      for (let i = 0; i < 3; i++) ball(b.soft, [-0.1, 0.93 + i * 0.05, -0.06], [0.14 - i * 0.045, 0.045, 0.14 - i * 0.045], '#ffffff', hd); ball(b.gloss, [-0.1, 1.08, -0.06], 0.055, '#e8203a', hd); } };
});

const scarab = low((ap, prims, glow) => {
  prims.push(E([0, 0.58, -0.12], [0.48, 0.39, 0.52], 'head', 0, 0), E([0, 0.6, 0.18], [0.41, 0.31, 0.24], 'head', 5, 0.012), E([0, 0.46, 0.4], [0.29, 0.21, 0.2], 'head', 1, 0.02), ...feet(0.25, 0.075), ...mirrored([K([0.36, 0.34, -0.34], [0.46, 0.08, -0.4], 0.06, 0.055, 'leg_L', 5, 0.03)]), ...mitts(0.36, 0.42, 0.08));
  const f = face(prims, { eye: [0.13, 0.52, 0.1], eo: { yaw: 0.18, tilt: 0.3, squint: 0.8, lid: 1, brow: [1.2, 1, 0.032, 5] }, smile: [0.1, 0.36, 0.03, 0.02] });
  return { ...f, arms: [0.36, 0.42], hip: 0.25, look: LOOK('#c88a1a', '#fff0a0'), rough: 0.1, coat: 1, relief: (x, y, z) => (z < 0.1 && y > 0.4 ? 0.01 * Math.sin(Math.abs(x) * 70) : 0), paint: (p, o) => { if (p.z < 0.12 && p.y > 0.3) { o.lerp(C(glow), 0.5 * smooth(0.3, 1, Math.sin(p.z * 5 + p.y * 9 + 1))); o.lerp(C(ap.accentColor), 1 - smooth(0.01, 0.018, Math.abs(p.x))); } }, parts: (b, body) => {
    const hd = body.rigid('head'), G = '#ffc83a'; for (let i = 0; i < 7; i++) { const a = -0.9 + i * 0.3; ball(b.gloss, [Math.sin(a) * 0.27, 0.68 + Math.cos(a) * 0.02, 0.32 + Math.cos(a) * 0.1], [0.04, 0.05, 0.03], G, hd, [-0.5, a, 0]); } const p = top(body, 0, 0.16); b.gloss.mesh(new THREE.SphereGeometry(0.1, 24, 14), M([0, p.y - 0.01, p.z], [1, 0.5, 1]), C('#e8304a'), hd); b.gloss.mesh(new THREE.TorusGeometry(0.1, 0.02, 10, 30), M([0, p.y, p.z], 1, [1.571, 0, 0]), C(G), hd); both((s) => { tube(b.gloss, [[s * 0.1, 0.62, 0.52], [s * 0.2, 0.72, 0.62], [s * 0.32, 0.72, 0.66]], (t) => 0.026 - 0.008 * t, G, hd); ball(b.gloss, [s * 0.33, 0.72, 0.665], 0.042, '#e8304a', hd); }); } };
});

const pillbug = low((ap, prims) => {
  for (let i = 0; i < 7; i++) { const z = 0.26 - i * 0.135, k = Math.sin(0.75 + i * 0.32); prims.push(E([0, 0.42, z], [0.45 * k, 0.45 * k, 0.12], 'head', i % 2 ? 1 : 0, i ? 0.006 : 0)); }
  prims.push(E([0, 0.45, 0.36], [0.28, 0.25, 0.18], 'head', 5, 0.015), ...feet(0.24, 0.06), ...mirrored([0, 1, 2].map((i) => K([0.34, 0.24, 0.02 - i * 0.2], [0.42, 0.06, 0.02 - i * 0.22], 0.045, 0.045, i ? 'leg_L' : 'arm_L', 5, 0.02))));
  const f = face(prims, { eye: [0.125, 0.52, 0.105], eo: { yaw: 0.15, tilt: -0.12, brow: [1.4, 1.2, 0.022, 0] }, smile: [0.07, 0.35, -0.02, 0.018] });
  return { ...f, arms: [0.34, 0.3], hip: 0.24, look: LOOK('#3a5ab0', '#c8e4ff'), height: 1, face: [0, 0.48, 0.38], rough: 0.2, coat: 0.9, blush: [0.21, 0.42, 0.5], blushC: '#ff9ab0', parts: (b, body) => { const hd = body.rigid('head'); both((s) => { tube(b.hard, [[s * 0.1, 0.66, 0.44], [s * 0.2, 0.76, 0.6], [s * 0.36, 0.68, 0.7]], 0.018, ap.accentColor, hd); ball(b.hard, [s * 0.37, 0.67, 0.71], 0.03, ap.primaryColor, hd); }); } };
});

export const HORDE_E: Record<string, Build> = {
  mariquin_v2: ladybug, bellotin_v2: acorn, nuecin_v2: walnut, donutin_v2: donut, hamburguin_v2: burger, quesin_v2: cheese, tamborin_v2: drum, cojinin_v2: cushion,
  muellin_v2: spring, cajin_v2: box, barrilin_v2: barrel, teterin_v2: teapot, macaronin_v2: macaron, flanin_v2: flan, escarabin_v2: scarab, cochinin_v2: pillbug,
};
