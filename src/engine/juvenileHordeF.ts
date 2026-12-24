import * as THREE from 'three';
import { C } from './juvenileSculpts';
import { Build, LOOK, M, both, lathe, tufts } from './juvenileCrew';
import { E, K, ball, chain, cloth, cyl, face, fangs, petal, strip, tube, V } from './juvenileGear';
import { crate, feet, low, mitts, puck, side, top } from './juvenileHordeE';
import { V3, castOnPrims, fbm3, mirrored, noise3, smooth } from './sculptCore';

/** Sexta tanda: más juveniles pisables. Tres vuelan bajo, para saltar de uno a otro. */
const caterpillar = low((ap, prims) => {
  prims.push(E([0, 0.52, 0.3], [0.37, 0.35, 0.33], 'head', 1, 0)); const seg: V3[] = [[0, 0.38, -0.08], [0.06, 0.42, -0.38], [0.02, 0.36, -0.68], [-0.08, 0.3, -0.94]];
  seg.forEach((p, i) => prims.push(E(p, 0.3 - i * 0.032, i < 1 ? 'body' : 'tail', i % 2 ? 1 : 0, 0.03))); for (const [i, p] of seg.entries()) prims.push(...mirrored([E([0.17, 0.07, p[2] + 0.02], [0.08, 0.07, 0.09], i < 2 ? 'leg_L' : 'tail', 5, 0.02), K([0.15, 0.2, p[2]], [0.17, 0.08, p[2] + 0.01], 0.055, 0.055, i < 2 ? 'leg_L' : 'tail', 5, 0.03)])); prims.push(...mirrored([E([0.18, 0.1, 0.34], [0.08, 0.09, 0.1], 'leg_L', 5, 0.03)]));
  const f = face(prims, { eye: [0.14, 0.6, 0.115], eo: { yaw: 0.18, lid: 1 }, smile: [0.12, 0.41, 0.05, 0.03] });
  return { ...f, arms: [0.3, 0.4], look: LOOK('#3a8a2a', '#e8ffa0', { irisR: 0.62 }), face: [0, 0.52, 0.5], rough: 0.4, coat: 0.5, blush: [0.25, 0.47, 0.55], paint: (p, o) => { if (p.z < 0.05 && p.y > 0.35) o.lerp(C('#ffe06a'), 1 - smooth(0.055, 0.07, Math.min(...seg.map((q) => Math.hypot(Math.abs(p.x - q[0]) - 0.17, p.z - q[2]))))); }, parts: (b, body) => { const hd = body.rigid('head'); both((s) => { tube(b.hard, [[s * 0.12, 0.8, 0.26], [s * 0.18, 0.93, 0.26], [s * 0.27, 0.94, 0.3]], 0.02, ap.accentColor, hd); ball(b.gloss, [s * 0.28, 0.94, 0.31], 0.05, '#ffe06a', hd); }); fangs(b, body, f.mouth, [5], 0.045, 0.024); } };
});

const clam = low((ap, prims) => {
  prims.push(E([0, 0.32, -0.02], [0.5, 0.17, 0.46], 'body', 0, 0), E([0, 0.54, 0.02], [0.38, 0.24, 0.36], 'head', 1, 0.02), E([0, 0.8, -0.1], [0.52, 0.21, 0.46], 'head', 0, 0.02), ...feet(0.2, 0.075, 0));
  const f = face(prims, { eye: [0.14, 0.655, 0.095], eo: { yaw: 0.12, tilt: -0.05, lid: 1 }, smile: [0.1, 0.51, 0.035, 0.028] });
  return { ...f, look: LOOK('#1a6ab8', '#a0f8ff'), height: 1.15, face: [0, 0.58, 0.32], rough: 0.2, coat: 1, blush: [0.24, 0.51, 0.3], relief: (x, y, z) => { if (y > 0.42 && y < 0.72 && z > 0.1) return 0; const a = Math.atan2(x, z + 0.55); return 0.022 * Math.abs(Math.cos(a * 11)) * smooth(-0.42, -0.15, z) * smooth(0.52, 0.3, Math.abs(z)); },
    paint: (p, o) => { if (p.reg[1] > 0.4) return; const a = Math.atan2(p.x, p.z + 0.55), r = Math.hypot(p.x, p.z + 0.55); o.lerp(C(ap.accentColor), 0.55 * smooth(0.3, 0.8, Math.sin(r * 26)) + 0.2 * Math.abs(Math.sin(a * 11))); }, parts: (b, body) => { const hd = body.rigid('head'); fangs(b, body, f.mouth, [3, 8], 0.05, 0.02); ball(b.gloss, [0.33, 0.5, 0.35], 0.085, '#fff4fa', hd); } };
});

