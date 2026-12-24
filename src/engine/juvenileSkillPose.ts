import * as THREE from 'three';
import type { EnemyRig } from './enemyBuilder';
import { SkillPose, skillPhase } from './skillFx';

/** Pose exagerada de la habilidad especial. Solo para rigs esculpidos (`skillRoot`), que saltan y giran enteros. */
export function poseJuvenileSkill(rig: EnemyRig, pose: SkillPose, u: number, dt: number) {
  const R = rig.skillRoot;
  if (!R) return;
  const { wind: w, hit: h } = skillPhase(u), k = 1 - Math.exp(-22 * dt);
  const to = (o: THREE.Object3D, x: number, y: number, z: number) => {
    o.rotation.x += (x - o.rotation.x) * k; o.rotation.y += (y - o.rotation.y) * k; o.rotation.z += (z - o.rotation.z) * k;
  };
  let pitch = 0, head = 0, armX = 0, armZ = 0, squash = 1 - 0.14 * w + 0.05 * h, up = 0, fwd = 0, yaw = 0, leg = 0;
  const arc = Math.sin(Math.PI * THREE.MathUtils.clamp((u - 0.18) / 0.26, 0, 1));
  switch (pose) {
    case 'roar': pitch = -0.24 * w + 0.16 * h; head = -0.2 * w - 0.12 * h; armX = 0.5 * w - 0.4 * h; armZ = 0.15 * w + 0.7 * h; break;
    case 'slam': pitch = -0.24 * w + 0.32 * h; armX = -2.5 * w - 0.8 * h; armZ = 0.15 * w; up = arc * 0.18; squash = 1 + 0.06 * w - 0.16 * h; break;
    case 'cast': pitch = -0.1 * w + 0.12 * h; armX = -1 * w - 1.5 * h; armZ = 0.6 * w + 0.15 * h; up = 0.1 * w + 0.18 * h; break;
    case 'charge': pitch = 0.12 * w + 0.34 * h; armX = 0.7 * w + 1.1 * h; armZ = 0.2; fwd = -0.35 * w + 1.5 * h; leg = 0.6 * h; break;
    case 'spin': yaw = -0.7 * w + THREE.MathUtils.smoothstep(u, 0.32, 0.86) * Math.PI * 6; armZ = 0.3 * w + 1.1 * h; up = 0.12 * h; break;
    case 'leap': pitch = -0.16 * w + 0.14 * h; armX = -2.2 * w - 0.4 * h; armZ = 0.2 * w + 0.5 * h; up = arc * 1.25; squash = 1 - 0.1 * w * (1 - arc) + 0.14 * arc - 0.24 * h * (1 - THREE.MathUtils.smoothstep(u, 0.5, 0.65)); leg = -0.3 * arc; break;
  }
  const rest = rig.armRestZ ?? 0;
  to(rig.bodyGroup, pitch, 0, 0);
  to(rig.headGroup, head, 0, Math.sin(u * 120) * 0.04 * h);
  to(rig.leftArmGroup, armX, 0, rest + armZ);
  to(rig.rightArmGroup, armX, 0, -rest - armZ);
  rig.legGroups.forEach((g, i) => { g.rotation.x += ((i % 2 ? leg : -leg) - g.rotation.x) * k; });
  const wide = 1 / Math.sqrt(squash);
  rig.bodyGroup.scale.set(wide, squash, wide);
  rig.bodyGroup.position.y *= 1 - w;
  R.position.set(0, up, fwd);
  R.rotation.y = yaw;
}

/** Devuelve al reposo lo que ninguna otra animación toca. */
export function endJuvenileSkill(rig: EnemyRig) {
  const rest = rig.armRestZ ?? 0;
  rig.skillRoot?.position.set(0, 0, 0);
  if (rig.skillRoot) {
    rig.skillRoot.rotation.y = 0;
    rig.leftArmGroup.rotation.z = rest;
    rig.rightArmGroup.rotation.z = -rest;
    rig.headGroup.rotation.set(0, 0, 0);
  }
}
