import * as THREE from 'three';
import { EnemyAppearance } from '../types/enemy';
import { BuildContext, EnemyRig, buildCuteWing, buildToyShield, buildToyWeapon, trackGeo, trackMat } from './enemyBuilder';
import { JUVENILE_BONES, JuvenileBone, buildJuvenileSculpt } from './juvenileSculpts';

/**
 * Monta una escultura juvenil sobre los mismos grupos articulados que anima CombatSimulation.
 * La piel es una sola malla, así que los grupos hacen de huesos.
 * Devuelve null si el arquetipo no es una escultura V2.
 */
export function buildSculptedJuvenile(
  ctx: BuildContext,
  ap: EnemyAppearance,
  elem: { hex: string; emissive: string }
): EnemyRig | null {
  const sculpt = buildJuvenileSculpt(ap, elem.hex);
  if (!sculpt) return null;

  const root = new THREE.Group();
  const groups = {} as Record<JuvenileBone, THREE.Group>;
  for (const name of JUVENILE_BONES) groups[name] = new THREE.Group();
  const parentOf: Record<JuvenileBone, THREE.Object3D> = {
    root, body: groups.root, head: groups.body, arm_L: groups.body, arm_R: groups.body,
    leg_L: groups.root, leg_R: groups.root, tail: groups.body,
  };
  for (const name of JUVENILE_BONES) {
    parentOf[name].add(groups[name]);
    groups[name].position.set(...sculpt.joints[name]);
    if (parentOf[name] !== root) groups[name].position.sub(new THREE.Vector3(...sculpt.joints[parentOf[name] === groups.body ? 'body' : 'root']));
  }

  groups.arm_L.rotation.z = sculpt.armSculptZ;
  groups.arm_R.rotation.z = -sculpt.armSculptZ;
  root.updateMatrixWorld(true);

  // three solo lee matrixWorld de cada hueso, por eso valen los Group del rig existente
  const bones = JUVENILE_BONES.map((n) => groups[n]);
  const skeleton = new THREE.Skeleton(bones as unknown as THREE.Bone[], bones.map((b) => b.matrixWorld.clone().invert()));
  const addSkin = (geometry: THREE.BufferGeometry, material: THREE.Material) => {
    const mesh = new THREE.SkinnedMesh(trackGeo(ctx, geometry), trackMat(ctx, material, { flashable: true }));
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    root.add(mesh);
    mesh.bind(skeleton, new THREE.Matrix4());
  };
  addSkin(sculpt.body.geometry, sculpt.skin);
  for (const e of sculpt.extras) addSkin(e.geometry, e.material);

  groups.arm_L.rotation.z = sculpt.armRestZ;
  groups.arm_R.rotation.z = -sculpt.armRestZ;

  const [gx, gy, gz] = sculpt.grip;
  if (ap.weapon !== 'none') {
    const w = buildToyWeapon(ctx, ap.weapon, ap.accentColor, elem.hex, elem.emissive);
    w.scale.setScalar(sculpt.gearScale);
    w.position.set(-gx, gy, gz);
    w.rotation.set(Math.PI * 0.38, 0, 0);
    groups.arm_R.add(w);
  }
  if (ap.hasShield) {
    const sh = buildToyShield(ctx, ap.primaryColor, ap.accentColor, elem.hex);
    sh.scale.setScalar(sculpt.gearScale);
    sh.position.set(gx + 0.04, gy + 0.08, gz + 0.12);
    sh.rotation.y = 0.4;
    groups.arm_L.add(sh);
  }

  let leftWingGroup: THREE.Group | null = null;
  let rightWingGroup: THREE.Group | null = null;
  if (ap.hasWings) {
    const frame = trackMat(ctx, new THREE.MeshPhysicalMaterial({ color: ap.primaryColor, roughness: 0.45, clearcoat: 0.35 }), { flashable: true });
    const lobe = trackMat(ctx, new THREE.MeshPhysicalMaterial({ color: ap.accentColor, roughness: 0.4, clearcoat: 0.35, side: THREE.DoubleSide }), { flashable: true });
    const { y, z, scale } = sculpt.wing;
    leftWingGroup = buildCuteWing(ctx, -1, frame, lobe, scale);
    rightWingGroup = buildCuteWing(ctx, 1, frame, lobe, scale);
    leftWingGroup.position.set(-0.1, y, z);
    rightWingGroup.position.set(0.1, y, z);
    groups.body.add(leftWingGroup, rightWingGroup);
  }

  const auraGeo = trackGeo(ctx, new THREE.RingGeometry(0.95, 1.18, 36));
  auraGeo.rotateX(-Math.PI / 2);
  const auraRing = new THREE.Mesh(auraGeo, trackMat(ctx, new THREE.MeshBasicMaterial({
    color: elem.emissive, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
  })));
  auraRing.position.y = 0.038;
  root.add(auraRing);

  const haloGroup = new THREE.Group();
  groups.body.add(haloGroup);
  root.scale.setScalar(ap.scale);

  return {
    root,
    bodyGroup: groups.body,
    headGroup: groups.head,
    rightArmGroup: groups.arm_R,
    leftArmGroup: groups.arm_L,
    haloGroup,
    leftWingGroup,
    rightWingGroup,
    tailGroup: ap.hasTail ? groups.tail : null,
    legGroups: [groups.leg_R, groups.leg_L],
    neckGroups: [],
    tendrilGroups: [],
    auraRing,
    emissiveMaterials: ctx.emissiveMaterials,
    maliceVeinMaterials: ctx.maliceVeinMaterials,
    hitFlashMaterials: ctx.hitFlashMaterials,
    baseHeight: sculpt.height * ap.scale,
    skillRoot: groups.root,
    armRestZ: sculpt.armRestZ,
    dispose: () => {
      for (const g of ctx.geometries) g.dispose();
      for (const m of ctx.materials) m.dispose();
      for (const t of sculpt.textures) t.dispose();
      skeleton.dispose();
    },
  };
}