const bee = low((ap, prims) => {
  prims.push(E([0, 0.86, 0], [0.42, 0.38, 0.46], 'head', 0, 0), ...mirrored([K([0.14, 0.52, 0.08], [0.16, 0.4, 0.12], 0.045, 0.055, 'leg_L', 5, 0.03), K([0.16, 0.54, -0.14], [0.18, 0.43, -0.14], 0.045, 0.05, 'leg_L', 5, 0.03)]));
  const f = face(prims, { eye: [0.15, 0.94, 0.12], eo: { yaw: 0.22, tilt: 0.2, squint: 0.85, brow: [1.2, 1.25, 0.028, 5] }, smile: [0.1, 0.74, 0.04, 0.026] });
  return { ...f, arms: [0.24, 1.12], look: LOOK('#3a2412', '#c8903a', { irisR: 0.62 }), face: [0, 0.86, 0.32], height: 1.4, rough: 0.75, coat: 0.1, blush: [0.28, 0.8, 0.34], paint: (p, o) => { if (p.y > 0.55) o.lerp(C(ap.accentColor), smooth(0.05, 0.12, Math.sin((p.z + 0.02) * 15.5)) * (p.z < 0.2 ? 1 : 0)); }, parts: (b, body) => {
    const hd = body.rigid('head'); tufts(b.soft, body, { d: 0.05, len: 0.09, w: 0.034, a: C('#fff0c0'), z: C('#ffffff'), on: (q) => q.y > 0.72 && q.z > 0.12 && q.z < 0.27 && q.y > 0.9, flow: () => [0, -0.2, -1] }); both((s) => { const w = body.rigid(s > 0 ? 'arm_L' : 'arm_R'); for (const [L, r, yaw, up] of [[0.52, 0.17, -0.3, 0.32], [0.36, 0.12, -0.9, 0.16]]) { const D = V([s * Math.cos(yaw), up, Math.sin(yaw)]).normalize(), O = V([s * 0.2, 1.14, -0.02]); tube(b.gloss, [O.toArray() as V3, O.clone().addScaledVector(D, L * 0.5).toArray() as V3, O.clone().addScaledVector(D, L).toArray() as V3], (t) => r * Math.sin(Math.PI * Math.min(0.98, 0.1 + t * 0.85)), '#e0f4ff', w, { flat: 0.12, up: [0, 1, 0.2] }); } tube(b.hard, [[s * 0.08, 1.2, 0.18], [s * 0.13, 1.3, 0.3], [s * 0.2, 1.28, 0.38]], 0.017, ap.accentColor, hd); ball(b.gloss, [s * 0.21, 1.27, 0.39], 0.038, ap.accentColor, hd); });
    tube(b.hard, [[0, 0.84, -0.42], [0, 0.8, -0.55], [0, 0.74, -0.62]], (t) => 0.06 * (1 - t) + 0.006, '#2a1c14', hd); } };
});

