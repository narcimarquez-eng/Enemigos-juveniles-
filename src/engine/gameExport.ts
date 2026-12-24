import * as THREE from 'three';
import { EXTRA_CREATURE_SPECS } from '../data/extraCreatures';
import { JUVENILE_SKILLS } from '../data/juvenileSkills';
import type { EnemyConfig } from '../types/enemy';
import { type EnemyRig, buildEnemyModel } from './enemyBuilder';
import { GAME_LEVELS, type GameLevel, gamePackToGLB, packForGame } from './gamePack';
import { poseJuvenileSkill } from './juvenileSkillPose';
import { PISABLES, STOMP_SECONDS } from '../data/pisables';
import { poseStomp } from './juvenileStomp';
import { createProceduralTextures } from './textures';

const slug = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '');
const FPS = 20, TAU = Math.PI * 2;

/** Solo las esculturas V2 tienen piel continua y habilidad propia. */
export const hasGameVersion = (c: EnemyConfig) => c.appearance.archetype in JUVENILE_SKILLS;

/** Hornea en clips los movimientos que CombatSimulation calcula en vivo. Reposo y caminar cierran en bucle. */
function bakeClips(rig: EnemyRig, nodes: THREE.Object3D[], config: EnemyConfig): THREE.AnimationClip[] {
  const { bodyGroup: B, headGroup: H, rightArmGroup: R, leftArmGroup: L, legGroups, tailGroup: T, leftWingGroup: WL, rightWingGroup: WR } = rig;
  const motion = EXTRA_CREATURE_SPECS[config.appearance.archetype]?.motion, G = rig.skillRoot!;
  const rest = nodes.map((o) => ({ o, p: o.position.clone(), q: o.quaternion.clone(), s: o.scale.clone() }));
  const reset = () => rest.forEach(({ o, p, q, s }) => { o.position.copy(p); o.quaternion.copy(q); o.scale.copy(s); });
  const y0 = B.position.y, ease = THREE.MathUtils.smoothstep;
  const wings = (a: number) => { if (WL && WR) { WL.rotation.y = rest.find((x) => x.o === WL)!.o.userData.y0 - a; WR.rotation.y = WR.userData.y0 + a; } };
  if (WL && WR) { WL.userData.y0 = WL.rotation.y; WR.userData.y0 = WR.rotation.y; }

  /** `a` recorre una vuelta por paso o respiración. */
  const breathe = (a: number, move: boolean) => {
    if (motion === 'hover') B.position.y = y0 + Math.sin(a) * (move ? 0.1 : 0.14);
    else B.position.y = y0 + Math.abs(Math.sin(a)) * (motion === 'bounce' ? (move ? 0.11 : 0.05) : move ? 0.075 : 0.035);
    const q = motion === 'bounce' ? 1 + Math.sin(a) * (move ? 0.06 : 0.032) : 1;
    B.scale.set(1 / Math.sqrt(q), q, 1 / Math.sqrt(q));
    if (T) T.rotation.y = Math.sin(a) * (move ? 0.3 : 0.18);
    wings(Math.sin(a * 2) * 0.35);
  };
  const bake = (name: string, seconds: number, pose: (u: number, dt: number) => void) => {
    reset();
    const n = Math.max(2, Math.round(seconds * FPS)), sub = 4, times = new Float32Array(n + 1);
    const data = nodes.map(() => ({ p: [] as number[], q: [] as number[], s: [] as number[] }));
    for (let i = 0; i <= n; i++) {
      for (let k = i ? 1 : sub; k <= sub; k++) pose(i ? (i - 1 + k / sub) / n : 0, seconds / n / sub);
      times[i] = (i / n) * seconds;
      nodes.forEach((o, j) => {
        const d = data[j], q = o.quaternion.clone(), m = d.q.length;
        if (m && q.x * d.q[m - 4] + q.y * d.q[m - 3] + q.z * d.q[m - 2] + q.w * d.q[m - 1] < 0) q.set(-q.x, -q.y, -q.z, -q.w);
        d.p.push(...o.position.toArray()); d.q.push(...q.toArray()); d.s.push(...o.scale.toArray());
      });
    }
    reset();
    return new THREE.AnimationClip(name, seconds, nodes.flatMap((o, j) => [
      new THREE.VectorKeyframeTrack(`${o.name}.position`, times, data[j].p), new THREE.QuaternionKeyframeTrack(`${o.name}.quaternion`, times, data[j].q), new THREE.VectorKeyframeTrack(`${o.name}.scale`, times, data[j].s),
    ]));
  };

  const skill = JUVENILE_SKILLS[config.appearance.archetype]!, stomp = PISABLES[config.appearance.archetype];
  return [
    bake('Idle', 3.2, (u) => { breathe(u * TAU * 2, false); H.rotation.y = Math.sin(u * TAU) * 0.14; }),
    bake('Walk', 0.72, (u) => {
      const s = Math.sin(u * TAU); breathe(u * TAU, true);
      R.rotation.x = s * 0.28; L.rotation.x = -s * 0.28; legGroups.forEach((g, i) => (g.rotation.x = (i % 2 ? -s : s) * 0.44));
    }),
    bake('Attack', 1.1, (u) => {
      const wind = ease(u, 0, 0.38) * (1 - ease(u, 0.42, 0.52)), hit = ease(u, 0.42, 0.54) * (1 - ease(u, 0.68, 1));
      R.rotation.x = -1.42 * wind + 1.22 * hit; L.rotation.x = -0.38 * wind + 0.28 * hit; B.rotation.x = -0.16 * wind + 0.22 * hit; wings(-0.4 * wind + 0.5 * hit);
    }),
    bake('Hit', 0.5, (u) => { const k = Math.sin(Math.PI * Math.sqrt(u)); B.rotation.x = -0.3 * k; H.rotation.y = Math.sin(u * TAU * 2) * 0.25 * (1 - u); R.rotation.x = L.rotation.x = 0.5 * k; }),
    bake('Death', 1.4, (u) => { const k = ease(u, 0.15, 0.62), b = Math.sin(Math.PI * THREE.MathUtils.clamp((u - 0.62) / 0.2, 0, 1)) * 0.06; G.rotation.x = -1.5 * k + b; G.position.y = 0.26 * k + b; R.rotation.x = L.rotation.x = -0.7 * k; legGroups.forEach((g) => (g.rotation.x = -0.35 * k)); }),
    bake('SpecialSkill', skill.seconds, (u, dt) => {
      B.position.y = y0;
      if (u > 0.9) { const k = 1 - Math.exp(-14 * dt); for (const x of rest) { x.o.position.lerp(x.p, k); x.o.quaternion.slerp(x.q, k); x.o.scale.lerp(x.s, k); } } else poseJuvenileSkill(rig, skill.pose, u, dt);
    }),
    ...(stomp ? [bake('Stomped', STOMP_SECONDS, (u) => poseStomp(rig, stomp.effect, u, motion === 'hover' ? 0.38 : 0))] : []),
  ];
}

