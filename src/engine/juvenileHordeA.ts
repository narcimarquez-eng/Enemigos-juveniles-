import * as THREE from 'three';
import { C, v } from './juvenileSculpts';
import { Build, JOINTS, LOOK, M, both, scarf, tufts } from './juvenileCrew';
import { E, K, ball, belt, buckler, capeJ, chain, chibi, cone, cyl, face, fangs, hat, paws4, petal, strip, tool, toy, tube, wrapJ } from './juvenileGear';
import { Prim, V3, cell3, mirrored, rng, smooth } from './sculptCore';

const panda = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.25, fat: 1.12, head: [0.41, 0.335, 0.345], arm: 1.2, hand: 1, armReg: 5, handReg: 5, legReg: 5, footReg: 5, foot: 1.1 });
  prims.push(E([0, 0.86, 0], [0.225, 0.09, 0.19], 'body', 5, 0.04), ...mirrored([E([0.29, 1.62, -0.02], [0.125, 0.125, 0.07], 'head', 5, 0.03), E([0.165, 1.37, 0.27], [0.12, 0.14, 0.09], 'head', 5, 0.03, [0, 0.3, -0.5])]));
  const f = face(prims, { muzzle: { y: 1.2, z: 0.27, r: [0.14, 0.095, 0.11] }, nose: { y: 1.245, r: [0.042, 0.03, 0.028], reg: 5 }, smile: [0.09, 1.175, 0.03, 0.006], eye: [0.165, 1.37, 0.1], eo: { yaw: 0.18, lid: 5, squint: 0.85, tilt: 0.3 } });
  if (ap.hasTail) prims.push(E([0, 0.5, -0.27], 0.09, 'tail', 5));
  return { prims, joints, ...f, look: LOOK('#3a2a1a', '#c8843a'), blush: [0.28, 1.2, 0.22], parts: (b, body) => {
    const red = C('#e03028'), hd = body.rigid('head');
    if (ap.hasCrest) { b.soft.sweep({ pts: Array.from({ length: 33 }, (_, i) => { const a = 3.14 + i * 0.199; return body.cast([Math.sin(a), 1.53 + 0.03 * Math.cos(a), Math.cos(a)], [-Math.sin(a), 0, -Math.cos(a)]).add(v(Math.sin(a) * 0.012, 0, Math.cos(a) * 0.012)); }), segs: 8, rings: 60, flat: 2.4, r: () => 0.02, color: () => red.clone(), skin: hd }); both((s) => petal(b.soft, [[s * 0.02, 1.53, -0.33], [s * 0.1, 1.45, -0.5], [s * 0.16, 1.2, -0.58]], 0.07, red, '#8a1410', hd)); }
    belt(b, body, prims, 0.55, '#1a1a22', undefined, 0.04); both((s) => petal(b.soft, [[s * 0.02, 0.55, 0.29], [s * 0.06, 0.45, 0.33], [s * 0.09, 0.3, 0.33]], 0.04, '#1a1a22', '#3a3a48', body.rigid('body')));
    if (ap.weapon === 'none') tool(b, body, 'bamboo', { at: [0.47, 0.44, 0.17], a: '#7ac83a', z: '#3a7a1a', k: 1.15 });
  } };
});

const penguin = toy((ap) => {
  const prims: Prim[] = [E([0, 0.62, 0], [0.33, 0.45, 0.3], 'body', 0, 0), E([0, 0.6, 0.11], [0.25, 0.37, 0.22], 'body', 1, 0.04), E([0, 1.24, 0], [0.33, 0.3, 0.3], 'head', 0, 0.12), E([0, 0.98, 0], 0.2, 'body', 0, 0.1),
    ...mirrored([E([0.12, 1.2, 0.17], [0.16, 0.19, 0.15], 'head', 1, 0.04), E([0.4, 0.68, 0.03], [0.07, 0.27, 0.13], 'arm_L', 0, 0.05, [0, 0, 0.35]), E([0.17, 0.07, 0.12], [0.13, 0.055, 0.17], 'leg_L', 5, 0.03), ...[-0.07, 0, 0.07].map((d) => E([0.17 + d, 0.05, 0.27 - Math.abs(d) * 0.4], 0.042, 'leg_L', 5, 0.02)), K([0.15, 0.25, 0.02], [0.17, 0.1, 0.05], 0.1, 0.06, 'leg_L', 5, 0.04)])];
  if (ap.hasTail) prims.push(E([0, 0.24, -0.32], [0.12, 0.05, 0.16], 'tail', 0, 0.05, [-0.4, 0, 0]));
  const f = face(prims, { eye: [0.125, 1.28, 0.088], eo: { yaw: 0.15, lid: 1, brow: [1.1, 1.45, 0.02, 2] } });
  return { prims, joints: JOINTS({ head: [0, 0.98, 0], arm_L: [0.3, 0.86, 0], arm_R: [-0.3, 0.86, 0], leg_L: [0.15, 0.28, 0], leg_R: [-0.15, 0.28, 0], tail: [0, 0.28, -0.25] }), ...f, look: LOOK('#1f4a9a', '#7ac8ff'), face: [0, 1.24, 0.2], height: 1.65, coat: 0.6, blush: [0.22, 1.14, 0.26], armRestZ: 0, parts: (b, body) => {
    const hd = body.rigid('head'), st = '#b8c4d4';
    ball(b.gloss, [0, 1.17, 0.35], [0.075, 0.045, 0.1], '#ffa01a', hd); ball(b.gloss, [0, 1.14, 0.33], [0.055, 0.03, 0.075], '#e07a10', hd);
    if (ap.hasCrest) hat(b, hd, 'knight', M([0, 1.37, -0.03], 1, [-0.12, 0, 0]), st, '#e0382e', 0.3);
    belt(b, body, prims, 0.42, '#7a4a24', '#ffc83a'); both((s) => { ball(b.gloss, [s * 0.32, 0.9, 0.02], [0.13, 0.1, 0.15], st, body.rigid('body')); ball(b.gloss, [s * 0.36, 0.86, 0.02], [0.12, 0.08, 0.14], '#93a2b6', body.rigid('body')); });
    if (ap.weapon === 'none') tool(b, body, 'sword', { at: [0.5, 0.48, 0.12], k: 1.05 }); buckler(b, body, 0.2, ap.accentColor, '#ffc83a', [0.52, 0.55, 0.16]);
  } };
});