const balloon = low((ap, prims) => {
  prims.push(E([0, 0.98, 0], [0.44, 0.45, 0.42], 'head', 0, 0), E([0, 0.52, 0], [0.12, 0.1, 0.12], 'head', 0, 0.16), E([0, 0.45, 0], [0.075, 0.045, 0.075], 'head', 5, 0.015));
  const f = face(prims, { eye: [0.15, 1.04, 0.115], eo: { yaw: 0.2, brow: [1.35, 1.5, 0.024, 5] }, smile: [0.07, 0.83, -0.03, 0.035] });
  return { ...f, arms: [0.4, 0.8], look: LOOK('#8a1a4a', '#ffc8dc', { irisR: 0.5 }), face: [0, 0.95, 0.3], height: 1.5, rough: 0.06, coat: 1, blush: [0.28, 0.88, 0.33], paint: (p, o) => { o.lerp(C('#ffffff'), 0.65 * (1 - smooth(0.07, 0.11, Math.hypot(p.x + 0.24, (p.y - 1.24) * 0.8, p.z - 0.2)))); if (p.y > 0.6 && !(p.z > 0.25 && Math.abs(p.x) < 0.33)) { const a = Math.atan2(p.x, p.z) * 1.6, u = a - Math.round(a), v = ((p.y - 0.62) * 3.4) % 1 - 0.5; o.lerp(C(ap.secondaryColor), 1 - smooth(0.16, 0.19, Math.hypot(u, v))); } }, parts: (b, body) => {
    const tl = body.rigid('tail'); tube(b.soft, [[0, 0.43, 0], [0.06, 0.32, 0.02], [-0.05, 0.2, 0], [0.05, 0.08, -0.03], [0.0, -0.02, 0]], 0.011, '#ffffff', tl, { rings: 36, segs: 6 }); both((s) => { petal(b.gloss, [[0, 0.3, 0.02], [s * 0.1, 0.36, 0.03], [s * 0.18, 0.3, 0.04]], 0.05, ap.accentColor, ap.accentColor, tl); const q = body.rigid(s > 0 ? 'arm_L' : 'arm_R'); ball(b.gloss, [s * 0.47, 0.76, 0.1], [0.075, 0.06, 0.07], ap.primaryColor, q); }); } };
});

const saucer = low((ap, prims, glow) => {
  prims.push(E([0, 0.72, 0], [0.62, 0.2, 0.6], 'head', 0, 0), E([0, 0.86, 0], [0.4, 0.17, 0.38], 'head', 1, 0.05), E([0, 0.54, 0], [0.3, 0.12, 0.3], 'head', 5, 0.03));
  const f = face(prims, { eye: [0.15, 0.78, 0.115], eo: { yaw: 0.1, tilt: 0.3, squint: 0.8 }, smile: [0.12, 0.645, 0.03, 0.035] });
  return { ...f, arms: [0.5, 0.7], look: LOOK('#1ab84a', '#e0ffb0', { irisR: 0.66 }), face: [0, 0.72, 0.45], height: 1.3, rough: 0.12, coat: 1, paint: (p, o) => { const a = Math.atan2(p.x, p.z) * 1.91; if (p.y > 0.55 && p.y < 0.84) o.multiplyScalar(0.75 + 0.25 * smooth(0.015, 0.04, Math.abs(a - Math.round(a)))); }, parts: (b, body) => {
    const hd = body.rigid('head'); for (let i = 0; i < 12; i++) { const a = 0.75 + (i / 11) * 4.78, p = side(body, a, 0.72); ball(b.glow, [p.x, p.y, p.z], 0.045, i % 2 ? glow : '#ffffff', hd); } b.gloss.mesh(lathe([[0.001, 1.045], [0.2, 1.035], [0.27, 1.0], [0.27, 0.96]], 40), M([0, 0, 0]), C(ap.accentColor), hd); b.glow.mesh(new THREE.TorusGeometry(0.17, 0.018, 8, 40), M([0, 1.042, 0], 1, [1.571, 0, 0]), C(glow), hd);
    for (let i = 0; i < 3; i++) b.glow.mesh(new THREE.TorusGeometry(0.2 - i * 0.045, 0.014, 6, 36), M([0, 0.36 - i * 0.1, 0], 1, [1.571, 0, 0]), C(glow).multiplyScalar(1 - i * 0.2), body.rigid('tail')); both((s) => { cyl(b.gloss, [s * 0.2, 0.42, 0], 0.03, 0.05, 0.12, '#8a94b0', hd, [0, 0, s * 0.3]); }); } };
});

