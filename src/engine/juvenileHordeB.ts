import * as THREE from 'three';
import { C, v } from './juvenileSculpts';
import { Build, JOINTS, LOOK, M, both, scarf, tufts } from './juvenileCrew';
import { E, K, ball, belt, bow, buckler, capeJ, chain, chibi, cloth, cone, cyl, face, fangs, hat, paws4, petal, strip, tool, toy, tube, wrapJ } from './juvenileGear';
import { Prim, V3, cell3, fbm3, mirrored, noise3, rng, smooth } from './sculptCore';

const ghost = toy((ap, glow) => {
  const prims: Prim[] = [E([0, 1.15, 0], [0.4, 0.42, 0.36], 'head', 0, 0), K([0, 0.95, 0], [0, 0.55, -0.08], 0.36, 0.33, 'body', 0, 0.06), ...mirrored([K([0.34, 0.95, 0.04], [0.55, 0.86, 0.18], 0.095, 0.075, 'arm_L', 0, 0.06), E([0.58, 0.85, 0.22], [0.085, 0.08, 0.08], 'arm_L', 0, 0.03)])];
  for (let i = 0; i < 9; i++) { const a = i * 0.698; prims.push(K([Math.sin(a) * 0.26, 0.5, -0.08 + Math.cos(a) * 0.24], [Math.sin(a) * 0.33, 0.3 + 0.05 * (i % 2), -0.12 + Math.cos(a) * 0.3], 0.1, 0.055, 'body', 0, 0.04)); }
  prims.push(E([0, 0.28, -0.08], [0.27, 0.22, 0.24], 'body', 5, 0.02, undefined, true));
  if (ap.hasTail) prims.push(...chain([[0, 0.55, -0.35], [0.05, 0.35, -0.55], [0.18, 0.3, -0.72]], [0.14, 0.08, 0.02], 'tail'));
  const f = face(prims, { smile: [0.13, 0.98, 0.05, 0.04], eye: [0.15, 1.22, 0.115], eo: { yaw: 0.18 } });
  return { prims, joints: JOINTS({ head: [0, 0.85, 0], arm_L: [0.34, 0.95, 0.04], arm_R: [-0.34, 0.95, 0.04], tail: [0, 0.55, -0.3] }), ...f, look: LOOK('#3a3aa8', '#a8d8ff', { irisR: 0.66, pupilR: 0.6 }), face: [0, 1.12, 0.22], height: 1.7, armRestZ: 0, blush: [0.26, 1.06, 0.24], blushC: '#ff8ad0', coat: 0.6, rough: 0.3,
    paint: (p, o) => { o.lerp(C(glow), smooth(0.65, 0.25, p.y) * 0.65); },
    parts: (b, body) => {
      const hd = body.rigid('head'); tube(b.gloss, [[0.02, 0.97, 0.33], [0.05, 0.9, 0.42], [0.07, 0.78, 0.41]], (t) => 0.055 * Math.sqrt(1 - Math.pow(t, 6)) + 0.002, '#ff6a9a', hd, { flat: 0.35, up: [0, 0.3, 1] });
      if (ap.hasCrest) { hat(b, hd, 'top', M([0.1, 1.53, -0.02], 1, [-0.08, 0, -0.24]), '#2a2440', ap.accentColor, 0.17); } bow(b.gloss, [0, 0.8, 0.37], 0.95, ap.accentColor, body.rigid('body'));
      const rd = rng(5); for (let i = 0; i < 8; i++) { const a = i * 0.785; ball(b.glow, [Math.sin(a + 0.4) * 0.68, 0.5 + rd() * 0.9, -0.12 - 0.3 * Math.abs(Math.cos(a + 0.4))], 0.02 + rd() * 0.02, C(glow).multiplyScalar(1.4), body.rigid('body')); }
    } };
});

const snowman = toy((ap, glow) => {
  const prims: Prim[] = [E([0, 0.36, 0], [0.4, 0.37, 0.38], 'body', 0, 0), E([0, 0.88, 0], [0.3, 0.28, 0.28], 'body', 0, 0.04), E([0, 1.36, 0], [0.33, 0.31, 0.31], 'head', 0, 0.035)];
  const f = face(prims, { eye: [0.13, 1.42, 0.09], eo: { yaw: 0.2, brow: [1.15, 1.45, 0.024, 5] } });
  return { prims, joints: JOINTS({ head: [0, 1.12, 0], arm_L: [0.26, 0.95, 0], arm_R: [-0.26, 0.95, 0] }), ...f, look: LOOK('#1f5ac8', '#9ae8ff'), face: [0, 1.38, 0.2], height: 2.0, armRestZ: 0, rough: 0.75, coat: 0, blush: [0.24, 1.3, 0.22], relief: (x, y, z) => 0.012 * (fbm3(x * 9, y * 9, z * 9) - 0.5), parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'); cone(b.hard, [0, 1.34, 0.28], [0.1, -0.05, 1], 0.05, 0.3, '#ff7a1a', hd);
    for (let i = 0; i < 6; i++) { const x = -0.13 + i * 0.052, p = body.cast([x, 1.215 - 0.035 * Math.sin((i / 5) * Math.PI), 1], [0, 0, -1]); ball(b.gloss, [p.x, p.y, p.z], 0.02, '#1f1a24', hd); }
    for (const y of [0.98, 0.84, 0.52, 0.34]) { const p = body.cast([0, y, 1], [0, 0, -1]); ball(b.gloss, [0, y, p.z], [0.04, 0.04, 0.025], ap.accentColor, bd); }
    both((s) => { const k = body.rigid(s > 0 ? 'arm_L' : 'arm_R'), w = '#6a4428'; tube(b.hard, [[s * 0.24, 0.95, 0], [s * 0.42, 0.86, 0.06], [s * 0.52, 0.68, 0.16]], (t) => 0.032 - 0.008 * t, w, k); ball(b.soft, [s * 0.53, 0.64, 0.18], [0.085, 0.09, 0.085], ap.accentColor, k); ball(b.soft, [s * 0.47, 0.67, 0.23], [0.035, 0.05, 0.035], ap.accentColor, k); tube(b.soft, Array.from({ length: 15 }, (_, i): V3 => [s * 0.51 + Math.cos(i * 0.45) * 0.07, 0.715, 0.15 + Math.sin(i * 0.45) * 0.07]), 0.026, '#ffffff', k); tube(b.hard, [[s * 0.4, 0.87, 0.05], [s * 0.45, 0.95, 0.05]], 0.012, w, k); });
    scarf(b, body, C(ap.accentColor), [0, 1.1, 0], 0.22, 0.21, 0.06, [[0.16, 0.36, -0.2], [0.28, 0.3, -0.14]]); if (ap.hasCrest) hat(b, hd, 'top', M([0.03, 1.62, -0.02], 1, [-0.1, 0, -0.12]), '#2a2c44', ap.accentColor, 0.21);
    for (let i = 0; i < 5; i++) b.glow.mesh(new THREE.OctahedronGeometry(0.035), M([Math.sin(i * 1.257 + 0.6) * 0.68, 0.9 + (i % 3) * 0.3, Math.cos(i * 1.257 + 0.6) * 0.5]), C(glow).multiplyScalar(1.3), bd);
    if (ap.weapon === 'none') tool(b, body, 'hammer', { at: [0.53, 0.64, 0.2], a: '#9ae8ff', k: 1.05 });
  } };
});

const mummy = toy((ap, glow) => {
  const { prims, joints } = chibi({ w: 1.05, belly: false, head: [0.36, 0.33, 0.32] }), band = (x: number, y: number, z: number) => (((y * 9 + Math.sin(Math.atan2(x, z + 0.001) * 1.3 + Math.floor(y * 3)) * 0.4 + noise3(x * 3, y * 3, z * 3) * 0.5) % 1) + 1) % 1;
  const f = face(prims, { eye: [0.145, 1.36, 0.118], eo: { yaw: 0.18, lid: 2 }, smile: [0.1, 1.15, 0.03, 0.014] });
  return { prims, joints, ...f, look: LOOK('#1a9a8a', '#a8ffd8', { irisR: 0.62 }), rough: 0.85, coat: 0, relief: (x, y, z) => 0.016 * smooth(0, 0.3, band(x, y, z)) - 0.012, paint: (p, o) => { const w = band(p.x, p.y, p.z); o.multiplyScalar(0.55 + 0.45 * smooth(0, 0.16, w)); if (p.z > 0.15 && Math.abs(p.y - 1.37) < 0.075 && Math.abs(p.x) < 0.3) o.copy(C('#3a2c3a')); },
    parts: (b, body) => {
      const hd = body.rigid('head'), bd = body.rigid('body'), w = C(ap.primaryColor);
      for (const [p, sk] of [[[[-0.2, 1.62, -0.18], [-0.35, 1.7, -0.35], [-0.42, 1.5, -0.5], [-0.55, 1.45, -0.62]], hd], [[[0.1, 0.7, -0.18], [0.2, 0.6, -0.4], [0.16, 0.35, -0.5], [0.3, 0.2, -0.62]], bd], [[[0.43, 0.5, 0.08], [0.5, 0.36, 0], [0.46, 0.2, -0.05]], body.rigid('arm_L')]] as Array<[V3[], typeof hd]>) tube(b.soft, p, (t) => 0.05 * (t > 0.95 ? 0.6 : 1), (t) => w.clone().multiplyScalar(0.7 + 0.3 * Math.cos(t * 9)), sk, { flat: 0.14, up: [0.3, 0.3, 1] });
      if (ap.hasCrest) { hat(b, hd, 'crown', M([0, 1.58, 0.02], 1, [-0.1, 0, 0]), '#ffc83a', glow, 0.23); } belt(b, body, prims, 0.57, '#ffc83a', glow, 0.036); { const p = body.cast([0, 0.8, 1], [0, 0, -1]); ball(b.gloss, [0, 0.8, p.z], [0.075, 0.095, 0.035], '#1fa8b8', bd); both((s) => petal(b.gloss, [[s * 0.05, 0.83, p.z], [s * 0.15, 0.87, p.z - 0.01], [s * 0.21, 0.83, p.z - 0.05]], 0.045, '#ffc83a', '#ffe88a', bd)); }
      if (ap.weapon === 'none') tool(b, body, 'staff', { a: glow, z: '#ffc83a' });
    } };
});