const octopus = toy((ap) => {
  const prims: Prim[] = [E([0, 1.12, -0.06], [0.44, 0.43, 0.42], 'head', 0, 0), E([0, 0.78, 0.02], [0.35, 0.24, 0.32], 'head', 0, 0.12), E([0, 0.58, 0], [0.26, 0.16, 0.25], 'body', 0, 0.08)];
  const T: Array<[string, number]> = [['arm_L', 1.25], ['leg_L', 0.55], ['leg_L', 2.0], ['body', 2.75]];
  prims.push(...mirrored(T.flatMap(([on, a]) => { const s = Math.sin(a), c = Math.cos(a), P = (r: number, y: number): V3 => [Math.max(0.03, s * r), y, c * r]; return on === 'arm_L' ? chain([[0.22, 0.6, 0.06], [0.45, 0.5, 0.12], [0.56, 0.66, 0.22], [0.5, 0.84, 0.28]], [0.12, 0.09, 0.07, 0.06], on, 0, 0.05) : chain([P(0.18, 0.55), P(0.36, 0.2), P(0.55, 0.07), P(0.72, 0.09), P(0.76, 0.2), P(0.68, 0.24)], [0.13, 0.1, 0.08, 0.06, 0.045, 0.03], on, 0, 0.05); })));
  const f = face(prims, { smile: [0.1, 0.76, 0.035, 0.018], eye: [0.17, 0.96, 0.125], eo: { yaw: 0.2, brow: [1.15, 1.3, 0.024, 2] } });
  return { prims, joints: JOINTS({ head: [0, 0.65, 0], arm_L: [0.24, 0.6, 0.06], arm_R: [-0.24, 0.6, 0.06], leg_L: [0.15, 0.5, 0.1], leg_R: [-0.15, 0.5, 0.1] }), ...f, look: LOOK('#b0341a', '#ffd06a'), face: [0, 0.95, 0.25], height: 1.85, coat: 0.7, rough: 0.35, armRestZ: 0, blush: [0.29, 0.82, 0.28],
    paint: (p, o) => { const c = cell3(p.x * 7, p.y * 7, p.z * 7); if (p.y > 1.15) o.lerp(C(ap.primaryColor).multiplyScalar(0.55), (1 - smooth(0.24, 0.3, c[0])) * 0.7); if (p.ny < -0.25 && p.y < 0.6) o.lerp(C(ap.secondaryColor), 0.8); },
    parts: (b, body) => {
      const hd = body.rigid('head'); if (ap.hasCrest) hat(b, hd, 'chef', M([0.04, 1.46, -0.08], 1, [-0.1, 0, -0.12]), '#ffffff', '#ffffff', 0.27);
      both((s) => tube(b.soft, [[s * 0.02, 0.83, 0.38], [s * 0.12, 0.81, 0.4], [s * 0.2, 0.86, 0.36]], (t) => 0.034 * Math.sin(Math.PI * (0.15 + t * 0.8)), '#3a1a14', hd));
      if (ap.weapon === 'none') tool(b, body, 'pan', { at: [0.5, 0.84, 0.28], a: '#3a3f4a', z: '#8a4a24' }); tool(b, body, 'dipper', { at: [0.5, 0.84, 0.28], s: 1, a: '#e0482a', z: '#c89a5a', k: 0.8 });
      for (let i = 0; i < 5; i++) ball(b.gloss, [(i - 2) * 0.1, 0.6 - Math.abs(i - 2) * -0.01, 0.27 - Math.abs(i - 2) * 0.03], 0.02, '#ffffff', body.rigid('body'));
    } };
});

const cactus = toy((ap) => {
  const prims: Prim[] = [K([0, 0.35, 0], [0, 1.25, 0], 0.27, 0.3, 'body', 0, 0), E([0, 1.3, 0], [0.31, 0.32, 0.3], 'head', 0, 0.06),
    ...mirrored([...chain([[0.24, 0.72, 0], [0.5, 0.7, 0.04], [0.56, 0.86, 0.1], [0.54, 1.05, 0.14]], [0.1, 0.105, 0.105, 0.095], 'arm_L', 0, 0.05), K([0.13, 0.28, 0], [0.15, 0.1, 0.04], 0.1, 0.09, 'leg_L', 0, 0.04), E([0.15, 0.07, 0.09], [0.11, 0.075, 0.16], 'leg_L', 5, 0.03)])];
  const f = face(prims, { smile: [0.13, 1.09, 0.05, 0.022], eye: [0.125, 1.3, 0.092], eo: { yaw: 0.2, brow: [1.2, 1.35, 0.024, 2] } });
  return { prims, joints: JOINTS({ head: [0, 1.0, 0], arm_L: [0.26, 0.72, 0], arm_R: [-0.26, 0.72, 0], leg_L: [0.13, 0.3, 0], leg_R: [-0.13, 0.3, 0] }), ...f, look: LOOK('#5a3410', '#ffc04a'), face: [0, 1.22, 0.2], height: 1.9, armRestZ: 0, blush: [0.2, 1.14, 0.22],
    relief: (x, y, z, reg) => (reg[5] > 0.5 ? 0 : (z > 0.17 && y > 0.98 ? 0 : 0.013 * Math.cos((Math.abs(x) > 0.42 ? Math.atan2(Math.abs(x) - 0.53, z - 0.08) : Math.atan2(x, z)) * 11))),
    parts: (b, body) => {
      const hd = body.rigid('head'), bd = body.rigid('body');
      for (const { p, n } of body.scatter(0.12, 5, (q) => q.reg[0] > 0.8 && !(q.z > 0.16 && q.y > 0.95 && q.y < 1.5) && q.y > 0.3 && q.y < 1.52)) for (const e of [-1, 1]) b.hard.sweep({ pts: [p, p.clone().addScaledVector(n, 0.055).add(v(e * 0.018, 0.01, 0))], segs: 5, rings: 3, r: (t) => 0.007 * (1 - t), color: () => C('#fff6d8'), skin: body.skinAt(p.x, p.y, p.z) });
      if (ap.hasCrest) hat(b, hd, 'sombrero', M([0, 1.5, -0.03], 1, [-0.16, 0, 0.06]), ap.accentColor, '#ffd24a', 0.27); else for (let i = 0; i < 7; i++) petal(b.soft, [[0, 1.6, 0], [Math.sin(i * 0.9) * 0.09, 1.68, Math.cos(i * 0.9) * 0.09], [Math.sin(i * 0.9) * 0.16, 1.69, Math.cos(i * 0.9) * 0.16]], 0.05, '#ff5a9a', '#ffc0dc', hd);
      both((s) => tube(b.soft, [[s * 0.01, 1.16, 0.32], [s * 0.1, 1.13, 0.34], [s * 0.2, 1.17, 0.29], [s * 0.24, 1.24, 0.25]], (t) => 0.04 * Math.sin(Math.PI * (0.22 + t * 0.76)) + 0.003, '#2a1810', hd));
      const cs = [ap.accentColor, '#ffd24a', '#2a9ad0', '#ffffff']; // sarape
      for (let i = 0; i < 9; i++) { const x0 = -0.2 + i * 0.05, L = 0.36; tube(b.soft, [0, 0.5, 1].map((t): V3 => { const q = body.cast([x0 + t * 0.03, 0.9 - t * L, 1], [0, 0, -1]); return [q.x, q.y, q.z + 0.015]; }), 0.027, cs[i % 4], bd, { flat: 0.4, up: [0, 0, 1] }); }
      if (ap.weapon === 'none') tool(b, body, 'maraca', { at: [0.54, 1.08, 0.16], dir: [0.1, 0.95, 0.3], a: ap.accentColor }); tool(b, body, 'maraca', { at: [0.54, 1.08, 0.16], dir: [0.1, 0.95, 0.3], a: '#2a9ad0', s: 1 });
    } };
});

const shroom = toy((ap, glow) => {
  const { prims, joints } = chibi({ w: 1.2, fat: 1.15, head: [0.33, 0.27, 0.31], hy: 1.2, arm: 0.9, belly: false, hand: 0.85 });
  const f = face(prims, { smile: [0.08, 1.06, 0.03, 0.014], eye: [0.13, 1.2, 0.1], eo: { yaw: 0.15 } });
  return { prims, joints, ...f, look: LOOK('#6a2a8a', '#ff9ae0', { irisR: 0.6 }), face: [0, 1.18, 0.2], blush: [0.22, 1.09, 0.22], rough: 0.7, parts: (b, body) => {
    const hd = body.rigid('head'), R = 0.58, H = 0.42, m = M([0, 1.33, -0.03], 1, [-0.1, 0, 0.05]), cap = C(ap.accentColor);
    b.gloss.mesh(new THREE.LatheGeometry([[0.001, H], [0.2, H * 0.95], [0.4, H * 0.7], [0.53, H * 0.36], [R, 0.04], [0.565, -0.02]].map((q) => new THREE.Vector2(q[0], q[1])), 60), m, cap, hd); b.soft.mesh(new THREE.LatheGeometry([[0.57, -0.02], [0.3, 0.05], [0.001, 0.06]].map((q) => new THREE.Vector2(q[0], q[1])), 60), m, C('#f8e4cc'), hd);
    for (let i = 0; i < 32; i++) { const a = i * 0.196; strip(b.soft, m, [[Math.sin(a) * 0.28, 0.045, Math.cos(a) * 0.28], [Math.sin(a) * 0.55, -0.02, Math.cos(a) * 0.55]], 0.008, '#d8b89a', hd, { rings: 4, segs: 5 }); }
    const rd = rng(4); for (let i = 0; i < 17; i++) { const a = i * 2.4, k = Math.sqrt((i + 0.3) / 17) * 0.93, h = H * Math.pow(1 - k * k, 0.62), s = 0.05 + rd() * 0.045; b.soft.mesh(new THREE.SphereGeometry(1, 16, 10), m.clone().multiply(M([Math.sin(a) * R * k, h * 0.97, Math.cos(a) * R * k], [s, s * 0.45, s], [Math.cos(a) * k * 1.2, 0, -Math.sin(a) * k * 1.2])), C('#fff8ec'), hd); }
    wrapJ(b.soft, body, prims, { y: [0.42, 0.62], c: '#4a8a3a', flare: 0.1 }); belt(b, body, prims, 0.62, '#7a4a24', '#ffc83a');
    for (const [x, z, s] of [[0.42, 0.3, 1], [-0.45, 0.1, 0.8], [0.3, -0.45, 0.7]]) ball(b.glow, [x, 1.5 + s * 0.25, z], 0.022 * s, C(glow).multiplyScalar(1.3), hd);
    if (ap.weapon === 'none') tool(b, body, 'staff', { a: glow, z: '#8a5a3a' });
  } };
});

