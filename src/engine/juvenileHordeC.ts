import * as THREE from 'three';
import { C } from './juvenileSculpts';
import { Build, JOINTS, LOOK, M, both, tufts } from './juvenileCrew';
import { E, K, X, ball, belt, bow, capeJ, chain, chibi, cone, cyl, face, fangs, hat, paws4, petal, strip, tool, toy, tube, wrapJ } from './juvenileGear';
import { Prim, V3, castOnPrims, mirrored, noise3, smooth } from './sculptCore';

/** Tercera tanda de juveniles V2: animales con oficio. */
const sloth = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.05, head: [0.37, 0.31, 0.31], hand: 0.8, footReg: 1 });
  prims.push(E([0, 1.33, 0.13], [0.285, 0.23, 0.22], 'head', 1, 0.03), ...mirrored([E([0.19, 1.345, 0.24], [0.15, 0.065, 0.1], 'head', 5, 0.03, [0, 0, -0.4]), ...[-0.055, 0, 0.055].map((d) => K([0.42 + d, 0.42, 0.18], [0.43 + d, 0.27, 0.27], 0.028, 0.008, 'arm_L', 1, 0.015))]));
  if (ap.hasTail) prims.push(E([0, 0.45, -0.24], [0.08, 0.08, 0.09], 'tail', 0, 0.04));
  const f = face(prims, { nose: { y: 1.275, r: [0.06, 0.042, 0.035], reg: 5 }, smile: [0.13, 1.19, 0.05, 0.012], eye: [0.155, 1.365, 0.085], eo: { yaw: 0.2, lid: 5, squint: 0.55 } });
  return { prims, joints, ...f, look: LOOK('#3a2a1c', '#a87a4a', { irisR: 0.66 }), rough: 0.85, coat: 0, blush: [0.24, 1.2, 0.26], parts: (b, body) => {
    const hd = body.rigid('head'), A = C(ap.primaryColor); tufts(b.soft, body, { d: 0.02, len: 0.12, w: 0.028, a: A.clone().multiplyScalar(0.75), z: A.clone().lerp(C('#ffffff'), 0.15), on: (q) => q.y > 1.42 && q.z < 0.14 && q.reg[0] > 0.6, flow: (p) => [p.x * 1.6, 0.35, -0.5] });
    b.soft.sweep({ pts: Array.from({ length: 33 }, (_, i) => { const a = i * 0.2; return new THREE.Vector3(Math.sin(a) * 0.348, 1.475 + Math.cos(a) * 0.01, Math.cos(a) * 0.3); }), segs: 8, rings: 60, flat: 1.7, r: () => 0.034, color: () => C('#d8263a'), skin: hd });
    both((s) => petal(b.soft, [[s * 0.03, 1.47, -0.33], [s * 0.1, 1.4, -0.48], [s * 0.2, 1.24, -0.58]], 0.05, '#d8263a', '#8a1424', hd, [0, 1, 0.3]));
    wrapJ(b.soft, body, prims, { y: [0.46, 0.94], a: [0.35, 5.93], c: '#2c3248', off: 0.022 }); belt(b, body, prims, 0.53, '#d8263a', '#ffc83a');
    if (ap.weapon === 'none') both((s) => { const k = body.rigid(s > 0 ? 'arm_L' : 'arm_R'), m = M(X(s, [0.47, 0.5, 0.3]), 1, [0.9, 0, s * -0.3]); for (let i = 0; i < 4; i++) strip(b.gloss, m, [0, 1, 2].map((j): V3 => { const a = i * 1.571 + j * 0.38, r = [0.03, 0.12, 0.19][j]; return [Math.cos(a) * r, 0, Math.sin(a) * r]; }), (t) => 0.045 * (1 - t) + 0.004, '#c8d4e2', k, { flat: 0.3, up: [0, 1, 0] }); b.gloss.mesh(new THREE.TorusGeometry(0.035, 0.014, 8, 20), m.clone().multiply(M([0, 0, 0], 1, [1.571, 0, 0])), C('#8a96a8'), k); });
  } };
});