const vampire = toy((ap, glow) => {
  const { prims, joints } = chibi({ w: 0.92, head: [0.355, 0.32, 0.32], belly: false, legReg: 5, footReg: 5, armReg: 5 });
  prims.push(E([0, 0.62, 0], [0.205, 0.32, 0.19], 'body', 5, 0.02), ...mirrored([K([0.33, 1.32, 0], [0.49, 1.42, -0.06], 0.07, 0.012, 'head', 0, 0.04)]));
  const f = face(prims, { nose: { y: 1.27, r: [0.03, 0.022, 0.024], reg: 0 }, smile: [0.12, 1.16, 0.035, 0.012, 0.04], eye: [0.145, 1.36, 0.108], eo: { yaw: 0.18, squint: 0.8, tilt: 0.35 } });
  return { prims, joints, ...f, look: LOOK('#d01a2a', '#ff9a6a', { pupil: 'slit', pupilR: 0.42 }), blush: [0.23, 1.22, 0.24], blushC: '#a87ae0', parts: (b, body) => {
    const hd = body.rigid('head'), H = C('#241a34'); fangs(b, body, f.mouth, [3, 9], 0.065);
    for (let i = 0; i < 26; i++) { const a = -2.6 + i * 0.208, k = Math.abs(a) < 0.9; petal(b.soft, [[Math.sin(a) * 0.12, 1.66, Math.cos(a) * 0.12 - 0.03], [Math.sin(a) * 0.31, 1.6, Math.cos(a) * 0.3], [Math.sin(a) * 0.375, k ? 1.51 - 0.06 * (0.9 - Math.abs(a)) : 1.3, Math.cos(a) * 0.35]], 0.1, H, '#5a3a7a', hd, [Math.sin(a), 0.6, Math.cos(a)], 0.4); }
    both((s) => tube(b.soft, [[s * 0.07, 1.47, 0.32], [s * 0.15, 1.495, 0.31], [s * 0.23, 1.55, 0.24]], (t) => 0.02 * Math.sin(Math.PI * (0.2 + t * 0.75)), H, hd));
    if (ap.hasCrest) petal(b.soft, [[0, 1.68, 0.1], [0, 1.82, 0.02], [0.05, 1.86, -0.2]], 0.1, H, '#5a3a7a', hd, [1, 0, 0], 0.6);
    capeJ(b, body, '#8a1428', { w: 1.15, y1: 0.1, collar: 0.3 }); wrapJ(b.soft, body, prims, { y: [0.45, 0.95], a: [-0.42, 0.42], c: '#f8f4ff', off: 0.012 }); bow(b.gloss, [0, 0.93, 0.18], 0.75, '#e0283a', body.rigid('body')); for (const y of [0.78, 0.66, 0.54]) { const p = body.cast([0, y, 1], [0, 0, -1]); ball(b.gloss, [0, y, p.z + 0.012], 0.016, '#ffc83a', body.rigid('body')); }
    if (ap.weapon === 'none') tool(b, body, 'wand', { a: glow, z: '#3a2440', k: 1.1 });
  } };
});

const skeleton = toy((ap, glow) => {
  const prims: Prim[] = [E([0, 1.4, 0], [0.37, 0.33, 0.34], 'head', 0, 0), E([0, 1.15, 0.12], [0.21, 0.12, 0.2], 'head', 0, 0.06), K([0, 0.45, 0], [0, 1.1, 0], 0.045, 0.05, 'body', 0, 0.02), E([0, 0.46, 0], [0.17, 0.08, 0.11], 'body', 0, 0.03), ...[0, 1, 2, 3].flatMap((i) => mirrored([K([0.02, 0.88 - i * 0.085, 0.14 - i * 0.01], [0.19 - i * 0.02, 0.9 - i * 0.085, 0.02], 0.03, 0.028, 'body', 0, 0.015), K([0.19 - i * 0.02, 0.9 - i * 0.085, 0.02], [0.03, 0.92 - i * 0.085, -0.11], 0.028, 0.026, 'body', 0, 0.015)])),
    ...mirrored([E([0.23, 0.92, 0], 0.062, 'arm_L', 0, 0.02), K([0.24, 0.9, 0], [0.36, 0.7, 0.04], 0.036, 0.034, 'arm_L', 0, 0.015), E([0.365, 0.69, 0.04], 0.05, 'arm_L', 0, 0.015), K([0.37, 0.68, 0.05], [0.42, 0.53, 0.13], 0.034, 0.034, 'arm_L', 0, 0.015), E([0.425, 0.47, 0.15], [0.08, 0.08, 0.08], 'arm_L', 0, 0.02), K([0.11, 0.43, 0], [0.15, 0.26, 0.02], 0.04, 0.036, 'leg_L', 0, 0.015), E([0.15, 0.25, 0.02], 0.052, 'leg_L', 0, 0.015), K([0.15, 0.24, 0.02], [0.17, 0.1, 0], 0.036, 0.036, 'leg_L', 0, 0.015), E([0.18, 0.06, 0.07], [0.095, 0.065, 0.15], 'leg_L', 0, 0.03), E([0.145, 1.4, 0.3], [0.1, 0.115, 0.12], 'head', 2, 0.02, [0, 0, -0.2], true), E([0.03, 1.255, 0.36], [0.022, 0.034, 0.05], 'head', 2, 0.01, undefined, true)])];
  return { prims, joints: JOINTS({ head: [0, 1.08, 0], arm_L: [0.23, 0.92, 0], arm_R: [-0.23, 0.92, 0] }), look: LOOK('#000000', '#000000'), face: [0, 1.36, 0.22], height: 1.9, rough: 0.6, paint: (p, o) => { if (p.z > 0.15 && Math.hypot(Math.abs(p.x) - 0.145, (p.y - 1.4) * 0.87) < 0.108) o.copy(C('#2a1a34')); }, parts: (b, body) => {
    const hd = body.rigid('head'), g = C(glow).multiplyScalar(1.6); both((s) => { ball(b.glow, [s * 0.14, 1.39, 0.255], 0.045, g, hd); ball(b.gloss, [s * 0.128, 1.41, 0.295], 0.014, '#ffffff', hd); });
    for (let i = 0; i < 7; i++) { const a = (i - 3) * 0.24, p = body.cast([Math.sin(a) * 0.2, 1.13 - 0.01 * Math.cos(a), 1], [0, 0, -1]); b.hard.mesh(new THREE.BoxGeometry(0.042, 0.055, 0.024, 2, 2, 1), M([p.x, p.y, p.z - 0.002], 1, [0, a, 0]), C('#ffffff'), hd); if (i < 6) b.soft.mesh(new THREE.BoxGeometry(0.008, 0.06, 0.01), M([p.x + 0.024, p.y, p.z + 0.012]), C('#3a2a44'), hd); }
    if (ap.hasCrest) { cloth(b.soft, 30, 8, (u, w) => { const a = -3.1 + 6.2 * u, q = 0.05 + w * 1.25; const y = 1.44 + Math.cos(q) * 0.345, r = Math.sin(q) * 0.385; return v(Math.sin(a) * r, y + 0.02, Math.cos(a) * r * 0.93); }, ap.accentColor, hd); both((s) => petal(b.soft, [[s * 0.02 + 0.3, 1.52, -0.16], [0.42 + s * 0.05, 1.44, -0.3], [0.46 + s * 0.12, 1.26, -0.36]], 0.06, ap.accentColor, ap.accentColor, hd)); for (let i = 0; i < 9; i++) { const a = i * 0.7; ball(b.soft, [Math.sin(a) * 0.3, 1.665, Math.cos(a) * 0.28], [0.03, 0.02, 0.03], '#ffffff', hd); } }
    if (ap.weapon === 'none') tool(b, body, 'bone', { a: '#fff8e4', k: 1.25 }); buckler(b, body, 0.2, '#6a4a8a', '#d8c8a0', [0.5, 0.56, 0.24]);
  } };
});

