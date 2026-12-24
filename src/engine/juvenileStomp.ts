import * as THREE from 'three';
import type { StompKind } from '../data/pisables';
import type { EnemyRig } from './enemyBuilder';

const ease = THREE.MathUtils.smoothstep;
/** Pose del pisotón. El golpe llega en u = 0, y al acabar queda como lo deja: plano, metido en su concha o igual que antes. */
export function poseStomp(rig: EnemyRig, kind: StompKind, u: number, hover = 0) {
  const G = rig.skillRoot;
  if (!G) return;
  let y = 1, wide = 1, tuck = 1, wobble = 0;
  const drop = ease(u, 0, 0.35), hit = ease(u, 0, 0.14);
  if (kind === 'aplasta') { y = 1 - 0.84 * hit + 0.1 * Math.sin(Math.PI * ease(u, 0.14, 0.45)); wide = 1 + 0.42 * hit; }
  if (kind === 'caparazon') { tuck = 1 - 0.97 * ease(u, 0, 0.25); y = 1 - 0.4 * hit + 0.32 * ease(u, 0.14, 0.4); wobble = Math.sin(u * 38) * 0.16 * (1 - u) * hit; }
  if (kind === 'trampolin') { const k = Math.exp(-u * 5) * Math.cos(u * 26); y = 1 - 0.55 * k * (u > 0.96 ? (1 - u) * 25 : 1); wide = 1 / Math.sqrt(y); }
  if (kind === 'rompe') { const k = ease(u, 0.32, 0.55); y = (1 - 0.35 * hit) * (1 - 0.86 * k); wide = 1 + 0.12 * hit + 0.4 * k; wobble = Math.sin(u * 95) * 0.09 * (1 - k); }
  if (kind === 'estalla') { const k = ease(u, 0.3, 0.42); y = (1 - 0.45 * hit + 0.75 * ease(u, 0.1, 0.32)) * (1 - 0.97 * k); wide = (1 + 0.3 * hit) * (1 - 0.95 * k); }
  G.scale.set(wide, y, wide);
  G.rotation.z = wobble;
  G.position.y = -hover * (kind === 'trampolin' ? 0 : drop) * y - (kind === 'caparazon' ? 0.1 * (1 - tuck) : 0);
  for (const g of [rig.leftArmGroup, rig.rightArmGroup, ...rig.legGroups]) g.scale.setScalar(tuck);
}
export function endStomp(rig: EnemyRig) {
  rig.skillRoot?.scale.setScalar(1); rig.skillRoot?.position.setY(0); if (rig.skillRoot) rig.skillRoot.rotation.z = 0;
  for (const g of [rig.leftArmGroup, rig.rightArmGroup, ...rig.legGroups]) g.scale.setScalar(1);
}