const beaver = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.12, fat: 1.12, head: [0.36, 0.31, 0.32], handReg: 5, footReg: 5 });
  prims.push(...mirrored([E([0.29, 1.56, -0.02], [0.075, 0.08, 0.045], 'head', 0, 0.02), E([0.085, 1.2, 0.29], [0.105, 0.08, 0.09], 'head', 1, 0.035)]));
  if (ap.hasTail) prims.push(E([0, 0.34, -0.5], [0.21, 0.05, 0.31], 'tail', 5, 0.02, [0.35, 0, 0]), K([0, 0.44, -0.18], [0, 0.4, -0.3], 0.1, 0.07, 'tail', 0, 0.05));
  const f = face(prims, { nose: { y: 1.285, r: [0.06, 0.042, 0.04], reg: 5 }, smile: [0.09, 1.135, 0.02, 0.02], eye: [0.15, 1.39, 0.09], eo: { yaw: 0.2, brow: [1.2, 1.4, 0.026, 5] } });
  return { prims, joints, ...f, look: LOOK('#5a3414', '#e0a050', { irisR: 0.62 }), rough: 0.7, coat: 0.1, relief: (x, y, z) => (z < -0.3 && y < 0.6 ? 0.008 * Math.sin((x + z) * 60) * Math.sin((x - z) * 60) : 0), blush: [0.24, 1.23, 0.26], parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), z = castOnPrims(prims, [0, 1.13, 1.8], [0, 0, -1])[2]; both((s) => b.hard.mesh(new THREE.BoxGeometry(0.05, 0.085, 0.025, 2, 2, 1), M([s * 0.028, 1.105, z + 0.02], 1, [-0.1, 0, 0]), C('#fffbe8'), hd));
    if (ap.hasCrest) { b.gloss.mesh(new THREE.SphereGeometry(1, 34, 14, 0, 6.2832, 0, 1.5), M([0, 1.53, -0.02], [0.33, 0.26, 0.33], [-0.08, 0, 0]), C('#ffc81a'), hd); b.gloss.mesh(new THREE.TorusGeometry(0.335, 0.022, 10, 44), M([0, 1.545, -0.02], [1, 1, 1], [1.49, 0, 0]), C('#e8a80a'), hd); ball(b.gloss, [0, 1.555, 0.32], [0.2, 0.02, 0.12], '#ffc81a', hd, [0.15, 0, 0]); for (const k of [-0.09, 0, 0.09]) tube(b.gloss, [-1, -0.5, 0, 0.5, 1].map((t): V3 => [k, 1.53 + 0.27 * Math.sqrt(Math.max(0, 1 - t * t * 0.95)), -0.02 + t * 0.29]), 0.018, '#e8a80a', hd); }
    wrapJ(b.soft, body, prims, { y: [0.5, 0.94], a: [0.5, 5.78], c: '#ff7a1a', off: 0.022 }); wrapJ(b.glow, body, prims, { y: [0.66, 0.72], a: [0.5, 5.78], c: '#f4ffb0', off: 0.03 }); belt(b, body, prims, 0.5, '#5a3a20', '#c8d0da');
    both((s) => ball(b.soft, [s * 0.3, 0.46, 0.1], [0.06, 0.09, 0.08], '#7a4a24', bd)); if (ap.weapon === 'none') { tool(b, body, 'hammer', { a: '#a8b4c4', k: 1.05 }); const l = body.rigid('arm_L'); cyl(b.hard, [0.47, 0.52, 0.2], 0.075, 0.08, 0.5, '#8a5a30', l, [0.3, 0, 1.2]); both((s) => cyl(b.hard, [0.47 + s * 0.235, 0.52 - s * 0.087, 0.2 - s * 0.026], 0.066, 0.066, 0.01, '#f0cf98', l, [0.3, 0, 1.2])); }
  } };
});

const hippo = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.25, fat: 1.2, head: [0.36, 0.3, 0.3], arm: 1.2, hand: 0.95, footReg: 5, foot: 1.05 });
  prims.push(E([0, 1.21, 0.2], [0.31, 0.19, 0.23], 'head', 0, 0.09), ...mirrored([E([0.13, 1.33, 0.37], [0.065, 0.05, 0.05], 'head', 0, 0.03), E([0.13, 1.345, 0.42], [0.024, 0.02, 0.03], 'head', 5, 0.01, undefined, true), E([0.27, 1.6, -0.03], [0.07, 0.08, 0.045], 'head', 0, 0.02), E([0.27, 1.6, 0.012], [0.038, 0.045, 0.025], 'head', 1, 0.01)]));
  if (ap.hasTail) prims.push(...chain([[0, 0.48, -0.28], [0.03, 0.5, -0.42], [0.08, 0.6, -0.47]], [0.045, 0.03, 0.03], 'tail'));
  const f = face(prims, { smile: [0.2, 1.155, 0.055, 0.03], eye: [0.15, 1.455, 0.085], eo: { yaw: 0.16, lid: 1, squint: 0.85 } });
  return { prims, joints, ...f, look: LOOK('#8a3ac0', '#f0b0ff'), rough: 0.5, blush: [0.29, 1.27, 0.24], parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), P = ap.accentColor; fangs(b, body, f.mouth, [2, 9], -0.05, 0.022);
    wrapJ(b.soft, body, prims, { y: [0.5, 0.92], c: P, off: 0.02 }); for (let r = 0; r < 3; r++) for (let i = 0; i < 26; i++) { const a = i * 0.2417 + r * 0.12, R = 0.3, o = 0.52 + r * 0.04; petal(b.soft, [[Math.sin(a) * R, 0.56 + r * 0.025, Math.cos(a) * R * 0.95], [Math.sin(a) * (R + 0.14), 0.56 + r * 0.045, Math.cos(a) * (R + 0.12)], [Math.sin(a) * o, 0.5 + r * 0.055 + 0.03 * Math.sin(i * 2.1), Math.cos(a) * o * 0.95]], 0.075, r % 2 ? '#ffffff' : '#ffd0ec', '#ff9ad4', bd, [0, 1, 0], 0.12); }
    if (ap.hasCrest) { bow(b.gloss, [0.19, 1.66, 0.12], 1.35, P, hd); ball(b.gloss, [0, 1.7, -0.08], [0.11, 0.09, 0.11], '#6a3a5a', hd); } both((s) => { const k = body.rigid(s > 0 ? 'leg_L' : 'leg_R'); for (const y of [0.17, 0.25, 0.33]) tube(b.gloss, Array.from({ length: 17 }, (_, i): V3 => [s * 0.2 + Math.sin(i * 0.4) * 0.125, y + (i % 2) * 0.012, 0.01 + Math.cos(i * 0.4) * 0.125]), 0.014, P, k); });
    if (ap.weapon === 'none') { const r = body.rigid('arm_R'), m = M([-0.55, 0.62, 0.3], 1, [0.6, 0, 0.35]); strip(b.gloss, m, [[0, -0.2, 0], [0, 0.1, 0], [0, 0.38, 0]], 0.018, '#ffffff', r); b.glow.mesh(new THREE.OctahedronGeometry(0.075), m.clone().multiply(M([0, 0.42, 0])), C('#ffe06a'), r); strip(b.gloss, m, Array.from({ length: 24 }, (_, i): V3 => [Math.sin(i * 0.5) * (0.05 + i * 0.006), 0.4 + i * 0.012, Math.cos(i * 0.5) * (0.05 + i * 0.006) + i * 0.012]), 0.022, '#ff5ab0', r, { flat: 0.25, rings: 60, up: [0, 1, 0] }); }
  } };
});