const alien = toy((ap, glow) => {
  const prims: Prim[] = [E([0, 1.42, 0], [0.4, 0.33, 0.33], 'head', 0, 0), E([0, 1.2, 0.05], [0.22, 0.17, 0.2], 'head', 0, 0.12), E([0, 0.86, 0], [0.17, 0.24, 0.15], 'body', 5, 0.05), K([0, 1.0, 0], [0, 1.12, 0], 0.07, 0.075, 'body', 0, 0.03), ...mirrored([...chain([[0.15, 0.95, 0], [0.32, 0.84, 0.1], [0.4, 0.86, 0.24]], [0.055, 0.045, 0.045], 'arm_L', 5, 0.04), E([0.41, 0.87, 0.28], [0.06, 0.06, 0.06], 'arm_L', 0, 0.02), ...[-0.03, 0.03].map((d) => K([0.41 + d, 0.88, 0.3], [0.42 + d * 1.8, 0.9, 0.37], 0.025, 0.028, 'arm_L', 0, 0.01)), K([0.14, 1.66, -0.02], [0.22, 1.86, 0.02], 0.03, 0.022, 'head', 0, 0.03)])];
  const f = face(prims, { smile: [0.09, 1.15, 0.03, 0.014], eye: [0.17, 1.39, 0.12], eo: { yaw: 0.25, squint: 0.95, tilt: 0.5 } });
  return { prims, joints: JOINTS({ head: [0, 1.05, 0], arm_L: [0.15, 0.95, 0], arm_R: [-0.15, 0.95, 0] }), ...f, look: LOOK('#1a0a3a', '#8a5aff', { sclera: '#2a1a4a', scleraEdge: '#0a0418', irisR: 0.8 }), face: [0, 1.33, 0.2], height: 1.95, armRestZ: 0, coat: 0.8, rough: 0.3, blush: [0.24, 1.24, 0.23], parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), g = C(glow).multiplyScalar(1.5), P = (l: Array<[number, number]>) => new THREE.LatheGeometry(l.map((q) => new THREE.Vector2(q[0], q[1])), 56);
    both((s) => ball(b.glow, [s * 0.225, 1.88, 0.025], 0.052, g, hd));
    b.gloss.mesh(P([[0.001, 0.22], [0.2, 0.24], [0.42, 0.34], [0.66, 0.46], [0.7, 0.5], [0.66, 0.54], [0.46, 0.6], [0.3, 0.66], [0.27, 0.72]]), M([0, 0.06, 0]), C('#b8c4dc'), bd); b.gloss.mesh(new THREE.TorusGeometry(0.29, 0.035, 12, 44), M([0, 0.77, 0], 1, [1.571, 0, 0]), C(ap.accentColor), bd);
    for (let i = 0; i < 10; i++) { const a = i * 0.628; ball(b.glow, [Math.sin(a) * 0.62, 0.62, Math.cos(a) * 0.62], [0.05, 0.035, 0.05], i % 2 ? g : C('#ff6ad0').multiplyScalar(1.3), bd); } b.glow.mesh(P([[0.001, 0.1], [0.14, 0.12], [0.2, 0.22], [0.2, 0.26]]), M([0, 0.02, 0]), g, bd);
    const p = body.cast([0, 0.9, 1], [0, 0, -1]); ball(b.gloss, [0, 0.92, p.z], [0.045, 0.045, 0.02], '#ffd24a', bd); if (ap.weapon === 'none') tool(b, body, 'wand', { at: [0.42, 0.88, 0.32], a: glow, z: '#c8d0dc', k: 1.1 });
  } };
});

const cyclops = toy((ap) => {
  const prims: Prim[] = [E([0, 0.92, 0], [0.47, 0.5, 0.43], 'head', 0, 0), ...mirrored([...chain([[0.4, 0.86, 0.02], [0.58, 0.62, 0.06], [0.62, 0.42, 0.18]], [0.1, 0.085, 0.09], 'arm_L', 0, 0.05), E([0.62, 0.38, 0.2], [0.11, 0.1, 0.11], 'arm_L', 1, 0.03), K([0.2, 0.5, 0], [0.21, 0.15, 0.02], 0.12, 0.09, 'leg_L', 0, 0.05), E([0.21, 0.08, 0.1], [0.14, 0.08, 0.19], 'leg_L', 1, 0.03)])];
  prims.push(E([0, 1.08, 0.22], [0.25, 0.25, 0.22], 'head', 1, 0.03), E([0, 1.08, 0.42], [0.18, 0.165, 0.16], 'head', 2, 0.01, undefined, true), K([-0.17, 1.33, 0.36], [0.17, 1.33, 0.36], 0.035, 0.035, 'head', 2, 0.02));
  const f = face(prims, { smile: [0.2, 0.72, 0.05, 0.03] });
  return { prims, joints: JOINTS({ head: [0, 0.5, 0], arm_L: [0.4, 0.86, 0.02], arm_R: [-0.4, 0.86, 0.02], leg_L: [0.2, 0.48, 0], leg_R: [-0.2, 0.48, 0] }), eyes: [{ p: [0, 1.08, 0.21], r: 0.215, yaw: 0 }], mouth: f.mouth, look: LOOK('#c8400a', '#ffd23a', { irisR: 0.5 }), face: [0, 1.0, 0.25], faceR: 0.38, height: 1.8, blush: [0.3, 0.85, 0.31], parts: (b, body) => {
    const hd = body.rigid('head'), A = C(ap.primaryColor);
    both((s) => tube(b.hard, [[s * 0.24, 1.32, 0], [s * 0.4, 1.46, 0], [s * 0.42, 1.68, 0.06]], (t) => 0.085 * Math.pow(1 - t, 0.8) + 0.004, (t) => C('#d8b070').lerp(C('#fff4d8'), t), hd));
    tufts(b.soft, body, { d: 0.052, len: 0.13, w: 0.034, a: A.clone().multiplyScalar(0.55), z: A.clone().lerp(C('#ffffff'), 0.25), on: (q) => q.reg[0] > 0.8 && q.y > 0.4 && Math.abs(q.x) < 0.5 && !(q.z > 0.17 && q.y > 0.6 && q.y < 1.36 && Math.abs(q.x) < 0.32) });
    fangs(b, body, f.mouth, [2, 10], -0.085, 0.026); if (ap.hasCrest) for (let i = 0; i < 7; i++) petal(b.soft, [[0, 1.4, 0], [Math.sin(i) * 0.08, 1.56, Math.cos(i * 1.7) * 0.05], [Math.sin(i) * 0.17, 1.66 + (i % 3) * 0.05, Math.cos(i * 1.7) * 0.1]], 0.05, ap.accentColor, '#ffe08a', hd);
    if (ap.weapon === 'none') tool(b, body, 'club', { at: [0.63, 0.38, 0.22], k: 1.35, z: '#8a5a34' });
  } };
});