const bee = toy((ap) => {
  const prims: Prim[] = [E([0, 0.95, -0.22], [0.27, 0.27, 0.36], 'body', 0, 0, [0.35, 0, 0]), E([0, 1.2, 0.18], [0.36, 0.33, 0.32], 'head', 0, 0.06), ...mirrored([...chain([[0.18, 0.95, 0.05], [0.34, 0.8, 0.14], [0.38, 0.72, 0.24]], [0.045, 0.04, 0.05], 'arm_L', 5, 0.03), E([0.39, 0.7, 0.26], 0.075, 'arm_L', 5, 0.03), ...chain([[0.12, 0.76, -0.1], [0.18, 0.6, -0.06], [0.18, 0.5, 0.02]], [0.045, 0.04, 0.045], 'leg_L', 5, 0.03), E([0.18, 0.48, 0.05], [0.06, 0.045, 0.09], 'leg_L', 5, 0.02)])];
  const f = face(prims, { smile: [0.09, 1.05, 0.03, 0.013], eye: [0.15, 1.23, 0.118], eo: { yaw: 0.2, squint: 0.9, tilt: 0.3, brow: [1, 1.35, 0.024, 5] } });
  return { prims, joints: JOINTS({ head: [0, 1.0, 0.05], body: [0, 0, 0], arm_L: [0.18, 0.95, 0.05], arm_R: [-0.18, 0.95, 0.05], leg_L: [0.12, 0.76, -0.1], leg_R: [-0.12, 0.76, -0.1] }), ...f, look: LOOK('#3a1a08', '#ff9a2a', { irisR: 0.62 }), face: [0, 1.18, 0.4], height: 1.75, armRestZ: 0, blush: [0.26, 1.1, 0.4], grip: [0.22, -0.24, 0.2],
    paint: (p, o) => { if (p.z < 0.02 && p.reg[5] < 0.5) o.lerp(C(ap.accentColor), smooth(0.05, 0.25, Math.sin((p.z * 0.94 + (p.y - 0.95) * -0.34) * 24 + 1.2))); },
    parts: (b, body) => {
      const hd = body.rigid('head'), bd = body.rigid('body'); cone(b.gloss, [0, 0.77, -0.53], [0, -0.5, -1], 0.06, 0.2, '#3a3038', bd);
      both((s) => { for (const [L, y, w] of [[0.62, 0.32, 0.2], [0.42, 0.02, 0.15]]) petal(b.glow, [[s * 0.08, 1.16, -0.22], [s * L * 0.55, 1.2 + y * 0.8, -0.34], [s * L, 1.2 + y, -0.44]], w, '#bfe8ff', '#e8f8ff', body.rigid(s > 0 ? 'arm_L' : 'arm_R'), [0, 0, 1], 0.05); tube(b.hard, [[s * 0.09, 1.48, 0.24], [s * 0.14, 1.62, 0.3], [s * 0.24, 1.68, 0.36]], 0.014, ap.accentColor, hd); ball(b.gloss, [s * 0.25, 1.685, 0.365], 0.042, ap.accentColor, hd); });
      tufts(b.soft, body, { d: 0.05, len: 0.12, w: 0.032, a: C('#d8a86a'), z: C('#fff2cc'), on: (q) => q.y > 0.88 && q.y < 1.02 && q.z > -0.12 && q.z < 0.25 && Math.abs(q.x) < 0.26 });
      if (ap.hasCrest) hat(b, hd, 'crown', M([0, 1.48, 0.14], 1, [-0.12, 0, 0]), '#ffc83a', '#e0382e', 0.14); if (ap.weapon === 'none') tool(b, body, 'spear', { at: [0.39, 0.7, 0.27], dir: [0.05, 0.3, 0.95], a: '#ffd24a', k: 0.9 });
    } };
});

const frog = toy((ap, glow) => {
  const { prims, joints } = chibi({ w: 1.2, fat: 1.25, head: [0.44, 0.27, 0.33], hy: 1.22, hand: 1, handReg: 1, foot: 1.25, arm: 0.85 });
  prims.push(E([0, 1.12, 0.04], [0.41, 0.17, 0.31], 'head', 1, 0.04), ...mirrored([E([0.22, 1.45, 0.04], [0.15, 0.15, 0.14], 'head', 0, 0.05)]));
  const f = face(prims, { smile: [0.27, 1.19, 0.06, 0.006], eye: [0.22, 1.475, 0.118], eo: { yaw: 0.12, out: 0.035 } });
  return { prims, joints, ...f, look: LOOK('#c88a00', '#fff07a', { pupil: 'round', pupilR: 0.56, irisR: 0.68 }), face: [0, 1.32, 0.18], faceR: 0.36, coat: 0.8, rough: 0.3, blush: [0.32, 1.16, 0.22], height: 1.8,
    paint: (p, o) => { const c = cell3(p.x * 6, p.y * 6, p.z * 6); if (p.reg[0] > 0.7 && p.z < 0.12) o.lerp(C(ap.primaryColor).multiplyScalar(0.55), (1 - smooth(0.26, 0.32, c[0])) * 0.8); },
    parts: (b, body) => {
      const hd = body.rigid('head'); if (ap.hasCrest) hat(b, hd, 'wizard', M([0, 1.5, -0.14], 1, [-0.32, 0, 0.08]), ap.accentColor, '#ffd24a', 0.2);
      capeJ(b, body, ap.accentColor, { w: 1.2, y1: 0.1, collar: 0.1 }); belt(b, body, prims, 0.62, '#ffd24a', '#ff5a9a');
      both((s) => ball(b.gloss, [s * 0.05, 1.29, 0.33], [0.013, 0.01, 0.01], '#1f3a14', hd)); for (let i = 0; i < 6; i++) { const a = i * 1.047; ball(b.glow, [Math.sin(a) * 0.62, 0.9 + 0.12 * Math.sin(a * 3), Math.cos(a) * 0.62], 0.028, C(glow).multiplyScalar(1.3), body.rigid('body')); }
      if (ap.weapon === 'none') tool(b, body, 'staff', { at: [0.47, 0.46, 0.17], a: glow, z: '#5a3a6a' });
    } };
});