const giraffe = toy((ap) => {
  const { prims, joints } = chibi({ w: 0.95, hy: 1.62, head: [0.27, 0.25, 0.28], footReg: 5, handReg: 5 });
  prims.push(K([0, 0.9, -0.02], [0, 1.5, -0.02], 0.13, 0.105, 'body', 0, 0.07), E([0, 1.53, 0.2], [0.17, 0.13, 0.17], 'head', 1, 0.05), ...mirrored([K([0.09, 1.8, -0.02], [0.115, 2.0, -0.02], 0.032, 0.026, 'head', 0, 0.03), E([0.12, 2.02, -0.02], 0.052, 'head', 5, 0.012), E([0.31, 1.75, -0.05], [0.12, 0.05, 0.035], 'head', 0, 0.03, [0, 0, 0.35]), E([0.05, 1.58, 0.365], [0.016, 0.02, 0.02], 'head', 5, 0.01, undefined, true)]));
  if (ap.hasTail) prims.push(...chain([[0, 0.5, -0.17], [0, 0.4, -0.35], [0.05, 0.25, -0.42]], [0.035, 0.022, 0.018], 'tail'), E([0.06, 0.2, -0.43], [0.045, 0.07, 0.045], 'tail', 5, 0.02));
  const f = face(prims, { smile: [0.095, 1.475, 0.035, 0.018], eye: [0.125, 1.68, 0.082], eo: { yaw: 0.3, brow: [1.1, 1.35, 0.02, 5] } });
  return { prims, joints: { ...joints, head: [0, 1.42, 0] }, ...f, look: LOOK('#6a3a14', '#ffc06a', { irisR: 0.62 }), face: [0, 1.62, 0.2], height: 2.25, blush: [0.19, 1.57, 0.2], paint: (p, o) => { if (p.reg[0] > 0.7 && p.y > 0.2) { const q = noise3(p.x * 8 + 3, p.y * 8, p.z * 8); o.lerp(C(ap.accentColor), smooth(0.56, 0.6, q)); } }, parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'); wrapJ(b.soft, body, prims, { y: [0.42, 0.95], c: '#2c3250', off: 0.022, flare: 0.05 }); for (const y of [0.5, 0.78]) wrapJ(b.glow, body, prims, { y: [y, y + 0.045], c: '#f8ff9a', off: 0.034 }); belt(b, body, prims, 0.63, '#d82a2a', '#ffc83a');
    if (ap.hasCrest) { b.gloss.mesh(new THREE.SphereGeometry(1, 32, 12, 0, 6.2832, 0, 1.45), M([0, 1.8, -0.02], [0.215, 0.19, 0.225], [-0.1, 0, 0]), C('#e02a2a'), hd); b.gloss.mesh(new THREE.CylinderGeometry(0.24, 0.34, 0.035, 36), M([0, 1.815, -0.05], [0.95, 1, 1.05], [-0.18, 0, 0]), C('#e02a2a'), hd); petal(b.gloss, [[0, 1.83, 0.17], [0, 1.9, 0.185], [0, 1.985, 0.14]], 0.075, '#ffc83a', '#ffe89a', hd); }
    ball(b.gloss, [0, 0.76, -0.27], [0.13, 0.24, 0.12], '#e02a2a', bd); both((s) => tube(b.soft, [[s * 0.12, 0.96, -0.14], [s * 0.15, 0.97, 0.04], [s * 0.15, 0.8, 0.17], [s * 0.18, 0.58, 0.1]], 0.024, '#5a3a24', bd));
    if (ap.weapon === 'none') { const r = body.rigid('arm_R'), m = M([-0.42, 0.52, 0.24], 1, [1.25, 0, 0]); strip(b.gloss, m, [[0, -0.1, 0], [0, 0.1, 0], [0, 0.3, 0]], (t) => 0.05 - 0.018 * t, '#ffc83a', r); strip(b.soft, m, [[0, -0.1, 0], [-0.12, -0.22, 0.14], [-0.1, -0.3, 0.36], [0.05, -0.55, 0.3], [0.25, -0.75, -0.1]], 0.032, '#e8dcc0', r, { rings: 40 }); ball(b.glow, [-0.42, 0.42, 0.62], [0.05, 0.05, 0.07], '#7ad8ff', r); }
  } };
});