const rex = toy((ap) => {
  const prims: Prim[] = [E([0, 0.62, -0.04], [0.29, 0.31, 0.32], 'body', 0, 0), K([0, 0.8, 0.02], [0, 1.1, 0.08], 0.21, 0.18, 'body', 0, 0.08), E([0, 0.62, 0.12], [0.2, 0.27, 0.2], 'body', 1, 0.05), E([0, 1.36, 0.08], [0.33, 0.28, 0.31], 'head', 0, 0.06), E([0, 1.24, 0.38], [0.24, 0.17, 0.25], 'head', 0, 0.08), E([0, 1.12, 0.33], [0.21, 0.09, 0.22], 'head', 1, 0.04), ...mirrored([K([0.2, 0.9, 0.12], [0.27, 0.78, 0.24], 0.055, 0.045, 'arm_L', 0, 0.04), ...[-0.025, 0.025].map((d) => K([0.27 + d, 0.78, 0.25], [0.28 + d * 1.6, 0.74, 0.31], 0.027, 0.024, 'arm_L', 1, 0.01)), K([0.2, 0.52, -0.06], [0.23, 0.18, -0.02], 0.17, 0.1, 'leg_L', 0, 0.06), E([0.23, 0.08, 0.07], [0.14, 0.08, 0.19], 'leg_L', 0, 0.04), ...[-0.07, 0, 0.07].map((d) => E([0.23 + d, 0.05, 0.24 - Math.abs(d) * 0.4], 0.038, 'leg_L', 1, 0.012)), E([0.08, 1.34, 0.59], [0.018, 0.018, 0.03], 'head', 2, 0.008, undefined, true)])];
  if (ap.hasTail) prims.push(...chain([[0, 0.55, -0.25], [0, 0.4, -0.55], [0.06, 0.3, -0.82], [0.2, 0.36, -1.06]], [0.22, 0.15, 0.09, 0.02], 'tail', 0, 0.08));
  const f = face(prims, { smile: [0.21, 1.2, 0.045, 0.03], eye: [0.175, 1.47, 0.09], eo: { yaw: 0.3, out: 0.03, squint: 0.85, tilt: 0.3, brow: [1.05, 1.35, 0.024, 2] } });
  return { prims, joints: JOINTS({ head: [0, 1.08, 0.06], arm_L: [0.2, 0.9, 0.12], arm_R: [-0.2, 0.9, 0.12], leg_L: [0.2, 0.52, -0.06], leg_R: [-0.2, 0.52, -0.06], tail: [0, 0.55, -0.25] }), ...f, look: LOOK('#c86a00', '#ffee5a', { pupil: 'slit', pupilR: 0.45, irisR: 0.62 }), face: [0, 1.3, 0.35], faceR: 0.36, height: 1.85, armRestZ: 0, blush: [0.24, 1.27, 0.42], grip: [0.1, -0.12, 0.2],
    paint: (p, o) => { if (p.reg[0] > 0.6) o.lerp(C(ap.primaryColor).multiplyScalar(0.55), smooth(0.35, 0.6, Math.sin(p.z * 24 + Math.abs(p.x) * 6)) * smooth(0, 0.5, p.ny) * (p.z < 0 ? 1 : 0)); },
    parts: (b, body) => {
      const hd = body.rigid('head'); f.mouth.forEach((p, i) => { if (i % 2 && i < 12) { cone(b.hard, [p[0], p[1] + 0.022, p[2]], [0, -1, 0.1], 0.02, 0.05, '#ffffff', hd); } });
      const S: Array<[V3, V3, number]> = [[[0, 1.9, 0.1], [0, -1, 0], 0.13], [[0, 1.6, -0.5], [0, -0.3, 1], 0.17], [[0, 1.25, -0.7], [0, 0, 1], 0.17], [[0, 1.0, -0.8], [0, 0, 1], 0.19], [[0, 0.72, -0.9], [0, -0.15, 1], 0.17], [[0, 1, -0.5], [0, -1, 0], 0.14], [[0.05, 1, -0.75], [0, -1, 0], 0.11]];
      if (ap.hasCrest) for (const [o, d, h] of S) { const p = body.cast(o, d); if (Math.abs(p.z) < 1.2 && p.y > 0.2) { const n = v(0, 0.8, o[2] < 0 ? -0.8 : 0.1).normalize().toArray() as V3; b.hard.mesh(new THREE.ConeGeometry(h * 0.5, h, 4), new THREE.Matrix4().compose(p.clone().addScaledVector(v(...n), h * 0.36), new THREE.Quaternion().setFromUnitVectors(v(0, 1, 0), v(...n)), v(0.45, 1, 1)), C(ap.accentColor), body.skinAt(p.x, p.y, p.z)); } }
      scarf(b, body, C(ap.accentColor), [0, 1.0, 0.05], 0.2, 0.2, 0.05, [[0.2, 0.3, -0.2]]);
    } };
});

const trike = toy((ap) => {
  const prims: Prim[] = [E([0, 0.6, -0.14], [0.34, 0.31, 0.44], 'body', 0, 0), E([0, 0.52, -0.1], [0.27, 0.26, 0.38], 'body', 1, 0.03), E([0, 0.86, 0.33], [0.31, 0.29, 0.3], 'head', 0, 0.07), E([0, 0.76, 0.58], [0.19, 0.16, 0.18], 'head', 1, 0.07), ...paws4(0.22, 0.12, -0.42, 0.48, 0.14, 0, 1), E([0, 1.12, 0.12], [0.52, 0.44, 0.07], 'head', 5, 0.03, [-0.35, 0, 0])];
  for (let i = 0; i < 9; i++) { const a = -1.9 + i * 0.475; prims.push(E([Math.sin(a) * 0.52, 1.12 + Math.cos(a) * 0.42, 0.12 - Math.cos(a) * 0.15], [0.085, 0.085, 0.06], 'head', 0, 0.02)); }
  if (ap.hasTail) prims.push(...chain([[0, 0.6, -0.5], [0, 0.45, -0.78], [0.05, 0.36, -1.0]], [0.19, 0.11, 0.03], 'tail', 0, 0.08));
  const f = face(prims, { smile: [0.12, 0.69, 0.03, 0.012], eye: [0.175, 0.94, 0.098], eo: { yaw: 0.28, brow: [1.15, 1.4, 0.024, 2] } });
  return { prims, joints: JOINTS({ head: [0, 0.75, 0.15], arm_L: [0.22, 0.5, 0.12], arm_R: [-0.22, 0.5, 0.12], leg_L: [0.22, 0.5, -0.42], leg_R: [-0.22, 0.5, -0.42], tail: [0, 0.6, -0.5] }), ...f, look: LOOK('#1a7a5a', '#a8ffb0'), face: [0, 0.88, 0.5], faceR: 0.36, height: 1.65, armRestZ: 0, blush: [0.25, 0.82, 0.55],
    paint: (p, o) => { const c = cell3(p.x * 5, p.y * 5, p.z * 5); if (p.reg[0] > 0.7 && p.z < 0.05 && p.y < 0.98) o.lerp(C(ap.primaryColor).multiplyScalar(0.6), (1 - smooth(0.26, 0.32, c[0])) * 0.8); if (p.reg[5] > 0.5 && p.nz > 0) { const r = Math.hypot(p.x / 0.52, (p.y - 1.12) / 0.44); o.lerp(C('#ffe08a'), smooth(0.62, 0.68, r) * (1 - smooth(0.8, 0.86, r))); } },
    parts: (b, body) => {
      const hd = body.rigid('head'), h = (pts: V3[], r: number) => tube(b.hard, pts, (t) => r * Math.pow(1 - t, 0.75) + 0.003, (t) => C('#e8c88a').lerp(C('#fffaf0'), t), hd); both((s) => h([[s * 0.16, 1.08, 0.48], [s * 0.21, 1.24, 0.68], [s * 0.2, 1.33, 0.9]], 0.062)); h([[0, 0.86, 0.72], [0, 0.96, 0.82], [0, 1.08, 0.84]], 0.05);
      if (ap.hasCrest) { const t = body.rigid('body'); cloth(b.soft, 20, 10, (u, w) => { const a = -1.35 + 2.7 * u, z = -0.42 + 0.42 * w; const p = body.cast([Math.sin(a) * 1.2, 0.6 + Math.cos(a) * 1.2, z], [-Math.sin(a), -Math.cos(a), 0]); return p.add(v(Math.sin(a) * 0.02, Math.cos(a) * 0.02, 0)); }, '#e04a3a', t); both((s) => { for (let i = 0; i < 4; i++) ball(b.gloss, [s * 0.365, 0.64, -0.4 + i * 0.125], 0.03, '#ffc83a', t); }); }
    } };
});

const seal = toy((ap) => {
  const prims: Prim[] = [E([0, 0.32, -0.3], [0.32, 0.27, 0.42], 'body', 0, 0), E([0, 0.55, 0.05], [0.29, 0.38, 0.28], 'body', 0, 0.12), E([0, 0.5, 0.13], [0.22, 0.34, 0.23], 'body', 1, 0.04), E([0, 1.12, 0.13], [0.33, 0.31, 0.31], 'head', 0, 0.12), ...mirrored([E([0.075, 1.02, 0.4], [0.1, 0.075, 0.085], 'head', 1, 0.03), K([0.24, 0.6, 0.1], [0.46, 0.34, 0.24], 0.09, 0.07, 'arm_L', 0, 0.06), E([0.53, 0.26, 0.29], [0.15, 0.045, 0.12], 'arm_L', 0, 0.04, [0, 0.5, -0.5])])];
  if (ap.hasTail) prims.push(K([0, 0.3, -0.62], [0, 0.26, -0.88], 0.17, 0.09, 'tail', 0, 0.06), ...mirrored([E([0.16, 0.32, -1.02], [0.16, 0.045, 0.1], 'tail', 0, 0.04, [0, 0.6, 0.35])]));
  const f = face(prims, { nose: { y: 1.09, r: [0.045, 0.034, 0.034] }, smile: [0.09, 0.96, 0.025, 0.018], eye: [0.155, 1.2, 0.108], eo: { yaw: 0.22 } });
  return { prims, joints: JOINTS({ head: [0, 0.85, 0.08], arm_L: [0.24, 0.6, 0.1], arm_R: [-0.24, 0.6, 0.1], tail: [0, 0.3, -0.6] }), ...f, look: LOOK('#14203a', '#5a8ad8', { irisR: 0.7 }), face: [0, 1.12, 0.32], height: 1.65, coat: 0.9, rough: 0.22, armRestZ: 0, blush: [0.25, 1.06, 0.34], grip: [0.2, -0.3, 0.2], parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'); both((s) => { for (let i = 0; i < 3; i++) tube(b.hard, [[s * 0.13, 1.02 - i * 0.02, 0.44], [s * 0.24, 1.03 - i * 0.035, 0.47], [s * 0.34, 1.0 - i * 0.05, 0.42]], (t) => 0.007 * (1 - t * 0.7), '#ffffff', hd, { segs: 5, rings: 8 }); });
    if (ap.hasCrest) { const c0: V3 = [0, 1.68, 0.2], cs = ['#e0382e', '#ffffff', '#ffc83a', '#ffffff', '#2a8ad8', '#ffffff']; for (let i = 0; i < 6; i++) b.gloss.mesh(new THREE.SphereGeometry(0.24, 10, 18, i * 1.0472, 1.0472), M(c0, 1, [0.4, 0.2, 0.3]), C(cs[i]), hd); }
    for (let k = 0; k < 2; k++) for (let i = 0; i < 18; i++) { const a = i * 0.349 + k * 0.17; petal(b.soft, [[Math.sin(a) * 0.19, 0.84 - k * 0.03, 0.07 + Math.cos(a) * 0.19], [Math.sin(a) * 0.29, 0.85 - k * 0.04, 0.07 + Math.cos(a) * 0.29], [Math.sin(a) * 0.38, 0.78 - k * 0.05, 0.07 + Math.cos(a) * 0.38]], 0.055, i % 2 ? ap.accentColor : '#ffffff', i % 2 ? ap.accentColor : '#ffffff', bd, [0, 1, 0], 0.2); }
  } };
});