const fox = toy((ap) => {
  const { prims, joints } = chibi({ w: 0.92, head: [0.37, 0.3, 0.32], handReg: 5, footReg: 5, arm: 0.95 });
  prims.push(...mirrored([K([0.21, 1.56, -0.02], [0.31, 1.86, -0.04], 0.13, 0.02, 'head', 0, 0.04), E([0.235, 1.64, 0.07], [0.06, 0.13, 0.04], 'head', 1, 0.015, [0, 0, -0.32], true), E([0.2, 1.2, 0.13], [0.17, 0.11, 0.17], 'head', 1, 0.05)]), K([0, 1.24, 0.24], [0, 1.2, 0.42], 0.12, 0.045, 'head', 1, 0.05));
  if (ap.hasTail) prims.push(...chain([[0, 0.45, -0.17], [0.05, 0.42, -0.45], [0.18, 0.72, -0.62], [0.24, 1.08, -0.6]], [0.06, 0.14, 0.19, 0.1], 'tail'), K([0.24, 1.08, -0.6], [0.2, 1.36, -0.5], 0.14, 0.02, 'tail', 1, 0.03));
  const f = face(prims, { nose: { y: 1.215, r: [0.036, 0.028, 0.028], reg: 5 }, smile: [0.1, 1.13, 0.03, 0.004, 0.05], eye: [0.16, 1.38, 0.098], eo: { yaw: 0.2, squint: 0.75, tilt: 0.42, lid: 5 } });
  return { prims, joints, ...f, look: LOOK('#1a8a5a', '#a8ff9a', { pupil: 'slit', pupilR: 0.46, irisR: 0.6 }), height: 1.9,
    paint: (p, o) => { if (p.z > 0.12 && Math.abs(p.y - 1.385) < 0.085 - Math.abs(p.x) * 0.08 && p.y > 1.2) o.copy(C('#20222e')); },
    parts: (b, body) => {
      scarf(b, body, C(ap.accentColor), [0, 0.95, 0], 0.17, 0.155, 0.06, [[0.14, 0.35, -0.2], [0.26, 0.28, -0.16]]); belt(b, body, prims, 0.56, '#3a2a20', '#ffc83a');
      tufts(b.soft, body, { d: 0.055, len: 0.11, w: 0.03, a: C('#e8c8a0'), z: C('#ffffff'), on: (q) => q.reg[1] > 0.6 && q.y > 0.72 && q.y < 0.86 && q.z > 0.05 });
      if (ap.hasCrest) { ball(b.soft, [-0.33, 0.5, -0.16], [0.15, 0.17, 0.13], '#a87a4a', body.rigid('body')); ball(b.soft, [-0.33, 0.68, -0.16], [0.07, 0.045, 0.06], '#7a5430', body.rigid('body')); for (let i = 0; i < 3; i++) cyl(b.gloss, [-0.36 + i * 0.03, 0.72 + i * 0.012, -0.15], 0.034, 0.034, 0.012, '#ffd24a', body.rigid('body'), [0.6, 0, i * 0.6]); }
      if (ap.weapon === 'none') { tool(b, body, 'sword', { k: 0.72, dir: [0.2, 0.3, 0.93] }); tool(b, body, 'sword', { k: 0.72, s: 1, dir: [0.2, 0.3, 0.93] }); }
    } };
});

const lion = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.1, head: [0.355, 0.32, 0.32], arm: 1.15, hand: 1, foot: 1.1 });
  prims.push(...mirrored([E([0.27, 1.6, 0.02], [0.09, 0.09, 0.045], 'head', 0, 0.03), E([0.06, 1.2, 0.28], [0.09, 0.075, 0.09], 'head', 1, 0.03)]));
  if (ap.hasTail) prims.push(...chain([[0, 0.45, -0.17], [0, 0.35, -0.45], [0.1, 0.6, -0.66], [0.2, 0.9, -0.62]], [0.05, 0.045, 0.04, 0.035], 'tail'));
  const f = face(prims, { nose: { y: 1.265, r: [0.05, 0.034, 0.03] }, smile: [0.11, 1.155, 0.035, 0.016], eye: [0.15, 1.38, 0.1], eo: { yaw: 0.18, brow: [1.1, 1.4, 0.026, 5] } });
  return { prims, joints, ...f, look: LOOK('#a85a08', '#ffe04a'), blush: [0.26, 1.24, 0.22], parts: (b, body) => {
    const hd = body.rigid('head'), A = C(ap.accentColor), rd = rng(6);
    for (let k = 0; k < 3; k++) for (let i = 0; i < 17; i++) { const a = (i + k * 0.33) * 0.3696, s = Math.sin(a), c = Math.cos(a), R0 = 0.27, L = 0.3 + 0.06 * k + rd() * 0.05, z = 0.1 - k * 0.12; petal(b.soft, [[s * R0, 1.34 + c * R0 * 0.92, z], [s * (R0 + L * 0.55), 1.34 + c * (R0 + L * 0.55), z - 0.02], [s * (R0 + L), 1.34 + c * (R0 + L) - 0.04, z - 0.13]], 0.082, A.clone().multiplyScalar(0.55 + 0.12 * k), A.clone().lerp(C('#ffd08a'), 0.15 + rd() * 0.25), hd, [s * 0.2, c * 0.2, 1], 0.4); }
    if (ap.hasTail) for (let i = 0; i < 9; i++) petal(b.soft, [[0.2, 0.88, -0.62], [0.2 + Math.sin(i * 0.7) * 0.08, 1.0, -0.62 + Math.cos(i * 0.7) * 0.08], [0.2 + Math.sin(i * 0.7) * 0.03, 1.15, -0.62]], 0.045, A.clone().multiplyScalar(0.6), A, body.rigid('tail'));
    if (ap.hasCrest) hat(b, hd, 'crown', M([0, 1.63, 0.04], 1, [-0.08, 0, -0.1]), '#ffc83a', '#e0382e', 0.2);
    capeJ(b, body, '#c8283a', { w: 1.15, y1: 0.14 }); fangs(b, body, f.mouth, [4, 8], 0.055); belt(b, body, prims, 0.55, '#ffc83a', '#e0382e');
    if (ap.weapon === 'none') tool(b, body, 'staff', { a: '#ffd24a', z: '#ffc83a' });
  } };
});

const rabbit = toy((ap) => {
  const { prims, joints } = chibi({ w: 0.95, head: [0.35, 0.31, 0.32], foot: 1.35, arm: 0.95 });
  prims.push(...mirrored([...chain([[0.14, 1.58, -0.02], [0.2, 1.9, -0.05], [0.24, 2.2, 0]], [0.09, 0.105, 0.05], 'head', 0, 0.04), E([0.2, 1.92, 0.06], [0.05, 0.22, 0.04], 'head', 1, 0.015, [0, 0, -0.17], true), E([0.055, 1.21, 0.28], [0.075, 0.06, 0.07], 'head', 1, 0.03)]));
  if (ap.hasTail) prims.push(E([0, 0.5, -0.24], 0.11, 'tail', 1, 0.03));
  const f = face(prims, { nose: { y: 1.265, r: [0.03, 0.022, 0.022], reg: 5 }, smile: [0.075, 1.17, 0.025, 0.008], eye: [0.15, 1.37, 0.106], eo: { yaw: 0.18, squint: 0.82, tilt: 0.35, brow: [0.9, 1.35, 0.024, 2] } });
  return { prims, joints, ...f, look: LOOK('#c8203a', '#ff9aa8'), height: 2.1, blush: [0.25, 1.23, 0.23], parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'); both((s) => b.hard.mesh(new THREE.BoxGeometry(0.03, 0.055, 0.016), M([s * 0.017, 1.135, 0.345]), C('#ffffff'), hd));
    wrapJ(b.soft, body, prims, { y: [0.45, 0.95], c: '#ffffff', off: 0.02, a: [0.12, 6.16], flare: 0.04 }); belt(b, body, prims, 0.57, '#1a1a22', undefined, 0.036); both((s) => { petal(b.soft, [[s * 0.02, 0.57, 0.23], [s * 0.07, 0.46, 0.27], [s * 0.1, 0.34, 0.27]], 0.034, '#1a1a22', '#3a3a48', bd); tube(b.soft, [[s * 0.15, 0.95, 0.06], [s * 0.07, 0.8, 0.2], [-s * 0.02, 0.62, 0.235]], 0.03, '#e8ecf4', bd, { flat: 0.4, up: [0, 0, 1] }); });
    if (ap.hasCrest) { b.soft.sweep({ pts: Array.from({ length: 33 }, (_, i) => { const a = 3.14 + i * 0.199; return body.cast([Math.sin(a), 1.55, Math.cos(a)], [-Math.sin(a), 0, -Math.cos(a)]).add(v(Math.sin(a) * 0.012, 0, Math.cos(a) * 0.012)); }), segs: 8, rings: 60, flat: 2, r: () => 0.02, color: () => C(ap.accentColor), skin: hd }); both((s) => petal(b.soft, [[s * 0.02, 1.55, -0.28], [s * 0.12, 1.5, -0.45], [s * 0.2, 1.3, -0.52]], 0.055, ap.accentColor, ap.accentColor, hd)); }
    if (ap.weapon === 'none') tool(b, body, 'carrot', { k: 1.15 });
  } };
});