const nigiri = low((ap, prims) => {
  prims.push(crate(0.17, 0.68, 0.42, 0.33, 0.13, 1), E([0, 0.78, 0], [0.5, 0.17, 0.4], 'head', 0, 0.02), E([0, 0.72, 0.22], [0.42, 0.1, 0.2], 'head', 0, 0.06), ...feet(0.2, 0.075), ...mitts(0.4, 0.44, 0.07));
  const f = face(prims, { eye: [0.14, 0.53, 0.1], eo: { yaw: 0.08, out: 0.04, lid: 1 }, smile: [0.08, 0.36, 0.035, 0.022] });
  return { ...f, arms: [0.4, 0.44], look: LOOK('#2a1a1a', '#8a5a4a', { irisR: 0.68 }), height: 1.1, face: [0, 0.5, 0.34], rough: 0.35, coat: 0.6, blush: [0.24, 0.42, 0.34], relief: (x, y, z) => (y > 0.24 && y < 0.62 && Math.abs(x) < 0.44 && !(z > 0.24 && Math.abs(x) < 0.27) ? 0.03 * (1 - smooth(0.1, 0.4, noise3(x * 24, y * 40, z * 24))) : 0), paint: (p, o) => { if (p.reg[0] > 0.5 && p.y > 0.6) o.lerp(C('#fff0e0'), smooth(0.82, 0.93, Math.sin(p.x * 26 + p.z * 9 + Math.sin(p.z * 6)))); }, parts: (b, body) => {
    const hd = body.rigid('head'); // alga alrededor
    cloth(b.soft, 60, 5, (u, w) => { const a = u * 6.2832, x = -0.22 + w * 0.1, p = castOnPrims(prims.filter((q) => q.bone === 'head' && !q.sub), [0.3, 0.55 + Math.cos(a) * 0.9, Math.sin(a) * 0.9], [0, -Math.cos(a), -Math.sin(a)]); return V([x + 0.53, p[1] + Math.cos(a) * 0.012, p[2] + Math.sin(a) * 0.012]); }, '#1a3a2a', hd); for (let i = 0; i < 9; i++) ball(b.gloss, [-0.22 + (i % 3) * 0.055, 0.945, -0.1 + Math.floor(i / 3) * 0.055], 0.034, '#ff7a1a', hd); } };
});

const can = low((ap, prims) => {
  prims.push(puck(0.18, 1.08, 0.37, 0.09), ...feet(0.17, 0.075), ...mitts(0.37, 0.58, 0.08));
  const f = face(prims, { eye: [0.14, 0.74, 0.11], eo: { yaw: 0.2, tilt: 0.28, squint: 0.75, brow: [1.2, 0.95, 0.03, 5] }, smile: [0.13, 0.53, 0.02, 0.03, 0.04] });
  return { ...f, arms: [0.37, 0.58], hip: 0.17, look: LOOK('#1a7ad8', '#c0f4ff'), face: [0, 0.68, 0.3], height: 1.3, rough: 0.12, coat: 1, blush: [0.26, 0.6, 0.27], paint: (p, o) => { if (p.y < 0.25 || p.y > 0.99) { o.copy(C('#c8d2de')); return; } const a = Math.atan2(p.x, p.z), e = 0.42 + 0.07 * Math.sin(a * 2 + 0.6); o.lerp(C(ap.secondaryColor), smooth(e + 0.012, e, p.y)); o.lerp(C(ap.accentColor), 1 - smooth(0.018, 0.026, Math.abs(p.y - e - 0.045))); }, parts: (b, body) => {
    const hd = body.rigid('head'), S = '#d4dde8'; fangs(b, body, f.mouth, [2, 9], 0.045, 0.018); b.gloss.mesh(lathe([[0.001, 1.055], [0.28, 1.055], [0.3, 1.06], [0.32, 1.105], [0.35, 1.1], [0.35, 1.05]], 48), M([0, 0, 0]), C(S), hd); b.gloss.mesh(new THREE.TorusGeometry(0.07, 0.018, 8, 28).scale(1, 1.3, 1), M([0, 1.075, -0.06], 1, [1.571, 0, 0]), C('#a8b4c4'), hd); ball(b.gloss, [0, 1.075, 0.04], [0.05, 0.015, 0.05], '#a8b4c4', hd); ball(b.hard, [0, 1.062, 0.15], [0.08, 0.008, 0.07], '#4a5262', hd);
    for (let i = 0; i < 5; i++) ball(b.glow, [0.12 + Math.sin(i * 2) * 0.09, 1.13 + i * 0.05, 0.1 + Math.cos(i * 2.6) * 0.06], 0.028 - i * 0.003, '#d8f4ff', hd); } };
});