const mole = toy((ap, glow) => {
  const { prims, joints } = chibi({ w: 1.15, fat: 1.2, head: [0.36, 0.3, 0.31], hand: 1.2, handReg: 1, footReg: 1, arm: 1.15 });
  prims.push(K([0, 1.26, 0.26], [0, 1.29, 0.42], 0.11, 0.06, 'head', 0, 0.06), E([0, 1.3, 0.475], [0.06, 0.05, 0.045], 'head', 1, 0.01), ...mirrored([-0.07, 0, 0.07].map((d) => K([0.45 + d, 0.42, 0.21], [0.47 + d * 1.2, 0.28, 0.31], 0.032, 0.008, 'arm_L', 1, 0.015))));
  if (ap.hasTail) prims.push(...chain([[0, 0.42, -0.24], [0.03, 0.36, -0.42]], [0.045, 0.02], 'tail', 1));
  const f = face(prims, { smile: [0.11, 1.12, 0.04, 0.02], eye: [0.165, 1.375, 0.07], eo: { yaw: 0.25 } });
  return { prims, joints, ...f, look: LOOK('#2a2030', '#8a7aa0', { irisR: 0.75 }), rough: 0.8, coat: 0, blush: [0.25, 1.24, 0.24], parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), z = 0.325; both((s) => { b.gloss.mesh(new THREE.TorusGeometry(0.095, 0.02, 10, 34), M([s * 0.17, 1.375, z - 0.02], 1, [0, s * 0.28, 0]), C('#c8963a'), hd); });
    for (let i = 0; i < 6; i++) { const s = i % 2 ? 1 : -1; tube(b.hard, [[s * 0.05, 1.255 - i * 0.008, 0.44], [s * 0.16, 1.26 - i * 0.02, 0.46], [s * 0.24, 1.24 - i * 0.026, 0.4]], 0.005, '#f4ecd8', hd); }
    if (ap.hasCrest) { hat(b, hd, 'pot', M([0, 1.5, -0.03], [1, 0.85, 1], [-0.12, 0, 0]), ap.accentColor, '#c8861a', 0.3); cyl(b.gloss, [0, 1.67, 0.27], 0.075, 0.09, 0.09, '#5a6270', hd, [1.45, 0, 0]); ball(b.glow, [0, 1.675, 0.31], [0.07, 0.07, 0.035], '#fff4b0', hd); }
    both((s) => { tube(b.soft, [[s * 0.13, 0.96, -0.12], [s * 0.16, 0.95, 0.1], [s * 0.16, 0.7, 0.26], [s * 0.15, 0.55, 0.28]], 0.03, '#3a5a9a', bd, { flat: 1.4 }); ball(b.gloss, [s * 0.155, 0.66, 0.29], 0.028, '#ffc83a', bd); }); wrapJ(b.soft, body, prims, { y: [0.4, 0.64], c: '#3a5a9a', off: 0.022 });
    if (ap.weapon === 'none') { const r = body.rigid('arm_R'), m = M([-0.49, 0.48, 0.24], 1, [0.7, 0, 0.15]); strip(b.hard, m, [[0, -0.2, 0], [0, 0.2, 0], [0, 0.58, 0]], 0.032, '#8a5a30', r); strip(b.gloss, m, [[0, 0.42, -0.34], [0, 0.55, -0.16], [0, 0.6, 0], [0, 0.55, 0.16], [0, 0.42, 0.34]], (t) => 0.055 * Math.pow(Math.sin(Math.PI * (0.03 + t * 0.94)), 0.7) + 0.003, '#b8c4d4', r, { flat: 0.7 }); }
    for (let i = 0; i < 4; i++) b.glow.mesh(new THREE.OctahedronGeometry(0.05 + (i % 2) * 0.02), M([-0.12 + i * 0.08, 0.98 + (i % 2) * 0.05, -0.36], [1, 1.5, 1], [0, i, 0.2 * i - 0.3]), C(glow).multiplyScalar(1.2), bd); ball(b.soft, [0, 0.76, -0.33], [0.2, 0.23, 0.14], '#8a5a34', bd);
  } };
});