const bear = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.3, fat: 1.3, head: [0.39, 0.33, 0.34], arm: 1.35, hand: 1.1, foot: 1.2 });
  prims.push(...mirrored([E([0.28, 1.6, 0], [0.11, 0.11, 0.06], 'head', 0, 0.03), E([0.285, 1.6, 0.05], [0.065, 0.065, 0.03], 'head', 1, 0.012, undefined, true)]));
  const f = face(prims, { muzzle: { y: 1.21, z: 0.28, r: [0.155, 0.11, 0.13] }, nose: { y: 1.27, r: [0.055, 0.038, 0.034] }, smile: [0.1, 1.16, 0.035, 0.02], eye: [0.15, 1.4, 0.082], eo: { yaw: 0.18, brow: [1.3, 1.25, 0.024, 2] } });
  if (ap.hasTail) prims.push(E([0, 0.5, -0.32], 0.08, 'tail', 0));
  return { prims, joints, ...f, look: LOOK('#4a2408', '#d88a3a'), blush: [0.29, 1.23, 0.23], parts: (b, body) => {
    const hd = body.rigid('head'), honey = '#ffb01a', bd = body.rigid('body');
    if (ap.hasCrest) { hat(b, hd, 'pot', M([0, 1.56, -0.02], 1, [-0.1, 0, -0.14]), '#c8683a', '#e8905a', 0.25); for (const [a, L] of [[0.3, 0.2], [-0.5, 0.28], [1.2, 0.16], [-1.5, 0.22], [2.4, 0.2]]) { const s = Math.sin(a), c = Math.cos(a); tube(b.gloss, [[s * 0.27, 1.6, c * 0.27], [s * 0.35, 1.6 - L * 0.5, c * 0.335], [s * 0.375, 1.6 - L, c * 0.345]], (t) => (0.026 + 0.022 * smooth(0.5, 0.85, t)) * Math.sqrt(1 - Math.pow(t, 9)) + 0.001, honey, hd); } }
    wrapJ(b.soft, body, prims, { y: [0.5, 0.9], a: [0.7, 5.58], c: ap.accentColor, off: 0.02 }); const p = body.cast([0, 0.63, 1], [0, 0, -1]); for (const [x, y] of [[0, 0], [0.07, 0.045], [-0.07, 0.045], [0, 0.09]]) b.gloss.mesh(new THREE.CylinderGeometry(0.042, 0.042, 0.02, 6), M([x, p.y + y - 0.03, p.z - Math.abs(x) * 0.12 + 0.005], 1, [1.571, 0, 0]), C(honey), bd);
    if (ap.weapon === 'none') tool(b, body, 'dipper', { at: [0.5, 0.44, 0.18], k: 1.5, a: honey, z: '#a8703a' });
  } };
});

const chick = toy((ap) => {
  const prims: Prim[] = [E([0, 0.72, 0], [0.4, 0.4, 0.38], 'body', 0, 0), E([0, 1.13, 0.05], [0.31, 0.29, 0.29], 'head', 0, 0.12), E([0, 0.6, 0.14], [0.29, 0.28, 0.28], 'body', 1, 0.05), ...mirrored([E([0.42, 0.72, -0.02], [0.08, 0.2, 0.2], 'arm_L', 0, 0.05, [0.3, 0, 0.4]), E([0.5, 0.56, -0.1], [0.05, 0.1, 0.13], 'arm_L', 0, 0.05, [0.3, 0, 0.5]), K([0.15, 0.36, 0.02], [0.16, 0.08, 0.04], 0.045, 0.035, 'leg_L', 5, 0.03), ...[-0.5, 0, 0.5].map((a) => K([0.16, 0.05, 0.04], [0.16 + Math.sin(a) * 0.17, 0.035, 0.04 + Math.cos(a) * 0.17], 0.036, 0.025, 'leg_L', 5, 0.015)), K([0.16, 0.05, 0.04], [0.16, 0.035, -0.09], 0.034, 0.02, 'leg_L', 5, 0.015)])];
  if (ap.hasTail) for (const a of [-0.4, 0, 0.4]) prims.push(K([a * 0.2, 0.82, -0.3], [a * 0.5, 1.08 - Math.abs(a) * 0.2, -0.56], 0.09, 0.03, 'tail', 0, 0.06));
  const f = face(prims, { eye: [0.14, 1.19, 0.1], eo: { yaw: 0.25, squint: 0.85, tilt: 0.35, brow: [1, 1.4, 0.026, 5] } });
  return { prims, joints: JOINTS({ head: [0, 0.98, 0.02], arm_L: [0.36, 0.84, 0], arm_R: [-0.36, 0.84, 0], leg_L: [0.15, 0.38, 0], leg_R: [-0.15, 0.38, 0], tail: [0, 0.8, -0.3] }), ...f, look: LOOK('#1a1a2a', '#6a6aa8', { irisR: 0.66 }), face: [0, 1.14, 0.25], height: 1.6, armRestZ: 0, blush: [0.22, 1.05, 0.25], parts: (b, body) => {
    const hd = body.rigid('head'); cone(b.gloss, [0, 1.1, 0.32], [0, -0.05, 1], 0.068, 0.15, '#ff9a1a', hd); cone(b.gloss, [0, 1.055, 0.31], [0, -0.3, 1], 0.045, 0.09, '#e07a10', body.rigid('head')); both((s) => ball(b.gloss, [s * 0.035, 0.99, 0.35], [0.03, 0.055, 0.025], '#e0282e', hd));
    if (ap.hasCrest) for (const [z, h, r] of [[0.2, 0.15, 0.07], [0.08, 0.22, 0.085], [-0.05, 0.17, 0.07]]) ball(b.gloss, [0, 1.37 + h * 0.45, z], [0.035, h * 0.6, r], '#e0282e', hd, [-0.25, 0, 0]);
    tufts(b.soft, body, { d: 0.07, len: 0.1, w: 0.04, a: C(ap.primaryColor).multiplyScalar(0.75), z: C(ap.primaryColor).lerp(C('#ffffff'), 0.4), on: (q) => q.reg[0] > 0.8 && q.z < 0.1 && q.y > 0.5 && q.y < 1.0 && Math.abs(q.x) < 0.4 });
    both((s) => { ball(b.gloss, [s * 0.56, 0.5, 0.02], [0.12, 0.13, 0.13], ap.accentColor, body.rigid(s > 0 ? 'arm_L' : 'arm_R')); tube(b.soft, Array.from({ length: 15 }, (_, i): V3 => [s * (0.52 + 0.02 * Math.sin(i * 0.45)), 0.62 + 0.03 * Math.cos(i * 0.45) * s, 0 + 0.09 * Math.cos(i * 0.45)]), 0.022, '#ffffff', body.rigid(s > 0 ? 'arm_L' : 'arm_R')); });
  } };
});

