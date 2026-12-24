import * as THREE from 'three';
import { EXTRA_CREATURE_SPECS } from '../data/extraCreatures';
import { ELEMENT_META, isCharmingArchetype } from '../data/presets';
import { EnemyAppearance, WeaponType } from '../types/enemy';
import { buildSculptedJuvenile } from './juvenileRig';
import { buildParametricCreature } from './parametricBuilder';
import { ProceduralTextureSet } from './textures';

export interface EnemyRig {
  root: THREE.Group;
  bodyGroup: THREE.Group;
  headGroup: THREE.Group;
  rightArmGroup: THREE.Group;
  leftArmGroup: THREE.Group;
  haloGroup: THREE.Group;
  leftWingGroup: THREE.Group | null;
  rightWingGroup: THREE.Group | null;
  tailGroup: THREE.Group | null;
  legGroups: THREE.Group[];
  neckGroups: THREE.Group[];
  tendrilGroups: THREE.Group[];
  auraRing: THREE.Mesh;
  emissiveMaterials: THREE.MeshStandardMaterial[];
  maliceVeinMaterials: THREE.MeshStandardMaterial[];
  hitFlashMaterials: THREE.MeshStandardMaterial[];
  baseHeight: number;
  /** Solo esculturas V2: nodo que mueve el cuerpo entero (saltos y giros) y giro Z de los brazos en reposo. */
  skillRoot?: THREE.Object3D;
  armRestZ?: number;
  dispose: () => void;
}

export interface BuildContext {
  geometries: THREE.BufferGeometry[];
  materials: THREE.Material[];
  emissiveMaterials: THREE.MeshStandardMaterial[];
  maliceVeinMaterials: THREE.MeshStandardMaterial[];
  hitFlashMaterials: THREE.MeshStandardMaterial[];
  textures: ProceduralTextureSet;
  isSoftwareGl: boolean;
}

export function trackGeo<T extends THREE.BufferGeometry>(ctx: BuildContext, geo: T): T {
  ctx.geometries.push(geo);
  return geo;
}

export function trackMat<T extends THREE.Material>(
  ctx: BuildContext,
  mat: T,
  opts?: { emissive?: boolean; maliceVein?: boolean; flashable?: boolean }
): T {
  ctx.materials.push(mat);
  if (opts?.emissive && mat instanceof THREE.MeshStandardMaterial) {
    ctx.emissiveMaterials.push(mat);
  }
  if (opts?.maliceVein && mat instanceof THREE.MeshStandardMaterial) {
    ctx.maliceVeinMaterials.push(mat);
  }
  if (opts?.flashable && mat instanceof THREE.MeshStandardMaterial) {
    ctx.hitFlashMaterials.push(mat);
  }
  return mat;
}

export function addMesh(
  parent: THREE.Object3D,
  geo: THREE.BufferGeometry,
  mat: THREE.Material,
  pos: [number, number, number] = [0, 0, 0],
  rot: [number, number, number] = [0, 0, 0],
  scale: [number, number, number] = [1, 1, 1]
) {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(pos[0], pos[1], pos[2]);
  m.rotation.set(rot[0], rot[1], rot[2]);
  m.scale.set(scale[0], scale[1], scale[2]);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}

export function addClawHand(
  ctx: BuildContext,
  parent: THREE.Object3D,
  boneMat: THREE.Material,
  pos: [number, number, number],
  scale = 1
) {
  const g = new THREE.Group();
  g.position.set(pos[0], pos[1], pos[2]);
  g.scale.setScalar(scale);
  const clawGeo = trackGeo(ctx, new THREE.ConeGeometry(0.028, 0.22, 5));
  for (let i = -1; i <= 1; i++) {
    addMesh(g, clawGeo, boneMat, [i * 0.055, -0.09, 0.04], [Math.PI * 0.82, 0, i * 0.18]);
  }
  parent.add(g);
}

export function buildDemonicWing(
  ctx: BuildContext,
  side: -1 | 1,
  boneMat: THREE.Material,
  membraneMat: THREE.Material,
  accentMat: THREE.Material,
  scale = 1.0
): THREE.Group {
  const wing = new THREE.Group();
  wing.scale.set(side * scale, scale, scale);

  // Sculpted upper bone arm + thumb claw
  const armCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(0.55, 0.42, -0.1),
    new THREE.Vector3(1.22, 0.62, -0.18),
    new THREE.Vector3(1.78, 0.22, -0.06),
  ]);
  addMesh(wing, trackGeo(ctx, new THREE.TubeGeometry(armCurve, 16, 0.052, 7, false)), accentMat);
  // Sharp hooked wing-thumb claw at apex
  addMesh(wing, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.34, 6)), boneMat, [1.22, 0.78, -0.12], [0.2, 0, -0.35]);

  // 3 radiating wing finger ribs
  const fingerTips: [number, number, number][] = [
    [1.68, -0.45, -0.08],
    [1.18, -0.78, -0.14],
    [0.64, -0.68, -0.1],
  ];
  for (const [fx, fy, fz] of fingerTips) {
    const fCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(1.18, 0.58, -0.16),
      new THREE.Vector3((1.18 + fx) * 0.52, (0.58 + fy) * 0.56 + 0.06, fz),
      new THREE.Vector3(fx, fy, fz),
    ]);
    addMesh(wing, trackGeo(ctx, new THREE.TubeGeometry(fCurve, 10, 0.028, 6, false)), boneMat);
  }

  // Scalloped bat/dragon membrane (ExtrudeGeometry for crisp edge catch-lights)
  const memShape = new THREE.Shape();
  memShape.moveTo(0.05, 0.0);
  memShape.lineTo(0.55, 0.4);
  memShape.lineTo(1.2, 0.58);
  memShape.lineTo(1.76, 0.2);
  memShape.quadraticCurveTo(1.62, -0.14, 1.66, -0.44);
  memShape.quadraticCurveTo(1.38, -0.35, 1.16, -0.76);
  memShape.quadraticCurveTo(0.86, -0.48, 0.62, -0.66);
  memShape.quadraticCurveTo(0.32, -0.34, 0.06, -0.46);
  memShape.closePath();

  const memGeo = trackGeo(
    ctx,
    new THREE.ExtrudeGeometry(memShape, {
      depth: 0.018,
      bevelEnabled: true,
      bevelThickness: 0.008,
      bevelSize: 0.008,
      bevelSegments: 1,
    })
  );
  memGeo.translate(0, 0, -0.14);
  addMesh(wing, memGeo, membraneMat);

  return wing;
}

export function buildSpikedTail(
  ctx: BuildContext,
  primaryMat: THREE.Material,
  boneMat: THREE.Material,
  emissiveMat: THREE.Material,
  lengthScale = 1.0
): THREE.Group {
  const tail = new THREE.Group();
  tail.scale.setScalar(lengthScale);

  const curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(0, -0.1, -0.55),
    new THREE.Vector3(0.08, 0.05, -1.15),
    new THREE.Vector3(-0.04, 0.34, -1.68),
  ]);
  addMesh(tail, trackGeo(ctx, new THREE.TubeGeometry(curve, 18, 0.085, 8, false)), primaryMat);

  // Dorsal bone spikes along the tail ridge
  const spikeGeo = trackGeo(ctx, new THREE.ConeGeometry(0.045, 0.24, 5));
  for (let i = 1; i <= 5; i++) {
    const t = i / 6;
    const pt = curve.getPoint(t);
    addMesh(tail, spikeGeo, boneMat, [pt.x, pt.y + 0.1, pt.z], [-0.45, 0, 0]);
  }

  // Wicked spiked tail stinger / mace tip
  const tip = curve.getPoint(1);
  addMesh(tail, trackGeo(ctx, new THREE.OctahedronGeometry(0.14, 0)), emissiveMat, [tip.x, tip.y, tip.z]);
  addMesh(tail, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.42, 5)), boneMat, [tip.x, tip.y + 0.14, tip.z - 0.18], [-1.0, 0, 0]);
  addMesh(tail, trackGeo(ctx, new THREE.ConeGeometry(0.05, 0.28, 5)), boneMat, [tip.x - 0.1, tip.y + 0.04, tip.z - 0.08], [-0.7, 0, 0.6]);
  addMesh(tail, trackGeo(ctx, new THREE.ConeGeometry(0.05, 0.28, 5)), boneMat, [tip.x + 0.1, tip.y + 0.04, tip.z - 0.08], [-0.7, 0, -0.6]);

  return tail;
}

export function buildCursedWeapon(
  ctx: BuildContext,
  weapon: WeaponType,
  accentHex: string,
  elementHex: string,
  elementEmissive: string
): THREE.Group {
  const group = new THREE.Group();
  if (weapon === 'none') return group;

  const darkSteelMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: '#252b36',
      metalness: 0.86,
      roughness: 0.26,
      bumpMap: ctx.textures.armorBump,
      bumpScale: 0.02,
      emissive: elementEmissive,
      emissiveMap: ctx.textures.maliceVeins,
      emissiveIntensity: 0.65,
    })
  );
  const edgeSteelMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: accentHex,
      metalness: 0.9,
      roughness: 0.2,
    })
  );
  const boneMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: '#dcd2c0',
      metalness: 0.08,
      roughness: 0.48,
    })
  );
  const runeMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: elementHex,
      emissive: elementEmissive,
      emissiveIntensity: 2.5,
      roughness: 0.15,
      metalness: 0.1,
    }),
    { emissive: true }
  );

  if (weapon === 'sword') {
    // Oversized serrated cursed greatsword
    addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.042, 0.048, 0.42, 8)), darkSteelMat, [0, -0.08, 0]);
    addMesh(group, trackGeo(ctx, new THREE.OctahedronGeometry(0.09, 0)), runeMat, [0, -0.32, 0]);

    // Forward-hooked demonic crossguard
    const guardCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-0.34, 0.26, 0),
      new THREE.Vector3(-0.18, 0.12, 0),
      new THREE.Vector3(0, 0.14, 0),
      new THREE.Vector3(0.18, 0.12, 0),
      new THREE.Vector3(0.34, 0.26, 0),
    ]);
    addMesh(group, trackGeo(ctx, new THREE.TubeGeometry(guardCurve, 16, 0.045, 7, false)), edgeSteelMat);

    // Jagged serrated blade shape
    const blade = new THREE.Shape();
    blade.moveTo(-0.1, 0);
    blade.lineTo(0.1, 0);
    blade.lineTo(0.14, 0.34);
    blade.lineTo(0.08, 0.42);
    blade.lineTo(0.15, 0.72);
    blade.lineTo(0.09, 0.8);
    blade.lineTo(0.14, 1.12);
    blade.lineTo(0.0, 1.48);
    blade.lineTo(-0.14, 1.12);
    blade.lineTo(-0.09, 0.8);
    blade.lineTo(-0.15, 0.72);
    blade.lineTo(-0.08, 0.42);
    blade.lineTo(-0.14, 0.34);
    blade.closePath();

    const bladeGeo = trackGeo(
      ctx,
      new THREE.ExtrudeGeometry(blade, {
        depth: 0.036,
        bevelEnabled: true,
        bevelThickness: 0.018,
        bevelSize: 0.015,
        bevelSegments: 2,
      })
    );
    bladeGeo.translate(0, 0, -0.018);
    addMesh(group, bladeGeo, darkSteelMat, [0, 0.14, 0]);
    addMesh(group, trackGeo(ctx, new THREE.BoxGeometry(0.04, 1.02, 0.08)), runeMat, [0, 0.72, 0]);
  } else if (weapon === 'axe') {
    // Massive demonic barbed twin-blade greataxe
    addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.042, 0.05, 1.62, 8)), darkSteelMat, [0, 0.45, 0]);
    addMesh(group, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.42, 5)), edgeSteelMat, [0, 1.42, 0]);
    addMesh(group, trackGeo(ctx, new THREE.OctahedronGeometry(0.12, 0)), runeMat, [0, 1.05, 0]);

    const axeBlade = new THREE.Shape();
    axeBlade.moveTo(0, -0.18);
    axeBlade.quadraticCurveTo(0.32, -0.34, 0.56, -0.48);
    axeBlade.lineTo(0.46, -0.16);
    axeBlade.lineTo(0.62, 0.05);
    axeBlade.lineTo(0.48, 0.24);
    axeBlade.lineTo(0.58, 0.52);
    axeBlade.quadraticCurveTo(0.3, 0.32, 0, 0.18);
    axeBlade.closePath();

    const headGeo = trackGeo(
      ctx,
      new THREE.ExtrudeGeometry(axeBlade, {
        depth: 0.04,
        bevelEnabled: true,
        bevelThickness: 0.018,
        bevelSize: 0.015,
        bevelSegments: 2,
      })
    );
    headGeo.translate(0, 0, -0.02);
    addMesh(group, headGeo, darkSteelMat, [0.02, 1.02, 0]);
    addMesh(group, headGeo, darkSteelMat, [-0.02, 1.02, 0], [0, Math.PI, 0]);
    addMesh(group, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.24, 5)), boneMat, [0, -0.42, 0], [Math.PI, 0, 0]);
  } else if (weapon === 'spear') {
    // Wicked halberd-scythe
    addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.036, 0.042, 1.95, 8)), darkSteelMat, [0, 0.55, 0]);
    addMesh(group, trackGeo(ctx, new THREE.OctahedronGeometry(0.095, 0)), runeMat, [0, 1.48, 0]);
    addMesh(group, trackGeo(ctx, new THREE.ConeGeometry(0.085, 0.56, 4)), edgeSteelMat, [0, 1.82, 0]);

    const scythe = new THREE.Shape();
    scythe.moveTo(0, 0.14);
    scythe.quadraticCurveTo(0.42, 0.26, 0.68, -0.18);
    scythe.quadraticCurveTo(0.36, -0.02, 0, -0.12);
    scythe.closePath();
    const scytheGeo = trackGeo(
      ctx,
      new THREE.ExtrudeGeometry(scythe, {
        depth: 0.03,
        bevelEnabled: true,
        bevelThickness: 0.012,
        bevelSize: 0.012,
        bevelSegments: 2,
      })
    );
    scytheGeo.translate(0, 0, -0.015);
    addMesh(group, scytheGeo, darkSteelMat, [0.02, 1.48, 0]);
    addMesh(group, trackGeo(ctx, new THREE.ConeGeometry(0.05, 0.34, 5)), boneMat, [-0.18, 1.48, 0], [0, 0, Math.PI * 0.5]);
  } else if (weapon === 'staff') {
    // Twisted gnarly staff crowned with 3 grasping metal talons & floating core
    const shaftCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, -0.25, 0),
      new THREE.Vector3(0.05, 0.35, 0.04),
      new THREE.Vector3(-0.06, 0.92, -0.03),
      new THREE.Vector3(0, 1.42, 0),
    ]);
    addMesh(group, trackGeo(ctx, new THREE.TubeGeometry(shaftCurve, 18, 0.04, 7, false)), darkSteelMat);
    for (let i = 0; i < 3; i++) {
      const a = (i / 3) * Math.PI * 2;
      const clawCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(Math.cos(a) * 0.04, 1.38, Math.sin(a) * 0.04),
        new THREE.Vector3(Math.cos(a) * 0.24, 1.54, Math.sin(a) * 0.24),
        new THREE.Vector3(Math.cos(a) * 0.14, 1.78, Math.sin(a) * 0.14),
      ]);
      addMesh(group, trackGeo(ctx, new THREE.TubeGeometry(clawCurve, 10, 0.026, 6, false)), edgeSteelMat);
    }
    addMesh(group, trackGeo(ctx, new THREE.OctahedronGeometry(0.14, 0)), runeMat, [0, 1.62, 0]);
  } else if (weapon === 'bow') {
    const bowCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, -0.78, -0.22),
      new THREE.Vector3(0, -0.44, 0.18),
      new THREE.Vector3(0, 0, 0.28),
      new THREE.Vector3(0, 0.44, 0.18),
      new THREE.Vector3(0, 0.78, -0.22),
    ]);
    addMesh(group, trackGeo(ctx, new THREE.TubeGeometry(bowCurve, 24, 0.042, 7, false)), boneMat, [0, 0.2, 0]);
    addMesh(group, trackGeo(ctx, new THREE.ConeGeometry(0.05, 0.28, 5)), edgeSteelMat, [0, 1.04, -0.24], [-0.4, 0, 0]);
    addMesh(group, trackGeo(ctx, new THREE.ConeGeometry(0.05, 0.28, 5)), edgeSteelMat, [0, -0.64, -0.24], [Math.PI + 0.4, 0, 0]);
    addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.01, 0.01, 1.56, 6)), runeMat, [0, 0.2, -0.22]);
    addMesh(group, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.26, 5)), runeMat, [0, 0.2, 0.42], [Math.PI / 2, 0, 0]);
  }

  return group;
}