const armadillo = low((ap, prims) => {
  prims.push(E([0, 0.58, -0.1], [0.44, 0.4, 0.5], 'head', 0, 0), E([0, 0.42, 0.34], [0.23, 0.2, 0.24], 'head', 1, 0.03), K([0, 0.4, 0.45], [0, 0.35, 0.64], 0.13, 0.065, 'head', 1, 0.05), ...mirrored([E([0.17, 0.68, 0.34], [0.065, 0.12, 0.04], 'head', 1, 0.015, [-0.2, 0.2, -0.45]), E([0.175, 0.685, 0.365], [0.036, 0.08, 0.03], 'head', 5, 0.008, [-0.2, 0.2, -0.45])]), ...feet(0.24, 0.08, 1), ...mirrored([K([0.24, 0.3, -0.36], [0.27, 0.09, -0.34], 0.085, 0.08, 'leg_L', 1, 0.05)]), ...mitts(0.3, 0.32, 0.075, 1));
  if (ap.hasTail) prims.push(...chain([[0, 0.36, -0.55], [0.04, 0.2, -0.74], [0.16, 0.14, -0.9]], [0.1, 0.07, 0.03], 'tail', 0, 0.06));
  const f = face(prims, { eye: [0.115, 0.5, 0.085], eo: { yaw: 0.3, brow: [1.3, 1.2, 0.024, 0] }, nose: { y: 0.37, r: [0.045, 0.034, 0.03], reg: 5 }, smile: [0.08, 0.29, 0.02, 0.015] });
  return { ...f, arms: [0.3, 0.32], hip: 0.24, look: LOOK('#4a2a1a', '#d8a06a', { irisR: 0.64 }), height: 1.05, face: [0, 0.45, 0.42], rough: 0.35, coat: 0.5, blush: [0.17, 0.4, 0.48], relief: (x, y, z) => (z < 0.22 && y > 0.3 ? 0.024 * Math.pow(Math.abs(Math.sin((z + 0.1 + Math.abs(x) * 0.12) * 21)), 0.5) : 0), paint: (p, o) => { if (p.z < 0.24 && p.y > 0.28 && p.reg[0] > 0.5) { const s = Math.abs(Math.sin((p.z + 0.1 + Math.abs(p.x) * 0.12) * 21)); o.lerp(C(ap.accentColor), 0.7 * smooth(0.35, 0.1, s)); o.lerp(C('#ffffff'), 0.18 * smooth(0.7, 1, s)); } } };
});

const potato = low((ap, prims) => {
  prims.push(E([0, 0.56, 0], [0.42, 0.36, 0.38], 'head', 0, 0), E([0.06, 0.78, -0.02], [0.33, 0.28, 0.32], 'head', 0, 0.12), E([-0.22, 0.5, 0.05], [0.2, 0.2, 0.24], 'head', 0, 0.12), ...feet(0.18, 0.085, 0), ...mitts(0.42, 0.52, 0.09, 0));
  const f = face(prims, { eye: [0.14, 0.72, 0.1], eo: { yaw: 0.16, tilt: -0.15, squint: 0.7, brow: [1.5, 1.05, 0.034, 5] }, smile: [0.13, 0.49, -0.025, 0.025, 0.03] });
  return { ...f, arms: [0.42, 0.52], look: LOOK('#5a4a1a', '#e8d88a'), rough: 0.8, coat: 0.05, blush: [0.26, 0.58, 0.3], relief: (x, y, z) => 0.014 * (fbm3(x * 9, y * 9, z * 9) - 0.5), paint: (p, o) => { const n = noise3(p.x * 13 + 5, p.y * 13, p.z * 13); o.lerp(C(ap.accentColor), 0.6 * smooth(0.74, 0.8, n)); o.lerp(C(ap.secondaryColor), 0.35 * smooth(0.5, 0.8, fbm3(p.x * 4, p.y * 4, p.z * 4))); }, parts: (b, body) => {
    const hd = body.rigid('head'); for (const [x, z, n] of [[0.1, -0.05, 3], [-0.22, -0.18, 2]]) { const p = top(body, x, z); for (let i = 0; i < n; i++) { const a = i * 2.2 + x * 9; petal(b.soft, [[p.x, p.y - 0.01, p.z], [p.x + Math.sin(a) * 0.05, p.y + 0.07, p.z + Math.cos(a) * 0.05], [p.x + Math.sin(a) * 0.13, p.y + 0.08, p.z + Math.cos(a) * 0.13]], 0.045, '#6ab83a', '#d0f07a', hd, [0, 1, 0], 0.3); } } fangs(b, body, f.mouth, [3], -0.05, 0.024); both((s) => { for (let i = 0; i < 2; i++) { const q = side(body, s * (1.5 + i * 0.6), 0.5 + i * 0.25); ball(b.soft, [q.x, q.y, q.z], [0.04, 0.025, 0.04], ap.accentColor, hd); } }); } };
});