const pig = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.25, fat: 1.35, head: [0.38, 0.32, 0.33], arm: 1.15, hand: 0.95, footReg: 2 });
  prims.push(...mirrored([E([0.27, 1.6, 0.06], [0.1, 0.13, 0.03], 'head', 0, 0.03, [0.5, 0.3, -0.6])]), K([0, 1.25, 0.25], [0, 1.25, 0.4], 0.125, 0.115, 'head', 5, 0.03));
  prims.push(...mirrored([E([0.045, 1.255, 0.515], [0.022, 0.034, 0.03], 'head', 2, 0.008, undefined, true)]));
  if (ap.hasTail) prims.push(...chain([[0, 0.55, -0.3], [0.06, 0.6, -0.4], [0, 0.66, -0.43], [-0.05, 0.6, -0.45], [0.02, 0.55, -0.52]], [0.035, 0.032, 0.03, 0.026, 0.018], 'tail', 0, 0.015));
  const f = face(prims, { smile: [0.13, 1.09, 0.035, 0.014], eye: [0.185, 1.38, 0.088], eo: { yaw: 0.22, brow: [1.05, 1.4, 0.026, 2] } });
  return { prims, joints, ...f, look: LOOK('#3a5a1a', '#c8e86a'), blush: [0.29, 1.2, 0.22], face: [0, 1.3, 0.28], parts: (b, body) => {
    const hd = body.rigid('head'); if (ap.hasCrest) hat(b, hd, 'viking', M([0, 1.53, -0.02], 1, [-0.12, 0, 0]), '#a8b4c4', '#ffc83a', 0.28); fangs(b, body, f.mouth, [2, 10], -0.075, 0.022);
    wrapJ(b.soft, body, prims, { y: [0.42, 0.62], c: '#7a4a2a', flare: 0.07 }); belt(b, body, prims, 0.62, '#4a2a18', '#ffc83a', 0.04);
    tufts(b.soft, body, { d: 0.05, len: 0.12, w: 0.034, a: C('#6a4a30'), z: C('#d8b48a'), on: (q) => q.y > 0.82 && q.y < 0.96 && Math.abs(q.x) < 0.26 });
    if (ap.weapon === 'none') tool(b, body, 'axe', { at: [0.48, 0.44, 0.17], k: 1.2 }); buckler(b, body, 0.22, '#3a7ac8', '#ffc83a', [0.52, 0.55, 0.24]);
  } };
});

const shark = toy((ap) => {
  const prims: Prim[] = [E([0, 0.95, 0.02], [0.4, 0.47, 0.37], 'head', 0, 0), E([0, 0.83, 0.16], [0.31, 0.4, 0.26], 'head', 1, 0.05), E([0, 1.33, 0.12], [0.2, 0.14, 0.24], 'head', 0, 0.12), ...mirrored([E([0.46, 0.8, 0], [0.19, 0.06, 0.13], 'arm_L', 0, 0.05, [0, 0.3, -0.7]), K([0.17, 0.52, 0], [0.18, 0.18, 0.02], 0.12, 0.09, 'leg_L', 0, 0.05), E([0.18, 0.08, 0.08], [0.12, 0.08, 0.17], 'leg_L', 5, 0.04)])];
  if (ap.hasCrest) prims.push(K([0, 1.32, -0.18], [0, 1.72, -0.42], 0.13, 0.02, 'head', 0, 0.08));
  if (ap.hasTail) prims.push(...chain([[0, 0.75, -0.28], [0, 0.6, -0.55], [0, 0.66, -0.78]], [0.17, 0.1, 0.06], 'tail'), K([0, 0.66, -0.78], [0, 1.0, -0.98], 0.07, 0.02, 'tail', 0, 0.03), K([0, 0.66, -0.78], [0, 0.46, -0.95], 0.06, 0.02, 'tail', 0, 0.03));
  const f = face(prims, { smile: [0.26, 0.95, 0.11, 0.055], eye: [0.175, 1.17, 0.09], eo: { yaw: 0.25, squint: 0.8, tilt: 0.4, brow: [1, 1.15, 0.022, 2] } });
  return { prims, joints: JOINTS({ head: [0, 0.55, 0], arm_L: [0.34, 0.9, 0], arm_R: [-0.34, 0.9, 0], leg_L: [0.17, 0.45, 0], leg_R: [-0.17, 0.45, 0], tail: [0, 0.72, -0.28] }), ...f, mouthW: 0.055, look: LOOK('#0a4a8a', '#5ad8ff'), face: [0, 1.0, 0.25], faceR: 0.36, height: 1.75, coat: 0.7, rough: 0.32, armRestZ: 0, blush: [0.31, 1.05, 0.24],
    paint: (p, o) => { for (let i = 0; i < 3; i++) if (Math.abs(p.z - 0.02 + i * 0.055) < 0.01 && Math.abs(p.y - 0.9) < 0.11 && Math.abs(p.x) > 0.3) o.multiplyScalar(0.35); },
    parts: (b, body) => {
      const hd = body.rigid('head'); f.mouth.forEach((p, i) => { if (i > 0 && i < 12) { const up = 0.035 * Math.sin((i / 12) * Math.PI) + 0.012; cone(b.hard, [p[0], p[1] + up, p[2] - 0.005], [0, -1, 0.1], 0.021, 0.055, '#ffffff', hd); if (i % 2) cone(b.hard, [p[0], p[1] - up - 0.012, p[2] - 0.012], [0, 1, 0.1], 0.018, 0.042, '#ffffff', hd); } });
      tube(b.soft, Array.from({ length: 30 }, (_, i): V3 => { const a = i * 0.2167, p = body.cast([Math.sin(a), 0.62, Math.cos(a)], [-Math.sin(a), 0, -Math.cos(a)]); return [p.x, p.y, p.z]; }), 0.05, (t) => (Math.sin(t * 60) > 0 ? C(ap.accentColor) : C('#ffffff')), hd, { rings: 120 });
      ball(b.gloss, [0.05, 1.45, 0.16], [0.035, 0.05, 0.02], '#ffe0a0', hd); if (ap.weapon === 'none') tool(b, body, 'trident', { at: [0.55, 0.72, 0.1], a: '#ffc83a', k: 0.95 });
    } };
});

const unicorn = toy((ap, glow) => {
  const prims: Prim[] = [E([0, 0.68, -0.1], [0.27, 0.26, 0.38], 'body', 0, 0), K([0, 0.78, 0.12], [0, 1.05, 0.26], 0.18, 0.16, 'body', 0, 0.08), E([0, 1.3, 0.28], [0.33, 0.31, 0.32], 'head', 0, 0.06), E([0, 1.16, 0.52], [0.17, 0.125, 0.15], 'head', 1, 0.07), ...paws4(0.16, 0.13, -0.34, 0.55, 0.105, 0, 5), ...mirrored([K([0.2, 1.55, 0.2], [0.27, 1.76, 0.17], 0.08, 0.015, 'head', 0, 0.04), E([0.045, 1.19, 0.66], [0.016, 0.02, 0.02], 'head', 2, 0.008, undefined, true)])];
  const f = face(prims, { smile: [0.09, 1.1, 0.03, 0.007], eye: [0.17, 1.35, 0.115], eo: { yaw: 0.28 } });
  return { prims, joints: JOINTS({ head: [0, 1.02, 0.22], arm_L: [0.16, 0.56, 0.13], arm_R: [-0.16, 0.56, 0.13], leg_L: [0.16, 0.55, -0.34], leg_R: [-0.16, 0.55, -0.34], tail: [0, 0.78, -0.45] }), ...f, look: LOOK('#8a2ad0', '#ff9af8', { irisR: 0.6 }), face: [0, 1.25, 0.45], height: 2.05, armRestZ: 0, blush: [0.27, 1.2, 0.47], parts: (b, body) => {
    const hd = body.rigid('head'), R = ['#ff5a9a', '#ffb03a', '#ffe95a', '#6ae08a', '#5ac8ff', '#b07aff'];
    if (ap.hasCrest) { tube(b.glow, [[0, 1.58, 0.42], [0, 1.76, 0.5], [0, 1.98, 0.58]], (t) => 0.058 * (1 - t) + 0.004, C(glow).lerp(C('#fff4b0'), 0.6).multiplyScalar(1.15), hd); tube(b.gloss, Array.from({ length: 34 }, (_, i): V3 => { const t = i / 33, a = t * 22, r = 0.055 * (1 - t); return [Math.cos(a) * r, 1.58 + 0.38 * t, 0.42 + 0.15 * t + Math.sin(a) * r]; }), 0.009, '#ffd24a', hd, { rings: 110, segs: 6 }); }
    R.forEach((c, i) => { const k = (i - 2.5) * 0.05; tube(b.soft, [[k, 1.6, 0.2 - Math.abs(k)], [k * 1.6, 1.72, -0.02], [k * 2 + 0.04, 1.4, -0.24], [k * 2.4, 1.05, -0.22], [k * 3, 0.86, -0.34]], (t) => 0.062 * Math.sin(Math.PI * (0.18 + t * 0.78)), c, hd, { rings: 34 }); if (i % 2 === 0) tube(b.soft, [[k, 1.6, 0.3], [k * 1.6, 1.68, 0.48], [k * 2.2 + 0.06, 1.52, 0.6]], (t) => 0.05 * Math.sin(Math.PI * (0.2 + t * 0.77)), c, hd); if (ap.hasTail) tube(b.soft, [[k * 0.4, 0.78, -0.45], [k, 0.92, -0.66], [k * 2, 0.66, -0.9], [k * 2.6, 0.32, -0.8]], (t) => 0.055 * Math.sin(Math.PI * (0.15 + t * 0.82)), c, body.rigid('tail'), { rings: 30 }); });
    const p = body.cast([1, 0.68, -0.32], [-1, 0, 0]); both((s) => { const g = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i * 0.628, r = i % 2 ? 0.045 : 0.1; g[i ? 'lineTo' : 'moveTo'](Math.sin(a) * r, Math.cos(a) * r); } b.gloss.mesh(new THREE.ExtrudeGeometry(g, { depth: 0.012, bevelEnabled: false }), M([s * p.x, p.y, p.z], 1, [0, s * 1.571, 0]), C('#ffd24a'), body.rigid('body')); });
  } };
});