export function buildSpikedShield(
  ctx: BuildContext,
  isMetallic: boolean,
  primaryHex: string,
  accentHex: string,
  elementEmissive: string
): THREE.Group {
  const group = new THREE.Group();
  const bodyMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: isMetallic ? primaryHex : '#2a1d1a',
      metalness: isMetallic ? 0.8 : 0.15,
      roughness: isMetallic ? 0.28 : 0.78,
      bumpMap: ctx.textures.maliceBump,
      bumpScale: 0.025,
      emissive: elementEmissive,
      emissiveMap: ctx.textures.maliceVeins,
      emissiveIntensity: 0.55,
    })
  );
  const steelMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: accentHex,
      metalness: 0.88,
      roughness: 0.22,
    })
  );
  const boneMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({ color: '#ddd2bf', roughness: 0.45, metalness: 0.06 })
  );
  const eyeMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: '#ffdf6b',
      emissive: elementEmissive,
      emissiveIntensity: 2.6,
      roughness: 0.1,
    }),
    { emissive: true }
  );

  if (isMetallic) {
    // Jagged angular dark-fantasy tower shield with spikes and glowing Malice eye
    const shape = new THREE.Shape();
    shape.moveTo(-0.42, 0.54);
    shape.lineTo(0, 0.42);
    shape.lineTo(0.42, 0.54);
    shape.lineTo(0.46, 0.04);
    shape.lineTo(0.32, -0.34);
    shape.lineTo(0, -0.64);
    shape.lineTo(-0.32, -0.34);
    shape.lineTo(-0.46, 0.04);
    shape.closePath();

    const geo = trackGeo(
      ctx,
      new THREE.ExtrudeGeometry(shape, {
        depth: 0.06,
        bevelEnabled: true,
        bevelThickness: 0.025,
        bevelSize: 0.022,
        bevelSegments: 2,
      })
    );
    geo.translate(0, 0, -0.03);
    addMesh(group, geo, bodyMat);

    // 5 protruding steel rim spikes
    const spikeGeo = trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.3, 5));
    addMesh(group, spikeGeo, steelMat, [-0.44, 0.58, 0.02], [0, 0, 0.42]);
    addMesh(group, spikeGeo, steelMat, [0.44, 0.58, 0.02], [0, 0, -0.42]);
    addMesh(group, spikeGeo, steelMat, [-0.48, 0.04, 0.04], [0, 0, 1.45]);
    addMesh(group, spikeGeo, steelMat, [0.48, 0.04, 0.04], [0, 0, -1.45]);
    addMesh(group, spikeGeo, steelMat, [0, -0.68, 0.02], [0, 0, Math.PI]);

    // Glowing Malice Eye emblem in center
    addMesh(group, trackGeo(ctx, new THREE.SphereGeometry(0.14, 12, 10)), eyeMat, [0, 0.06, 0.05], [0, 0, 0], [1.2, 0.72, 0.5]);
    addMesh(group, trackGeo(ctx, new THREE.BoxGeometry(0.032, 0.16, 0.08)), trackMat(ctx, new THREE.MeshBasicMaterial({ color: '#09090d' })), [0, 0.06, 0.11]);
  } else {
    // Savage fanged buckler
    addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.4, 0.42, 0.07, 12)), bodyMat, [0, 0, 0], [Math.PI / 2, 0, 0]);
    addMesh(group, trackGeo(ctx, new THREE.TorusGeometry(0.41, 0.038, 7, 16)), steelMat);
    addMesh(group, trackGeo(ctx, new THREE.ConeGeometry(0.12, 0.24, 6)), steelMat, [0, 0, 0.12], [Math.PI / 2, 0, 0]);
    const fangGeo = trackGeo(ctx, new THREE.ConeGeometry(0.045, 0.26, 5));
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2;
      addMesh(group, fangGeo, boneMat, [Math.cos(a) * 0.44, Math.sin(a) * 0.44, 0.03], [0, 0, a - Math.PI / 2]);
    }
  }

  return group;
}

export function buildDragonHead(
  ctx: BuildContext,
  primaryMat: THREE.Material,
  boneMat: THREE.Material,
  emissiveMat: THREE.Material,
  scale = 1.0
): THREE.Group {
  const head = new THREE.Group();
  head.scale.setScalar(scale);

  // Sculpted angular dragon cranium & snout
  addMesh(head, trackGeo(ctx, new THREE.BoxGeometry(0.32, 0.24, 0.36)), primaryMat, [0, 0.04, 0.04]);
  addMesh(head, trackGeo(ctx, new THREE.ConeGeometry(0.18, 0.44, 5)), primaryMat, [0, 0.02, 0.34], [Math.PI * 0.5, 0, 0]);
  // Lower fanged jaw slightly agape
  addMesh(head, trackGeo(ctx, new THREE.BoxGeometry(0.22, 0.08, 0.36)), primaryMat, [0, -0.1, 0.22], [0.22, 0, 0]);

  // Glowing ferocious slit eyes + angry brow ridges
  addMesh(head, trackGeo(ctx, new THREE.SphereGeometry(0.055, 8, 8)), emissiveMat, [-0.14, 0.08, 0.16]);
  addMesh(head, trackGeo(ctx, new THREE.SphereGeometry(0.055, 8, 8)), emissiveMat, [0.14, 0.08, 0.16]);
  addMesh(head, trackGeo(ctx, new THREE.BoxGeometry(0.14, 0.04, 0.18)), boneMat, [-0.14, 0.14, 0.16], [0.18, 0, -0.32]);
  addMesh(head, trackGeo(ctx, new THREE.BoxGeometry(0.14, 0.04, 0.18)), boneMat, [0.14, 0.14, 0.16], [0.18, 0, 0.32]);

  // 4 razor white fangs
  const fangGeo = trackGeo(ctx, new THREE.ConeGeometry(0.024, 0.12, 5));
  addMesh(head, fangGeo, boneMat, [-0.08, -0.05, 0.34], [Math.PI, 0, 0]);
  addMesh(head, fangGeo, boneMat, [0.08, -0.05, 0.34], [Math.PI, 0, 0]);
  addMesh(head, fangGeo, boneMat, [-0.06, -0.08, 0.3], [0.2, 0, 0]);
  addMesh(head, fangGeo, boneMat, [0.06, -0.08, 0.3], [0.2, 0, 0]);

  // Sweeping twin dragon horns
  for (const s of [-1, 1] as const) {
    const hCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(s * 0.12, 0.14, -0.02),
      new THREE.Vector3(s * 0.26, 0.32, -0.26),
      new THREE.Vector3(s * 0.32, 0.52, -0.54),
    ]);
    addMesh(head, trackGeo(ctx, new THREE.TubeGeometry(hCurve, 10, 0.036, 6, false)), boneMat);
  }

  return head;
}

export function addCuteFace(
  ctx: BuildContext,
  parent: THREE.Object3D,
  opts: {
    eyeX: number;
    eyeY: number;
    eyeZ: number;
    eyeScale?: number;
    blushY?: number;
    blushX?: number;
    browTilt?: number;
    browMat?: THREE.Material;
    showSmile?: boolean;
    singleFang?: boolean;
  }
) {
  const s = opts.eyeScale ?? 1.0;
  const scleraMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.18, metalness: 0.0 })
  );
  const pupilMat = trackMat(
    ctx,
    new THREE.MeshPhysicalMaterial({
      color: '#111827',
      roughness: 0.05,
      metalness: 0.05,
      clearcoat: 1.0,
      clearcoatRoughness: 0.03,
    })
  );
  const catchlightMat = trackMat(ctx, new THREE.MeshBasicMaterial({ color: '#ffffff' }));
  const blushMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: '#ff8fab',
      emissive: '#ff5d8f',
      emissiveIntensity: 0.18,
      roughness: 0.52,
      metalness: 0.0,
    })
  );

  const scleraGeo = trackGeo(ctx, new THREE.SphereGeometry(0.115 * s, 16, 14));
  const pupilGeo = trackGeo(ctx, new THREE.SphereGeometry(0.095 * s, 16, 14));
  const glintBigGeo = trackGeo(ctx, new THREE.SphereGeometry(0.032 * s, 10, 10));
  const glintSmallGeo = trackGeo(ctx, new THREE.SphereGeometry(0.016 * s, 8, 8));
  const blushGeo = trackGeo(ctx, new THREE.SphereGeometry(0.075 * s, 12, 10));

  for (const side of [-1, 1] as const) {
    const ex = side * opts.eyeX;
    addMesh(parent, scleraGeo, scleraMat, [ex, opts.eyeY, opts.eyeZ], [0, 0, 0], [0.95, 1.12, 0.55]);
    addMesh(parent, pupilGeo, pupilMat, [ex, opts.eyeY, opts.eyeZ + 0.025 * s], [0, 0, 0], [0.88, 1.08, 0.55]);
    // Crisp twin specular catchlights (Pixar / Link's Awakening charm!)
    addMesh(parent, glintBigGeo, catchlightMat, [ex + 0.026 * s, opts.eyeY + 0.036 * s, opts.eyeZ + 0.074 * s]);
    addMesh(parent, glintSmallGeo, catchlightMat, [ex - 0.024 * s, opts.eyeY - 0.028 * s, opts.eyeZ + 0.074 * s]);

    // Soft rosy blush cheeks
    const bx = side * (opts.blushX ?? opts.eyeX + 0.09 * s);
    const by = opts.blushY ?? opts.eyeY - 0.11 * s;
    addMesh(parent, blushGeo, blushMat, [bx, by, opts.eyeZ - 0.015 * s], [0, 0, 0], [1.25, 0.68, 0.4]);

    if (opts.browTilt !== undefined && opts.browMat) {
      addMesh(
        parent,
        trackGeo(ctx, new THREE.CapsuleGeometry(0.022 * s, 0.1 * s, 6, 8)),
        opts.browMat,
        [ex, opts.eyeY + 0.145 * s, opts.eyeZ + 0.03 * s],
        [0, 0, Math.PI / 2 + side * opts.browTilt]
      );
    }
  }

  if (opts.showSmile) {
    const smileCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-0.08 * s, opts.eyeY - 0.11 * s, opts.eyeZ + 0.04 * s),
      new THREE.Vector3(0, opts.eyeY - 0.155 * s, opts.eyeZ + 0.065 * s),
      new THREE.Vector3(0.08 * s, opts.eyeY - 0.11 * s, opts.eyeZ + 0.04 * s),
    ]);
    addMesh(parent, trackGeo(ctx, new THREE.TubeGeometry(smileCurve, 12, 0.018 * s, 8, false)), pupilMat);
    if (opts.singleFang) {
      addMesh(
        parent,
        trackGeo(ctx, new THREE.ConeGeometry(0.024 * s, 0.068 * s, 8)),
        scleraMat,
        [0.038 * s, opts.eyeY - 0.145 * s, opts.eyeZ + 0.06 * s],
        [Math.PI, 0, 0]
      );
    }
  }
}

export function buildCuteWing(
  ctx: BuildContext,
  side: -1 | 1,
  frameMat: THREE.Material,
  lobeMat: THREE.Material,
  scale = 1.0
): THREE.Group {
  const wing = new THREE.Group();
  wing.scale.set(side * scale, scale, scale);

  const shape = new THREE.Shape();
  shape.moveTo(0.0, 0.0);
  shape.quadraticCurveTo(0.28, 0.44, 0.72, 0.48);
  shape.quadraticCurveTo(1.06, 0.46, 1.02, 0.14);
  shape.quadraticCurveTo(0.98, -0.06, 0.76, -0.1);
  shape.quadraticCurveTo(0.84, -0.3, 0.56, -0.34);
  shape.quadraticCurveTo(0.32, -0.38, 0.04, -0.22);
  shape.closePath();

  const geo = trackGeo(
    ctx,
    new THREE.ExtrudeGeometry(shape, {
      depth: 0.045,
      bevelEnabled: true,
      bevelThickness: 0.025,
      bevelSize: 0.025,
      bevelSegments: 3,
    })
  );
  geo.translate(0, 0, -0.022);
  addMesh(wing, geo, lobeMat);

  const rimCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0.0, 0.02, 0),
    new THREE.Vector3(0.4, 0.36, 0),
    new THREE.Vector3(0.88, 0.36, 0),
  ]);
  addMesh(wing, trackGeo(ctx, new THREE.TubeGeometry(rimCurve, 12, 0.042, 8, false)), frameMat);
  return wing;
}

export function buildFeatheredWing(
  ctx: BuildContext,
  side: -1 | 1,
  primaryMat: THREE.Material,
  secondaryMat: THREE.Material,
  accentMat: THREE.Material,
  scale = 1.0
): THREE.Group {
  const wing = new THREE.Group();
  wing.scale.set(side * scale, scale, scale);

  const armCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(0.48, 0.32, -0.06),
    new THREE.Vector3(1.12, 0.44, -0.1),
  ]);
  addMesh(wing, trackGeo(ctx, new THREE.TubeGeometry(armCurve, 14, 0.055, 8, false)), accentMat);

  // Layered aerodynamic primary flight feathers
  const featherGeo = trackGeo(ctx, new THREE.CapsuleGeometry(0.075, 0.68, 6, 10));
  for (let i = 0; i < 6; i++) {
    const t = i / 5;
    const fx = 0.22 + t * 0.96;
    const fy = 0.16 + Math.sin(t * Math.PI) * 0.2 - t * 0.12;
    const rotZ = -0.35 - t * 0.78;
    const fScaleY = 0.72 + t * 0.58;
    addMesh(
      wing,
      featherGeo,
      i % 2 === 0 ? primaryMat : secondaryMat,
      [fx, fy - 0.18, -0.06],
      [0, 0, rotZ],
      [0.85, fScaleY, 0.32]
    );
  }
  return wing;
}

export function buildCuteTail(
  ctx: BuildContext,
  bodyMat: THREE.Material,
  tipMat: THREE.Material,
  lengthScale = 1.0
): THREE.Group {
  const tail = new THREE.Group();
  tail.scale.setScalar(lengthScale);

  const curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(0, -0.05, -0.36),
    new THREE.Vector3(0, 0.06, -0.76),
    new THREE.Vector3(0, 0.28, -1.04),
  ]);
  addMesh(tail, trackGeo(ctx, new THREE.TubeGeometry(curve, 16, 0.12, 12, false)), bodyMat);

  // Cute puffy heart/spade cushion tip
  const tip = curve.getPoint(1);
  addMesh(tail, trackGeo(ctx, new THREE.SphereGeometry(0.15, 14, 12)), tipMat, [tip.x, tip.y + 0.04, tip.z - 0.06], [0, 0, 0], [1.1, 0.9, 1.2]);
  addMesh(tail, trackGeo(ctx, new THREE.SphereGeometry(0.1, 12, 10)), tipMat, [tip.x - 0.08, tip.y + 0.02, tip.z + 0.02]);
  addMesh(tail, trackGeo(ctx, new THREE.SphereGeometry(0.1, 12, 10)), tipMat, [tip.x + 0.08, tip.y + 0.02, tip.z + 0.02]);
  return tail;
}