const snail = toy((ap, glow) => {
  const prims: Prim[] = [...chain([[0, 0.14, -0.85], [0, 0.16, -0.4], [0, 0.2, 0.1], [0, 0.32, 0.4]], [0.04, 0.17, 0.21, 0.2], 'body', 0, 0.05), K([0, 0.35, 0.4], [0, 0.78, 0.5], 0.2, 0.19, 'body', 0, 0.08), E([0, 0.98, 0.52], [0.3, 0.27, 0.27], 'head', 0, 0.08), E([0, 0.55, 0.58], [0.14, 0.26, 0.12], 'body', 1, 0.04), ...mirrored([K([0.14, 1.18, 0.5], [0.2, 1.46, 0.54], 0.06, 0.05, 'head', 0, 0.05), E([0.205, 1.56, 0.55], [0.135, 0.135, 0.125], 'head', 0, 0.04), K([0.17, 0.6, 0.52], [0.34, 0.5, 0.66], 0.05, 0.045, 'arm_L', 0, 0.04), E([0.36, 0.49, 0.69], 0.062, 'arm_L', 0, 0.02)])];
  const f = face(prims, { smile: [0.14, 0.92, 0.045, 0.022], eye: [0.205, 1.57, 0.112], eo: { yaw: 0.12, out: 0.03, squint: 0.75 } });
  return { prims, joints: JOINTS({ head: [0, 0.78, 0.5], arm_L: [0.17, 0.6, 0.52], arm_R: [-0.17, 0.6, 0.52], tail: [0, 0.16, -0.5] }), ...f, look: LOOK('#2a6a9a', '#a8f0ff'), face: [0, 1.25, 0.65], faceR: 0.42, height: 1.75, coat: 0.9, rough: 0.25, armRestZ: 0, blush: [0.22, 0.98, 0.7], grip: [0.18, -0.12, 0.2], parts: (b, body) => {
    const bd = body.rigid('body'), A = C(ap.accentColor), Z = C('#ffe0a0'); both((s) => tube(b.gloss, Array.from({ length: 46 }, (_, i): V3 => { const t = i / 45, a = 0.5 + t * 15.2, r = 0.42 * Math.pow(1 - t, 0.9) + 0.02; return [s * (0.05 + t * 0.2), 0.66 + Math.sin(a) * r, -0.22 + Math.cos(a) * r]; }), (t) => 0.19 * Math.pow(1 - t, 0.75) + 0.02, (t) => A.clone().lerp(Z, 0.5 + 0.5 * Math.sin(t * 75)), bd, { rings: 170, segs: 18 }));
    ball(b.gloss, [0, 0.66, -0.22], [0.2, 0.44, 0.44], A, bd); if (ap.hasCrest) for (let i = 0; i < 5; i++) { const a = 0.75 + i * 0.42; cone(b.glow, [0, 0.66 + Math.sin(a) * 0.55, -0.22 + Math.cos(a) * 0.55], [0, Math.sin(a), Math.cos(a)], 0.06, 0.2, C(glow).multiplyScalar(1.2), bd); }
    const p = body.rigid('head'); hat(b, p, 'knight', M([0, 1.17, 0.46], 1, [-0.05, 0, 0]), '#c8d0da', ap.accentColor, 0.13); if (ap.weapon === 'none') tool(b, body, 'spear', { at: [0.37, 0.49, 0.7], dir: [0.05, 0.25, 0.96], k: 0.9 });
  } };
});

const beetle = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.15, fat: 1.1, head: [0.35, 0.29, 0.31], hy: 1.27, belly: true, armReg: 5, handReg: 5, legReg: 5, footReg: 5, arm: 1.05 });
  prims.push(E([0, 0.95, -0.02], [0.32, 0.16, 0.25], 'body', 0, 0.04), E([0, 1.36, -0.06], [0.36, 0.25, 0.27], 'head', 5, 0.02));
  const f = face(prims, { smile: [0.11, 1.12, 0.03, 0.016], eye: [0.155, 1.29, 0.108], eo: { yaw: 0.22, brow: [1.1, 1.3, 0.026, 5] } });
  return { prims, joints, ...f, look: LOOK('#e08a00', '#fff08a', { irisR: 0.62 }), coat: 1, rough: 0.2, blush: [0.25, 1.19, 0.24], height: 2.0, parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), H = C('#3a2a24'), T = C('#c89a5a'), h = (pts: V3[], r: number) => tube(b.gloss, pts, (t) => r * Math.pow(1 - t, 0.6) + 0.006, (t) => H.clone().lerp(T, t), hd);
    if (ap.hasCrest) { h([[0, 1.5, 0.18], [0, 1.74, 0.3], [0, 1.95, 0.3], [0, 2.1, 0.22]], 0.085); both((s) => h([[0, 1.93, 0.3], [s * 0.11, 2.02, 0.31], [s * 0.2, 2.14, 0.27]], 0.045)); }
    both((s) => { const m = M([s * 0.12, 0.72, -0.2], [0.24, 0.42, 0.24], [0.15, s * 0.15, s * 0.14]); b.gloss.mesh(new THREE.SphereGeometry(1, 28, 18), m, C(ap.primaryColor).multiplyScalar(0.95), bd); for (const [x, y] of [[0.3, 0.45], [0.45, -0.1], [0.2, -0.5]]) { const z = -Math.sqrt(1 - x * x - y * y); b.gloss.mesh(new THREE.SphereGeometry(1, 14, 10), m.clone().multiply(M([s * x, y, z], [0.2, 0.12, 0.08])), C(ap.accentColor), bd); } petal(b.glow, [[s * 0.12, 0.72, -0.4], [s * 0.3, 0.45, -0.5], [s * 0.42, 0.18, -0.56]], 0.11, '#c8f0ff', '#f0fcff', bd, [0, 0.2, 1], 0.05); });
    both((s) => { ball(b.gloss, [s * 0.05, 1.05, 0.29], [0.035, 0.028, 0.03], H, hd); }); belt(b, body, prims, 0.55, '#7a4a24', '#ffc83a'); if (ap.weapon === 'none') tool(b, body, 'hammer', { a: '#a8b4c4', k: 1.1 });
  } };
});

const monkey = toy((ap) => {
  const { prims, joints } = chibi({ w: 0.98, head: [0.35, 0.32, 0.32], arm: 1.1, hand: 1.1, handReg: 1, footReg: 1, foot: 1.1 });
  prims.push(...mirrored([E([0.4, 1.36, -0.02], [0.13, 0.14, 0.055], 'head', 0, 0.03), E([0.405, 1.36, 0.035], [0.08, 0.09, 0.03], 'head', 1, 0.012, undefined, true), E([0.12, 1.4, 0.2], [0.15, 0.14, 0.13], 'head', 1, 0.03)]), E([0, 1.2, 0.25], [0.21, 0.125, 0.14], 'head', 1, 0.04));
  if (ap.hasTail) prims.push(...chain([[0, 0.45, -0.17], [0, 0.32, -0.42], [0.04, 0.5, -0.66], [0.06, 0.85, -0.68], [0.06, 1.0, -0.52], [0.06, 0.9, -0.42], [0.06, 0.8, -0.48]], [0.055, 0.052, 0.05, 0.046, 0.042, 0.038, 0.034], 'tail', 0, 0.015));
  const f = face(prims, { smile: [0.15, 1.16, 0.05, 0.03], eye: [0.12, 1.41, 0.092], eo: { yaw: 0.15, lid: 1, brow: [1.15, 1.35, 0.022, 0] } });
  return { prims, joints, ...f, look: LOOK('#5a2a10', '#e08a3a'), blush: [0.22, 1.24, 0.25], height: 1.85, parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'), Y = '#ffd42a'; both((s) => ball(b.soft, [s * 0.025, 1.285, 0.375], [0.011, 0.009, 0.01], '#4a2a1a', hd));
    if (ap.hasCrest) { hat(b, hd, 'cap', M([0, 1.55, -0.01], 1, [-0.16, 0, 0]), ap.accentColor, '#ffffff', 0.285); ball(b.soft, [0, 1.8, -0.05], 0.03, '#ffffff', hd); }
    const nana = (m: THREE.Matrix4, k: number, sk: typeof hd) => { strip(b.gloss, m, [[0, -0.02 * k, 0], [0.05 * k, 0.15 * k, 0], [0.16 * k, 0.3 * k, 0], [0.32 * k, 0.38 * k, 0]], (t) => 0.062 * k * Math.sin(Math.PI * (0.12 + t * 0.8)) + 0.006, Y, sk); strip(b.hard, m, [[0.31 * k, 0.378 * k, 0], [0.36 * k, 0.39 * k, 0]], 0.014 * k, '#6a4a1a', sk); };
    tube(b.soft, [[0.15, 0.95, 0.05], [0.05, 0.78, 0.2], [-0.12, 0.6, 0.18], [-0.18, 0.55, 0]], 0.03, '#6a4224', bd, { flat: 0.4, up: [0, 0, 1] }); for (let i = 0; i < 5; i++) nana(M([-0.1 + i * 0.05, 0.6 + i * 0.015, -0.24], 1, [-0.5, 1.4 + i * 0.12, 0.2]), 1.15, bd); cyl(b.soft, [0, 0.68, -0.25], 0.16, 0.13, 0.32, '#a8703a', bd); for (const y of [0.56, 0.68, 0.8]) b.soft.mesh(new THREE.TorusGeometry(0.155, 0.018, 8, 28), M([0, y, -0.25], 1, [1.571, 0, 0]), C('#7a4a24'), bd);
    if (ap.weapon === 'none') nana(M([-0.43, 0.42, 0.18], 1, [0.9, -1.2, 0]), 1.6, body.rigid('arm_R'));
  } };
});