const koala = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.12, fat: 1.2, head: [0.39, 0.32, 0.32], arm: 1.1, hand: 0.95 });
  prims.push(...mirrored([E([0.41, 1.52, -0.02], [0.19, 0.19, 0.08], 'head', 0, 0.04), E([0.415, 1.51, 0.05], [0.12, 0.12, 0.05], 'head', 1, 0.015, undefined, true)]), E([0, 1.31, 0.32], [0.065, 0.105, 0.055], 'head', 5, 0.02));
  const f = face(prims, { smile: [0.09, 1.13, 0.025, 0.012], eye: [0.165, 1.37, 0.09], eo: { yaw: 0.18, squint: 0.5, tilt: 0.05 } });
  return { prims, joints, ...f, look: LOOK('#4a3a6a', '#b89ae0'), blush: [0.26, 1.22, 0.23], height: 1.9, parts: (b, body) => {
    const hd = body.rigid('head'); if (ap.hasCrest) hat(b, hd, 'nightcap', M([0.02, 1.56, -0.02], 1, [-0.1, 0, -0.18]), '#5a7ae0', '#ffffff', 0.25);
    tufts(b.soft, body, { d: 0.05, len: 0.1, w: 0.032, a: C(ap.primaryColor).multiplyScalar(0.8), z: C('#ffffff'), on: (q) => Math.abs(q.x) > 0.44 && q.y > 1.4 && q.z > -0.06, flow: (p) => [p.x, p.y - 1.5, 0.2] });
    const k = body.rigid('arm_L'); // almohada
    const g = new THREE.SphereGeometry(1, 36, 24), q = g.getAttribute('position'); for (let i = 0; i < q.count; i++) q.setXYZ(i, Math.sign(q.getX(i)) * Math.pow(Math.abs(q.getX(i)), 0.55), Math.sign(q.getY(i)) * Math.pow(Math.abs(q.getY(i)), 0.55), q.getZ(i)); g.computeVertexNormals(); b.soft.mesh(g, M([0.48, 0.5, 0.32], [0.2, 0.15, 0.09], [0.1, 0.4, 0.2]), C('#f4f0ff'), k);
    if (ap.weapon === 'none') tool(b, body, 'club', { z: '#8a6a4a', k: 0.95 }); ['z', 'z'].forEach((_, i) => tube(b.glow, [[0.42 + i * 0.12, 1.82 + i * 0.17, 0.2], [0.5 + i * 0.13, 1.82 + i * 0.17, 0.2], [0.42 + i * 0.12, 1.74 + i * 0.17, 0.2], [0.5 + i * 0.13, 1.74 + i * 0.17, 0.2]], 0.011, '#bcd0ff', hd, { rings: 40, segs: 6 }));
  } };
});

const hamster = toy((ap) => {
  const prims: Prim[] = [E([0, 0.72, 0], [0.45, 0.5, 0.42], 'head', 0, 0), E([0, 0.56, 0.16], [0.33, 0.36, 0.3], 'head', 1, 0.05), ...mirrored([E([0.23, 0.72, 0.27], [0.17, 0.14, 0.14], 'head', 1, 0.06), E([0.27, 1.17, -0.02], [0.105, 0.105, 0.05], 'head', 0, 0.03), E([0.27, 1.165, 0.03], [0.065, 0.065, 0.03], 'head', 5, 0.012, undefined, true), K([0.38, 0.62, 0.12], [0.44, 0.52, 0.28], 0.075, 0.06, 'arm_L', 0, 0.04), E([0.44, 0.5, 0.31], 0.065, 'arm_L', 5, 0.02), E([0.2, 0.17, 0.1], [0.12, 0.1, 0.17], 'leg_L', 0, 0.05), ...[-0.06, 0, 0.06].map((d) => E([0.2 + d, 0.12, 0.27], 0.036, 'leg_L', 5, 0.015))])];
  if (ap.hasTail) prims.push(E([0, 0.45, -0.42], 0.06, 'tail', 5));
  const f = face(prims, { nose: { y: 0.84, r: [0.032, 0.024, 0.024], reg: 5 }, smile: [0.07, 0.75, 0.025, 0.012], eye: [0.17, 0.93, 0.1], eo: { yaw: 0.28, brow: [1.2, 1.35, 0.022, 2] } });
  return { prims, joints: JOINTS({ head: [0, 0.25, 0], arm_L: [0.38, 0.62, 0.12], arm_R: [-0.38, 0.62, 0.12], leg_L: [0.2, 0.25, 0.02], leg_R: [-0.2, 0.25, 0.02], tail: [0, 0.45, -0.38] }), ...f, look: LOOK('#1a0f0a', '#8a4a2a', { irisR: 0.68 }), face: [0, 0.88, 0.28], height: 1.45, armRestZ: 0, blush: [0.28, 0.76, 0.33], grip: [0.08, -0.12, 0.2], paint: (p, o) => { if (p.z < 0 && Math.abs(p.x) < 0.09 + 0.02 * Math.sin(p.y * 20) && p.y > 0.4) o.multiplyScalar(0.55); }, parts: (b, body) => {
    const hd = body.rigid('head'), k = body.rigid('arm_L'); both((s) => b.hard.mesh(new THREE.BoxGeometry(0.03, 0.05, 0.016), M([s * 0.017, 0.715, 0.42]), C('#ffffff'), hd));
    const m = new THREE.Matrix4().compose(v(0.52, 0.56, 0.42), new THREE.Quaternion().setFromUnitVectors(v(0, 0, 1), v(0.4, 0.1, 0.9).normalize()), v(1, 1, 1)); // girasol-escudo
    b.soft.mesh(new THREE.SphereGeometry(0.13, 26, 14), m.clone().multiply(M([0, 0, 0], [1, 1, 0.35])), C('#5a3414'), k); for (let r = 0; r < 2; r++) for (let i = 0; i < 14; i++) { const a = (i + r * 0.5) * 0.4488, P = (q: number, z: number) => v(Math.sin(a) * q, Math.cos(a) * q, z).applyMatrix4(m).toArray() as V3; petal(b.soft, [P(0.1, -0.01 - r * 0.02), P(0.18, 0.01 - r * 0.02), P(0.27, -0.02 - r * 0.02)], 0.042, '#ff9a1a', '#ffe04a', k, [0.4, 0.1, 0.9]); }
    if (ap.hasCrest) hat(b, hd, 'knight', M([0, 1.13, -0.03], 1, [-0.15, 0, 0]), '#e8c05a', '#e0382e', 0.23); if (ap.weapon === 'none') tool(b, body, 'spear', { at: [0.45, 0.5, 0.32], a: '#c8d0da', k: 0.85 });
  } };
});