const axolotl = toy((ap, glow) => {
  const { prims, joints } = chibi({ w: 1, head: [0.41, 0.29, 0.31], hand: 0.8 });
  prims.push(...mirrored([[0.36, 1.46, 0.56, 1.72], [0.4, 1.34, 0.68, 1.46], [0.38, 1.22, 0.62, 1.2]].map(([x, y, X1, Y1]) => K([x, y, -0.08], [X1, Y1, -0.16], 0.05, 0.022, 'head', 0, 0.03))));
  if (ap.hasTail) prims.push(...chain([[0, 0.45, -0.18], [0.02, 0.32, -0.45], [0.12, 0.38, -0.72], [0.24, 0.58, -0.88]], [0.13, 0.09, 0.06, 0.02], 'tail'));
  const f = face(prims, { smile: [0.2, 1.24, 0.07, 0.02], eye: [0.215, 1.36, 0.07], eo: { yaw: 0.35 } });
  return { prims, joints, ...f, look: LOOK('#1a1420', '#6a4a7a', { irisR: 0.86, pupilR: 0.7 }), rough: 0.25, coat: 0.8, blush: [0.28, 1.25, 0.24], blushC: '#ff5a9a', paint: (p, o) => { if (p.y > 1.45 && noise3(p.x * 16, p.y * 16, p.z * 16) > 0.72) o.lerp(C(ap.accentColor), 0.5); }, parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), G = C(ap.accentColor); both((s) => { for (const [x, y, x1, y1] of [[0.36, 1.46, 0.56, 1.72], [0.4, 1.34, 0.68, 1.46], [0.38, 1.22, 0.62, 1.2]]) for (let i = 0; i < 9; i++) for (const e of [1, -1]) { const t = 0.25 + i * 0.085, px = x + (x1 - x) * t, py = y + (y1 - y) * t, nx = -(y1 - y), ny = x1 - x, L = Math.hypot(nx, ny), l = 0.1 * (1.15 - t * 0.7); petal(b.soft, [[s * px, py, -0.08 - 0.08 * t], [s * (px + (nx / L) * l * 0.5 * e + 0.02), py + (ny / L) * l * 0.5 * e, -0.1 - 0.08 * t], [s * (px + (nx / L) * l * e + 0.05), py + (ny / L) * l * e, -0.14 - 0.08 * t]], 0.017, G.clone().multiplyScalar(0.8), G.clone().lerp(C('#ffffff'), 0.25), hd); } });
    if (ap.hasTail) petal(b.soft, [[0, 0.62, -0.34], [0.06, 0.56, -0.62], [0.24, 0.72, -0.92]], 0.1, G, '#ffd8ec', body.rigid('tail'), [1, 0, 0], 0.15);
    if (ap.hasCrest) hat(b, hd, 'wizard', M([0, 1.585, -0.02], 1, [-0.12, 0, 0.1]), '#4a4ac8', '#ffd24a', 0.21); capeJ(b, body, '#4a4ac8', { y1: 0.2, collar: 0.13 }); b.gloss.mesh(new THREE.OctahedronGeometry(0.05), M([0, 0.93, 0.2]), C('#ffd24a'), bd);
    for (let i = 0; i < 7; i++) ball(b.gloss, [Math.sin(i * 0.9) * 0.72, 0.6 + (i % 4) * 0.32, Math.cos(i * 0.9) * 0.55], 0.03 + (i % 3) * 0.014, '#b8f4ff', bd); if (ap.weapon === 'none') tool(b, body, 'staff', { a: glow, z: '#7a4a8a' });
  } };
});