export function buildToyWeapon(
  ctx: BuildContext,
  weapon: WeaponType,
  accentHex: string,
  elementHex: string,
  elementEmissive: string
): THREE.Group {
  const group = new THREE.Group();
  if (weapon === 'none') return group;

  const toyBladeMat = trackMat(
    ctx,
    new THREE.MeshPhysicalMaterial({
      color: '#e2e8f0',
      metalness: 0.45,
      roughness: 0.18,
      clearcoat: 0.9,
      clearcoatRoughness: 0.1,
    })
  );
  const goldMat = trackMat(
    ctx,
    new THREE.MeshPhysicalMaterial({
      color: accentHex,
      metalness: 0.35,
      roughness: 0.22,
      clearcoat: 0.85,
    })
  );
  const woodMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({ color: '#b45309', roughness: 0.58, metalness: 0.05 })
  );
  const gemMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: elementHex,
      emissive: elementEmissive,
      emissiveIntensity: 1.6,
      roughness: 0.15,
    }),
    { emissive: true }
  );

  if (weapon === 'sword') {
    // Chunky glossy Link's Awakening style hero sword!
    addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.05, 0.055, 0.34, 12)), woodMat, [0, -0.04, 0]);
    addMesh(group, trackGeo(ctx, new THREE.SphereGeometry(0.085, 12, 10)), goldMat, [0, -0.22, 0]);
    addMesh(group, trackGeo(ctx, new THREE.CapsuleGeometry(0.052, 0.34, 8, 12)), goldMat, [0, 0.15, 0], [0, 0, Math.PI / 2]);
    addMesh(group, trackGeo(ctx, new THREE.SphereGeometry(0.072, 12, 10)), gemMat, [0, 0.15, 0.05]);
    addMesh(group, trackGeo(ctx, new THREE.CapsuleGeometry(0.095, 0.72, 8, 14)), toyBladeMat, [0, 0.62, 0], [0, 0, 0], [1.15, 1, 0.42]);
  } else if (weapon === 'axe') {
    addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.05, 0.055, 1.15, 12)), woodMat, [0, 0.38, 0]);
    addMesh(group, trackGeo(ctx, new THREE.SphereGeometry(0.11, 12, 10)), goldMat, [0, 0.96, 0]);
    addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.26, 0.26, 0.09, 16)), toyBladeMat, [0.2, 0.85, 0], [Math.PI / 2, 0, 0], [1, 1, 1.25]);
    addMesh(group, trackGeo(ctx, new THREE.SphereGeometry(0.08, 10, 10)), gemMat, [0, 0.85, 0.08]);
  } else if (weapon === 'spear') {
    addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.045, 0.05, 1.45, 12)), woodMat, [0, 0.45, 0]);
    addMesh(group, trackGeo(ctx, new THREE.TorusGeometry(0.075, 0.025, 8, 14)), goldMat, [0, 1.15, 0], [Math.PI / 2, 0, 0]);
    addMesh(group, trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.42, 12)), toyBladeMat, [0, 1.38, 0]);
  } else if (weapon === 'staff') {
    addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.048, 0.054, 1.32, 12)), woodMat, [0, 0.42, 0]);
    addMesh(group, trackGeo(ctx, new THREE.TorusGeometry(0.18, 0.04, 10, 18)), goldMat, [0, 1.22, 0]);
    addMesh(group, trackGeo(ctx, new THREE.OctahedronGeometry(0.14, 0)), gemMat, [0, 1.22, 0]);
  } else if (weapon === 'bow') {
    const bowCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, -0.58, -0.14),
      new THREE.Vector3(0, -0.32, 0.16),
      new THREE.Vector3(0, 0, 0.24),
      new THREE.Vector3(0, 0.32, 0.16),
      new THREE.Vector3(0, 0.58, -0.14),
    ]);
    addMesh(group, trackGeo(ctx, new THREE.TubeGeometry(bowCurve, 20, 0.052, 10, false)), woodMat, [0, 0.2, 0]);
    addMesh(group, trackGeo(ctx, new THREE.SphereGeometry(0.07, 10, 10)), goldMat, [0, 0.78, -0.14]);
    addMesh(group, trackGeo(ctx, new THREE.SphereGeometry(0.07, 10, 10)), goldMat, [0, -0.38, -0.14]);
    addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.012, 0.012, 1.16, 6)), gemMat, [0, 0.2, -0.14]);
  }
  return group;
}

export function buildToyShield(
  ctx: BuildContext,
  primaryHex: string,
  accentHex: string,
  elementHex: string
): THREE.Group {
  const group = new THREE.Group();
  const shieldMat = trackMat(
    ctx,
    new THREE.MeshPhysicalMaterial({
      color: primaryHex,
      roughness: 0.24,
      metalness: 0.12,
      clearcoat: 0.85,
      clearcoatRoughness: 0.12,
    })
  );
  const rimMat = trackMat(
    ctx,
    new THREE.MeshPhysicalMaterial({
      color: accentHex,
      roughness: 0.22,
      metalness: 0.35,
      clearcoat: 0.85,
    })
  );
  const emblemMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: elementHex,
      emissive: elementHex,
      emissiveIntensity: 0.65,
      roughness: 0.2,
    })
  );
  addMesh(group, trackGeo(ctx, new THREE.CylinderGeometry(0.38, 0.38, 0.08, 22)), shieldMat, [0, 0, 0], [Math.PI / 2, 0, 0]);
  addMesh(group, trackGeo(ctx, new THREE.TorusGeometry(0.38, 0.052, 10, 24)), rimMat);
  addMesh(group, trackGeo(ctx, new THREE.SphereGeometry(0.14, 14, 12)), emblemMat, [0, 0, 0.04], [0, 0, 0], [1, 1, 0.45]);
  return group;
}