export async function packJuvenile(config: EnemyConfig, level: GameLevel) {
  if (!hasGameVersion(config)) throw new Error('La versión para juegos solo está disponible en los juveniles V2.');
  const rig = buildEnemyModel(config.appearance, createProceduralTextures(4), false);
  try {
    const all: THREE.Mesh[] = []; let skin: THREE.SkinnedMesh | null = null;
    rig.root.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh || m === rig.auraRing) return; all.push(m); if ((m as THREE.SkinnedMesh).isSkinnedMesh) skin ??= m as THREE.SkinnedMesh; });
    const skeleton = (skin as unknown as THREE.SkinnedMesh).skeleton, bones = [...skeleton.bones] as THREE.Object3D[], inverses = skeleton.boneInverses.map((m) => m.clone());
    ['root', 'body', 'head', 'arm_L', 'arm_R', 'leg_L', 'leg_R', 'tail'].forEach((n, i) => (bones[i].name = n));
    rig.root.updateMatrixWorld(true);
    const inv = rig.root.matrixWorld.clone().invert();
    [rig.leftWingGroup, rig.rightWingGroup].forEach((w, i) => { if (w) { w.name = i ? 'wing_R' : 'wing_L'; bones.push(w); inverses.push(inv.clone().multiply(w.matrixWorld).invert()); } });
    const name = slug(config.name.split(',')[0]);
    return await packForGame({ name, root: rig.root, meshes: all, bones, boneInverses: inverses, clips: bakeClips(rig, bones, config) }, level);
  } finally { rig.dispose(); }
}

export async function buildGameGLB(config: EnemyConfig, level: GameLevel) {
  const pack = await packJuvenile(config, level), data = await gamePackToGLB(pack);
  pack.dispose();
  return { data, triangles: pack.triangles, vertices: pack.vertices, draws: pack.draws, filename: `${slug(config.name.split(',')[0])}_${GAME_LEVELS[level].suffix}.glb` };
}