const tomato = low((ap, prims) => {
  prims.push(E([0, 0.6, 0], [0.47, 0.38, 0.45], 'head', 0, 0), ...feet(0.18, 0.08), ...mitts(0.43, 0.52, 0.075));
  const f = face(prims, { eye: [0.15, 0.68, 0.115], eo: { yaw: 0.2, tilt: 0.38, squint: 0.75, brow: [1.3, 0.85, 0.034, 5] }, smile: [0.12, 0.46, -0.035, 0.028] });
  return { ...f, look: LOOK('#8a1a1a', '#ffd06a'), rough: 0.08, coat: 1, relief: (x, y, z) => 0.03 * Math.pow(Math.abs(Math.cos(Math.atan2(x, z) * 3.5)), 0.6) * smooth(0.05, 0.2, Math.hypot(x, z)) * (z > 0 ? smooth(0.26, 0.36, Math.abs(x)) : 1) * smooth(0.22, 0.3, y), paint: (p, o) => { o.lerp(C(ap.secondaryColor), 0.5 * smooth(0.72, 0.98, p.y)); }, parts: (b, body) => {
    const hd = body.rigid('head'), t = top(body, 0, 0); fangs(b, body, f.mouth, [3, 8], -0.05, 0.02); tube(b.hard, [[0, t.y - 0.02, 0], [0.01, t.y + 0.07, 0], [0.05, t.y + 0.11, 0]], 0.03, '#3a7a2a', hd); for (let i = 0; i < 6; i++) { const a = i * 1.047 + 0.5, p = (r: number, h: number): V3 => { const q = top(body, Math.sin(a) * r, Math.cos(a) * r); return [q.x, q.y + h, q.z]; }; petal(b.soft, [p(0.01, 0.015), p(0.16, 0.03), p(0.32, 0.02)], 0.07, '#3a9a2a', '#7ad84a', hd, [0, 1, 0], 0.2); } } };
});

const slug = low((ap, prims) => {
  prims.push(...chain([[0, 0.24, 0.3], [0, 0.26, -0.1], [0, 0.2, -0.5], [0, 0.1, -0.86]], [0.27, 0.3, 0.22, 0.06], 'body', 0, 0.08), E([0, 0.52, 0.26], [0.34, 0.31, 0.28], 'head', 0, 0.12), E([0, 0.44, -0.18], [0.3, 0.21, 0.36], 'body', 5, 0.05), E([0, 0.06, -0.12], [0.4, 0.07, 0.68], 'body', 1, 0.04));
  const f = face(prims, { eye: [0.14, 0.62, 0.115], eo: { yaw: 0.2, tilt: -0.15, squint: 0.72 }, smile: [0.14, 0.42, 0.03, 0.03] });
  return { ...f, arms: [0.3, 0.4], look: LOOK('#8a4ac8', '#f0c8ff'), height: 1, face: [0, 0.52, 0.45], rough: 0.08, coat: 1, blush: [0.25, 0.49, 0.45], paint: (p, o) => { if (p.reg[5] > 0.4) o.lerp(C('#ffe06a'), 1 - smooth(0.3, 0.36, Math.hypot(((p.x * 6 + 10) % 1) - 0.5, ((p.z * 6 + 10) % 1) - 0.5))); }, parts: (b, body) => {
    const hd = body.rigid('head'); both((s) => { tube(b.gloss, [[s * 0.12, 0.76, 0.24], [s * 0.18, 0.88, 0.26], [s * 0.24, 0.9, 0.3]], 0.03, ap.primaryColor, hd); ball(b.gloss, [s * 0.25, 0.9, 0.31], 0.05, ap.accentColor, hd); }); tube(b.gloss, [[0.07, 0.38, 0.52], [0.1, 0.27, 0.56], [0.11, 0.18, 0.55]], (t) => 0.02 + 0.018 * t, '#d8ffa0', hd); for (let i = 0; i < 4; i++) ball(b.gloss, [Math.sin(i * 2) * 0.1, 0.012, -0.9 - i * 0.12], [0.07 - i * 0.01, 0.012, 0.06], '#d8ffa0', body.rigid('body')); } };
});