const owl = toy((ap, glow) => {
  const prims: Prim[] = [E([0, 0.72, 0], [0.38, 0.44, 0.34], 'body', 0, 0), E([0, 0.62, 0.14], [0.28, 0.33, 0.24], 'body', 1, 0.05), E([0, 1.2, 0.02], [0.39, 0.32, 0.32], 'head', 0, 0.1), ...mirrored([E([0.155, 1.22, 0.24], [0.17, 0.17, 0.09], 'head', 1, 0.03), K([0.22, 1.42, 0.06], [0.37, 1.66, 0.04], 0.09, 0.015, 'head', 0, 0.05), E([0.41, 0.74, -0.02], [0.08, 0.3, 0.19], 'arm_L', 0, 0.05, [0.15, 0, 0.18]), E([0.15, 0.25, 0.05], [0.1, 0.12, 0.1], 'leg_L', 1, 0.04), ...[-0.5, 0, 0.5].map((a) => K([0.15, 0.07, 0.08], [0.15 + Math.sin(a) * 0.13, 0.04, 0.08 + Math.cos(a) * 0.15], 0.04, 0.026, 'leg_L', 5, 0.015))])];
  if (ap.hasTail) prims.push(E([0, 0.35, -0.36], [0.16, 0.05, 0.2], 'tail', 0, 0.05, [-0.5, 0, 0]));
  const f = face(prims, { eye: [0.155, 1.225, 0.128], eo: { yaw: 0.14, lid: 1, out: 0.03, squint: 0.85, tilt: 0.25, brow: [1.05, 1.3, 0.03, 0] } });
  return { prims, joints: JOINTS({ head: [0, 0.98, 0], arm_L: [0.36, 0.94, 0], arm_R: [-0.36, 0.94, 0], leg_L: [0.15, 0.32, 0.03], leg_R: [-0.15, 0.32, 0.03], tail: [0, 0.4, -0.3] }), ...f, look: LOOK('#d87a00', '#fff06a', { irisR: 0.72, pupilR: 0.46 }), face: [0, 1.22, 0.22], height: 1.8, armRestZ: 0, grip: [0.14, -0.36, 0.14], parts: (b, body) => {
    const hd = body.rigid('head'), A = C(ap.primaryColor), k = C(ap.accentColor); cone(b.gloss, [0, 1.17, 0.34], [0, -0.75, 0.6], 0.045, 0.13, '#ffa82a', hd);
    for (let r = 0; r < 5; r++) for (let i = 0; i < 5; i++) { const x = (i - 2 + (r % 2) * 0.5) * 0.095, p = body.cast([x, 0.86 - r * 0.095, 1], [0, 0, -1]); if (Math.abs(x) < 0.24) petal(b.soft, [[p.x, p.y + 0.03, p.z - 0.005], [p.x, p.y - 0.02, p.z + 0.016], [p.x, p.y - 0.07, p.z + 0.006]], 0.04, C(ap.secondaryColor).multiplyScalar(0.65), ap.secondaryColor, body.rigid('body'), [0, 0, 1], 0.3); }
    both((s) => { const w = body.rigid(s > 0 ? 'arm_L' : 'arm_R'); for (let r = 0; r < 3; r++) for (let i = 0; i < 6; i++) petal(b.soft, [[s * (0.47 - r * 0.005), 0.86 - r * 0.13, 0.12 - i * 0.055], [s * (0.52 + r * 0.01), 0.74 - r * 0.13, 0.1 - i * 0.06], [s * (0.52 + r * 0.02), 0.6 - r * 0.13, 0.05 - i * 0.065]], 0.042, A.clone().multiplyScalar(0.55 + r * 0.12), A.clone().lerp(k, 0.25), w, [s, 0, 0], 0.25); });
    if (ap.hasCrest) hat(b, hd, 'wizard', M([0, 1.47, -0.02], 1, [-0.14, 0, 0.06]), ap.accentColor, '#ffd24a', 0.2); both((s) => b.gloss.mesh(new THREE.TorusGeometry(0.148, 0.015, 10, 34), M([s * 0.165, 1.225, 0.345], 1, [0, s * 0.18, 0]), C('#ffc83a'), hd)); tube(b.gloss, [[-0.03, 1.24, 0.365], [0.03, 1.24, 0.365]], 0.013, '#ffc83a', hd);
    if (ap.weapon === 'none') tool(b, body, 'staff', { at: [0.53, 0.55, 0.12], a: glow, z: '#6a4a2a' }); const l = body.rigid('arm_L'); b.soft.mesh(new THREE.BoxGeometry(0.2, 0.26, 0.07), M([0.56, 0.52, 0.14], 1, [0, 0.3, 0.15]), C('#8a2a5a'), l); b.hard.mesh(new THREE.BoxGeometry(0.185, 0.24, 0.055), M([0.57, 0.52, 0.145], 1, [0, 0.3, 0.15]), C('#fff4d8'), l);
  } };
});

const cupcake = toy((ap) => {
  const prims: Prim[] = [K([0, 0.45, 0], [0, 0.72, 0], 0.27, 0.35, 'head', 0, 0), E([0, 0.98, 0], [0.42, 0.2, 0.4], 'head', 5, 0.03), ...mirrored([...chain([[0.33, 0.68, 0.02], [0.48, 0.55, 0.08], [0.52, 0.45, 0.18]], [0.055, 0.05, 0.05], 'arm_L', 1, 0.03), E([0.53, 0.42, 0.21], 0.085, 'arm_L', 1, 0.02), K([0.13, 0.25, 0], [0.15, 0.12, 0.02], 0.06, 0.055, 'leg_L', 1, 0.03), E([0.15, 0.07, 0.08], [0.1, 0.07, 0.15], 'leg_L', 1, 0.03)])];
  const f = face(prims, { smile: [0.12, 0.54, 0.045, 0.024], eye: [0.14, 0.72, 0.105], eo: { yaw: 0.2, brow: [1.1, 1.4, 0.022, 2] } });
  return { prims, joints: JOINTS({ head: [0, 0.3, 0], arm_L: [0.33, 0.68, 0.02], arm_R: [-0.33, 0.68, 0.02], leg_L: [0.13, 0.25, 0], leg_R: [-0.13, 0.25, 0] }), ...f, look: LOOK('#8a3a1a', '#ffb06a'), face: [0, 0.68, 0.25], height: 1.85, coat: 0.5, armRestZ: 0, blush: [0.25, 0.63, 0.27], relief: (x, y, z, reg) => (reg[5] > 0.4 || y > 0.82 || y < 0.24 || Math.abs(x) > 0.42 || (z > 0.2 && Math.abs(x) < 0.27) ? 0 : 0.014 * Math.cos(Math.atan2(x, z) * 24)), parts: (b, body) => {
    const hd = body.rigid('head'), F = C(ap.accentColor), L = F.clone().lerp(C('#ffffff'), 0.55);
    tube(b.gloss, Array.from({ length: 70 }, (_, i): V3 => { const t = i / 69, a = t * 21, r = 0.31 * Math.pow(1 - t, 0.72); return [Math.sin(a) * r, 1.0 + t * 0.6, Math.cos(a) * r]; }), (t) => 0.135 * Math.pow(1 - t, 0.6) + 0.012, (t) => F.clone().lerp(L, 0.5 + 0.5 * Math.sin(t * 9)), hd, { rings: 210, segs: 16 }); ball(b.gloss, [0, 1.2, 0], [0.24, 0.28, 0.24], F, hd);
    for (const a of [0.35, 1.3, 2.5, 3.7, 4.9, 5.8]) tube(b.gloss, [[Math.sin(a) * 0.38, 0.95, Math.cos(a) * 0.36], [Math.sin(a) * 0.4, 0.86, Math.cos(a) * 0.38], [Math.sin(a) * 0.375, 0.79, Math.cos(a) * 0.36]], (t) => 0.055 * Math.sqrt(1 - Math.pow(t, 7)) + 0.001, F, hd);
    const rd = rng(8), cs = ['#ffd42a', '#4ad0ff', '#ff5a5a', '#8af05a', '#ffffff']; for (let i = 0; i < 38; i++) { const t = rd() * 0.7, a = rd() * 6.28, r = 0.31 * Math.pow(1 - t, 0.72) + 0.125 * Math.pow(1 - t, 0.6); b.gloss.mesh(new THREE.CapsuleGeometry(0.012, 0.04, 3, 8), M([Math.sin(a) * r, 1.02 + t * 0.6, Math.cos(a) * r], 1, [rd() * 3, rd() * 3, rd() * 3]), C(cs[i % 5]), hd); }
    if (ap.hasCrest) { ball(b.gloss, [0, 1.7, 0], 0.095, '#e0182e', hd); tube(b.hard, [[0, 1.78, 0], [0.03, 1.88, 0], [0.12, 1.95, 0]], 0.01, '#3a7a2a', hd); } if (ap.weapon === 'none') tool(b, body, 'lolly', { at: [0.54, 0.42, 0.22], a: '#ffffff', z: '#ff4a7a', k: 1.1 });
  } };
});