const hedgehog = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.02, head: [0.35, 0.31, 0.32], arm: 0.95 });
  prims.push(E([0, 1.3, 0.18], [0.27, 0.23, 0.2], 'head', 1, 0.05), K([0, 1.25, 0.3], [0, 1.24, 0.42], 0.09, 0.05, 'head', 1, 0.05), ...mirrored([E([0.3, 1.52, 0.1], [0.075, 0.075, 0.04], 'head', 1, 0.03)]));
  const f = face(prims, { nose: { y: 1.255, r: [0.042, 0.034, 0.034] }, smile: [0.12, 1.13, 0.02, 0.008, -0.05], eye: [0.145, 1.38, 0.09], eo: { yaw: 0.2, squint: 0.75, tilt: 0.4, brow: [0.85, 1.4, 0.026, 2] } });
  return { prims, joints, ...f, look: LOOK('#1a7ad0', '#9af0ff'), blush: [0.22, 1.2, 0.27], height: 2.0, parts: (b, body) => {
    const hd = body.rigid('head'), A = C(ap.accentColor), base = C(ap.primaryColor);
    for (const { p, n } of body.scatter(0.085, 9, (q) => q.z < 0.08 && q.y > 0.5 && Math.abs(q.x) < 0.42 && q.reg[1] < 0.4 && (q.y > 1.1 || (q.z < -0.03 && q.y < 0.95)))) { const L = p.y > 1.1 ? 0.24 : 0.15, d = n.clone().add(v(0, 0.35, -0.35)).normalize(); b.hard.sweep({ pts: [p.clone().addScaledVector(n, -0.03), p.clone().addScaledVector(d, L * 0.5), p.clone().addScaledVector(d, L)], segs: 8, rings: 7, r: (t) => 0.036 * (1 - t) + 0.001, color: (t) => base.clone().multiplyScalar(0.5).lerp(p.y > 1.45 && Math.abs(p.x) < 0.14 ? A : C('#fff0d0'), smooth(0.2, 0.85, t)), skin: body.skinAt(p.x, p.y, p.z) }); }
    if (ap.hasCrest) for (let i = 0; i < 7; i++) { const a = 0.75 - i * 0.36, y = 1.33 + Math.cos(a) * 0.3, z = Math.sin(a) * 0.3; petal(b.soft, [[0, y, z], [0, y + Math.cos(a) * 0.2, z + Math.sin(a) * 0.2], [0, y + Math.cos(a) * 0.4, z + Math.sin(a) * 0.36 - 0.06]], 0.085, A.clone().multiplyScalar(0.6), A.clone().lerp(C('#ffffff'), 0.25), hd, [1, 0, 0], 0.5); }
    wrapJ(b.soft, body, prims, { y: [0.5, 0.92], a: [0.55, 5.73], c: '#23232e', off: 0.022 }); for (let i = 0; i < 6; i++) both((s) => { const p = body.cast([s * 0.14, 0.86 - i * 0.055, 1], [0, 0, -1]); ball(b.gloss, [p.x, p.y, p.z + 0.028], 0.013, '#e8ecf4', body.rigid('body')); }); belt(b, body, prims, 0.5, '#23232e', '#e8ecf4');
    both((s) => ball(b.gloss, [s * 0.35, 1.5, 0.13], 0.02, '#ffd24a', hd)); if (ap.weapon === 'none') tool(b, body, 'club', { z: '#5a4038', k: 1.05 });
  } };
});

const robot = toy((ap, glow) => {
  const prims: Prim[] = [E([0, 0.68, 0], [0.25, 0.27, 0.21], 'body', 0, 0), K([-0.17, 1.27, 0], [0.17, 1.27, 0], 0.27, 0.27, 'head', 0, 0), K([0, 0.9, 0], [0, 1.05, 0], 0.08, 0.08, 'body', 2, 0.02), K([-0.15, 1.27, 0.2], [0.15, 1.27, 0.2], 0.17, 0.17, 'head', 2, 0.01), ...mirrored([E([0.31, 0.83, 0], 0.095, 'arm_L', 5, 0.02), ...chain([[0.33, 0.78, 0], [0.43, 0.62, 0.05], [0.45, 0.5, 0.14]], [0.045, 0.045, 0.05], 'arm_L', 2, 0.01), E([0.45, 0.46, 0.16], 0.1, 'arm_L', 5, 0.015), K([0.14, 0.42, 0], [0.16, 0.2, 0], 0.055, 0.055, 'leg_L', 2, 0.02), E([0.17, 0.1, 0.05], [0.13, 0.1, 0.19], 'leg_L', 5, 0.01)])];
  return { prims, joints: JOINTS({ head: [0, 1.02, 0], arm_L: [0.29, 0.83, 0], arm_R: [-0.29, 0.83, 0] }), look: LOOK('#000000', '#000000'), face: [0, 1.27, 0.2], height: 1.85, coat: 0.9, rough: 0.28, parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), g = C(glow).multiplyScalar(1.5), st = '#c8d0da';
    both((s) => { ball(b.glow, [s * 0.13, 1.31, 0.355], [0.05, 0.07, 0.025], g, hd); cyl(b.gloss, [s * 0.45, 1.27, 0], 0.12, 0.12, 0.05, ap.accentColor, hd, [0, 0, 1.571]); cyl(b.gloss, [s * 0.48, 1.27, 0], 0.07, 0.07, 0.05, st, hd, [0, 0, 1.571]); });
    tube(b.glow, [[-0.09, 1.19, 0.365], [-0.03, 1.165, 0.372], [0.03, 1.165, 0.372], [0.09, 1.19, 0.365]], 0.012, g, hd);
    if (ap.hasCrest) { tube(b.hard, [[0, 1.5, 0], [0, 1.68, 0], [0.03, 1.78, 0]], 0.018, st, hd); for (let i = 0; i < 4; i++) cyl(b.gloss, [0, 1.56 + i * 0.045, 0], 0.045 - i * 0.006, 0.045 - i * 0.006, 0.016, st, hd); ball(b.glow, [0.03, 1.83, 0], 0.055, g, hd); }
    b.gloss.mesh(new THREE.TorusGeometry(0.095, 0.022, 12, 34), M([0, 0.72, 0.2]), C('#ffc83a'), bd); ball(b.glow, [0, 0.72, 0.195], [0.085, 0.085, 0.03], g, bd); both((s) => { for (const y of [0.55, 0.85]) ball(b.gloss, [s * 0.15, y, 0.155], 0.02, st, bd); cyl(b.gloss, [s * 0.11, 0.78, -0.24], 0.06, 0.05, 0.24, st, bd); ball(b.glow, [s * 0.11, 0.6, -0.24], [0.045, 0.1, 0.045], g, bd); });
    for (let i = 0; i < 3; i++) b.gloss.mesh(new THREE.TorusGeometry(0.2 - i * 0.008, 0.018, 8, 40), M([0, 0.47 - i * 0.035, 0], [1.05, 1, 1], [1.571, 0, 0]), C('#7a8496'), bd);
    if (ap.weapon === 'none') tool(b, body, 'wrench', { at: [0.45, 0.46, 0.2], a: st, k: 1.1 });
  } };
});

export const HORDE_A: Record<string, Build> = {
  bandu_v2: panda, pingo_v2: penguin, octavio_v2: octopus, pancho_v2: cactus, champi_v2: shroom, zumbi_v2: bee, croak_v2: frog, zorrin_v2: fox, leonzo_v2: lion, saltarin_v2: rabbit,
  melosin_v2: bear, kikiri_v2: chick, tocino_v2: pig, dentin_v2: shark, brillo_v2: unicorn, siestin_v2: koala, bolita_v2: hamster, pinchin_v2: hedgehog, tornilin_v2: robot,
};