const piggy = low((ap, prims) => {
  prims.push(E([0, 0.6, -0.04], [0.45, 0.37, 0.46], 'head', 0, 0), E([0, 0.52, 0.42], [0.14, 0.11, 0.09], 'head', 1, 0.03), ...mirrored([E([0.045, 0.52, 0.52], [0.022, 0.035, 0.03], 'head', 2, 0.008, undefined, true), K([0.25, 0.9, 0.14], [0.37, 0.86, 0.26], 0.085, 0.045, 'head', 0, 0.03), K([0.22, 0.3, 0.2], [0.23, 0.09, 0.22], 0.095, 0.09, 'arm_L', 0, 0.04), K([0.22, 0.3, -0.26], [0.23, 0.09, -0.26], 0.095, 0.09, 'leg_L', 0, 0.04), E([0.23, 0.045, 0.22], [0.09, 0.045, 0.09], 'arm_L', 5, 0.01), E([0.23, 0.045, -0.26], [0.09, 0.045, 0.09], 'leg_L', 5, 0.01)]));
  const f = face(prims, { eye: [0.19, 0.72, 0.095], eo: { yaw: 0.35 }, smile: [0.09, 0.375, 0.03, 0.018] });
  return { ...f, arms: [0.22, 0.3], hip: 0.22, look: LOOK('#3a2a5a', '#a88ad8', { irisR: 0.66 }), rough: 0.06, coat: 1, height: 1.2, face: [0, 0.62, 0.34], blush: [0.32, 0.6, 0.3], paint: (p, o) => { if (p.z < 0.22 && p.y > 0.4 && Math.abs(p.x) > 0.16) { const u = (p.z + 0.12) * 5, v = (p.y - 0.62) * 5, t = Math.atan2(u, v), r = Math.hypot(u, v); o.lerp(C(ap.secondaryColor), 1 - smooth(0.6, 0.66, r + 0.16 * Math.cos(t * 5))); } }, parts: (b, body) => {
    const hd = body.rigid('head'), t = top(body, 0, -0.06), G = '#ffc83a'; b.hard.mesh(new THREE.CapsuleGeometry(0.03, 0.2, 4, 12), M([0, t.y - 0.012, -0.06], [1, 1, 0.8], [1.571, 0, 0]), C('#3a1a2a'), hd); b.gloss.mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.03, 32), M([0, t.y + 0.04, -0.06], 1, [0, 0, 1.571]), C(G), hd); b.gloss.mesh(new THREE.TorusGeometry(0.085, 0.012, 8, 30), M([0.016, t.y + 0.04, -0.06], 1, [0, 1.571, 0]), C('#fff0a0'), hd); if (ap.hasTail) tube(b.gloss, Array.from({ length: 13 }, (_, i): V3 => [Math.sin(i * 0.95) * 0.055, 0.62 + Math.cos(i * 0.95) * 0.055, -0.48 - i * 0.012]), 0.02, ap.primaryColor, body.rigid('tail'));
    for (const [x, z, r] of [[0.52, 0.35, 0.3], [0.45, 0.48, 1.2]]) b.gloss.mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.026, 28), M([x, 0.016 + r * 0.01, z]), C(G), body.rigid('body')); } };
});