const cloud = toy((ap, glow) => {
  const prims: Prim[] = [E([0, 1.05, 0], [0.46, 0.36, 0.34], 'head', 0, 0), E([0, 1.36, -0.04], [0.27, 0.24, 0.25], 'head', 0, 0.03), E([0.0, 0.92, 0.14], [0.36, 0.23, 0.26], 'head', 1, 0.04), ...mirrored([E([0.38, 1.02, -0.02], [0.25, 0.23, 0.24], 'head', 0, 0.03), E([0.25, 1.28, -0.06], [0.2, 0.19, 0.2], 'head', 0, 0.03), E([0.24, 0.85, -0.05], [0.23, 0.19, 0.22], 'head', 1, 0.03), E([0.18, 1.1, -0.26], [0.24, 0.23, 0.18], 'head', 0, 0.03), E([0.7, 0.86, 0.15], [0.12, 0.11, 0.12], 'arm_L', 0, 0.02), E([0.76, 0.93, 0.18], [0.075, 0.07, 0.075], 'arm_L', 0, 0.02)])];
  const f = face(prims, { smile: [0.13, 0.9, -0.03, 0.022], eye: [0.165, 1.1, 0.12], eo: { yaw: 0.2, squint: 0.75, tilt: 0.45, brow: [0.75, 1.35, 0.034, 5] } });
  return { prims, joints: JOINTS({ head: [0, 0.7, 0], arm_L: [0.6, 0.9, 0.08], arm_R: [-0.6, 0.9, 0.08] }), ...f, look: LOOK('#e0a800', '#ffff9a', { irisR: 0.58 }), face: [0, 1.05, 0.28], faceR: 0.36, height: 1.8, rough: 0.8, coat: 0, armRestZ: 0, blush: [0.29, 0.97, 0.3], blushC: '#ff9ac0', grip: [0.12, 0, 0.12], parts: (b, body) => {
    const g = C(glow).multiplyScalar(1.35), bolt = (p: V3, k: number, r: V3, sk: ReturnType<typeof body.rigid>) => { const s = new THREE.Shape(([[0.02, 0], [0.13, 0], [0.05, -0.16], [0.14, -0.16], [-0.06, -0.44], [0, -0.24], [-0.09, -0.24]] as Array<[number, number]>).map((q) => new THREE.Vector2(...q))); b.glow.mesh(new THREE.ExtrudeGeometry(s, { depth: 0.04, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 2 }).translate(-0.02, 0, -0.02), M(p, k, r), g, sk); };
    bolt([0.2, 0.68, 0.02], 1.15, [0, 0.2, 0], body.rigid('leg_L')); bolt([-0.2, 0.68, 0.02], 1.15, [0, -0.2, 0], body.rigid('leg_R')); if (ap.hasTail) bolt([0, 0.76, -0.25], 1.3, [0.5, 1.2, 0], body.rigid('tail')); if (ap.weapon === 'none') bolt([-0.8, 1.3, 0.24], 1.5, [-0.35, 0.3, 0.15], body.rigid('arm_R'));
    if (ap.hasCrest) for (let i = 0; i < 3; i++) { const x = (i - 1) * 0.2; tube(b.glow, [[x * 0.6, 1.55, 0], [x + 0.04, 1.68, 0], [x - 0.02, 1.72, 0], [x * 1.4 + 0.02, 1.88, 0]], 0.017, g, body.rigid('head'), { segs: 6 }); } for (let i = 0; i < 7; i++) ball(b.gloss, [-0.3 + i * 0.1, 0.5 + (i % 3) * 0.09, 0.12 - (i % 2) * 0.2], [0.02, 0.035, 0.02], '#6ac8ff', body.rigid('body'));
  } };
});

const plant = toy((ap) => {
  const prims: Prim[] = [...chain([[0, 0.42, 0], [0.04, 0.62, -0.08], [0, 0.86, -0.06]], [0.09, 0.075, 0.085], 'body', 1, 0.03), E([0, 1.22, 0.06], [0.42, 0.4, 0.4], 'head', 0, 0.03), ...mirrored([K([0.05, 0.6, -0.04], [0.32, 0.66, 0.06], 0.04, 0.035, 'arm_L', 1, 0.03), E([0.47, 0.66, 0.12], [0.18, 0.04, 0.11], 'arm_L', 1, 0.03, [0.3, 0, -0.1])])];
  const f = face(prims, { smile: [0.29, 1.12, 0.1, 0.07], eye: [0.165, 1.42, 0.1], eo: { yaw: 0.22, out: 0.045, squint: 0.85, tilt: 0.35, brow: [1.05, 1.1, 0.024, 2] } });
  return { prims, joints: JOINTS({ head: [0, 0.86, -0.04], arm_L: [0.06, 0.6, -0.04], arm_R: [-0.06, 0.6, -0.04] }), ...f, mouthW: 0.075, look: LOOK('#3a9a1a', '#eaff6a', { irisR: 0.6 }), face: [0, 1.22, 0.25], faceR: 0.42, height: 1.8, coat: 0.8, rough: 0.28, armRestZ: 0, grip: [0.42, 0.06, 0.12], paint: (p, o) => { const c = cell3(p.x * 5.5, p.y * 5.5, p.z * 5.5); if (p.reg[0] > 0.7 && (p.z < 0.15 || p.y > 1.45)) o.lerp(C('#fff4e4'), (1 - smooth(0.24, 0.28, c[0])) * 0.95); }, parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('root'), lat = (l: Array<[number, number]>, c: string, buf = b.gloss) => buf.mesh(new THREE.LatheGeometry(l.map((q) => new THREE.Vector2(...q)), 44), M([0, 0, 0]), C(c), bd);
    lat([[0.001, 0.01], [0.24, 0.01], [0.32, 0.32], [0.38, 0.32], [0.4, 0.36], [0.4, 0.43], [0.37, 0.46], [0.33, 0.44], [0.32, 0.38]], ap.accentColor); lat([[0.33, 0.4], [0.2, 0.44], [0.001, 0.45]], '#4a2c1a', b.soft); for (let i = 0; i < 9; i++) { const a = i * 0.698; ball(b.gloss, [Math.sin(a) * 0.29, 0.18, Math.cos(a) * 0.29], [0.035, 0.035, 0.02], '#ffe08a', bd, [0, a, 0]); }
    f.mouth.forEach((p, i) => { if (i > 0 && i < 12) { const up = 0.05 * Math.sin((i / 12) * Math.PI) + 0.014; cone(b.hard, [p[0], p[1] + up, p[2]], [0, -1, 0.15], 0.025, 0.075, '#ffffff', hd); if (i % 2) cone(b.hard, [p[0], p[1] - up - 0.02, p[2] - 0.01], [0, 1, 0.15], 0.024, 0.07, '#ffffff', hd); } });
    const q = f.mouth, L = '#ff9aa8'; for (const s of [1, -1]) tube(b.gloss, q.map((p, i): V3 => { const w = 0.092 * Math.sin((i / 12) * Math.PI); return [p[0] * 1.02, p[1] + s * w, p[2] + 0.004]; }), 0.028, L, hd, { rings: 60 });
    for (let i = 0; i < 6; i++) { const a = 0.5 + i * 1.047; petal(b.soft, [[Math.sin(a) * 0.08, 0.45, Math.cos(a) * 0.08], [Math.sin(a) * 0.3, 0.62, Math.cos(a) * 0.3], [Math.sin(a) * 0.54, 0.45, Math.cos(a) * 0.54]], 0.1, '#2a7a2a', '#7ad04a', bd, [0, 1, 0], 0.16); }
    if (ap.hasCrest) for (let i = 0; i < 9; i++) { const a = i * 0.698; petal(b.soft, [[Math.sin(a) * 0.05, 1.6, Math.cos(a) * 0.05], [Math.sin(a) * 0.18, 1.72, Math.cos(a) * 0.18], [Math.sin(a) * 0.3, 1.66, Math.cos(a) * 0.3]], 0.08, '#ffb02a', '#fff08a', hd, [0, 1, 0], 0.25); }
  } };
});