const peacock = toy((ap, glow) => {
  const prims: Prim[] = [E([0, 0.68, 0], [0.27, 0.33, 0.27], 'body', 0, 0), K([0, 0.85, 0.02], [0, 1.2, 0.02], 0.15, 0.12, 'body', 0, 0.08), E([0, 1.36, 0.02], [0.29, 0.27, 0.27], 'head', 0, 0.06), ...mirrored([E([0.14, 1.38, 0.2], [0.13, 0.11, 0.09], 'head', 1, 0.03), E([0.29, 0.72, -0.01], [0.075, 0.23, 0.17], 'arm_L', 0, 0.05, [0.15, 0, 0.2]), K([0.12, 0.42, 0], [0.13, 0.08, 0.02], 0.055, 0.035, 'leg_L', 5, 0.05), ...[-0.5, 0, 0.5].map((a) => K([0.13, 0.05, 0.03], [0.13 + Math.sin(a) * 0.13, 0.035, 0.03 + Math.cos(a) * 0.15], 0.036, 0.022, 'leg_L', 5, 0.015))])];
  const f = face(prims, { eye: [0.13, 1.385, 0.093], eo: { yaw: 0.2, lid: 0, squint: 0.8 } });
  return { prims, joints: JOINTS({ head: [0, 1.15, 0], arm_L: [0.27, 0.86, 0], arm_R: [-0.27, 0.86, 0], leg_L: [0.12, 0.42, 0], leg_R: [-0.12, 0.42, 0], tail: [0, 0.6, -0.24] }), ...f, look: LOOK('#1a8a6a', '#a8ffd0'), face: [0, 1.36, 0.2], height: 1.75, armRestZ: 0, blush: [0.22, 1.28, 0.2], parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), tl = body.rigid(ap.hasTail ? 'tail' : 'body'), g = C(ap.accentColor), B = C(ap.primaryColor);
    cone(b.gloss, [0, 1.31, 0.27], [0, -0.35, 1], 0.055, 0.15, '#ffb82a', hd);
    for (let r = 0; r < 2; r++) for (let i = 0; i < 11 - r * 2; i++) { const n = 10 - r * 2, a = (i / n - 0.5) * 2.75, L = r ? 0.72 : 1.05, z = -0.32 + r * 0.05, at = (k: number): V3 => [Math.sin(a) * L * k, 0.6 + Math.cos(a) * L * k, z - 0.16 * k]; petal(b.soft, [at(0.05), at(0.55), at(1.05)], 0.135, g.clone().multiplyScalar(0.5), g, tl, [0, 0, 1], 0.1); const e = at(0.84); for (const [q, c, d] of [[0.105, '#ffd24a', 0.018], [0.078, '#2ac8d8', 0.027], [0.048, '#2a2a9a', 0.036]] as Array<[number, string, number]>) b.gloss.mesh(new THREE.SphereGeometry(1, 18, 10), M([e[0], e[1], e[2] + d], [q, q * 1.12, 0.012], [0, 0, -a]), C(c), tl); }
    for (let i = 0; i < 5; i++) { const a = (i - 2) * 0.3; tube(b.gloss, [[Math.sin(a) * 0.04, 1.6, 0], [Math.sin(a) * 0.14, 1.72, 0], [Math.sin(a) * 0.23, 1.8, 0.01]], 0.008, B, hd); ball(b.gloss, [Math.sin(a) * 0.24, 1.82, 0.01], [0.03, 0.036, 0.02], glow, hd); } if (ap.hasCrest) hat(b, hd, 'crown', M([0, 1.58, 0], 1, [-0.08, 0, 0]), '#ffc83a', '#ff4a6a', 0.13);
    both((s) => { const w = body.rigid(s > 0 ? 'arm_L' : 'arm_R'); for (let r = 0; r < 3; r++) for (let i = 0; i < 4; i++) petal(b.soft, [[s * 0.34, 0.86 - r * 0.1, 0.1 - i * 0.06], [s * 0.395, 0.76 - r * 0.1, 0.08 - i * 0.065], [s * 0.4, 0.62 - r * 0.1, 0.03 - i * 0.07]], 0.042, B.clone().multiplyScalar(0.6), B.clone().lerp(g, 0.35), w, [s, 0, 0], 0.25); });
    bow(b.gloss, [0, 1.06, 0.18], 0.9, '#ff4a6a', bd); if (ap.weapon === 'none') tool(b, body, 'sword', { at: [0.4, 0.52, 0.14], a: '#e8f4ff' });
  } };
});