const dice = low((ap, prims) => {
  prims.push(crate(0.2, 1.0, 0.4, 0.4, 0.09), ...feet(0.2, 0.08), ...mitts(0.41, 0.52, 0.08));
  const pip = (p: V3) => prims.push(E(p, 0.075, 'head', 5, 0.008, undefined, true)); for (const [y, z] of [[0.4, -0.2], [0.4, 0.2], [0.8, -0.2], [0.8, 0.2], [0.6, 0]]) pip([0.42, y, z]); for (const [y, z] of [[0.4, -0.2], [0.8, 0.2]]) pip([-0.42, y, z]); for (const [x, z] of [[-0.2, -0.2], [0.2, -0.2], [0, 0], [-0.2, 0.2], [0.2, 0.2], [0.2, 0]]) if (x || z === 0) pip([x, 1.02, z]); for (const [x, y] of [[-0.2, 0.4], [0.2, 0.8], [0, 0.6]]) pip([x, y, -0.42]);
  const f = face(prims, { eye: [0.15, 0.7, 0.12], eo: { yaw: 0.1, tilt: 0.12, brow: [1.2, 1.45, 0.028, 5] }, smile: [0.15, 0.47, 0.05, 0.035, 0.04] });
  return { ...f, arms: [0.41, 0.52], look: LOOK('#c82a2a', '#ffc8a0'), rough: 0.1, coat: 1, blush: [0.29, 0.54, 0.4], paint: (p, o) => { if (p.reg[5] < 0.4) o.lerp(C(ap.secondaryColor), 0.25 * smooth(0.5, 0.2, p.y)); }, parts: (b, body) => fangs(b, body, f.mouth, [8], 0.05, 0.022) };
});

const gift = low((ap, prims) => {
  prims.push(crate(0.2, 0.8, 0.4, 0.38, 0.03), crate(0.75, 0.98, 0.45, 0.43, 0.03, 1), ...feet(0.2, 0.08), ...mitts(0.41, 0.46, 0.08));
  const f = face(prims, { eye: [0.14, 0.59, 0.105], eo: { yaw: 0.1, out: 0.03 }, smile: [0.13, 0.4, 0.05, 0.035] });
  return { ...f, arms: [0.41, 0.46], look: LOOK('#1a8a6a', '#c0ffd8'), rough: 0.35, coat: 0.6, blush: [0.27, 0.47, 0.37], face: [0, 0.52, 0.32], paint: (p, o) => { if (p.reg[0] > 0.5 && !(p.z > 0.3 && Math.abs(p.x) < 0.3)) { const u = ((p.x + p.z) * 5 + 20) % 1 - 0.5, v = (p.y * 5) % 1 - 0.5; o.lerp(C('#ffffff'), 0.85 * (1 - smooth(0.17, 0.2, Math.hypot(u, v)))); } if (p.y > 0.24) o.lerp(C(ap.accentColor), 1 - smooth(0.06, 0.065, Math.min(p.z > 0.3 && p.y < 0.76 ? 1 : Math.abs(p.x), Math.abs(p.z)))); }, parts: (b, body) => {
    const hd = body.rigid('head'), A = ap.accentColor; fangs(b, body, f.mouth, [2, 5, 6, 9], 0.045, 0.018); for (let i = 0; i < 4; i++) { const a = 0.785 + i * 1.571, s = Math.sin(a), c = Math.cos(a); strip(b.gloss, M([0, 0.99, 0]), [[0, 0, 0], [s * 0.14, 0.11, c * 0.14], [s * 0.24, 0.05, c * 0.24], [s * 0.13, 0.005, c * 0.13], [0, 0, 0]], 0.055, A, hd, { flat: 0.25, up: [c, 0, -s], rings: 30 }); } ball(b.gloss, [0, 1.025, 0], [0.065, 0.045, 0.065], A, hd); } };
});

export const HORDE_F: Record<string, Build> = {
  orugin_v2: caterpillar, almejin_v2: clam, zumbon_v2: bee, globin_v2: balloon, platillin_v2: saucer, sushin_v2: nigiri, latoncin_v2: can,
  armadin_v2: armadillo, patatin_v2: potato, tomatin_v2: tomato, babosin_v2: slug, huchin_v2: piggy, dadin_v2: dice, regalin_v2: gift,
};