const raccoon = toy((ap) => {
  const { prims, joints } = chibi({ w: 1.1, fat: 1.15, head: [0.385, 0.3, 0.32], handReg: 5, footReg: 5 });
  prims.push(...mirrored([E([0.27, 1.58, 0], [0.1, 0.12, 0.05], 'head', 0, 0.03, [0, 0, -0.35]), E([0.275, 1.58, 0.045], [0.055, 0.07, 0.03], 'head', 5, 0.012, [0, 0, -0.35], true), E([0.19, 1.34, 0.2], [0.16, 0.1, 0.13], 'head', 5, 0.03, [0, 0, -0.35])]), E([0, 1.22, 0.28], [0.13, 0.09, 0.13], 'head', 1, 0.04));
  if (ap.hasTail) prims.push(...chain([[0, 0.45, -0.2], [0, 0.4, -0.5], [0.12, 0.68, -0.72], [0.2, 1.02, -0.72]], [0.08, 0.14, 0.15, 0.05], 'tail'));
  const f = face(prims, { nose: { y: 1.255, r: [0.04, 0.03, 0.03], reg: 5 }, smile: [0.09, 1.155, 0.025, 0.012, 0.04], eye: [0.165, 1.365, 0.093], eo: { yaw: 0.2, lid: 5, squint: 0.8, tilt: 0.25, brow: [1.35, 1.35, 0.026, 1] } });
  return { prims, joints, ...f, look: LOOK('#8a5a10', '#ffd86a'), height: 1.85, paint: (p, o) => { if (p.z < -0.32 && p.y > 0.3) o.lerp(C(ap.accentColor), smooth(0.1, 0.35, Math.sin((p.y - p.z * 0.6) * 21))); }, parts: (b, body) => {
    const hd = body.rigid('head'), bd = body.rigid('body'); wrapJ(b.soft, body, prims, { y: [0.46, 0.93], a: [0.55, 5.73], c: '#c8783a', off: 0.022 }); belt(b, body, prims, 0.52, '#5a3a24', '#c8d0da');
    ball(b.soft, [0, 0.8, -0.3], [0.21, 0.25, 0.15], '#5a7a4a', bd); ball(b.soft, [0, 0.72, -0.43], [0.13, 0.11, 0.06], '#4a663c', bd); cyl(b.soft, [0, 1.06, -0.29], 0.065, 0.065, 0.46, '#c8a05a', bd, [0, 0, 1.571]); tube(b.gloss, [[0.18, 0.95, -0.32], [0.24, 1.2, -0.34], [0.2, 1.34, -0.36]], 0.022, '#c8d0da', bd); cone(b.gloss, [-0.17, 0.98, -0.34], [-0.2, 1, 0], 0.07, 0.2, '#ff8a2a', bd);
    if (ap.hasCrest) { b.gloss.mesh(new THREE.CylinderGeometry(0.24, 0.27, 0.13, 32), M([0.02, 1.62, -0.03], 1, [-0.12, 0, -0.1]), C('#a8b4c0'), hd); b.gloss.mesh(new THREE.TorusGeometry(0.27, 0.022, 10, 40), M([0.014, 1.56, -0.024], 1, [1.45, 0.1, 0]), C('#7a8694'), hd); b.gloss.mesh(new THREE.TorusGeometry(0.06, 0.016, 8, 20, 3.14), M([0.03, 1.69, -0.035], 1, [-0.12, 0, -0.1]), C('#7a8694'), hd); }
    buckler(b, body, 0.23, '#a8b4c0', '#7a8694', [0.51, 0.56, 0.24], 0.2); if (ap.weapon === 'none') tool(b, body, 'wrench', { a: '#e0883a', k: 1.05 });
  } };
});

const jelly = toy((ap, glow) => {
  const prims: Prim[] = [E([0, 1.3, 0], [0.47, 0.42, 0.45], 'head', 0, 0), E([0, 1.0, 0], [0.5, 0.13, 0.48], 'head', 0, 0.06), E([0, 0.9, 0], [0.37, 0.14, 0.35], 'head', 1, 0.015, undefined, true)];
  for (let i = 0; i < 12; i++) { const a = i * 0.5236; prims.push(E([Math.sin(a) * 0.47, 0.95, Math.cos(a) * 0.45], [0.095, 0.075, 0.095], 'head', 5, 0.03)); }
  const f = face(prims, { smile: [0.09, 1.12, 0.035, 0.016], eye: [0.17, 1.26, 0.122], eo: { yaw: 0.25 } });
  return { prims, joints: JOINTS({ head: [0, 1.0, 0], arm_L: [0.3, 0.95, 0.12], arm_R: [-0.3, 0.95, 0.12] }), ...f, look: LOOK('#1a6ad8', '#a8ffff', { irisR: 0.66 }), face: [0, 1.22, 0.28], faceR: 0.36, height: 1.85, coat: 1, rough: 0.1, armRestZ: 0, blush: [0.28, 1.14, 0.35], grip: [0.26, -0.38, 0.14], paint: (p, o) => { const a = Math.atan2(p.x, p.z), c = Math.abs(((a / 6.2832) * 6 + 9) % 1 - 0.5); if (p.y > 1.42) o.lerp(C(glow), smooth(0.2, 0.05, Math.abs(c - 0.25)) * 0.6 * smooth(1.42, 1.5, p.y)); o.lerp(C('#ffffff'), 0.25 * smooth(0.3, 1, p.ny)); }, parts: (b, body) => {
    const A = C(ap.accentColor), Z = C(ap.primaryColor), bd = body.rigid('body');
    for (let i = 0; i < 9; i++) { const a = i * 0.698 + 0.35, s = Math.sin(a), c = Math.cos(a); tube(b.gloss, [0, 0.25, 0.5, 0.75, 1].map((t): V3 => [s * (0.33 + 0.12 * t) + Math.sin(t * 7 + i) * 0.05, 0.93 - t * 0.78, c * (0.31 + 0.12 * t) + Math.cos(t * 7 + i) * 0.05]), (t) => 0.034 * (1 - t * 0.85), (t) => A.clone().lerp(Z, t), bd, { rings: 30 }); }
    for (let i = 0; i < 4; i++) { const a = i * 1.571 + 0.5; tube(b.soft, Array.from({ length: 9 }, (_, k): V3 => [Math.sin(a) * 0.13 + Math.sin(k * 1.9) * 0.04, 0.95 - k * 0.075, Math.cos(a) * 0.13 + Math.cos(k * 1.9) * 0.04]), (t) => 0.075 * (1 - t * 0.75), (t) => C('#ffffff').lerp(A, t * 0.7), bd, { flat: 0.4, rings: 50 }); }
    both((s) => { const k = body.rigid(s > 0 ? 'arm_L' : 'arm_R'); tube(b.gloss, [[s * 0.28, 0.95, 0.18], [s * 0.45, 0.72, 0.3], [s * 0.6, 0.72, 0.36], [s * 0.62, 0.88, 0.36]], (t) => 0.058 * (1 - t * 0.45), Z, k); ball(b.gloss, [s * 0.62, 0.9, 0.36], 0.05, A, k); });
    if (ap.hasCrest) hat(b, body.rigid('head'), 'crown', M([0, 1.67, 0], 1, [-0.05, 0, -0.08]), '#ffc83a', '#ff6aa8', 0.17); for (let i = 0; i < 6; i++) ball(b.glow, [Math.sin(i * 1.047) * 0.66, 0.7 + (i % 3) * 0.32, Math.cos(i * 1.047) * 0.6], 0.028, C(glow).multiplyScalar(1.3), bd); if (ap.weapon === 'none') tool(b, body, 'trident', { at: [0.62, 0.89, 0.36], a: '#ffc83a', z: '#e0f8ff', k: 0.95, dir: [0.05, 0.85, 0.5] });
  } };
});

export const HORDE_B: Record<string, Build> = {
  buuno_v2: ghost, nevadin_v2: snowman, vendi_v2: mummy, colmillin_v2: vampire, huesin_v2: skeleton, zorp_v2: alien, ojon_v2: cyclops, rexito_v2: rex, tricornio_v2: trike, foquin_v2: seal,
  caracolo_v2: snail, cornelio_v2: beetle, bananin_v2: monkey, ululo_v2: owl, cupi_v2: cupcake, nimbo_v2: cloud, mordisca_v2: plant, mapachin_v2: raccoon, medusina_v2: jelly,
};