const kangaroo = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.02, head: [0.32, 0.29, 0.3], foot: 1.3, footReg: 5, fat: 1.12 });
  prims.push(E([0, 1.26, 0.25], [0.15, 0.115, 0.16], 'head', 1, 0.05), ...mirrored([K([0.13, 1.56, -0.02], [0.22, 1.98, -0.04], 0.085, 0.04, 'head', 0, 0.04), K([0.137, 1.62, 0.045], [0.215, 1.92, 0.01], 0.045, 0.02, 'head', 1, 0.012)]), E([0, 0.56, 0.2], [0.18, 0.16, 0.12], 'body', 1, 0.03));
  if (ap.hasTail) prims.push(...chain([[0, 0.42, -0.18], [0, 0.18, -0.46], [0.04, 0.12, -0.78], [0.14, 0.26, -1.02]], [0.14, 0.1, 0.075, 0.03], 'tail'));
  const f = face(prims, { nose: { y: 1.32, r: [0.055, 0.04, 0.035], reg: 5 }, smile: [0.09, 1.2, 0.03, 0.016, 0.03], eye: [0.145, 1.405, 0.088], eo: { yaw: 0.22, brow: [1.2, 1.35, 0.026, 5], tilt: 0.2, squint: 0.85 } });
  return { prims, joints, ...f, look: LOOK('#6a3a1a', '#ffb86a'), rough: 0.7, coat: 0.1, height: 2.05, blush: [0.22, 1.28, 0.22], parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), R = ap.accentColor; b.soft.sweep({ pts: Array.from({ length: 33 }, (_, i) => new THREE.Vector3(Math.sin(i * 0.2) * 0.242, 1.555, Math.cos(i * 0.2) * 0.224)), segs: 8, rings: 60, flat: 1.8, r: () => 0.034, color: () => C('#e02a3a'), skin: hd });
    both((s) => { const k = body.rigid(s > 0 ? 'arm_L' : 'arm_R'); ball(b.gloss, [s * 0.44, 0.48, 0.2], [0.135, 0.14, 0.16], '#e02a3a', k); ball(b.gloss, [s * 0.35, 0.51, 0.25], [0.05, 0.055, 0.08], '#e02a3a', k); cyl(b.soft, [s * 0.405, 0.58, 0.09], 0.085, 0.09, 0.08, '#ffffff', k, [-0.5, 0, s * 0.2]); });
    wrapJ(b.soft, body, prims, { y: [0.4, 0.55], a: [0.9, 5.38], c: '#2a4ac8', off: 0.03, flare: 0.05 }); belt(b, body, prims, 0.72, '#ffc83a', '#ffe89a', 0.04); // la cría asoma en la bolsa
    ball(b.soft, [0, 0.72, 0.34], [0.105, 0.095, 0.09], ap.primaryColor, bd); ball(b.soft, [0, 0.695, 0.41], [0.05, 0.038, 0.045], ap.secondaryColor, bd); ball(b.gloss, [0, 0.715, 0.45], 0.014, R, bd); both((s) => { ball(b.gloss, [s * 0.042, 0.745, 0.415], [0.018, 0.022, 0.012], '#1a1420', bd); ball(b.glow, [s * 0.036, 0.753, 0.427], 0.006, '#ffffff', bd); ball(b.soft, [s * 0.06, 0.84, 0.32], [0.026, 0.065, 0.018], ap.primaryColor, bd, [0, 0, s * -0.25]); });
  } };
});

const griffin = toy((ap) => {
  const prims: Prim[] = [E([0, 0.52, -0.12], [0.26, 0.24, 0.38], 'body', 0, 0), E([0, 0.66, 0.16], [0.24, 0.25, 0.2], 'body', 1, 0.07), E([0, 1.06, 0.26], [0.31, 0.29, 0.29], 'head', 1, 0.05), ...paws4(0.17, 0.2, -0.36, 0.42, 0.1, 0, 5), ...mirrored([K([0.19, 1.27, 0.2], [0.27, 1.47, 0.14], 0.07, 0.014, 'head', 1, 0.03)])];
  if (ap.hasTail) prims.push(...chain([[0, 0.55, -0.46], [0, 0.72, -0.68], [0.08, 0.98, -0.76]], [0.05, 0.035, 0.03], 'tail'), E([0.1, 1.06, -0.76], [0.08, 0.11, 0.08], 'tail', 5, 0.03));
  const f = face(prims, { eye: [0.14, 1.09, 0.1], eo: { yaw: 0.22, brow: [1.2, 1.3, 0.026, 5], tilt: 0.25, squint: 0.85 } });
  return { prims, joints: JOINTS({ head: [0, 0.82, 0.16], arm_L: [0.17, 0.42, 0.2], arm_R: [-0.17, 0.42, 0.2], leg_L: [0.17, 0.42, -0.36], leg_R: [-0.17, 0.42, -0.36], tail: [0, 0.55, -0.44] }), ...f, look: LOOK('#d88a00', '#fff08a', { irisR: 0.6 }), face: [0, 1.06, 0.46], height: 1.55, armRestZ: 0, blush: [0.23, 0.98, 0.46], parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), G = C(ap.accentColor), W = C(ap.secondaryColor); tube(b.gloss, [[0, 1.06, 0.5], [0, 1.045, 0.64], [0, 0.95, 0.68]], (t) => 0.075 * Math.pow(1 - t, 0.6) + 0.004, '#ffb02a', hd); ball(b.gloss, [0, 0.965, 0.54], [0.045, 0.025, 0.06], '#e08a1a', hd);
    tufts(b.soft, body, { d: 0.03, len: 0.13, w: 0.05, a: W.clone().multiplyScalar(0.72), z: W, on: (q) => q.reg[1] > 0.7 && q.y > 0.62 && q.y < 0.95 && q.z > -0.05, flow: (p) => [p.x, -1, 0.35] });
    both((s) => { for (let r = 0; r < 2; r++) for (let i = 0; i < 7; i++) { const a = 0.15 + i * 0.2, L = (r ? 0.34 : 0.62) * (1 - i * 0.05), o: V3 = [s * (0.16 + i * 0.015), 0.74, -0.06 - i * 0.03]; petal(b.soft, [o, [s * (0.2 + Math.cos(a) * L * 0.55), 0.78 + Math.sin(1.35 - a) * L * 0.75, -0.14 - i * 0.05], [s * (0.2 + Math.cos(a) * L * 1.1), 0.78 + Math.sin(1.35 - a) * L * 1.15, -0.22 - i * 0.075 + r * 0.05]], r ? 0.055 : 0.07, G, r ? W : G.clone().lerp(W, 0.6), bd, [0.2 * s, 0, 1], 0.14); } });
    if (ap.hasCrest) { for (let i = 0; i < 5; i++) petal(b.soft, [[0, 1.32 - i * 0.05, 0.2 - i * 0.06], [0, 1.46 - i * 0.06, 0.08 - i * 0.08], [0, 1.5 - i * 0.09, -0.08 - i * 0.07]], 0.055, G, W, hd, [1, 0, 0], 0.25); } b.gloss.sweep({ pts: Array.from({ length: 33 }, (_, i) => new THREE.Vector3(Math.sin(i * 0.2) * 0.235, 0.83 + Math.cos(i * 0.2) * -0.05, 0.19 + Math.cos(i * 0.2) * 0.215)), segs: 8, rings: 60, flat: 1.6, r: () => 0.026, color: () => C('#2a5ac8'), skin: bd }); ball(b.gloss, [0, 0.75, 0.425], [0.05, 0.055, 0.025], '#ffc83a', bd);
  } };
});