export function buildEnemyModel(
  appearance: EnemyAppearance,
  textures: ProceduralTextureSet,
  isSoftwareGl: boolean
): EnemyRig {
  const ctx: BuildContext = {
    geometries: [],
    materials: [],
    emissiveMaterials: [],
    maliceVeinMaterials: [],
    hitFlashMaterials: [],
    textures,
    isSoftwareGl,
  };

  const elem = ELEMENT_META[appearance.element];
  const sculpted = buildSculptedJuvenile(ctx, appearance, elem);
  if (sculpted) return sculpted;

  const isCharming = isCharmingArchetype(appearance.archetype);
  const corruptionNorm = THREE.MathUtils.clamp((appearance.corruption ?? (isCharming ? 0 : 75)) / 100, 0, 1);

  const root = new THREE.Group();
  const bodyGroup = new THREE.Group();
  const headGroup = new THREE.Group();
  const rightArmGroup = new THREE.Group();
  const leftArmGroup = new THREE.Group();
  const haloGroup = new THREE.Group();
  const legGroups: THREE.Group[] = [];
  const neckGroups: THREE.Group[] = [];
  const tendrilGroups: THREE.Group[] = [];

  root.add(bodyGroup);
  bodyGroup.add(headGroup, rightArmGroup, leftArmGroup, haloGroup);

  // Adaptive PBR materials: glossy clay/vinyl diorama quality for charming style, obsidian/Malice for dark fantasy
  const primaryMat = trackMat(
    ctx,
    isCharming
      ? new THREE.MeshPhysicalMaterial({
          color: appearance.primaryColor,
          roughness: 0.28,
          metalness: 0.04,
          clearcoat: 0.72,
          clearcoatRoughness: 0.16,
          emissive: new THREE.Color(elem.emissive),
          emissiveMap: textures.maliceVeins,
          emissiveIntensity: corruptionNorm * 1.6,
        })
      : new THREE.MeshStandardMaterial({
          color: appearance.primaryColor,
          roughness: appearance.archetype === 'darknut' ? 0.34 : 0.62,
          metalness:
            appearance.archetype === 'darknut'
              ? 0.78
              : appearance.archetype === 'sentinel'
                ? 0.45
                : 0.22,
          bumpMap: textures.maliceBump,
          bumpScale: 0.042,
          emissive: new THREE.Color(elem.emissive),
          emissiveMap: textures.maliceVeins,
          emissiveIntensity: corruptionNorm * 1.9,
        }),
    { maliceVein: true, flashable: true }
  );

  const secondaryMat = trackMat(
    ctx,
    isCharming
      ? new THREE.MeshStandardMaterial({
          color: appearance.secondaryColor,
          roughness: 0.56,
          metalness: 0.02,
        })
      : new THREE.MeshStandardMaterial({
          color: appearance.secondaryColor,
          roughness: 0.78,
          metalness: 0.16,
          bumpMap: textures.armorBump,
          bumpScale: 0.02,
        }),
    { flashable: true }
  );

  const accentMat = trackMat(
    ctx,
    isCharming
      ? new THREE.MeshPhysicalMaterial({
          color: appearance.accentColor,
          roughness: 0.22,
          metalness: 0.24,
          clearcoat: 0.82,
          clearcoatRoughness: 0.12,
        })
      : new THREE.MeshStandardMaterial({
          color: appearance.accentColor,
          roughness: 0.24,
          metalness: 0.86,
          bumpMap: textures.armorBump,
          bumpScale: 0.015,
        }),
    { flashable: true }
  );

  const boneMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: isCharming ? '#fff8eb' : '#ddd3c0',
      roughness: isCharming ? 0.3 : 0.44,
      metalness: 0.04,
    })
  );

  const emissiveMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: elem.hex,
      emissive: elem.emissive,
      emissiveIntensity: isCharming ? 1.85 : 2.4,
      roughness: 0.14,
      metalness: 0.1,
    }),
    { emissive: true }
  );

  const wingMembraneMat = trackMat(
    ctx,
    isCharming
      ? new THREE.MeshPhysicalMaterial({
          color: appearance.accentColor,
          roughness: 0.26,
          metalness: 0.06,
          clearcoat: 0.7,
          side: THREE.DoubleSide,
          emissive: new THREE.Color(elem.emissive),
          emissiveMap: textures.maliceVeins,
          emissiveIntensity: corruptionNorm * 1.2,
        })
      : new THREE.MeshStandardMaterial({
          color: appearance.secondaryColor,
          roughness: 0.62,
          metalness: 0.15,
          side: THREE.DoubleSide,
          emissive: new THREE.Color(elem.emissive),
          emissiveMap: textures.maliceVeins,
          emissiveIntensity: corruptionNorm * 1.5,
        }),
    { maliceVein: true }
  );

  let baseHeight = 2.2;
  let wingAnchorY = 1.5;
  let wingAnchorZ = -0.36;
  let wingScale = 1.0;
  let tailAnchorY = 0.85;
  let tailAnchorZ = -0.38;
  let tailScale = 1.0;

  if (appearance.archetype === 'darknut') {
    baseHeight = 2.4;
    wingAnchorY = 1.56;
    wingAnchorZ = -0.44;
    tailAnchorY = 0.84;
    tailAnchorZ = -0.42;

    // Articulated armored legs with sharp knee spikes & sabatons
    for (const s of [-1, 1] as const) {
      const leg = new THREE.Group();
      leg.position.set(s * 0.27, 0.84, 0);
      addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.15, 0.18, 0.76, 8)), primaryMat, [0, -0.38, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.22, 5)), accentMat, [0, -0.32, 0.22], [Math.PI * 0.42, 0, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.BoxGeometry(0.26, 0.16, 0.38)), accentMat, [0, -0.76, 0.06]);
      addMesh(leg, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.2, 4)), boneMat, [0, -0.78, 0.28], [Math.PI * 0.5, 0, 0]);
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Angular armored tassets & jagged belt
    addMesh(bodyGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.42, 0.58, 0.42, 6)), secondaryMat, [0, 0.84, 0]);
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2;
      addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.32, 4)), accentMat, [Math.cos(a) * 0.48, 0.7, Math.sin(a) * 0.48], [Math.PI, 0, 0]);
    }

    // Broad V-tapered obsidian cuirass + glowing cracked chest core
    const torsoPts = [
      new THREE.Vector2(0.32, 0),
      new THREE.Vector2(0.48, 0.36),
      new THREE.Vector2(0.62, 0.74),
      new THREE.Vector2(0.4, 0.9),
      new THREE.Vector2(0, 0.9),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(torsoPts, 8)), primaryMat, [0, 0.92, 0]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.15, 0)), emissiveMat, [0, 1.48, 0.54], [0, 0, 0], [0.85, 1.35, 0.65]);

    // Dorsal spine blades along back
    for (let i = 0; i < 3; i++) {
      addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.34, 4)), boneMat, [0, 1.15 + i * 0.24, -0.46], [-0.9, 0, 0]);
    }

    // Shredded tattered 3-panel war cape
    for (const cx of [-0.28, 0, 0.28]) {
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.ConeGeometry(0.24, 1.35, 4)),
        secondaryMat,
        [cx, 0.95, -0.48],
        [Math.PI + 0.18, 0, cx * 0.25]
      );
    }

    // Fierce horned skull-visor greathelm
    headGroup.position.set(0, 1.82, 0.04);
    addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.24, 0.3, 0.48, 6)), primaryMat, [0, 0.24, 0]);
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.28, 0.3, 6)), primaryMat, [0, 0.6, 0]);
    // Glowing fierce slanted eyes + vertical visor slit
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.13, 0.045, 0.08)), emissiveMat, [-0.1, 0.28, 0.26], [0, 0, -0.26]);
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.13, 0.045, 0.08)), emissiveMat, [0.1, 0.28, 0.26], [0, 0, 0.26]);
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.05, 0.2, 0.08)), emissiveMat, [0, 0.16, 0.26]);
    // Jaw grille spikes
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.032, 0.16, 4)), boneMat, [-0.1, 0.05, 0.28], [Math.PI * 0.85, 0, 0]);
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.032, 0.16, 4)), boneMat, [0.1, 0.05, 0.28], [Math.PI * 0.85, 0, 0]);

    if (appearance.hasCrest) {
      for (const s of [-1, 1] as const) {
        const horn = new THREE.CatmullRomCurve3([
          new THREE.Vector3(s * 0.2, 0.4, 0),
          new THREE.Vector3(s * 0.52, 0.54, 0.1),
          new THREE.Vector3(s * 0.64, 0.94, 0.28),
          new THREE.Vector3(s * 0.48, 1.18, 0.22),
        ]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(horn, 14, 0.052, 7, false)), boneMat);
      }
    }

    // Massive spiked demonic pauldrons + clawed arms
    rightArmGroup.position.set(-0.66, 1.62, 0);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.3, 8, 8, 0, Math.PI * 2, 0, Math.PI * 0.65)), accentMat, [0, 0.06, 0]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.44, 5)), boneMat, [-0.22, 0.26, 0], [0, 0, 0.58]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.05, 0.34, 5)), boneMat, [-0.1, 0.32, -0.14], [-0.45, 0, 0.25]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.12, 0.11, 0.64, 8)), primaryMat, [-0.04, -0.32, 0.08], [0.32, 0, 0.12]);
    addClawHand(ctx, rightArmGroup, boneMat, [-0.08, -0.62, 0.22], 1.1);

    leftArmGroup.position.set(0.66, 1.62, 0);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.3, 8, 8, 0, Math.PI * 2, 0, Math.PI * 0.65)), accentMat, [0, 0.06, 0]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.44, 5)), boneMat, [0.22, 0.26, 0], [0, 0, -0.58]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.12, 0.11, 0.64, 8)), primaryMat, [0.04, -0.32, 0.12], [0.36, 0, -0.12]);
    addClawHand(ctx, leftArmGroup, boneMat, [0.08, -0.62, 0.25], 1.1);

    const weapon = buildCursedWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
    weapon.position.set(-0.08, -0.56, 0.26);
    weapon.rotation.set(Math.PI * 0.38, 0, 0);
    rightArmGroup.add(weapon);

    if (appearance.hasShield) {
      const shield = buildSpikedShield(ctx, true, appearance.primaryColor, appearance.accentColor, elem.emissive);
      shield.position.set(0.2, -0.36, 0.36);
      shield.rotation.set(0, 0.42, 0);
      leftArmGroup.add(shield);
    }
  } else if (appearance.archetype === 'bokoblin') {
    baseHeight = 1.9;
    wingAnchorY = 1.18;
    wingAnchorZ = -0.32;
    wingScale = 0.82;
    tailAnchorY = 0.66;
    tailAnchorZ = -0.3;
    tailScale = 0.85;

    // Predatory bent legs with sharp clawed feet
    for (const s of [-1, 1] as const) {
      const leg = new THREE.Group();
      leg.position.set(s * 0.22, 0.62, 0);
      addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.1, 0.085, 0.6, 8)), primaryMat, [0, -0.3, 0.04], [0.16, 0, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.BoxGeometry(0.18, 0.1, 0.26)), secondaryMat, [0, -0.57, 0.08]);
      addMesh(leg, trackGeo(ctx, new THREE.ConeGeometry(0.032, 0.16, 4)), boneMat, [-0.05, -0.58, 0.24], [Math.PI * 0.5, 0, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.ConeGeometry(0.032, 0.16, 4)), boneMat, [0.05, -0.58, 0.24], [Math.PI * 0.5, 0, 0]);
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Ragged loincloth & bone-spiked belt
    addMesh(bodyGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.32, 0.4, 0.32, 8)), secondaryMat, [0, 0.64, 0]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.36, 4)), secondaryMat, [0, 0.45, 0.34], [Math.PI, 0, 0]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.08, 0)), boneMat, [0, 0.68, 0.34]);

    // Hunched sinewy torso + protruding dorsal bone spines
    addMesh(bodyGroup, trackGeo(ctx, new THREE.DodecahedronGeometry(0.42, 1)), primaryMat, [0, 1.0, 0.06], [0.22, 0, 0], [1.0, 1.08, 0.92]);
    for (let i = 0; i < 4; i++) {
      addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.28, 5)), boneMat, [0, 0.85 + i * 0.18, -0.34], [-0.95, 0, 0]);
    }

    // Snarling goblin-demon head with jaw, 4 white fangs & giant TotK blade-horn
    headGroup.position.set(0, 1.36, 0.2);
    addMesh(headGroup, trackGeo(ctx, new THREE.DodecahedronGeometry(0.29, 1)), primaryMat, [0, 0.16, 0]);
    // Heavy snout + open lower jaw
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.24, 0.14, 0.24)), primaryMat, [0, 0.09, 0.24]);
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.2, 0.07, 0.22)), primaryMat, [0, -0.02, 0.22], [0.28, 0, 0]);
    // 4 sharp white fangs
    const fangGeo = trackGeo(ctx, new THREE.ConeGeometry(0.028, 0.12, 4));
    addMesh(headGroup, fangGeo, boneMat, [-0.08, 0.02, 0.34], [Math.PI, 0, 0]);
    addMesh(headGroup, fangGeo, boneMat, [0.08, 0.02, 0.34], [Math.PI, 0, 0]);
    addMesh(headGroup, fangGeo, boneMat, [-0.07, 0.01, 0.31], [0.15, 0, 0]);
    addMesh(headGroup, fangGeo, boneMat, [0.07, 0.01, 0.31], [0.15, 0, 0]);
    // Glowing fierce slanted eyes
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.11, 0.045, 0.06)), emissiveMat, [-0.11, 0.22, 0.24], [0, 0, -0.28]);
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.11, 0.045, 0.06)), emissiveMat, [0.11, 0.22, 0.24], [0, 0, 0.28]);
    // Jagged torn ears
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.1, 0.46, 5)), primaryMat, [-0.36, 0.24, -0.04], [-0.15, 0, 1.15]);
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.1, 0.46, 5)), primaryMat, [0.36, 0.24, -0.04], [-0.15, 0, -1.15]);

    if (appearance.hasCrest) {
      // Iconic Tears of the Kingdom massive curved Silver/Boss Bokoblin horn-blade!
      const totkHorn = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0.34, 0.04),
        new THREE.Vector3(0, 0.68, 0.22),
        new THREE.Vector3(0, 0.94, 0.08),
        new THREE.Vector3(0, 0.98, -0.22),
      ]);
      addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(totkHorn, 16, 0.068, 7, false)), accentMat);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.32, 4)), emissiveMat, [0, 0.96, -0.34], [-Math.PI * 0.55, 0, 0]);
    }

    // Clawed muscular arms with shoulder spikes
    rightArmGroup.position.set(-0.46, 1.16, 0.06);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.24, 5)), boneMat, [-0.12, 0.14, 0], [0, 0, 0.55]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.095, 0.08, 0.62, 8)), primaryMat, [-0.06, -0.26, 0.1], [0.42, 0, 0.18]);
    addClawHand(ctx, rightArmGroup, boneMat, [-0.1, -0.54, 0.26], 0.95);

    leftArmGroup.position.set(0.46, 1.16, 0.06);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.24, 5)), boneMat, [0.12, 0.14, 0], [0, 0, -0.55]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.095, 0.08, 0.62, 8)), primaryMat, [0.06, -0.26, 0.12], [0.45, 0, -0.18]);
    addClawHand(ctx, leftArmGroup, boneMat, [0.1, -0.54, 0.28], 0.95);

    const weapon = buildCursedWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
    weapon.position.set(-0.1, -0.48, 0.3);
    weapon.rotation.set(Math.PI * 0.4, 0, 0);
    rightArmGroup.add(weapon);

    if (appearance.hasShield) {
      const shield = buildSpikedShield(ctx, false, appearance.primaryColor, appearance.accentColor, elem.emissive);
      shield.position.set(0.16, -0.32, 0.32);
      shield.rotation.set(0, 0.36, 0);
      leftArmGroup.add(shield);
    }
  } else if (appearance.archetype === 'sentinel') {
    baseHeight = 2.25;
    wingAnchorY = 1.48;
    wingAnchorZ = -0.45;
    tailAnchorY = 0.72;
    tailAnchorZ = -0.55;

    // 6 Articulated Arachnid Metal Legs with Claws & Glowing Knees
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2 + Math.PI / 6;
      const leg = new THREE.Group();
      leg.position.set(Math.cos(a) * 0.42, 0.78, Math.sin(a) * 0.42);
      leg.rotation.y = -a;

      const lCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0, 0),
        new THREE.Vector3(0.45, 0.24, 0),
        new THREE.Vector3(0.76, -0.35, 0),
        new THREE.Vector3(0.68, -0.76, 0),
      ]);
      addMesh(leg, trackGeo(ctx, new THREE.TubeGeometry(lCurve, 14, 0.065, 7, false)), secondaryMat);
      addMesh(leg, trackGeo(ctx, new THREE.OctahedronGeometry(0.11, 0)), emissiveMat, [0.45, 0.24, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.26, 5)), accentMat, [0.68, -0.68, 0], [0, 0, Math.PI]);
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Cracked obsidian guardian chassis veined with Malice
    const bodyPts = [
      new THREE.Vector2(0.0, 0.48),
      new THREE.Vector2(0.64, 0.56),
      new THREE.Vector2(0.7, 0.84),
      new THREE.Vector2(0.5, 1.06),
      new THREE.Vector2(0.58, 1.28),
      new THREE.Vector2(0.42, 1.48),
      new THREE.Vector2(0.0, 1.52),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(bodyPts, 8)), primaryMat);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.62, 0.036, 7, 16)), emissiveMat, [0, 0.86, 0], [Math.PI / 2, 0, 0]);

    // Ring of aggressive armor spikes around rim
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.34, 4)), accentMat, [Math.cos(a) * 0.56, 1.28, Math.sin(a) * 0.56], [Math.sin(a) * 0.55, 0, -Math.cos(a) * 0.55]);
    }

    // 4 Writhing Malice Tendrils erupting from the back
    for (let i = 0; i < 4; i++) {
      const tGroup = new THREE.Group();
      const spread = (i - 1.5) * 0.24;
      tGroup.position.set(spread, 1.15 + (i % 2) * 0.16, -0.45);
      const tCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0, 0),
        new THREE.Vector3(spread * 1.1, 0.36, -0.32),
        new THREE.Vector3(spread * 1.8, 0.72, -0.18),
        new THREE.Vector3(spread * 1.4, 0.96, 0.1),
      ]);
      addMesh(tGroup, trackGeo(ctx, new THREE.TubeGeometry(tCurve, 14, 0.048, 6, false)), primaryMat);
      addMesh(tGroup, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.24, 5)), emissiveMat, [spread * 1.4, 1.05, 0.16], [0.55, 0, 0]);
      bodyGroup.add(tGroup);
      tendrilGroups.push(tGroup);
    }

    // Armored turret head with piercing glowing eye & menacing angular brow plates
    headGroup.position.set(0, 1.5, 0);
    addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.36, 0.44, 0.44, 8)), primaryMat, [0, 0.22, 0]);
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.36, 0.28, 8)), accentMat, [0, 0.56, 0]);
    addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.17, 0.04, 8, 16)), accentMat, [0, 0.22, 0.4]);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.145, 14, 12)), emissiveMat, [0, 0.22, 0.38]);
    // Dark slit pupil + angry armored brow
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.04, 0.22, 0.06)), trackMat(ctx, new THREE.MeshBasicMaterial({ color: '#09090d' })), [0, 0.22, 0.51]);
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.42, 0.07, 0.14)), accentMat, [0, 0.36, 0.42], [0.22, 0, 0]);

    if (appearance.hasCrest) {
      haloGroup.position.set(0, 1.78, -0.35);
      addMesh(haloGroup, trackGeo(ctx, new THREE.TorusGeometry(0.7, 0.032, 7, 20)), accentMat);
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        addMesh(haloGroup, trackGeo(ctx, new THREE.ConeGeometry(0.065, 0.3, 4)), emissiveMat, [Math.cos(a) * 0.78, Math.sin(a) * 0.78, 0], [0, 0, a - Math.PI / 2]);
      }
    }

    if (appearance.weapon !== 'none') {
      rightArmGroup.position.set(-0.68, 1.2, 0.15);
      const weapon = buildCursedWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      weapon.rotation.set(Math.PI * 0.42, 0, 0);
      rightArmGroup.add(weapon);
    }
  } else if (appearance.archetype === 'wizzrobe') {
    baseHeight = 2.45;
    wingAnchorY = 1.56;
    wingAnchorZ = -0.34;
    wingScale = 0.96;
    tailAnchorY = 0.75;
    tailAnchorZ = -0.35;

    // Tall ominous tattered spectral robe + floating jagged shroud flaps
    const cloakPts = [
      new THREE.Vector2(0.58, 0.22),
      new THREE.Vector2(0.4, 0.76),
      new THREE.Vector2(0.3, 1.4),
      new THREE.Vector2(0.46, 1.7),
      new THREE.Vector2(0.2, 1.82),
      new THREE.Vector2(0, 1.82),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(cloakPts, 10)), primaryMat);
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2;
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.ConeGeometry(0.18, 0.62, 4)),
        secondaryMat,
        [Math.cos(a) * 0.48, 0.26, Math.sin(a) * 0.48],
        [Math.PI + 0.12, -a, 0]
      );
    }
    // Thorny iron mantle collar
    addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.42, 0.055, 7, 14)), accentMat, [0, 1.7, 0], [Math.PI / 2, 0, 0]);
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2;
      addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.05, 0.3, 4)), boneMat, [Math.cos(a) * 0.45, 1.86, Math.sin(a) * 0.45], [Math.sin(a) * 0.4, 0, -Math.cos(a) * 0.4]);
    }

    // Grim horned skull-mask with 3 glowing eyes inside shadow hood
    headGroup.position.set(0, 1.78, 0.04);
    const voidMat = trackMat(ctx, new THREE.MeshStandardMaterial({ color: '#07080c', roughness: 0.95 }));
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.24, 10, 10)), voidMat, [0, 0.2, 0.06]);
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.4, 0.84, 8)), primaryMat, [0, 0.48, -0.06], [-0.24, 0, 0]);
    // Sharp pale skull mask plate
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.18, 0.34, 5)), boneMat, [0, 0.18, 0.22], [Math.PI, 0, 0]);
    // 3 glowing triad eyes!
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.045, 8, 8)), emissiveMat, [-0.09, 0.22, 0.28]);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.045, 8, 8)), emissiveMat, [0.09, 0.22, 0.28]);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.052, 8, 8)), emissiveMat, [0, 0.31, 0.27]);

    if (appearance.hasCrest) {
      for (const s of [-1, 1] as const) {
        const hCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(s * 0.16, 0.36, 0.02),
          new THREE.Vector3(s * 0.42, 0.56, -0.14),
          new THREE.Vector3(s * 0.5, 0.86, -0.34),
        ]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(hCurve, 12, 0.04, 6, false)), boneMat);
      }

      haloGroup.position.set(0, 1.35, 0);
      for (let i = 0; i < 4; i++) {
        const a = (i / 4) * Math.PI * 2;
        addMesh(haloGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.11, 0)), emissiveMat, [Math.cos(a) * 0.88, Math.sin(a * 2) * 0.15, Math.sin(a) * 0.88]);
      }
    }

    // Elongated clawed skeletal arms
    rightArmGroup.position.set(-0.5, 1.56, 0.04);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.2, 0.68, 7)), secondaryMat, [-0.06, -0.26, 0.14], [0.55, 0, 0.22]);
    addClawHand(ctx, rightArmGroup, boneMat, [-0.14, -0.58, 0.34], 1.25);

    leftArmGroup.position.set(0.5, 1.56, 0.04);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.2, 0.68, 7)), secondaryMat, [0.06, -0.26, 0.16], [0.6, 0, -0.22]);
    addClawHand(ctx, leftArmGroup, boneMat, [0.14, -0.58, 0.36], 1.25);

    const weapon = buildCursedWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
    weapon.position.set(-0.1, -0.34, 0.3);
    weapon.rotation.set(Math.PI * 0.14, 0, 0);
    rightArmGroup.add(weapon);

    if (appearance.hasShield) {
      const shield = buildSpikedShield(ctx, true, appearance.secondaryColor, appearance.accentColor, elem.emissive);
      shield.scale.setScalar(0.8);
      shield.position.set(0.14, -0.28, 0.34);
      leftArmGroup.add(shield);
    }
  } else if (appearance.archetype === 'chuchu') {
    baseHeight = 1.65;
    wingAnchorY = 0.88;
    wingAnchorZ = -0.52;
    wingScale = 0.78;
    tailAnchorY = 0.28;
    tailAnchorZ = -0.68;
    tailScale = 0.85;

    // Dark Malice-veined gelatinous gloom ooze dome
    const gloomMat = trackMat(
      ctx,
      new THREE.MeshPhysicalMaterial({
        color: appearance.primaryColor,
        roughness: 0.14,
        metalness: 0.1,
        clearcoat: 1.0,
        clearcoatRoughness: 0.08,
        transmission: isSoftwareGl ? 0 : 0.42,
        thickness: 1.4,
        ior: 1.45,
        transparent: true,
        opacity: isSoftwareGl ? 0.86 : 0.94,
        emissive: new THREE.Color(elem.emissive),
        emissiveMap: textures.maliceVeins,
        emissiveIntensity: corruptionNorm * 2.1,
      }),
      { maliceVein: true }
    );

    const blobPts = [
      new THREE.Vector2(0.0, 0.0),
      new THREE.Vector2(0.84, 0.02),
      new THREE.Vector2(0.8, 0.34),
      new THREE.Vector2(0.68, 0.78),
      new THREE.Vector2(0.45, 1.18),
      new THREE.Vector2(0.16, 1.38),
      new THREE.Vector2(0.0, 1.44),
    ];
    const outerBlob = addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(blobPts, 18)), gloomMat);
    outerBlob.renderOrder = 2;

    // Blazing internal Malice crystal core
    addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.32, 0)), emissiveMat, [0, 0.58, 0]);

    // Huge glaring Abyssal Cyclops Eye with vertical black slit pupil & angry brow!
    headGroup.position.set(0, 0.74, 0.56);
    const scleraMat = trackMat(ctx, new THREE.MeshStandardMaterial({ color: '#ffe57f', emissive: '#f59e0b', emissiveIntensity: 0.8, roughness: 0.15 }));
    const slitMat = trackMat(ctx, new THREE.MeshBasicMaterial({ color: '#07070b' }));
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.24, 14, 12)), scleraMat, [0, 0.02, 0], [0, 0, 0], [1.18, 0.92, 0.65]);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.15, 12, 10)), emissiveMat, [0, 0.02, 0.09], [0, 0, 0], [0.95, 0.95, 0.45]);
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.045, 0.28, 0.08)), slitMat, [0, 0.02, 0.14]);
    // Angry dark brow ridge
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.3, 0.08, 0.16)), secondaryMat, [-0.14, 0.2, 0.04], [0, 0, -0.35]);
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.3, 0.08, 0.16)), secondaryMat, [0.14, 0.2, 0.04], [0, 0, 0.35]);

    // Ring of razor fangs jutting from the front mouth maw
    const fangGeo = trackGeo(ctx, new THREE.ConeGeometry(0.045, 0.22, 5));
    for (let i = -2; i <= 2; i++) {
      addMesh(bodyGroup, fangGeo, boneMat, [i * 0.13, 0.28, 0.74 - Math.abs(i) * 0.05], [0.35, 0, -i * 0.1]);
    }

    // 4 Writhing Gloom Tentacles around the base
    for (let i = 0; i < 4; i++) {
      const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
      const tGroup = new THREE.Group();
      tGroup.position.set(Math.cos(a) * 0.66, 0.14, Math.sin(a) * 0.66);
      tGroup.rotation.y = -a;
      const tCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0, 0),
        new THREE.Vector3(0.32, 0.22, 0.06),
        new THREE.Vector3(0.56, 0.48, -0.06),
        new THREE.Vector3(0.46, 0.74, 0),
      ]);
      addMesh(tGroup, trackGeo(ctx, new THREE.TubeGeometry(tCurve, 12, 0.058, 6, false)), primaryMat);
      addMesh(tGroup, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.2, 5)), emissiveMat, [0.46, 0.82, 0]);
      bodyGroup.add(tGroup);
      tendrilGroups.push(tGroup);
    }

    if (appearance.hasCrest) {
      // Jagged crystal-spike crown
      haloGroup.position.set(0, 1.32, 0);
      for (let i = 0; i < 7; i++) {
        const a = (i / 7) * Math.PI * 2;
        addMesh(
          haloGroup,
          trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.44, 4)),
          emissiveMat,
          [Math.cos(a) * 0.28, 0.12, Math.sin(a) * 0.28],
          [Math.sin(a) * 0.48, 0, -Math.cos(a) * 0.48]
        );
      }
    }

    if (appearance.weapon !== 'none') {
      rightArmGroup.position.set(-0.75, 0.72, 0.15);
      const weapon = buildCursedWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      weapon.rotation.set(Math.PI * 0.35, 0, 0);
      rightArmGroup.add(weapon);
    }
  } else if (appearance.archetype === 'lynel') {
    // BOSS 1: Centauro del Cataclismo (Quadruped Armored Lion-Demon Centaur)
    baseHeight = 2.75;
    wingAnchorY = 1.88;
    wingAnchorZ = -0.18;
    wingScale = 1.18;
    tailAnchorY = 1.08;
    tailAnchorZ = -0.96;
    tailScale = 1.15;

    // Muscular armored equine lower body
    addMesh(bodyGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.48, 0.54, 1.48, 10)), primaryMat, [0, 1.02, -0.22], [Math.PI / 2, 0, 0]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.5, 10, 10)), primaryMat, [0, 1.02, -0.88]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.52, 10, 10)), primaryMat, [0, 1.06, 0.42]);
    // Armored saddle plates on flanks
    addMesh(bodyGroup, trackGeo(ctx, new THREE.BoxGeometry(1.08, 0.38, 0.85)), secondaryMat, [0, 1.12, -0.25]);

    // 4 Articulated Quadruped Legs with knee spikes & armored cloven hooves
    const legOffsets: [number, number][] = [
      [-0.42, 0.48],
      [0.42, 0.48],
      [-0.42, -0.86],
      [0.42, -0.86],
    ];
    for (const [lx, lz] of legOffsets) {
      const leg = new THREE.Group();
      leg.position.set(lx, 0.94, lz);
      addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.14, 0.12, 0.52, 8)), primaryMat, [0, -0.24, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.11, 0.13, 0.44, 8)), secondaryMat, [0, -0.66, 0.02]);
      addMesh(leg, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.24, 4)), boneMat, [0, -0.44, 0.16], [Math.PI * 0.45, 0, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.14, 0.18, 0.16, 6)), accentMat, [0, -0.86, 0.04]);
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Towering humanoid armored upper centaur torso
    const upperPts = [
      new THREE.Vector2(0.36, 0),
      new THREE.Vector2(0.52, 0.34),
      new THREE.Vector2(0.68, 0.72),
      new THREE.Vector2(0.42, 0.9),
      new THREE.Vector2(0, 0.9),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(upperPts, 8)), primaryMat, [0, 1.24, 0.38]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.16, 0)), emissiveMat, [0, 1.78, 0.94], [0, 0, 0], [1.0, 1.25, 0.65]);

    // Fierce spiky flaming/barbed lion mane around shoulders & back
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      const isEmber = i % 2 === 0;
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.ConeGeometry(0.12, 0.52, 5)),
        isEmber ? secondaryMat : emissiveMat,
        [Math.cos(a) * 0.52, 2.08, 0.38 + Math.sin(a) * 0.42],
        [Math.sin(a) * 0.65, 0, -Math.cos(a) * 0.65]
      );
    }

    // Snarling Lion-Demon Head with massive curved twin ram/demon horns
    headGroup.position.set(0, 2.18, 0.48);
    addMesh(headGroup, trackGeo(ctx, new THREE.DodecahedronGeometry(0.34, 1)), primaryMat, [0, 0.18, 0]);
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.28, 0.18, 0.3)), primaryMat, [0, 0.08, 0.26]);
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.24, 0.08, 0.26)), primaryMat, [0, -0.05, 0.24], [0.28, 0, 0]);
    // Glowing fierce beast eyes + 4 large fangs
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.12, 0.05, 0.06)), emissiveMat, [-0.12, 0.24, 0.28], [0, 0, -0.3]);
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.12, 0.05, 0.06)), emissiveMat, [0.12, 0.24, 0.28], [0, 0, 0.3]);
    const fangGeo = trackGeo(ctx, new THREE.ConeGeometry(0.032, 0.15, 4));
    addMesh(headGroup, fangGeo, boneMat, [-0.09, 0.0, 0.39], [Math.PI, 0, 0]);
    addMesh(headGroup, fangGeo, boneMat, [0.09, 0.0, 0.39], [Math.PI, 0, 0]);
    addMesh(headGroup, fangGeo, boneMat, [-0.08, -0.02, 0.35], [0.15, 0, 0]);
    addMesh(headGroup, fangGeo, boneMat, [0.08, -0.02, 0.35], [0.15, 0, 0]);

    if (appearance.hasCrest) {
      // Colossal sweeping Lynel demon horns
      for (const s of [-1, 1] as const) {
        const hCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(s * 0.2, 0.32, 0.04),
          new THREE.Vector3(s * 0.62, 0.42, 0.08),
          new THREE.Vector3(s * 0.84, 0.78, 0.22),
          new THREE.Vector3(s * 0.66, 1.12, 0.36),
        ]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(hCurve, 16, 0.068, 7, false)), boneMat);
      }
    }

    // Huge muscular armored arms
    rightArmGroup.position.set(-0.74, 1.94, 0.4);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 8, 8)), accentMat, [0, 0.04, 0]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.07, 0.42, 5)), boneMat, [-0.24, 0.24, 0], [0, 0, 0.65]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.14, 0.12, 0.76, 8)), primaryMat, [-0.06, -0.36, 0.12], [0.35, 0, 0.14]);
    addClawHand(ctx, rightArmGroup, boneMat, [-0.1, -0.72, 0.28], 1.25);

    leftArmGroup.position.set(0.74, 1.94, 0.4);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 8, 8)), accentMat, [0, 0.04, 0]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.07, 0.42, 5)), boneMat, [0.24, 0.24, 0], [0, 0, -0.65]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.14, 0.12, 0.76, 8)), primaryMat, [0.06, -0.36, 0.14], [0.38, 0, -0.14]);
    addClawHand(ctx, leftArmGroup, boneMat, [0.1, -0.72, 0.3], 1.25);

    const weapon = buildCursedWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
    weapon.scale.setScalar(1.22);
    weapon.position.set(-0.1, -0.66, 0.32);
    weapon.rotation.set(Math.PI * 0.38, 0, 0);
    rightArmGroup.add(weapon);

    if (appearance.hasShield) {
      const shield = buildSpikedShield(ctx, true, appearance.primaryColor, appearance.accentColor, elem.emissive);
      shield.scale.setScalar(1.12);
      shield.position.set(0.22, -0.44, 0.42);
      shield.rotation.set(0, 0.4, 0);
      leftArmGroup.add(shield);
    }
  } else if (appearance.archetype === 'gleeok') {
    // BOSS 2: Gleeok del Abismo (Three-Headed Winged Abyssal Dragon!)
    baseHeight = 3.0;
    wingAnchorY = 1.66;
    wingAnchorZ = -0.22;
    wingScale = 1.48;
    tailAnchorY = 0.88;
    tailAnchorZ = -0.68;
    tailScale = 1.4;

    // Grounded powerful clawed dragon legs
    for (const s of [-1, 1] as const) {
      const leg = new THREE.Group();
      leg.position.set(s * 0.48, 0.92, -0.1);
      addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.19, 0.14, 0.56, 8)), primaryMat, [0, -0.25, -0.05], [-0.2, 0, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.13, 0.15, 0.48, 8)), secondaryMat, [0, -0.66, 0.04], [0.22, 0, 0]);
      for (const tx of [-0.11, 0, 0.11]) {
        addMesh(leg, trackGeo(ctx, new THREE.ConeGeometry(0.05, 0.3, 5)), boneMat, [tx, -0.86, 0.24], [Math.PI * 0.52, 0, 0]);
      }
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    const dragonPts = [
      new THREE.Vector2(0.0, 0.42),
      new THREE.Vector2(0.56, 0.58),
      new THREE.Vector2(0.68, 1.1),
      new THREE.Vector2(0.62, 1.56),
      new THREE.Vector2(0.36, 1.84),
      new THREE.Vector2(0.0, 1.88),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(dragonPts, 9)), primaryMat, [0, 0, -0.08], [0.22, 0, 0]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.26, 0)), emissiveMat, [0, 1.32, 0.56], [0, 0, 0], [0.95, 1.3, 0.65]);
    for (let i = 0; i < 4; i++) {
      addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.085, 0.42, 4)), boneMat, [0, 0.85 + i * 0.28, -0.62 + i * 0.06], [-0.85, 0, 0]);
    }

    const neckConfigs: { x: number; spreadX: number; height: number; zReach: number }[] = [
      { x: -0.34, spreadX: -0.78, height: 1.12, zReach: 0.58 },
      { x: 0.0, spreadX: 0.0, height: 1.38, zReach: 0.68 },
      { x: 0.34, spreadX: 0.78, height: 1.12, zReach: 0.58 },
    ];
    for (const nc of neckConfigs) {
      const neck = new THREE.Group();
      neck.position.set(nc.x, 1.66, 0.2);

      const nCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0, 0),
        new THREE.Vector3(nc.spreadX * 0.48, nc.height * 0.42, nc.zReach * 0.32),
        new THREE.Vector3(nc.spreadX * 0.88, nc.height * 0.78, nc.zReach * 0.68),
        new THREE.Vector3(nc.spreadX, nc.height, nc.zReach),
      ]);
      addMesh(neck, trackGeo(ctx, new THREE.TubeGeometry(nCurve, 16, 0.13, 8, false)), primaryMat);

      for (let s = 1; s <= 4; s++) {
        const pt = nCurve.getPoint(s / 5);
        addMesh(neck, trackGeo(ctx, new THREE.ConeGeometry(0.045, 0.22, 4)), boneMat, [pt.x, pt.y + 0.1, pt.z - 0.08], [-0.6, 0, 0]);
      }

      const endPt = nCurve.getPoint(1);
      const dHead = buildDragonHead(ctx, primaryMat, boneMat, emissiveMat, nc.x === 0 ? 1.15 : 0.96);
      dHead.position.copy(endPt);
      dHead.rotation.y = nc.spreadX * 0.22;
      neck.add(dHead);

      bodyGroup.add(neck);
      neckGroups.push(neck);
    }

    if (appearance.hasCrest) {
      haloGroup.position.set(0, 2.35, -0.3);
      addMesh(haloGroup, trackGeo(ctx, new THREE.TorusGeometry(0.95, 0.035, 7, 24)), emissiveMat);
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        addMesh(haloGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.11, 0)), boneMat, [Math.cos(a) * 0.95, Math.sin(a) * 0.95, 0]);
      }
    }

    if (appearance.weapon !== 'none') {
      rightArmGroup.position.set(-0.76, 1.45, 0.25);
      const weapon = buildCursedWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      weapon.rotation.set(Math.PI * 0.35, 0, 0);
      rightArmGroup.add(weapon);
    }
  } else if (appearance.archetype === 'puffy_dragon') {
    // CHARMING 1: Dragón Bombón (Chubby Pixar/Nintendo Collectible Baby Dragon!)
    baseHeight = 2.05;
    wingAnchorY = 1.16;
    wingAnchorZ = -0.34;
    wingScale = 0.96;
    tailAnchorY = 0.56;
    tailAnchorZ = -0.5;
    tailScale = 1.05;

    // Chunky stompy dino legs with cute cream toe beans
    for (const s of [-1, 1] as const) {
      const leg = new THREE.Group();
      leg.position.set(s * 0.34, 0.48, 0.02);
      addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.17, 0.22, 10, 14)), primaryMat, [0, -0.2, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.21, 16, 12)), primaryMat, [0, -0.38, 0.08], [0, 0, 0], [1.0, 0.65, 1.3]);
      for (const tx of [-0.09, 0, 0.09]) {
        addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.055, 10, 10)), boneMat, [tx, -0.42, 0.3]);
      }
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Plump pear-shaped glossy vinyl torso + soft cream ribbed belly
    const pearPts = [
      new THREE.Vector2(0.0, 0.28),
      new THREE.Vector2(0.54, 0.38),
      new THREE.Vector2(0.64, 0.72),
      new THREE.Vector2(0.56, 1.08),
      new THREE.Vector2(0.38, 1.34),
      new THREE.Vector2(0.0, 1.42),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(pearPts, 24)), primaryMat);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.46, 20, 16)), secondaryMat, [0, 0.78, 0.24], [0, 0, 0], [0.95, 1.08, 0.68]);
    // Cute horizontal cream belly stripes
    for (let i = 0; i < 3; i++) {
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.TorusGeometry(0.36 - i * 0.04, 0.024, 8, 18, Math.PI * 0.62)),
        accentMat,
        [0, 0.62 + i * 0.18, 0.26],
        [Math.PI / 2, 0, -Math.PI * 0.81]
      );
    }

    // Adorable oversized round chibi dragon head
    headGroup.position.set(0, 1.38, 0.1);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.46, 24, 20)), primaryMat, [0, 0.32, 0], [0, 0, 0], [1.08, 0.96, 1.02]);
    // Plump cute rounded snout + nostrils + sweet smile
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.28, 18, 14)), primaryMat, [0, 0.22, 0.36], [0, 0, 0], [1.18, 0.78, 0.95]);
    const nostrilMat = trackMat(ctx, new THREE.MeshStandardMaterial({ color: '#1e293b', roughness: 0.4 }));
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.036, 10, 8)), nostrilMat, [-0.09, 0.28, 0.58]);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.036, 10, 8)), nostrilMat, [0.09, 0.28, 0.58]);
    // Cute rounded baby smile fangs
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.034, 0.08, 10)), boneMat, [-0.1, 0.1, 0.52], [Math.PI, 0, 0]);
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.034, 0.08, 10)), boneMat, [0.1, 0.1, 0.52], [Math.PI, 0, 0]);

    addCuteFace(ctx, headGroup, {
      eyeX: 0.22,
      eyeY: 0.42,
      eyeZ: 0.36,
      eyeScale: 1.15,
      blushX: 0.33,
      blushY: 0.28,
      browTilt: 0.14,
      browMat: accentMat,
    });

    if (appearance.hasCrest) {
      // Cute rounded golden baby dragon horns + scalloped pastel crest plates!
      for (const s of [-1, 1] as const) {
        const hCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(s * 0.2, 0.66, -0.02),
          new THREE.Vector3(s * 0.34, 0.86, -0.1),
          new THREE.Vector3(s * 0.38, 1.0, -0.18),
        ]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(hCurve, 12, 0.068, 10, false)), secondaryMat);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.072, 12, 10)), secondaryMat, [s * 0.38, 1.0, -0.18]);
      }
      // Cute dorsal ridge scallops on head & back
      for (let i = 0; i < 4; i++) {
        addMesh(
          bodyGroup,
          trackGeo(ctx, new THREE.SphereGeometry(0.11 - i * 0.01, 12, 10)),
          accentMat,
          [0, 1.56 - i * 0.24, -0.34 - i * 0.08],
          [0, 0, 0],
          [0.55, 1.0, 1.1]
        );
      }
    }

    // Stubby adorable chibi dragon arms
    rightArmGroup.position.set(-0.5, 1.12, 0.14);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.24, 10, 12)), primaryMat, [-0.06, -0.12, 0.08], [0.45, 0, 0.38]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.12, 12, 10)), boneMat, [-0.14, -0.24, 0.18]);

    leftArmGroup.position.set(0.5, 1.12, 0.14);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.24, 10, 12)), primaryMat, [0.06, -0.12, 0.08], [0.45, 0, -0.38]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.12, 12, 10)), boneMat, [0.14, -0.24, 0.18]);

    if (appearance.weapon !== 'none') {
      const w = buildToyWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      w.position.set(-0.14, -0.24, 0.24);
      w.rotation.set(Math.PI * 0.35, 0, 0);
      rightArmGroup.add(w);
    }
    if (appearance.hasShield) {
      const sh = buildToyShield(ctx, appearance.primaryColor, appearance.accentColor, elem.hex);
      sh.position.set(0.22, -0.22, 0.28);
      sh.rotation.set(0, 0.38, 0);
      leftArmGroup.add(sh);
    }
  } else if (appearance.archetype === 'shroom_knight') {
    // CHARMING 2: Seta Caballera (Link's Awakening / Mario Glossy Ceramic Toadstool Knight!)
    baseHeight = 1.9;
    wingAnchorY = 0.96;
    wingAnchorZ = -0.36;
    wingScale = 0.84;
    tailAnchorY = 0.48;
    tailAnchorZ = -0.38;
    tailScale = 0.85;

    // Bouncy stubby glossy toy knight boots
    for (const s of [-1, 1] as const) {
      const leg = new THREE.Group();
      leg.position.set(s * 0.24, 0.42, 0);
      addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.12, 0.18, 10, 12)), secondaryMat, [0, -0.16, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.17, 14, 12)), accentMat, [0, -0.32, 0.08], [0, 0, 0], [1.0, 0.72, 1.32]);
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Creamy plump mushroom stem torso + shiny royal belt & golden buckle
    const stemPts = [
      new THREE.Vector2(0.0, 0.28),
      new THREE.Vector2(0.46, 0.36),
      new THREE.Vector2(0.5, 0.68),
      new THREE.Vector2(0.42, 1.06),
      new THREE.Vector2(0.36, 1.24),
      new THREE.Vector2(0.0, 1.26),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(stemPts, 24)), secondaryMat);
    // Cute adventurer belt + golden star-like buckle
    addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.48, 0.055, 10, 24)), primaryMat, [0, 0.6, 0], [Math.PI / 2, 0, 0]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.BoxGeometry(0.18, 0.16, 0.08)), accentMat, [0, 0.6, 0.48]);

    // Expressive adorable face peeking right under the mushroom cap
    headGroup.position.set(0, 1.05, 0);
    addCuteFace(ctx, headGroup, {
      eyeX: 0.17,
      eyeY: -0.06,
      eyeZ: 0.39,
      eyeScale: 1.08,
      blushX: 0.28,
      blushY: -0.16,
      browTilt: -0.22, // Determined brave little knight brows!
      browMat: primaryMat,
      showSmile: true,
    });

    // Iconic oversized glossy Toadstool Cap with embossed cream polka-dots!
    const capPts = [
      new THREE.Vector2(0.32, 0.02),
      new THREE.Vector2(0.84, 0.08),
      new THREE.Vector2(0.92, 0.32),
      new THREE.Vector2(0.78, 0.62),
      new THREE.Vector2(0.46, 0.84),
      new THREE.Vector2(0.0, 0.92),
    ];
    addMesh(headGroup, trackGeo(ctx, new THREE.LatheGeometry(capPts, 28)), primaryMat, [0, 0.08, 0]);
    // Smooth creamy underside gills plate
    addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.76, 0.4, 0.1, 24)), boneMat, [0, 0.1, 0]);

    // 7 Glossy embossed white polka dots around the mushroom dome
    const dotGeo = trackGeo(ctx, new THREE.SphereGeometry(0.16, 14, 12));
    addMesh(headGroup, dotGeo, boneMat, [0, 0.96, 0], [0, 0, 0], [1.15, 0.42, 1.15]);
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2 + 0.3;
      addMesh(
        headGroup,
        dotGeo,
        boneMat,
        [Math.cos(a) * 0.72, 0.46, Math.sin(a) * 0.72],
        [Math.sin(a) * 0.95, 0, -Math.cos(a) * 0.95],
        [1.05, 0.38, 1.05]
      );
    }

    if (appearance.hasCrest) {
      // Adorable tilted golden miniature toy crown on top of the mushroom cap!
      const crown = new THREE.Group();
      crown.position.set(0.12, 1.0, 0.08);
      crown.rotation.set(0.12, 0, -0.18);
      addMesh(crown, trackGeo(ctx, new THREE.CylinderGeometry(0.22, 0.18, 0.2, 12)), accentMat);
      for (let i = 0; i < 5; i++) {
        const a = (i / 5) * Math.PI * 2;
        addMesh(crown, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.18, 8)), accentMat, [Math.cos(a) * 0.18, 0.16, Math.sin(a) * 0.18]);
        addMesh(crown, trackGeo(ctx, new THREE.SphereGeometry(0.036, 8, 8)), emissiveMat, [Math.cos(a) * 0.18, 0.26, Math.sin(a) * 0.18]);
      }
      headGroup.add(crown);
    }

    // Chunky mitten knight arms
    rightArmGroup.position.set(-0.5, 0.88, 0.06);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.1, 0.22, 8, 12)), secondaryMat, [-0.06, -0.14, 0.08], [0.4, 0, 0.25]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.13, 14, 12)), accentMat, [-0.1, -0.28, 0.16]);

    leftArmGroup.position.set(0.5, 0.88, 0.06);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.1, 0.22, 8, 12)), secondaryMat, [0.06, -0.14, 0.08], [0.4, 0, -0.25]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.13, 14, 12)), accentMat, [0.1, -0.28, 0.16]);

    if (appearance.weapon !== 'none') {
      const w = buildToyWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      w.position.set(-0.1, -0.26, 0.24);
      w.rotation.set(Math.PI * 0.36, 0, 0);
      rightArmGroup.add(w);
    }
    if (appearance.hasShield) {
      const sh = buildToyShield(ctx, appearance.primaryColor, appearance.accentColor, elem.hex);
      sh.position.set(0.22, -0.22, 0.28);
      sh.rotation.set(0, 0.4, 0);
      leftArmGroup.add(sh);
    }
  } else if (appearance.archetype === 'deku_sprout') {
    // CHARMING 3: Brote Deku (Joyful Korok / Deku Scrub Toy Figurine!)
    baseHeight = 1.78;
    wingAnchorY = 0.88;
    wingAnchorZ = -0.34;
    wingScale = 0.82;
    tailAnchorY = 0.42;
    tailAnchorZ = -0.36;
    tailScale = 0.8;

    // Stubby rounded wooden acorn feet
    for (const s of [-1, 1] as const) {
      const leg = new THREE.Group();
      leg.position.set(s * 0.22, 0.38, 0);
      addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.14, 8, 12)), secondaryMat, [0, -0.14, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.15, 14, 12)), secondaryMat, [0, -0.28, 0.06], [0, 0, 0], [1, 0.65, 1.25]);
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Plump wooden seed-acorn body + lush overlapping leaf collar skirt
    const acornPts = [
      new THREE.Vector2(0.0, 0.22),
      new THREE.Vector2(0.42, 0.34),
      new THREE.Vector2(0.46, 0.64),
      new THREE.Vector2(0.36, 0.92),
      new THREE.Vector2(0.0, 0.98),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(acornPts, 22)), secondaryMat);
    // 8 lush glossy leaf petals forming a joyful skirt/collar
    const leafGeo = trackGeo(ctx, new THREE.SphereGeometry(0.22, 14, 10));
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      addMesh(
        bodyGroup,
        leafGeo,
        primaryMat,
        [Math.cos(a) * 0.4, 0.74, Math.sin(a) * 0.4],
        [Math.sin(a) * 0.5, -a, -Math.cos(a) * 0.5],
        [1.15, 0.28, 0.72]
      );
    }

    // Oversized round wooden head with iconic Deku trumpet snout & sparkling eyes
    headGroup.position.set(0, 0.92, 0);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.44, 24, 20)), secondaryMat, [0, 0.36, 0]);
    // Cute flared Deku trumpet mouth
    const snoutPts = [
      new THREE.Vector2(0.12, 0.0),
      new THREE.Vector2(0.11, 0.14),
      new THREE.Vector2(0.18, 0.28),
      new THREE.Vector2(0.14, 0.28),
      new THREE.Vector2(0.08, 0.12),
    ];
    addMesh(headGroup, trackGeo(ctx, new THREE.LatheGeometry(snoutPts, 18)), secondaryMat, [0, 0.25, 0.34], [Math.PI / 2, 0, 0]);
    addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.16, 0.035, 10, 18)), accentMat, [0, 0.25, 0.61]);
    addMesh(headGroup, trackGeo(ctx, new THREE.CircleGeometry(0.13, 14)), trackMat(ctx, new THREE.MeshBasicMaterial({ color: '#1e1b18' })), [0, 0.25, 0.58]);

    addCuteFace(ctx, headGroup, {
      eyeX: 0.19,
      eyeY: 0.45,
      eyeZ: 0.36,
      eyeScale: 1.15,
      blushX: 0.31,
      blushY: 0.32,
    });

    if (appearance.hasCrest) {
      // Spinning/bobbing lush daisy flower + twin sprout leaves on top!
      haloGroup.position.set(0, 1.72, 0);
      addMesh(haloGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.045, 0.055, 0.24, 10)), primaryMat, [0, -0.02, 0]);
      addMesh(haloGroup, trackGeo(ctx, new THREE.SphereGeometry(0.15, 14, 12)), accentMat, [0, 0.14, 0], [0, 0, 0], [1, 0.55, 1]);
      const petalGeo = trackGeo(ctx, new THREE.SphereGeometry(0.16, 12, 10));
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        addMesh(
          haloGroup,
          petalGeo,
          i % 2 === 0 ? primaryMat : boneMat,
          [Math.cos(a) * 0.26, 0.14, Math.sin(a) * 0.26],
          [0, -a, 0],
          [1.2, 0.35, 0.72]
        );
      }
    }

    // Cute leaf-paddle arms
    rightArmGroup.position.set(-0.46, 0.78, 0.06);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.16, 14, 10)), primaryMat, [-0.14, -0.1, 0.1], [0.3, 0, 0.45], [1.4, 0.45, 0.85]);

    leftArmGroup.position.set(0.46, 0.78, 0.06);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.16, 14, 10)), primaryMat, [0.14, -0.1, 0.1], [0.3, 0, -0.45], [1.4, 0.45, 0.85]);

    if (appearance.weapon !== 'none') {
      const w = buildToyWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      w.position.set(-0.22, -0.14, 0.2);
      w.rotation.set(Math.PI * 0.38, 0, 0);
      rightArmGroup.add(w);
    }
    if (appearance.hasShield) {
      const sh = buildToyShield(ctx, appearance.primaryColor, appearance.accentColor, elem.hex);
      sh.position.set(0.24, -0.14, 0.24);
      sh.rotation.set(0, 0.4, 0);
      leftArmGroup.add(sh);
    }
  } else if (appearance.archetype === 'octorok_plush') {
    // CHARMING 4: Pulpito Octorok (Candy-Gloss Link's Awakening Diorama Octopus!)
    baseHeight = 1.55;
    wingAnchorY = 0.88;
    wingAnchorZ = -0.5;
    wingScale = 0.82;
    tailAnchorY = 0.44;
    tailAnchorZ = -0.58;
    tailScale = 0.8;

    // 6 Bouncy Curled Octopus Tentacles with adorable cream suction-cup dots!
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2 + Math.PI / 6;
      const leg = new THREE.Group();
      leg.position.set(Math.cos(a) * 0.44, 0.36, Math.sin(a) * 0.44);
      leg.rotation.y = -a;

      const tCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0, 0),
        new THREE.Vector3(0.24, -0.14, 0),
        new THREE.Vector3(0.46, -0.22, 0),
        new THREE.Vector3(0.62, -0.06, 0),
      ]);
      addMesh(leg, trackGeo(ctx, new THREE.TubeGeometry(tCurve, 14, 0.105, 10, false)), primaryMat);
      addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.11, 12, 10)), primaryMat, [0.62, -0.06, 0]);
      // Little cream suction cups along underside
      addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.048, 8, 8)), secondaryMat, [0.24, -0.22, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.045, 8, 8)), secondaryMat, [0.46, -0.29, 0]);
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Gleaming candy-ceramic rounded dome body + colorful accent headband
    const domePts = [
      new THREE.Vector2(0.0, 0.24),
      new THREE.Vector2(0.56, 0.3),
      new THREE.Vector2(0.68, 0.62),
      new THREE.Vector2(0.64, 0.98),
      new THREE.Vector2(0.44, 1.28),
      new THREE.Vector2(0.0, 1.38),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(domePts, 28)), primaryMat);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.64, 0.055, 10, 26)), secondaryMat, [0, 0.56, 0], [Math.PI / 2, 0, 0]);

    // Iconic cheerful trumpet snout + big sparkling cartoon eyes
    headGroup.position.set(0, 0.82, 0);
    const snoutPts = [
      new THREE.Vector2(0.16, 0.0),
      new THREE.Vector2(0.14, 0.16),
      new THREE.Vector2(0.23, 0.34),
      new THREE.Vector2(0.17, 0.34),
      new THREE.Vector2(0.11, 0.14),
    ];
    addMesh(headGroup, trackGeo(ctx, new THREE.LatheGeometry(snoutPts, 20)), primaryMat, [0, -0.14, 0.56], [Math.PI / 2, 0, 0]);
    addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.2, 0.046, 10, 20)), secondaryMat, [0, -0.14, 0.89]);
    addMesh(headGroup, trackGeo(ctx, new THREE.CircleGeometry(0.15, 14)), trackMat(ctx, new THREE.MeshBasicMaterial({ color: '#1e1b24' })), [0, -0.14, 0.86]);

    addCuteFace(ctx, headGroup, {
      eyeX: 0.25,
      eyeY: 0.12,
      eyeZ: 0.55,
      eyeScale: 1.25,
      blushX: 0.4,
      blushY: -0.02,
      browTilt: 0.16,
      browMat: accentMat,
    });

    if (appearance.hasCrest) {
      // Cute sailor coral crown / island water-drop sprout on top!
      haloGroup.position.set(0, 1.4, 0);
      addMesh(haloGroup, trackGeo(ctx, new THREE.TorusGeometry(0.24, 0.06, 10, 18)), accentMat, [0, 0.04, 0], [Math.PI / 2, 0, 0]);
      addMesh(haloGroup, trackGeo(ctx, new THREE.SphereGeometry(0.18, 16, 14)), secondaryMat, [0, 0.14, 0], [0, 0, 0], [1, 0.85, 1]);
      addMesh(haloGroup, trackGeo(ctx, new THREE.SphereGeometry(0.08, 12, 10)), accentMat, [0, 0.34, 0]);
    }

    if (appearance.weapon !== 'none') {
      rightArmGroup.position.set(-0.68, 0.68, 0.18);
      const w = buildToyWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      w.rotation.set(Math.PI * 0.35, 0, 0);
      rightArmGroup.add(w);
    }
    if (appearance.hasShield) {
      leftArmGroup.position.set(0.68, 0.68, 0.18);
      const sh = buildToyShield(ctx, appearance.primaryColor, appearance.accentColor, elem.hex);
      sh.rotation.set(0, 0.4, 0);
      leftArmGroup.add(sh);
    }
  } else if (appearance.archetype === 'boo_lantern') {
    // CHARMING 5: Fantasmín Farol (Storybook Luigi's Mansion / Ghibli Floating Ghost!)
    baseHeight = 2.05;
    wingAnchorY = 1.15;
    wingAnchorZ = -0.4;
    wingScale = 0.85;
    tailAnchorY = 0.58;
    tailAnchorZ = -0.42;
    tailScale = 0.82;

    const ghostPts = [
      new THREE.Vector2(0.0, 0.38),
      new THREE.Vector2(0.58, 0.44),
      new THREE.Vector2(0.64, 0.78),
      new THREE.Vector2(0.58, 1.18),
      new THREE.Vector2(0.42, 1.5),
      new THREE.Vector2(0.0, 1.62),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(ghostPts, 28)), primaryMat);

    const puffGeo = trackGeo(ctx, new THREE.SphereGeometry(0.2, 14, 12));
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      addMesh(bodyGroup, puffGeo, primaryMat, [Math.cos(a) * 0.48, 0.42, Math.sin(a) * 0.48], [0, 0, 0], [1, 0.88, 1]);
    }

    headGroup.position.set(0, 1.12, 0);
    addCuteFace(ctx, headGroup, {
      eyeX: 0.21,
      eyeY: 0.06,
      eyeZ: 0.52,
      eyeScale: 1.22,
      blushX: 0.35,
      blushY: -0.08,
      showSmile: true,
      singleFang: true,
    });

    if (appearance.hasCrest) {
      const hat = new THREE.Group();
      hat.position.set(0, 0.46, -0.02);
      hat.rotation.set(-0.12, 0, -0.14);
      addMesh(hat, trackGeo(ctx, new THREE.CylinderGeometry(0.72, 0.74, 0.07, 24)), secondaryMat, [0, 0.02, 0]);
      addMesh(hat, trackGeo(ctx, new THREE.ConeGeometry(0.46, 0.78, 20)), secondaryMat, [0, 0.42, 0]);
      addMesh(hat, trackGeo(ctx, new THREE.SphereGeometry(0.095, 12, 10)), accentMat, [0, 0.82, 0]);
      addMesh(hat, trackGeo(ctx, new THREE.TorusGeometry(0.44, 0.06, 10, 22)), accentMat, [0, 0.09, 0], [Math.PI / 2, 0, 0]);
      addMesh(hat, trackGeo(ctx, new THREE.OctahedronGeometry(0.12, 0)), emissiveMat, [0, 0.14, 0.46]);
      headGroup.add(hat);

      haloGroup.position.set(0, 1.18, 0);
      for (let i = 0; i < 4; i++) {
        const a = (i / 4) * Math.PI * 2;
        addMesh(
          haloGroup,
          trackGeo(ctx, new THREE.OctahedronGeometry(0.085, 0)),
          emissiveMat,
          [Math.cos(a) * 0.92, Math.sin(a * 2) * 0.18, Math.sin(a) * 0.92]
        );
      }
    }

    rightArmGroup.position.set(-0.56, 1.02, 0.12);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.13, 0.24, 10, 12)), primaryMat, [-0.14, -0.06, 0.12], [0.5, 0, 0.65]);

    leftArmGroup.position.set(0.56, 1.02, 0.12);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.13, 0.24, 10, 12)), primaryMat, [0.14, -0.06, 0.12], [0.5, 0, -0.65]);

    if (appearance.weapon !== 'none') {
      const w = buildToyWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      w.position.set(-0.22, -0.1, 0.24);
      w.rotation.set(Math.PI * 0.35, 0, 0);
      rightArmGroup.add(w);
    }

    if (appearance.hasShield) {
      const sh = buildToyShield(ctx, appearance.secondaryColor, appearance.accentColor, elem.hex);
      sh.position.set(0.24, -0.1, 0.26);
      sh.rotation.set(0, 0.4, 0);
      leftArmGroup.add(sh);
    } else {
      const lantern = new THREE.Group();
      lantern.position.set(0.26, -0.16, 0.28);
      addMesh(lantern, trackGeo(ctx, new THREE.TorusGeometry(0.06, 0.015, 8, 14)), accentMat, [0, 0.06, 0]);
      addMesh(lantern, trackGeo(ctx, new THREE.CylinderGeometry(0.12, 0.1, 0.22, 10)), emissiveMat, [0, -0.12, 0]);
      addMesh(lantern, trackGeo(ctx, new THREE.ConeGeometry(0.16, 0.1, 10)), accentMat, [0, 0.02, 0]);
      addMesh(lantern, trackGeo(ctx, new THREE.CylinderGeometry(0.13, 0.13, 0.04, 10)), accentMat, [0, -0.24, 0]);
      leftArmGroup.add(lantern);
    }
  } else if (appearance.archetype === 'volt_kitsune') {
    // JUVENIL 6: Zorro Volt (Sleek Shonen Electric Ninja Fox!)
    baseHeight = 2.15;
    wingAnchorY = 1.32;
    wingAnchorZ = -0.32;
    wingScale = 0.95;
    tailAnchorY = 0.72;
    tailAnchorZ = -0.34;
    tailScale = 1.0;

    // Agile athletic fox legs with stylized paw boots & glowing volt ankle rings
    for (const s of [-1, 1] as const) {
      const leg = new THREE.Group();
      leg.position.set(s * 0.22, 0.74, 0);
      addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.34, 8, 12)), primaryMat, [0, -0.2, 0.02], [0.14, 0, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.085, 0.28, 8, 12)), secondaryMat, [0, -0.5, -0.02], [-0.14, 0, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.TorusGeometry(0.1, 0.026, 8, 14)), emissiveMat, [0, -0.56, 0], [Math.PI / 2, 0, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.13, 12, 10)), secondaryMat, [0, -0.68, 0.08], [0, 0, 0], [1, 0.65, 1.45]);
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Sleek agile ninja-fox torso + fluffy cream chest tuft
    const torsoPts = [
      new THREE.Vector2(0.0, 0.64),
      new THREE.Vector2(0.28, 0.72),
      new THREE.Vector2(0.34, 1.08),
      new THREE.Vector2(0.4, 1.38),
      new THREE.Vector2(0.22, 1.54),
      new THREE.Vector2(0.0, 1.56),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(torsoPts, 20)), primaryMat);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.24, 0.44, 10)), secondaryMat, [0, 1.24, 0.28], [Math.PI + 0.15, 0, 0]);

    // Iconic trailing shonen adventurer ninja scarf!
    addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.32, 0.085, 10, 22)), accentMat, [0, 1.48, 0.02], [Math.PI / 2, 0, 0]);
    const scarfGroup = new THREE.Group();
    scarfGroup.position.set(0.16, 1.46, -0.28);
    const sCurve1 = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, 0, 0),
      new THREE.Vector3(0.16, -0.1, -0.35),
      new THREE.Vector3(0.34, 0.06, -0.78),
    ]);
    addMesh(scarfGroup, trackGeo(ctx, new THREE.TubeGeometry(sCurve1, 14, 0.06, 8, false)), accentMat);
    const sCurve2 = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-0.08, -0.02, 0),
      new THREE.Vector3(-0.18, -0.24, -0.32),
      new THREE.Vector3(-0.28, -0.14, -0.66),
    ]);
    addMesh(scarfGroup, trackGeo(ctx, new THREE.TubeGeometry(sCurve2, 14, 0.05, 8, false)), accentMat);
    bodyGroup.add(scarfGroup);
    tendrilGroups.push(scarfGroup);

    // 3 Sweeping Electric Kitsune Tails fanning behind (animated!)
    for (let i = -1; i <= 1; i++) {
      const kTail = new THREE.Group();
      kTail.position.set(i * 0.14, 0.78, -0.3);
      const tCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0, 0),
        new THREE.Vector3(i * 0.34, 0.18, -0.45),
        new THREE.Vector3(i * 0.62, 0.64, -0.74),
        new THREE.Vector3(i * 0.48, 1.04, -0.58),
      ]);
      addMesh(kTail, trackGeo(ctx, new THREE.TubeGeometry(tCurve, 16, 0.11, 10, false)), primaryMat);
      const tip = tCurve.getPoint(1);
      addMesh(kTail, trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.38, 10)), emissiveMat, [tip.x, tip.y + 0.12, tip.z + 0.06], [0.2, 0, -i * 0.3]);
      bodyGroup.add(kTail);
      tendrilGroups.push(kTail);
    }

    // Sleek Stylized Fox Head with Tall Neon-Tipped Ears & Sharp Anime Eyes!
    headGroup.position.set(0, 1.56, 0.06);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.34, 22, 18)), primaryMat, [0, 0.24, 0], [0, 0, 0], [1.14, 0.95, 1.02]);
    // Cheek fur tufts
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.28, 8)), secondaryMat, [-0.36, 0.18, 0.04], [0, 0, 1.28]);
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.28, 8)), secondaryMat, [0.36, 0.18, 0.04], [0, 0, -1.28]);
    // Pointed fox snout & glossy black nose
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.17, 0.34, 14)), secondaryMat, [0, 0.16, 0.36], [Math.PI / 2, 0, 0]);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.048, 10, 10)), trackMat(ctx, new THREE.MeshPhysicalMaterial({ color: '#0f172a', roughness: 0.1, clearcoat: 1 })), [0, 0.19, 0.52]);

    addCuteFace(ctx, headGroup, {
      eyeX: 0.16,
      eyeY: 0.29,
      eyeZ: 0.28,
      eyeScale: 0.96,
      blushX: 0.26,
      blushY: 0.18,
      browTilt: -0.26, // Confident shonen hero brows!
      browMat: accentMat,
    });

    // Tall sleek swept fox ears with glowing tips
    for (const s of [-1, 1] as const) {
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.13, 0.52, 8)), primaryMat, [s * 0.22, 0.62, -0.04], [-0.18, 0, -s * 0.28]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.34, 8)), secondaryMat, [s * 0.21, 0.56, 0.03], [-0.18, 0, -s * 0.28]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.068, 0.2, 8)), emissiveMat, [s * 0.29, 0.84, -0.09], [-0.18, 0, -s * 0.28]);
    }

    if (appearance.hasCrest) {
      // Crackling floating electric halo ring behind shoulders
      haloGroup.position.set(0, 1.5, -0.42);
      addMesh(haloGroup, trackGeo(ctx, new THREE.TorusGeometry(0.68, 0.028, 8, 24)), emissiveMat);
      for (let i = 0; i < 4; i++) {
        const a = (i / 4) * Math.PI * 2;
        addMesh(haloGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.09, 0)), accentMat, [Math.cos(a) * 0.68, Math.sin(a) * 0.68, 0]);
      }
    }

    // Nimble athletic arms with cream wrist wraps
    rightArmGroup.position.set(-0.42, 1.36, 0.04);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.085, 0.42, 8, 10)), primaryMat, [-0.05, -0.22, 0.08], [0.35, 0, 0.16]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.TorusGeometry(0.09, 0.025, 8, 12)), emissiveMat, [-0.08, -0.4, 0.16], [Math.PI / 2, 0, 0]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.1, 10, 10)), secondaryMat, [-0.1, -0.46, 0.18]);

    leftArmGroup.position.set(0.42, 1.36, 0.04);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.085, 0.42, 8, 10)), primaryMat, [0.05, -0.22, 0.08], [0.35, 0, -0.16]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.TorusGeometry(0.09, 0.025, 8, 12)), emissiveMat, [0.08, -0.4, 0.16], [Math.PI / 2, 0, 0]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.1, 10, 10)), secondaryMat, [0.1, -0.46, 0.18]);

    if (appearance.weapon !== 'none') {
      const w = buildToyWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      w.position.set(-0.1, -0.44, 0.24);
      w.rotation.set(Math.PI * 0.38, 0, 0);
      rightArmGroup.add(w);
    }
    if (appearance.hasShield) {
      const sh = buildToyShield(ctx, appearance.primaryColor, appearance.accentColor, elem.hex);
      sh.position.set(0.18, -0.34, 0.28);
      sh.rotation.set(0, 0.4, 0);
      leftArmGroup.add(sh);
    }
  } else if (appearance.archetype === 'slime_samurai') {
    // JUVENIL 7: Ronin Gel (Cool Translucent Aqua/Crystal Jelly Samurai with Kasa Straw Hat!)
    baseHeight = 1.92;
    wingAnchorY = 1.05;
    wingAnchorZ = -0.5;
    wingScale = 0.88;
    tailAnchorY = 0.42;
    tailAnchorZ = -0.62;
    tailScale = 0.86;

    const gelMat = trackMat(
      ctx,
      new THREE.MeshPhysicalMaterial({
        color: appearance.primaryColor,
        roughness: 0.1,
        metalness: 0.04,
        clearcoat: 1.0,
        clearcoatRoughness: 0.06,
        transmission: isSoftwareGl ? 0 : 0.48,
        thickness: 1.2,
        ior: 1.38,
        transparent: true,
        opacity: isSoftwareGl ? 0.86 : 0.94,
        emissive: new THREE.Color(elem.emissive),
        emissiveMap: textures.maliceVeins,
        emissiveIntensity: corruptionNorm * 1.5,
      }),
      { maliceVein: true }
    );

    const gelPts = [
      new THREE.Vector2(0.0, 0.0),
      new THREE.Vector2(0.76, 0.04),
      new THREE.Vector2(0.72, 0.44),
      new THREE.Vector2(0.6, 0.92),
      new THREE.Vector2(0.38, 1.28),
      new THREE.Vector2(0.0, 1.38),
    ];
    const outerGel = addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(gelPts, 26)), gelMat);
    outerGel.renderOrder = 2;

    // Glowing inner spirit-samurai crystal core floating inside the jelly!
    addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.24, 0)), emissiveMat, [0, 0.6, 0]);

    // Stylized samurai obi waist sash + big bow knot + fluttering streamers!
    addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.68, 0.085, 10, 26)), secondaryMat, [0, 0.46, 0], [Math.PI / 2, 0, 0]);
    const obiGroup = new THREE.Group();
    obiGroup.position.set(0, 0.46, -0.68);
    addMesh(obiGroup, trackGeo(ctx, new THREE.SphereGeometry(0.14, 12, 10)), accentMat, [0, 0, -0.04]);
    addMesh(obiGroup, trackGeo(ctx, new THREE.BoxGeometry(0.16, 0.48, 0.05)), secondaryMat, [-0.12, -0.2, -0.14], [0.3, 0, 0.25]);
    addMesh(obiGroup, trackGeo(ctx, new THREE.BoxGeometry(0.16, 0.48, 0.05)), secondaryMat, [0.12, -0.2, -0.14], [0.3, 0, -0.25]);
    bodyGroup.add(obiGroup);
    tendrilGroups.push(obiGroup);

    // Expressive sharp-cool ronin eyes peeking right under the kasa hat!
    headGroup.position.set(0, 0.98, 0);
    addCuteFace(ctx, headGroup, {
      eyeX: 0.21,
      eyeY: -0.04,
      eyeZ: 0.54,
      eyeScale: 1.05,
      blushX: 0.34,
      blushY: -0.16,
      browTilt: -0.28, // Cool determined ronin brows!
      browMat: secondaryMat,
    });

    if (appearance.hasCrest) {
      // Iconic wide stylized Ronin Kasa conical straw hat tilted coolly forward!
      const kasa = new THREE.Group();
      kasa.position.set(0, 0.36, 0.02);
      kasa.rotation.set(0.14, 0, -0.06);
      addMesh(kasa, trackGeo(ctx, new THREE.ConeGeometry(0.98, 0.42, 24)), secondaryMat, [0, 0.14, 0]);
      addMesh(kasa, trackGeo(ctx, new THREE.TorusGeometry(0.96, 0.04, 8, 28)), accentMat, [0, -0.06, 0], [Math.PI / 2, 0, 0]);
      addMesh(kasa, trackGeo(ctx, new THREE.TorusGeometry(0.42, 0.045, 8, 20)), primaryMat, [0, 0.2, 0], [Math.PI / 2, 0, 0]);
      addMesh(kasa, trackGeo(ctx, new THREE.SphereGeometry(0.09, 12, 10)), accentMat, [0, 0.38, 0]);
      headGroup.add(kasa);
    }

    // Hovering jelly-gauntlet samurai arms!
    rightArmGroup.position.set(-0.74, 0.82, 0.12);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.16, 14, 12)), gelMat, [0, 0, 0]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.TorusGeometry(0.14, 0.035, 8, 14)), secondaryMat, [0, 0, 0], [Math.PI / 2, 0, 0]);

    leftArmGroup.position.set(0.74, 0.82, 0.12);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.16, 14, 12)), gelMat, [0, 0, 0]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.TorusGeometry(0.14, 0.035, 8, 14)), secondaryMat, [0, 0, 0], [Math.PI / 2, 0, 0]);

    if (appearance.weapon !== 'none') {
      const w = buildToyWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      w.position.set(-0.04, -0.06, 0.16);
      w.rotation.set(Math.PI * 0.34, 0, 0);
      rightArmGroup.add(w);
    }
    if (appearance.hasShield) {
      const sh = buildToyShield(ctx, appearance.secondaryColor, appearance.accentColor, elem.hex);
      sh.position.set(0.16, -0.04, 0.24);
      sh.rotation.set(0, 0.4, 0);
      leftArmGroup.add(sh);
    }
  } else if (appearance.archetype === 'crystal_golem') {
    // JUVENIL 8: Gólem Prisma (Heroic Faceted Crystal-Tech Elemental Titan!)
    baseHeight = 2.38;
    wingAnchorY = 1.56;
    wingAnchorZ = -0.44;
    wingScale = 1.05;
    tailAnchorY = 0.84;
    tailAnchorZ = -0.42;
    tailScale = 0.95;

    // Sturdy faceted crystal pillar legs with glowing energy knee joints
    for (const s of [-1, 1] as const) {
      const leg = new THREE.Group();
      leg.position.set(s * 0.34, 0.78, 0);
      addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.17, 0.15, 0.38, 6)), secondaryMat, [0, -0.18, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.OctahedronGeometry(0.12, 0)), emissiveMat, [0, -0.42, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.16, 0.23, 0.36, 6)), primaryMat, [0, -0.62, 0.04]);
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Broad hexagonal crystal-stone torso + blazing faceted prism chest core!
    const chestPts = [
      new THREE.Vector2(0.0, 0.74),
      new THREE.Vector2(0.36, 0.8),
      new THREE.Vector2(0.58, 1.18),
      new THREE.Vector2(0.7, 1.58),
      new THREE.Vector2(0.46, 1.82),
      new THREE.Vector2(0.0, 1.86),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(chestPts, 6)), secondaryMat);
    // Vibrant beveled prism armor plates on chest & back
    addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.42, 0)), primaryMat, [-0.26, 1.48, 0.28], [0, 0, 0.22], [0.75, 0.95, 0.6]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.42, 0)), primaryMat, [0.26, 1.48, 0.28], [0, 0, -0.22], [0.75, 0.95, 0.6]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.24, 0)), emissiveMat, [0, 1.44, 0.56], [0, 0, 0], [0.85, 1.25, 0.65]);

    // Sleek geometric angular visor-helmet head with energetic neon eyes
    headGroup.position.set(0, 1.84, 0.04);
    addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.28, 0.32, 0.42, 6)), primaryMat, [0, 0.22, 0]);
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.28, 0.24, 6)), accentMat, [0, 0.54, 0]);
    // Dark sleek visor screen + glowing twin expressive anime-mech eyes
    addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.42, 0.16, 0.16)), secondaryMat, [0, 0.24, 0.22]);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.065, 10, 10)), emissiveMat, [-0.11, 0.25, 0.3], [0, 0, 0], [1.25, 0.78, 0.5]);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.065, 10, 10)), emissiveMat, [0.11, 0.25, 0.3], [0, 0, 0], [1.25, 0.78, 0.5]);
    // Swept crystal ear fins
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.38, 4)), accentMat, [-0.34, 0.34, -0.02], [0, 0, 0.62]);
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.38, 4)), accentMat, [0.34, 0.34, -0.02], [0, 0, -0.62]);

    if (appearance.hasCrest) {
      // 6 Orbiting Prism Crystal Shards floating in a tilted halo behind the golem!
      haloGroup.position.set(0, 1.72, -0.38);
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        addMesh(
          haloGroup,
          trackGeo(ctx, new THREE.OctahedronGeometry(0.14, 0)),
          i % 2 === 0 ? primaryMat : emissiveMat,
          [Math.cos(a) * 0.92, Math.sin(a) * 0.92, 0],
          [0, 0, a],
          [0.65, 1.45, 0.65]
        );
      }
    }

    // Floating magnetic crystal gauntlet arms!
    rightArmGroup.position.set(-0.84, 1.54, 0.04);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.28, 0)), primaryMat, [0, 0.08, 0], [0, 0, 0.3]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.1, 0)), emissiveMat, [-0.04, -0.22, 0.06]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.18, 0.24, 0.52, 6)), primaryMat, [-0.06, -0.52, 0.14], [0.32, 0, 0.08]);

    leftArmGroup.position.set(0.84, 1.54, 0.04);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.28, 0)), primaryMat, [0, 0.08, 0], [0, 0, -0.3]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.1, 0)), emissiveMat, [0.04, -0.22, 0.06]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.18, 0.24, 0.52, 6)), primaryMat, [0.06, -0.52, 0.14], [0.32, 0, -0.08]);

    if (appearance.weapon !== 'none') {
      const w = buildToyWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      w.scale.setScalar(1.15);
      w.position.set(-0.08, -0.68, 0.26);
      w.rotation.set(Math.PI * 0.38, 0, 0);
      rightArmGroup.add(w);
    }
    if (appearance.hasShield) {
      const sh = buildToyShield(ctx, appearance.primaryColor, appearance.accentColor, elem.hex);
      sh.scale.setScalar(1.1);
      sh.position.set(0.22, -0.46, 0.34);
      sh.rotation.set(0, 0.4, 0);
      leftArmGroup.add(sh);
    }
  } else if (appearance.archetype === 'sky_griffin') {
    // JUVENIL 9: Grifo Brisa (Noble Stylized Sky-Guardian Bird-Lion!)
    baseHeight = 2.15;
    wingAnchorY = 1.32;
    wingAnchorZ = -0.26;
    wingScale = 1.15;
    tailAnchorY = 0.72;
    tailAnchorZ = -0.44;
    tailScale = 1.05;

    // Agile golden taloned bird-guardian legs
    for (const s of [-1, 1] as const) {
      const leg = new THREE.Group();
      leg.position.set(s * 0.26, 0.7, 0.02);
      addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.13, 0.26, 8, 12)), primaryMat, [0, -0.16, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.065, 0.06, 0.34, 10)), accentMat, [0, -0.46, 0.02]);
      for (const tx of [-0.07, 0, 0.07]) {
        addMesh(leg, trackGeo(ctx, new THREE.ConeGeometry(0.036, 0.18, 6)), accentMat, [tx, -0.64, 0.14], [Math.PI * 0.48, 0, 0]);
      }
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Sleek streamlined feathered body + layered white breast plumage + gold medallion
    const birdPts = [
      new THREE.Vector2(0.0, 0.48),
      new THREE.Vector2(0.42, 0.62),
      new THREE.Vector2(0.5, 0.98),
      new THREE.Vector2(0.44, 1.34),
      new THREE.Vector2(0.26, 1.54),
      new THREE.Vector2(0.0, 1.58),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(birdPts, 22)), primaryMat);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.38, 18, 14)), secondaryMat, [0, 1.06, 0.2], [0, 0, 0], [0.95, 1.15, 0.68]);
    // Sculpted layered chest feathers + royal wind medallion
    for (let i = -1; i <= 1; i++) {
      addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.34, 8)), secondaryMat, [i * 0.16, 1.24, 0.38], [Math.PI + 0.2, 0, i * 0.22]);
    }
    addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.11, 0)), emissiveMat, [0, 1.38, 0.38]);

    // Noble Stylized Griffin Head with Curved Golden Hooked Beak & Feather Ear-Tufts!
    headGroup.position.set(0, 1.56, 0.08);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.36, 22, 18)), secondaryMat, [0, 0.26, 0], [0, 0, 0], [1.05, 0.98, 1.08]);
    // Sleek golden hooked beak
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.15, 0.38, 12)), accentMat, [0, 0.22, 0.42], [Math.PI * 0.56, 0, 0]);
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.16, 10)), accentMat, [0, 0.13, 0.56], [Math.PI * 0.85, 0, 0]);

    addCuteFace(ctx, headGroup, {
      eyeX: 0.18,
      eyeY: 0.32,
      eyeZ: 0.3,
      eyeScale: 1.02,
      blushX: 0.28,
      blushY: 0.2,
      browTilt: -0.22,
      browMat: primaryMat,
    });

    // Swept-back twin feather ear-tufts
    for (const s of [-1, 1] as const) {
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.095, 0.44, 8)), primaryMat, [s * 0.26, 0.48, -0.14], [-0.62, 0, -s * 0.45]);
    }

    if (appearance.hasCrest) {
      // Sweeping 3-plume sky-wind crest crown
      for (let i = -1; i <= 1; i++) {
        addMesh(
          headGroup,
          trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.48 - Math.abs(i) * 0.08, 8)),
          i === 0 ? accentMat : primaryMat,
          [i * 0.12, 0.66, -0.06],
          [-0.48, 0, -i * 0.24]
        );
      }
    }

    // Agile clawed front arms (for weapon/shield compatibility)
    rightArmGroup.position.set(-0.46, 1.24, 0.1);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.09, 0.26, 8, 10)), secondaryMat, [-0.06, -0.14, 0.08], [0.45, 0, 0.28]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.11, 10, 10)), accentMat, [-0.1, -0.28, 0.16]);

    leftArmGroup.position.set(0.46, 1.24, 0.1);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.09, 0.26, 8, 10)), secondaryMat, [0.06, -0.14, 0.08], [0.45, 0, -0.28]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.11, 10, 10)), accentMat, [0.1, -0.28, 0.16]);

    if (appearance.weapon !== 'none') {
      const w = buildToyWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      w.position.set(-0.1, -0.28, 0.22);
      w.rotation.set(Math.PI * 0.38, 0, 0);
      rightArmGroup.add(w);
    }
    if (appearance.hasShield) {
      const sh = buildToyShield(ctx, appearance.primaryColor, appearance.accentColor, elem.hex);
      sh.position.set(0.2, -0.22, 0.26);
      sh.rotation.set(0, 0.4, 0);
      leftArmGroup.add(sh);
    }
  } else if (appearance.archetype === 'ember_beetle') {
    // JUVENIL 10: Escarabajo Solar (Heroic Metallic Kabuto Rhino-Beetle Knight!)
    baseHeight = 2.25;
    wingAnchorY = 1.38;
    wingAnchorZ = -0.46;
    wingScale = 0.96;
    tailAnchorY = 0.72;
    tailAnchorZ = -0.48;
    tailScale = 0.85;

    // Sturdy plated beetle-knight legs with glossy golden greaves
    for (const s of [-1, 1] as const) {
      const leg = new THREE.Group();
      leg.position.set(s * 0.28, 0.72, 0);
      addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.13, 0.26, 8, 12)), secondaryMat, [0, -0.18, 0]);
      addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.13, 0.16, 0.34, 10)), primaryMat, [0, -0.48, 0.04]);
      addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.16, 12, 10)), accentMat, [0, -0.66, 0.1], [0, 0, 0], [1, 0.65, 1.35]);
      bodyGroup.add(leg);
      legGroups.push(leg);
    }

    // Gleaming armored carapace torso + split dorsal beetle wing-case (elytra) with glowing solar seam!
    const beetlePts = [
      new THREE.Vector2(0.0, 0.56),
      new THREE.Vector2(0.46, 0.68),
      new THREE.Vector2(0.56, 1.08),
      new THREE.Vector2(0.5, 1.48),
      new THREE.Vector2(0.32, 1.66),
      new THREE.Vector2(0.0, 1.7),
    ];
    addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(beetlePts, 16)), secondaryMat);
    // Gleaming chest carapace plate + solar emblem
    addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.46, 18, 14)), primaryMat, [0, 1.18, 0.18], [0, 0, 0], [1.05, 1.0, 0.65]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.14, 0)), emissiveMat, [0, 1.24, 0.48]);
    // Split glossy elytra shell plates on the back
    addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.42, 16, 14)), primaryMat, [-0.2, 1.15, -0.26], [0.12, -0.22, 0.12], [0.75, 1.28, 0.68]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.42, 16, 14)), primaryMat, [0.2, 1.15, -0.26], [0.12, 0.22, -0.12], [0.75, 1.28, 0.68]);
    addMesh(bodyGroup, trackGeo(ctx, new THREE.BoxGeometry(0.06, 0.85, 0.12)), emissiveMat, [0, 1.16, -0.48]);

    // Heroic Kabuto Helmeted Beetle Head + Luminous Compound Visor Eyes!
    headGroup.position.set(0, 1.66, 0.06);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.36, 20, 16)), primaryMat, [0, 0.24, 0], [0, 0, 0], [1.12, 0.94, 1.05]);
    // Sleek dark face faceplate + bright glowing anime-beetle visor eyes
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.28, 16, 14)), secondaryMat, [0, 0.2, 0.14], [0, 0, 0], [1.05, 0.82, 0.72]);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.1, 14, 12)), emissiveMat, [-0.15, 0.24, 0.3], [0, 0.25, -0.22], [1.28, 0.72, 0.5]);
    addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.1, 14, 12)), emissiveMat, [0.15, 0.24, 0.3], [0, -0.25, 0.22], [1.28, 0.72, 0.5]);
    // Stylized metallic golden beetle mandibles
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.22, 8)), accentMat, [-0.14, 0.06, 0.34], [Math.PI * 0.55, 0, -0.45]);
    addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.22, 8)), accentMat, [0.14, 0.06, 0.34], [Math.PI * 0.55, 0, 0.45]);

    if (appearance.hasCrest) {
      // Iconic sweeping forked golden Kabuto Rhinoceros-Beetle Horn!
      const mainHorn = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0.42, 0.14),
        new THREE.Vector3(0, 0.62, 0.36),
        new THREE.Vector3(0, 0.96, 0.46),
        new THREE.Vector3(0, 1.18, 0.32),
      ]);
      addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(mainHorn, 16, 0.068, 10, false)), accentMat);
      // Forked V-prongs at the tip of the kabuto horn!
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.058, 0.28, 8)), accentMat, [-0.11, 1.24, 0.26], [-0.35, 0, 0.48]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.058, 0.28, 8)), accentMat, [0.11, 1.24, 0.26], [-0.35, 0, -0.48]);
      // Secondary crest ridge fins on sides of helmet
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.07, 0.3, 6)), accentMat, [-0.34, 0.36, 0], [0, 0, 0.75]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.07, 0.3, 6)), accentMat, [0.34, 0.36, 0], [0, 0, -0.75]);
    }

    // Armored warrior beetle arms with glossy shoulder pauldrons
    rightArmGroup.position.set(-0.58, 1.4, 0.06);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.22, 14, 12)), primaryMat, [0, 0.04, 0]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.36, 8, 12)), secondaryMat, [-0.06, -0.24, 0.1], [0.36, 0, 0.16]);
    addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.13, 12, 10)), accentMat, [-0.1, -0.46, 0.2]);

    leftArmGroup.position.set(0.58, 1.4, 0.06);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.22, 14, 12)), primaryMat, [0, 0.04, 0]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.36, 8, 12)), secondaryMat, [0.06, -0.24, 0.1], [0.36, 0, -0.16]);
    addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.13, 12, 10)), accentMat, [0.1, -0.46, 0.2]);

    if (appearance.weapon !== 'none') {
      const w = buildToyWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
      w.scale.setScalar(1.08);
      w.position.set(-0.1, -0.44, 0.26);
      w.rotation.set(Math.PI * 0.38, 0, 0);
      rightArmGroup.add(w);
    }
    if (appearance.hasShield) {
      const sh = buildToyShield(ctx, appearance.primaryColor, appearance.accentColor, elem.hex);
      sh.scale.setScalar(1.05);
      sh.position.set(0.2, -0.34, 0.34);
      sh.rotation.set(0, 0.4, 0);
      leftArmGroup.add(sh);
    }
  } else {
    const spec = EXTRA_CREATURE_SPECS[appearance.archetype];
    if (spec) {
      const res = buildParametricCreature({
        ctx,
        spec,
        appearance,
        isCharming,
        elem,
        bodyGroup,
        headGroup,
        rightArmGroup,
        leftArmGroup,
        haloGroup,
        legGroups,
        neckGroups,
        tendrilGroups,
        primaryMat,
        secondaryMat,
        accentMat,
        boneMat,
        emissiveMat,
      });
      baseHeight = res.baseHeight;
      wingAnchorY = res.wingAnchorY;
      wingAnchorZ = res.wingAnchorZ;
      wingScale = res.wingScale;
      tailAnchorY = res.tailAnchorY;
      tailAnchorZ = res.tailAnchorZ;
      tailScale = res.tailScale;
    }
  }

  // Optional Articulated Wings (feathered sky wings, chibi glossy wings, or demonic bat wings!)
  let leftWingGroup: THREE.Group | null = null;
  let rightWingGroup: THREE.Group | null = null;
  if (appearance.hasWings) {
    const extraWingStyle = EXTRA_CREATURE_SPECS[appearance.archetype]?.wingStyle;
    const useFeathered =
      appearance.archetype === 'sky_griffin' || extraWingStyle === 'feathered';
    const useCute =
      !useFeathered && (extraWingStyle === 'cute' || (extraWingStyle !== 'demonic' && isCharming));

    leftWingGroup = useFeathered
      ? buildFeatheredWing(ctx, -1, primaryMat, secondaryMat, accentMat, wingScale)
      : useCute
        ? buildCuteWing(ctx, -1, primaryMat, wingMembraneMat, wingScale)
        : buildDemonicWing(ctx, -1, boneMat, wingMembraneMat, accentMat, wingScale);
    leftWingGroup.position.set(-0.24, wingAnchorY, wingAnchorZ);
    leftWingGroup.rotation.y = 0.28;
    bodyGroup.add(leftWingGroup);

    rightWingGroup = useFeathered
      ? buildFeatheredWing(ctx, 1, primaryMat, secondaryMat, accentMat, wingScale)
      : useCute
        ? buildCuteWing(ctx, 1, primaryMat, wingMembraneMat, wingScale)
        : buildDemonicWing(ctx, 1, boneMat, wingMembraneMat, accentMat, wingScale);
    rightWingGroup.position.set(0.24, wingAnchorY, wingAnchorZ);
    rightWingGroup.rotation.y = -0.28;
    bodyGroup.add(rightWingGroup);
  }

  // Optional Articulated Tail (bouncy heart-tip toy tail for charming creatures, spiked mace tail for dark beasts!)
  let tailGroup: THREE.Group | null = null;
  if (appearance.hasTail) {
    tailGroup = isCharming
      ? buildCuteTail(ctx, primaryMat, accentMat, tailScale)
      : buildSpikedTail(ctx, primaryMat, boneMat, emissiveMat, tailScale);
    tailGroup.position.set(0, tailAnchorY, tailAnchorZ);
    bodyGroup.add(tailGroup);
  }

  // Enrage / Malice aura ring at base
  const auraGeo = trackGeo(ctx, new THREE.RingGeometry(0.95, 1.18, 36));
  auraGeo.rotateX(-Math.PI / 2);
  const auraMat = trackMat(
    ctx,
    new THREE.MeshBasicMaterial({
      color: elem.emissive,
      transparent: true,
      opacity: 0.0,
      side: THREE.DoubleSide,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      polygonOffsetUnits: -2,
    })
  );
  const auraRing = new THREE.Mesh(auraGeo, auraMat);
  auraRing.position.y = 0.038;
  root.add(auraRing);

  root.scale.setScalar(appearance.scale);

  return {
    root,
    bodyGroup,
    headGroup,
    rightArmGroup,
    leftArmGroup,
    haloGroup,
    leftWingGroup,
    rightWingGroup,
    tailGroup,
    legGroups,
    neckGroups,
    tendrilGroups,
    auraRing,
    emissiveMaterials: ctx.emissiveMaterials,
    maliceVeinMaterials: ctx.maliceVeinMaterials,
    hitFlashMaterials: ctx.hitFlashMaterials,
    baseHeight: baseHeight * appearance.scale,
    dispose: () => {
      for (const g of ctx.geometries) g.dispose();
      for (const m of ctx.materials) m.dispose();
    },
  };
}