const bull = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.25, fat: 1.05, head: [0.35, 0.3, 0.31], arm: 1.25, hand: 1.05, footReg: 5 });
  prims.push(E([0, 1.19, 0.23], [0.21, 0.14, 0.17], 'head', 1, 0.05), E([0, 0.92, -0.04], [0.36, 0.17, 0.24], 'body', 0, 0.08), ...mirrored([E([0.4, 1.42, -0.04], [0.13, 0.06, 0.04], 'head', 0, 0.03, [0, 0, -0.2]), E([0.07, 1.215, 0.385], [0.026, 0.02, 0.025], 'head', 5, 0.012, undefined, true)]));
  if (ap.hasTail) prims.push(...chain([[0, 0.48, -0.22], [0, 0.36, -0.42], [0.08, 0.2, -0.5]], [0.04, 0.026, 0.02], 'tail'), E([0.1, 0.16, -0.51], [0.055, 0.08, 0.055], 'tail', 5, 0.02));
  const f = face(prims, { smile: [0.13, 1.115, -0.02, 0.016], eye: [0.15, 1.385, 0.09], eo: { yaw: 0.2, brow: [1.3, 1.3, 0.034, 5], tilt: 0.35, squint: 0.8 } });
  return { prims, joints, ...f, look: LOOK('#c82a1a', '#ffa86a'), rough: 0.7, coat: 0.1, height: 2.0, blush: [0.26, 1.26, 0.23], parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), A = C(ap.accentColor); both((s) => tube(b.hard, [[s * 0.24, 1.55, 0], [s * 0.46, 1.62, 0.02], [s * 0.58, 1.78, 0.08], [s * 0.54, 1.95, 0.14]], (t) => 0.078 * Math.pow(1 - t, 0.7) + 0.005, (t) => C('#d8b888').lerp(C('#fffaf0'), smooth(0.1, 0.8, t)), hd));
    b.gloss.mesh(new THREE.TorusGeometry(0.058, 0.014, 10, 28), M([0, 1.155, 0.415], 1, [0.25, 0, 0]), C('#ffc83a'), hd); tufts(b.soft, body, { d: 0.022, len: 0.15, w: 0.035, a: A.clone().multiplyScalar(0.8), z: A.clone().lerp(C('#ffffff'), 0.2), on: (q) => q.y > 1.53 && Math.abs(q.x) < 0.22, flow: (p) => [p.x * 2, 0.6, 0.6] });
    wrapJ(b.soft, body, prims, { y: [0.4, 0.62], c: '#7a4a2a', off: 0.026, flare: 0.07 }); belt(b, body, prims, 0.62, '#4a2e1c', '#ffc83a', 0.042); tube(b.soft, [[0.24, 1.0, 0.02], [0.12, 0.88, 0.27], [-0.08, 0.72, 0.28], [-0.27, 0.6, 0.12]], 0.034, '#4a2e1c', bd, { flat: 1.5, up: [0, 0, 1] }); both((s) => { const k = body.rigid(s > 0 ? 'arm_L' : 'arm_R'); b.gloss.mesh(new THREE.CylinderGeometry(0.098, 0.1, 0.1, 24, 1, true), M([s * 0.405, 0.63, 0.06], 1, [-0.55, 0, s * 0.4]), C('#ffc83a'), k); });
    if (ap.weapon === 'none') tool(b, body, 'axe', { a: '#c8d4e2', k: 1.35, at: [0.47, 0.44, 0.18] });
  } };
});

export const HORDE_C: Record<string, Build> = {
  perezin_v2: sloth, castorin_v2: beaver, hipolita_v2: hippo, jirafon_v2: giraffe, topin_v2: mole, ajolin_v2: axolotl, pavonio_v2: peacock, cangurin_v2: kangaroo, grifin_v2: griffin, torete_v2: bull,
};
