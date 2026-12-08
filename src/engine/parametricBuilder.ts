import * as THREE from 'three';
import { ParametricCreatureSpec } from '../data/extraCreatures';
import { EnemyAppearance } from '../types/enemy';
import {
  addClawHand,
  addCuteFace,
  addMesh,
  BuildContext,
  buildCursedWeapon,
  buildDragonHead,
  buildSpikedShield,
  buildToyShield,
  buildToyWeapon,
  trackGeo,
  trackMat,
} from './enemyBuilder';
import { buildExtraParametricHead } from './parametricHeadsExtra';

export interface ParametricBuildInput {
  ctx: BuildContext;
  spec: ParametricCreatureSpec;
  appearance: EnemyAppearance;
  isCharming: boolean;
  elem: { label: string; hex: string; emissive: string };
  bodyGroup: THREE.Group;
  headGroup: THREE.Group;
  rightArmGroup: THREE.Group;
  leftArmGroup: THREE.Group;
  haloGroup: THREE.Group;
  legGroups: THREE.Group[];
  neckGroups: THREE.Group[];
  tendrilGroups: THREE.Group[];
  primaryMat: THREE.Material;
  secondaryMat: THREE.Material;
  accentMat: THREE.Material;
  boneMat: THREE.Material;
  emissiveMat: THREE.Material;
}

export interface ParametricBuildResult {
  baseHeight: number;
  wingAnchorY: number;
  wingAnchorZ: number;
  wingScale: number;
  tailAnchorY: number;
  tailAnchorZ: number;
  tailScale: number;
}

function addDarkEyes(
  ctx: BuildContext,
  parent: THREE.Object3D,
  emissiveMat: THREE.Material,
  darkMat: THREE.Material,
  eyeX: number,
  eyeY: number,
  eyeZ: number,
  scale = 1.0
) {
  const s = scale;
  const eyeGeo = trackGeo(ctx, new THREE.SphereGeometry(0.068 * s, 10, 10));
  const browGeo = trackGeo(ctx, new THREE.BoxGeometry(0.16 * s, 0.042 * s, 0.08 * s));
  for (const side of [-1, 1] as const) {
    addMesh(parent, eyeGeo, emissiveMat, [side * eyeX, eyeY, eyeZ], [0, 0, 0], [1.15, 0.72, 0.7]);
    addMesh(
      parent,
      browGeo,
      darkMat,
      [side * eyeX, eyeY + 0.068 * s, eyeZ + 0.02 * s],
      [0.12, 0, -side * 0.34]
    );
  }
}

export function buildParametricCreature(input: ParametricBuildInput): ParametricBuildResult {
  const {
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
  } = input;

  const darkMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: '#111827',
      roughness: 0.35,
      metalness: 0.15,
    })
  );
  const leafMat = trackMat(
    ctx,
    new THREE.MeshPhysicalMaterial({
      color: '#22c55e',
      roughness: 0.3,
      metalness: 0.02,
      clearcoat: 0.55,
    })
  );
  const woodMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: '#9a5b2c',
      roughness: 0.72,
      metalness: 0.04,
    })
  );
  const pinkMat = trackMat(
    ctx,
    new THREE.MeshPhysicalMaterial({
      color: '#fb7185',
      roughness: 0.28,
      metalness: 0.02,
      clearcoat: 0.65,
    })
  );
  const orangeMat = trackMat(
    ctx,
    new THREE.MeshPhysicalMaterial({
      color: '#f97316',
      roughness: 0.24,
      metalness: 0.04,
      clearcoat: 0.7,
    })
  );
  const iceGlassMat = trackMat(
    ctx,
    new THREE.MeshPhysicalMaterial({
      color: '#a5f3fc',
      emissive: '#06b6d4',
      emissiveIntensity: 0.65,
      roughness: 0.1,
      metalness: 0.1,
      transparent: true,
      opacity: 0.84,
      clearcoat: 1.0,
    })
  );

  let baseHeight = 2.0;
  let wingAnchorY = 1.2;
  let wingAnchorZ = -0.34;
  let wingScale = 0.9;
  let tailAnchorY = 0.65;
  let tailAnchorZ = -0.44;
  let tailScale = 0.9;

  let weaponPos: [number, number, number] = [-0.1, -0.38, 0.24];
  let shieldPos: [number, number, number] = [0.2, -0.3, 0.32];
  let weaponScale = 1.0;

  // =========================================================================
  // 1. BODY SILHOUETTE (12 distinct 3D anatomies)
  // =========================================================================
  switch (spec.body) {
    case 'chubby_biped': {
      baseHeight = 1.92;
      wingAnchorY = 1.08;
      wingAnchorZ = -0.4;
      wingScale = 0.82;
      tailAnchorY = 0.56;
      tailAnchorZ = -0.44;
      tailScale = 0.85;

      // Plump rounded waddling legs
      for (const s of [-1, 1] as const) {
        const leg = new THREE.Group();
        leg.position.set(s * 0.24, 0.44, 0.02);
        addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.125, 0.14, 8, 12)), primaryMat, [0, -0.14, 0]);
        addMesh(
          leg,
          trackGeo(ctx, new THREE.SphereGeometry(0.15, 14, 12)),
          spec.head === 'penguin' ? orangeMat : secondaryMat,
          [0, -0.34, 0.08],
          [0, 0, 0],
          [1.05, 0.6, 1.32]
        );
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      // Soft toy pear-shaped lathe torso + cream belly patch
      const pts = [
        new THREE.Vector2(0.0, 0.32),
        new THREE.Vector2(0.46, 0.44),
        new THREE.Vector2(0.55, 0.78),
        new THREE.Vector2(0.47, 1.14),
        new THREE.Vector2(0.28, 1.34),
        new THREE.Vector2(0.0, 1.38),
      ];
      addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(pts, 24)), primaryMat);
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.SphereGeometry(0.41, 20, 16)),
        secondaryMat,
        [0, 0.82, 0.24],
        [0, 0, 0],
        [0.92, 1.06, 0.62]
      );

      headGroup.position.set(0, 1.34, 0.04);

      rightArmGroup.position.set(-0.5, 1.04, 0.06);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.105, 0.22, 8, 12)), primaryMat, [-0.08, -0.14, 0.05], [0.28, 0, 0.42]);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.115, 12, 10)), secondaryMat, [-0.15, -0.28, 0.12]);

      leftArmGroup.position.set(0.5, 1.04, 0.06);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.105, 0.22, 8, 12)), primaryMat, [0.08, -0.14, 0.05], [0.28, 0, -0.42]);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.115, 12, 10)), secondaryMat, [0.15, -0.28, 0.12]);

      weaponPos = [-0.16, -0.28, 0.22];
      shieldPos = [0.24, -0.22, 0.26];
      weaponScale = 0.88;
      break;
    }

    case 'agile_biped': {
      baseHeight = 2.22;
      wingAnchorY = 1.38;
      wingAnchorZ = -0.32;
      wingScale = 1.08;
      tailAnchorY = 0.76;
      tailAnchorZ = -0.38;
      tailScale = 1.02;

      // Athletic striding legs + armored/wrapped boots
      for (const s of [-1, 1] as const) {
        const leg = new THREE.Group();
        leg.position.set(s * 0.25, 0.78, 0);
        addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.125, 0.3, 8, 12)), primaryMat, [0, -0.18, 0]);
        addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.115, 0.14, 0.36, 12)), secondaryMat, [0, -0.52, 0.02]);
        addMesh(
          leg,
          trackGeo(ctx, new THREE.SphereGeometry(0.155, 12, 10)),
          accentMat,
          [0, -0.7, 0.1],
          [0, 0, 0],
          [0.95, 0.62, 1.38]
        );
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      // Heroic V-taper athletic torso + sash belt + chest crest
      const pts = [
        new THREE.Vector2(0.0, 0.66),
        new THREE.Vector2(0.34, 0.76),
        new THREE.Vector2(0.32, 1.02),
        new THREE.Vector2(0.46, 1.38),
        new THREE.Vector2(0.38, 1.58),
        new THREE.Vector2(0.0, 1.64),
      ];
      addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(pts, 20)), primaryMat);
      // Chest armor/fur bib & sash
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.36, 16, 14)), secondaryMat, [0, 1.24, 0.16], [0, 0, 0], [1.02, 1.02, 0.65]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.33, 0.055, 8, 20)), accentMat, [0, 0.84, 0], [Math.PI / 2, 0, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.11, 0)), emissiveMat, [0, 1.3, 0.4]);

      headGroup.position.set(0, 1.62, 0.06);

      // Strong sculpted arms
      rightArmGroup.position.set(-0.52, 1.42, 0.04);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.17, 14, 12)), isCharming ? accentMat : primaryMat, [0, 0.04, 0]);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.095, 0.38, 8, 12)), primaryMat, [-0.05, -0.24, 0.08], [0.35, 0, 0.16]);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.115, 12, 10)), secondaryMat, [-0.09, -0.48, 0.18]);
      if (!isCharming) addClawHand(ctx, rightArmGroup, boneMat, [-0.09, -0.5, 0.2], 0.95);

      leftArmGroup.position.set(0.52, 1.42, 0.04);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.17, 14, 12)), isCharming ? accentMat : primaryMat, [0, 0.04, 0]);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.095, 0.38, 8, 12)), primaryMat, [0.05, -0.24, 0.08], [0.35, 0, -0.16]);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.115, 12, 10)), secondaryMat, [0.09, -0.48, 0.18]);
      if (!isCharming) addClawHand(ctx, leftArmGroup, boneMat, [0.09, -0.5, 0.2], 0.95);

      weaponPos = [-0.1, -0.48, 0.26];
      shieldPos = [0.22, -0.36, 0.34];
      weaponScale = 1.05;
      break;
    }

    case 'titan_biped': {
      baseHeight = 2.65;
      wingAnchorY = 1.72;
      wingAnchorZ = -0.48;
      wingScale = 1.25;
      tailAnchorY = 0.88;
      tailAnchorZ = -0.52;
      tailScale = 1.15;

      // Massive pillar legs
      for (const s of [-1, 1] as const) {
        const leg = new THREE.Group();
        leg.position.set(s * 0.38, 0.86, 0);
        addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.22, 0.26, 0.52, 10)), primaryMat, [0, -0.24, 0]);
        addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.2, 0.26, 0.38, 10)), secondaryMat, [0, -0.62, 0.04]);
        addMesh(leg, trackGeo(ctx, new THREE.BoxGeometry(0.36, 0.18, 0.5)), accentMat, [0, -0.78, 0.1]);
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      // Towering armored colossus torso + glowing rune chest core
      addMesh(bodyGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.68, 0.46, 1.15, 10)), primaryMat, [0, 1.38, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.BoxGeometry(1.24, 0.56, 0.72)), secondaryMat, [0, 1.62, 0.04]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.2, 0)), emissiveMat, [0, 1.56, 0.42]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.26, 0.04, 8, 16)), accentMat, [0, 1.56, 0.4]);

      // Heavy spiked/carved shoulder pauldrons
      for (const s of [-1, 1] as const) {
        addMesh(bodyGroup, trackGeo(ctx, new THREE.DodecahedronGeometry(0.32, 0)), accentMat, [s * 0.76, 1.78, 0.02]);
        if (!isCharming) {
          addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.4, 6)), boneMat, [s * 0.86, 2.06, 0.02], [0, 0, -s * 0.45]);
        }
      }

      headGroup.position.set(0, 1.96, 0.12);

      // Massive crushing arms
      rightArmGroup.position.set(-0.84, 1.66, 0.08);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.17, 0.46, 8, 10)), primaryMat, [-0.08, -0.3, 0.08], [0.28, 0, 0.18]);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.BoxGeometry(0.34, 0.34, 0.36)), accentMat, [-0.14, -0.64, 0.2]);
      if (!isCharming) addClawHand(ctx, rightArmGroup, boneMat, [-0.14, -0.78, 0.24], 1.25);

      leftArmGroup.position.set(0.84, 1.66, 0.08);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.17, 0.46, 8, 10)), primaryMat, [0.08, -0.3, 0.08], [0.28, 0, -0.18]);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.BoxGeometry(0.34, 0.34, 0.36)), accentMat, [0.14, -0.64, 0.2]);
      if (!isCharming) addClawHand(ctx, leftArmGroup, boneMat, [0.14, -0.78, 0.24], 1.25);

      weaponPos = [-0.16, -0.68, 0.34];
      shieldPos = [0.3, -0.5, 0.42];
      weaponScale = 1.24;
      break;
    }

    case 'floating_wisp': {
      baseHeight = 2.38;
      wingAnchorY = 1.56;
      wingAnchorZ = -0.34;
      wingScale = 1.05;
      tailAnchorY = 0.72;
      tailAnchorZ = -0.36;
      tailScale = 0.95;

      // Floating tattered spectral robe / glacial cloak
      const robePts = [
        new THREE.Vector2(0.06, 0.34),
        new THREE.Vector2(0.28, 0.62),
        new THREE.Vector2(0.46, 1.02),
        new THREE.Vector2(0.4, 1.48),
        new THREE.Vector2(0.26, 1.68),
        new THREE.Vector2(0.0, 1.72),
      ];
      addMesh(bodyGroup, trackGeo(ctx, new THREE.LatheGeometry(robePts, 18)), primaryMat);
      // Tattered floating tendrils at hem
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        const tendril = new THREE.Group();
        tendril.position.set(Math.cos(a) * 0.32, 0.56, Math.sin(a) * 0.32);
        addMesh(tendril, trackGeo(ctx, new THREE.ConeGeometry(0.1, 0.48, 6)), secondaryMat, [0, -0.2, 0], [Math.PI, 0, 0]);
        bodyGroup.add(tendril);
        tendrilGroups.push(tendril);
      }
      // High spectral collar + glowing chest core
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.32, 0.08, 8, 18)), secondaryMat, [0, 1.62, 0], [Math.PI / 2, 0, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.16, 0)), emissiveMat, [0, 1.32, 0.36]);

      // Orbiting rune crystals / frost shards in haloGroup
      haloGroup.position.set(0, 1.38, 0);
      for (let i = 0; i < 5; i++) {
        const a = (i / 5) * Math.PI * 2;
        addMesh(
          haloGroup,
          trackGeo(ctx, new THREE.OctahedronGeometry(0.1, 0)),
          spec.head === 'frost_lich' ? iceGlassMat : emissiveMat,
          [Math.cos(a) * 0.85, Math.sin(a * 2) * 0.14, Math.sin(a) * 0.85],
          [0.3, a, 0.2],
          [0.7, 1.5, 0.7]
        );
      }

      headGroup.position.set(0, 1.72, 0.06);

      // Draped ghostly arms
      rightArmGroup.position.set(-0.46, 1.48, 0.04);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.17, 0.62, 10)), primaryMat, [-0.08, -0.26, 0.1], [0.45, 0, 0.24]);
      addClawHand(ctx, rightArmGroup, boneMat, [-0.14, -0.5, 0.22], 1.0);

      leftArmGroup.position.set(0.46, 1.48, 0.04);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.17, 0.62, 10)), primaryMat, [0.08, -0.26, 0.1], [0.45, 0, -0.24]);
      addClawHand(ctx, leftArmGroup, boneMat, [0.14, -0.5, 0.22], 1.0);

      weaponPos = [-0.14, -0.46, 0.28];
      shieldPos = [0.24, -0.34, 0.34];
      weaponScale = 1.08;
      break;
    }

    case 'quadruped': {
      baseHeight = 2.18;
      wingAnchorY = 1.24;
      wingAnchorZ = -0.14;
      wingScale = 1.1;
      tailAnchorY = 0.96;
      tailAnchorZ = -0.78;
      tailScale = 0.78;

      // Sculpted noble quadruped barrel torso (front chest + rear haunch)
      addMesh(bodyGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.34, 0.72, 10, 18)), primaryMat, [0, 0.96, -0.05], [Math.PI / 2, 0, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.36, 16, 14)), secondaryMat, [0, 1.02, 0.32], [0, 0, 0], [0.96, 1.04, 0.85]);
      // Arched graceful neck
      addMesh(bodyGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.18, 0.42, 8, 14)), primaryMat, [0, 1.32, 0.48], [0.48, 0, 0]);
      // Glowing woodland chest pendant
      addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.12, 0)), emissiveMat, [0, 1.06, 0.66]);

      // 4 graceful articulated legs with hooves
      const legOffsets: [number, number][] = [
        [-0.24, 0.34],
        [0.24, 0.34],
        [-0.24, -0.42],
        [0.24, -0.42],
      ];
      for (const [lx, lz] of legOffsets) {
        const leg = new THREE.Group();
        leg.position.set(lx, 0.86, lz);
        addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.085, 0.34, 8, 10)), primaryMat, [0, -0.24, 0]);
        addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.062, 0.068, 0.36, 10)), secondaryMat, [0, -0.58, 0]);
        addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.078, 0.092, 0.14, 10)), accentMat, [0, -0.78, 0.02]);
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      headGroup.position.set(0, 1.48, 0.62);

      // Subtle spirit mounts on flanks for optional weapon/shield compatibility
      rightArmGroup.position.set(-0.42, 1.12, 0.24);
      leftArmGroup.position.set(0.42, 1.12, 0.24);
      weaponPos = [-0.08, -0.05, 0.28];
      shieldPos = [0.14, -0.05, 0.24];
      weaponScale = 0.92;
      break;
    }

    case 'shell_domed': {
      baseHeight = 1.95;
      wingAnchorY = 1.06;
      wingAnchorZ = -0.35;
      wingScale = 0.92;
      tailAnchorY = 0.52;
      tailAnchorZ = -0.68;
      tailScale = 0.72;

      // Glossy domed turtle shell with rim flange & sculpted scute plates
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.SphereGeometry(0.68, 22, 16, 0, Math.PI * 2, 0, Math.PI * 0.56)),
        primaryMat,
        [0, 0.54, -0.02],
        [0, 0, 0],
        [1.06, 0.88, 1.15]
      );
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.68, 0.085, 10, 24)), accentMat, [0, 0.54, -0.02], [Math.PI / 2, 0, 0], [1.06, 1.14, 1]);
      // Soft cream plastron belly
      addMesh(bodyGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.64, 0.56, 0.24, 20)), secondaryMat, [0, 0.42, -0.02], [0, 0, 0], [1.04, 1, 1.12]);
      // Hexagonal scute plates on dome
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        addMesh(
          bodyGroup,
          trackGeo(ctx, new THREE.CylinderGeometry(0.18, 0.21, 0.06, 6)),
          accentMat,
          [Math.cos(a) * 0.4, 0.86, Math.sin(a) * 0.44 - 0.02],
          [Math.sin(a) * 0.55, 0, -Math.cos(a) * 0.55]
        );
      }

      // 4 sturdy stubby turtle legs
      const tLegs: [number, number][] = [
        [-0.44, 0.36],
        [0.44, 0.36],
        [-0.44, -0.4],
        [0.44, -0.4],
      ];
      for (const [lx, lz] of tLegs) {
        const leg = new THREE.Group();
        leg.position.set(lx, 0.42, lz);
        addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.13, 0.15, 0.36, 12)), secondaryMat, [0, -0.2, 0]);
        addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.14, 10, 10)), primaryMat, [0, -0.36, 0.06], [0, 0, 0], [1, 0.6, 1.25]);
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      headGroup.position.set(0, 0.66, 0.66);
      rightArmGroup.position.set(-0.56, 0.62, 0.42);
      leftArmGroup.position.set(0.56, 0.62, 0.42);
      weaponPos = [-0.14, 0.05, 0.26];
      shieldPos = [0.18, 0.02, 0.24];
      weaponScale = 0.85;
      break;
    }

    case 'crawler_6': {
      baseHeight = 1.65;
      wingAnchorY = 1.02;
      wingAnchorZ = -0.28;
      wingScale = 0.9;
      tailAnchorY = 0.86;
      tailAnchorZ = -0.68;
      tailScale = 0.95;

      // Armored wide carapace + segmented rear abdomen
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.SphereGeometry(0.56, 18, 14)),
        primaryMat,
        [0, 0.78, 0.04],
        [0, 0, 0],
        [1.18, 0.66, 1.05]
      );
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.SphereGeometry(0.48, 16, 14)),
        secondaryMat,
        [0, 0.88, -0.58],
        [0.18, 0, 0],
        [0.95, 0.82, 1.15]
      );
      addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.15, 0)), emissiveMat, [0, 1.16, -0.58]);

      // Scorpion iconic curved overhead stinger tail built right onto carapace!
      if (spec.head === 'scorpion') {
        baseHeight = 2.05;
        const tailCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(0, 0.92, -0.78),
          new THREE.Vector3(0, 1.38, -0.96),
          new THREE.Vector3(0, 1.88, -0.56),
          new THREE.Vector3(0, 1.98, 0.02),
        ]);
        addMesh(bodyGroup, trackGeo(ctx, new THREE.TubeGeometry(tailCurve, 18, 0.11, 10, false)), primaryMat);
        for (let i = 1; i <= 5; i++) {
          const p = tailCurve.getPoint(i / 6);
          addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.125, 0.032, 8, 14)), accentMat, [p.x, p.y, p.z], [0.4 * i, 0, 0]);
        }
        const tip = tailCurve.getPoint(1);
        addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.14, 12, 10)), emissiveMat, [tip.x, tip.y, tip.z]);
        addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.36, 8)), accentMat, [tip.x, tip.y - 0.08, tip.z + 0.2], [Math.PI * 0.72, 0, 0]);
      }

      // 6 articulated scuttling legs (3 per side)
      for (let i = 0; i < 6; i++) {
        const side = i < 3 ? -1 : 1;
        const idx = i % 3;
        const zOff = 0.28 - idx * 0.32;
        const leg = new THREE.Group();
        leg.position.set(side * 0.54, 0.72, zOff);
        addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.068, 0.34, 6, 10)), primaryMat, [side * 0.24, -0.02, 0], [0, 0, side * 1.15]);
        addMesh(leg, trackGeo(ctx, new THREE.ConeGeometry(0.065, 0.62, 8)), accentMat, [side * 0.44, -0.38, 0], [Math.PI, 0, side * 0.22]);
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      headGroup.position.set(0, 0.84, 0.56);

      // Front chelicerae / claw arms
      rightArmGroup.position.set(-0.5, 0.84, 0.44);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.09, 0.28, 8, 10)), primaryMat, [-0.14, -0.04, 0.16], [Math.PI * 0.45, 0, 0.45]);

      leftArmGroup.position.set(0.5, 0.84, 0.44);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.09, 0.28, 8, 10)), primaryMat, [0.14, -0.04, 0.16], [Math.PI * 0.45, 0, -0.45]);

      weaponPos = [-0.24, -0.04, 0.36];
      shieldPos = [0.28, -0.04, 0.34];
      weaponScale = 0.92;
      break;
    }

    case 'hydra_3': {
      baseHeight = 2.58;
      wingAnchorY = 1.46;
      wingAnchorZ = -0.32;
      wingScale = 1.15;
      tailAnchorY = 0.78;
      tailAnchorZ = -0.78;
      tailScale = 1.25;

      // Massive scaled swamp-hydra body
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.68, 20, 16)), primaryMat, [0, 0.96, -0.08], [0, 0, 0], [1.15, 0.88, 1.32]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.52, 16, 14)), secondaryMat, [0, 0.86, 0.28], [0, 0, 0], [1.0, 0.82, 0.88]);
      // Glowing dorsal swamp ridge spines
      for (let i = 0; i < 4; i++) {
        addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.36, 6)), emissiveMat, [0, 1.46 - i * 0.08, 0.12 - i * 0.28], [-0.45, 0, 0]);
      }

      // 4 heavy swamp-dragon legs
      const hLegs: [number, number][] = [
        [-0.56, 0.38],
        [0.56, 0.38],
        [-0.56, -0.46],
        [0.56, -0.46],
      ];
      for (const [lx, lz] of hLegs) {
        const leg = new THREE.Group();
        leg.position.set(lx, 0.78, lz);
        addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.16, 0.38, 8, 10)), primaryMat, [0, -0.26, 0]);
        addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.14, 0.2, 0.28, 8)), secondaryMat, [0, -0.62, 0.04]);
        addClawHand(ctx, leg, boneMat, [0, -0.72, 0.16], 1.15);
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      // 3 serpentine articulated hydra necks with dragon heads!
      const neckSpecs: { x: number; y: number; z: number; yaw: number; scale: number }[] = [
        { x: -0.46, y: 1.24, z: 0.42, yaw: -0.32, scale: 0.95 },
        { x: 0, y: 1.38, z: 0.48, yaw: 0, scale: 1.12 },
        { x: 0.46, y: 1.24, z: 0.42, yaw: 0.32, scale: 0.95 },
      ];
      for (const ns of neckSpecs) {
        const neck = new THREE.Group();
        neck.position.set(ns.x, ns.y, ns.z);
        neck.rotation.y = ns.yaw;
        const curve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(0, 0, 0),
          new THREE.Vector3(ns.x * 0.22, 0.46, 0.26),
          new THREE.Vector3(ns.x * 0.14, 0.94, 0.18),
          new THREE.Vector3(0, 1.16, 0.4),
        ]);
        addMesh(neck, trackGeo(ctx, new THREE.TubeGeometry(curve, 14, 0.115 * ns.scale, 8, false)), primaryMat);
        // Frilly swamp neck fins
        addMesh(neck, trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.3, 6)), emissiveMat, [0, 0.64, 0.08], [-0.6, 0, 0]);
        const dHead = buildDragonHead(ctx, primaryMat, boneMat, emissiveMat, ns.scale);
        dHead.position.set(0, 1.16, 0.44);
        neck.add(dHead);
        bodyGroup.add(neck);
        neckGroups.push(neck);
      }

      headGroup.position.set(0, 2.38, 0.65);
      rightArmGroup.position.set(-0.66, 1.05, 0.36);
      leftArmGroup.position.set(0.66, 1.05, 0.36);
      weaponPos = [-0.14, -0.05, 0.28];
      shieldPos = [0.18, -0.05, 0.24];
      break;
    }

    case 'cactus_pod': {
      baseHeight = 2.02;
      wingAnchorY = 1.16;
      wingAnchorZ = -0.34;
      wingScale = 0.8;
      tailAnchorY = 0.62;
      tailAnchorZ = -0.4;
      tailScale = 0.72;

      // Cute terracotta pot base + soil rim + stubby hopping pot feet
      for (const s of [-1, 1] as const) {
        const leg = new THREE.Group();
        leg.position.set(s * 0.22, 0.26, 0);
        addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.14, 12, 10)), secondaryMat, [0, -0.14, 0.04], [0, 0, 0], [1, 0.65, 1.2]);
        bodyGroup.add(leg);
        legGroups.push(leg);
      }
      addMesh(bodyGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.46, 0.34, 0.46, 18)), secondaryMat, [0, 0.44, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.46, 0.065, 10, 20)), secondaryMat, [0, 0.66, 0], [Math.PI / 2, 0, 0]);

      // Iconic fluted 8-ribbed glossy green cactus body!
      addMesh(bodyGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.36, 0.76, 12, 18)), primaryMat, [0, 1.12, 0]);
      for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2;
        addMesh(
          bodyGroup,
          trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.74, 8, 10)),
          primaryMat,
          [Math.cos(a) * 0.3, 1.12, Math.sin(a) * 0.3]
        );
        // Little golden spine tufts
        for (const sy of [0.92, 1.24]) {
          addMesh(
            bodyGroup,
            trackGeo(ctx, new THREE.ConeGeometry(0.022, 0.1, 6)),
            boneMat,
            [Math.cos(a) * 0.42, sy, Math.sin(a) * 0.42],
            [Math.sin(a) * 1.4, 0, -Math.cos(a) * 1.4]
          );
        }
      }

      headGroup.position.set(0, 1.42, 0.02);

      // Classic L-shaped saguaro cactus arms!
      rightArmGroup.position.set(-0.44, 1.06, 0.02);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.24, 8, 12)), primaryMat, [-0.14, 0, 0], [0, 0, Math.PI / 2]);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.105, 0.3, 8, 12)), primaryMat, [-0.26, 0.16, 0]);

      leftArmGroup.position.set(0.44, 1.06, 0.02);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.24, 8, 12)), primaryMat, [0.14, 0, 0], [0, 0, Math.PI / 2]);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.105, 0.3, 8, 12)), primaryMat, [0.26, 0.16, 0]);

      weaponPos = [-0.28, 0.24, 0.2];
      shieldPos = [0.34, 0.12, 0.24];
      weaponScale = 0.85;
      break;
    }

    case 'pumpkin_pod': {
      baseHeight = 1.88;
      wingAnchorY = 1.04;
      wingAnchorZ = -0.44;
      wingScale = 0.84;
      tailAnchorY = 0.52;
      tailAnchorZ = -0.5;
      tailScale = 0.78;

      // Cute bouncing leafy-vine feet
      for (const s of [-1, 1] as const) {
        const leg = new THREE.Group();
        leg.position.set(s * 0.24, 0.38, 0.02);
        addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.09, 0.16, 8, 10)), secondaryMat, [0, -0.14, 0]);
        addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.14, 12, 10)), secondaryMat, [0, -0.28, 0.06], [0, 0, 0], [1, 0.6, 1.3]);
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      // Plump 8-lobed glossy pumpkin gourd!
      for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2;
        addMesh(
          bodyGroup,
          trackGeo(ctx, new THREE.SphereGeometry(0.36, 16, 14)),
          primaryMat,
          [Math.cos(a) * 0.25, 0.84, Math.sin(a) * 0.25],
          [0, 0, 0],
          [0.92, 1.22, 0.92]
        );
      }
      // Inner warm lantern glow core
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.46, 16, 14)), emissiveMat, [0, 0.84, 0.02], [0, 0, 0], [1, 0.96, 0.96]);

      headGroup.position.set(0, 0.88, 0.06);

      // Curly green vine arms
      rightArmGroup.position.set(-0.56, 0.94, 0.04);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.085, 0.28, 8, 10)), leafMat, [-0.1, -0.14, 0.08], [0.35, 0, 0.45]);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.1, 10, 10)), accentMat, [-0.18, -0.26, 0.14]);

      leftArmGroup.position.set(0.56, 0.94, 0.04);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.085, 0.28, 8, 10)), leafMat, [0.1, -0.14, 0.08], [0.35, 0, -0.45]);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.1, 10, 10)), accentMat, [0.18, -0.26, 0.14]);

      weaponPos = [-0.18, -0.24, 0.24];
      shieldPos = [0.24, -0.2, 0.24];
      weaponScale = 0.86;
      break;
    }

    case 'bee_striped': {
      baseHeight = 1.98;
      wingAnchorY = 1.38;
      wingAnchorZ = -0.14;
      wingScale = 0.95;
      tailAnchorY = 0.96;
      tailAnchorZ = -0.6;
      tailScale = 0.7;

      // Buoyant striped bumblebee body (alternating honey-gold & espresso bands!)
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.SphereGeometry(0.46, 22, 18)),
        primaryMat,
        [0, 1.06, -0.1],
        [0.24, 0, 0],
        [0.95, 0.92, 1.24]
      );
      for (const zBand of [-0.34, -0.1, 0.12]) {
        const rad = zBand === -0.1 ? 0.445 : 0.39;
        addMesh(
          bodyGroup,
          trackGeo(ctx, new THREE.TorusGeometry(rad, 0.068, 10, 24)),
          secondaryMat,
          [0, 1.06 - zBand * 0.22, zBand],
          [0.24, 0, 0]
        );
      }
      // Cute glossy rear stinger tip
      addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.1, 0.28, 10)), secondaryMat, [0, 0.92, -0.72], [-Math.PI * 0.58, 0, 0]);
      // Fluffy golden neck ruff
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.29, 0.1, 10, 20)), accentMat, [0, 1.3, 0.2], [Math.PI * 0.42, 0, 0]);

      // 4 cute little dangling bee paws
      for (const [lx, lz] of [
        [-0.22, 0.14],
        [0.22, 0.14],
        [-0.24, -0.18],
        [0.24, -0.18],
      ] as [number, number][]) {
        const leg = new THREE.Group();
        leg.position.set(lx, 0.72, lz);
        addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.055, 0.16, 6, 8)), secondaryMat, [0, -0.1, 0]);
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      headGroup.position.set(0, 1.38, 0.32);

      rightArmGroup.position.set(-0.38, 1.18, 0.24);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.075, 0.18, 8, 10)), secondaryMat, [-0.08, -0.12, 0.08], [0.4, 0, 0.3]);

      leftArmGroup.position.set(0.38, 1.18, 0.24);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.075, 0.18, 8, 10)), secondaryMat, [0.08, -0.12, 0.08], [0.4, 0, -0.3]);

      weaponPos = [-0.1, -0.18, 0.22];
      shieldPos = [0.18, -0.14, 0.24];
      weaponScale = 0.84;
      break;
    }

    case 'dolphin_float': {
      baseHeight = 2.08;
      wingAnchorY = 1.24;
      wingAnchorZ = -0.12;
      wingScale = 0.92;
      tailAnchorY = 0.88;
      tailAnchorZ = -0.78;
      tailScale = 0.85;

      // Sleek hovering comet dolphin body curved upward gracefully!
      const bodyCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0.88, -0.76),
        new THREE.Vector3(0, 1.06, -0.26),
        new THREE.Vector3(0, 1.3, 0.24),
        new THREE.Vector3(0, 1.38, 0.48),
      ]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TubeGeometry(bodyCurve, 22, 0.29, 16, false)), primaryMat);
      // Cream belly curve
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.SphereGeometry(0.32, 18, 14)),
        secondaryMat,
        [0, 1.12, 0.1],
        [-0.3, 0, 0],
        [0.88, 0.72, 1.48]
      );
      // Sleek curved dorsal fin
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.42, 10)),
        accentMat,
        [0, 1.5, -0.14],
        [-0.48, 0, 0],
        [0.45, 1, 1.15]
      );
      // Twin horizontal tail flukes
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.ConeGeometry(0.18, 0.46, 10)),
        primaryMat,
        [-0.22, 0.84, -0.92],
        [-0.2, 0.35, 1.22],
        [0.45, 1, 0.9]
      );
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.ConeGeometry(0.18, 0.46, 10)),
        primaryMat,
        [0.22, 0.84, -0.92],
        [-0.2, -0.35, -1.22],
        [0.45, 1, 0.9]
      );

      // Swirling aqua/comet halo ring under dolphin
      haloGroup.position.set(0, 0.52, -0.05);
      addMesh(haloGroup, trackGeo(ctx, new THREE.TorusGeometry(0.68, 0.05, 10, 28)), iceGlassMat, [0, 0, 0], [Math.PI / 2, 0, 0]);
      for (let i = 0; i < 4; i++) {
        const a = (i / 4) * Math.PI * 2;
        addMesh(haloGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.09, 0)), emissiveMat, [Math.cos(a) * 0.72, 0.08, Math.sin(a) * 0.72]);
      }

      headGroup.position.set(0, 1.38, 0.46);

      // Pectoral flipper arms
      rightArmGroup.position.set(-0.34, 1.18, 0.2);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.46, 10)), primaryMat, [-0.18, -0.14, 0.04], [0.2, 0, 1.18], [0.45, 1, 1]);

      leftArmGroup.position.set(0.34, 1.18, 0.2);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.46, 10)), primaryMat, [0.18, -0.14, 0.04], [0.2, 0, -1.18], [0.45, 1, 1]);

      weaponPos = [-0.26, -0.14, 0.24];
      shieldPos = [0.28, -0.12, 0.24];
      weaponScale = 0.88;
      break;
    }

    case 'serpent_coil': {
      baseHeight = 2.28;
      wingAnchorY = 1.44;
      wingAnchorZ = -0.18;
      wingScale = 1.05;
      tailAnchorY = 0.32;
      tailAnchorZ = -0.62;
      tailScale = 1.0;

      // Coiled sinuous serpent base rings + rearing arched neck!
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.56, 0.19, 12, 26)), primaryMat, [0, 0.2, 0], [Math.PI / 2, 0, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.42, 0.16, 12, 24)), secondaryMat, [0, 0.44, -0.04], [Math.PI / 2, 0, 0]);
      const spineCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0.44, -0.18),
        new THREE.Vector3(0, 0.88, -0.26),
        new THREE.Vector3(0, 1.32, 0.04),
        new THREE.Vector3(0, 1.66, 0.22),
      ]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TubeGeometry(spineCurve, 22, 0.22, 14, false)), primaryMat);
      // Segmented ventral belly scales along upright neck
      for (let i = 0; i < 4; i++) {
        addMesh(bodyGroup, trackGeo(ctx, new THREE.BoxGeometry(0.24, 0.12, 0.12)), secondaryMat, [0, 0.78 + i * 0.22, 0.06 + i * 0.06]);
      }
      headGroup.position.set(0, 1.66, 0.24);
      rightArmGroup.position.set(-0.38, 1.32, 0.12);
      leftArmGroup.position.set(0.38, 1.32, 0.12);
      weaponPos = [-0.14, -0.1, 0.24];
      shieldPos = [0.18, -0.1, 0.24];
      break;
    }

    case 'avian_perch': {
      baseHeight = 2.04;
      wingAnchorY = 1.18;
      wingAnchorZ = -0.22;
      wingScale = 1.02;
      tailAnchorY = 0.72;
      tailAnchorZ = -0.46;
      tailScale = 0.86;

      // Slender striding bird legs with 3 splayed toes
      for (const s of [-1, 1] as const) {
        const leg = new THREE.Group();
        leg.position.set(s * 0.2, 0.66, 0.02);
        addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.055, 0.048, 0.56, 10)), orangeMat, [0, -0.3, 0]);
        for (const tx of [-0.06, 0, 0.06]) {
          addMesh(leg, trackGeo(ctx, new THREE.ConeGeometry(0.032, 0.18, 6)), orangeMat, [tx, -0.6, 0.1], [Math.PI * 0.48, 0, 0]);
        }
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      // Streamlined plump/elegant bird body + fanned tail feathers
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.42, 22, 18)), primaryMat, [0, 1.02, 0], [0.22, 0, 0], [0.95, 1.08, 1.18]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.33, 18, 14)), secondaryMat, [0, 1.04, 0.2], [0, 0, 0], [0.9, 1.02, 0.68]);
      for (let i = -1; i <= 1; i++) {
        addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.42, 8)), accentMat, [i * 0.12, 0.88, -0.52], [-Math.PI * 0.65, 0, i * 0.22]);
      }

      headGroup.position.set(0, 1.44, 0.14);
      rightArmGroup.position.set(-0.42, 1.14, 0.06);
      leftArmGroup.position.set(0.42, 1.14, 0.06);
      weaponPos = [-0.14, -0.18, 0.24];
      shieldPos = [0.2, -0.16, 0.24];
      weaponScale = 0.9;
      break;
    }

    case 'jelly_dome': {
      baseHeight = 2.18;
      wingAnchorY = 1.46;
      wingAnchorZ = -0.34;
      wingScale = 0.94;
      tailAnchorY = 0.84;
      tailAnchorZ = -0.36;
      tailScale = 0.88;

      // Glowing domed translucent jellyfish / kraken umbrella bell + 6 trailing animated tendrils!
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.SphereGeometry(0.62, 24, 18, 0, Math.PI * 2, 0, Math.PI * 0.58)),
        primaryMat,
        [0, 1.24, 0],
        [0, 0, 0],
        [1.06, 0.92, 1.06]
      );
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.62, 0.08, 10, 26)), accentMat, [0, 1.22, 0], [Math.PI / 2, 0, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.36, 16, 14)), emissiveMat, [0, 1.22, 0]);

      // 6 writhing trailing tendrils!
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        const tendril = new THREE.Group();
        tendril.position.set(Math.cos(a) * 0.38, 1.12, Math.sin(a) * 0.38);
        const tCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(0, 0, 0),
          new THREE.Vector3(Math.cos(a) * 0.14, -0.34, Math.sin(a) * 0.14),
          new THREE.Vector3(-Math.cos(a) * 0.08, -0.68, -Math.sin(a) * 0.08),
          new THREE.Vector3(Math.cos(a) * 0.1, -0.94, Math.sin(a) * 0.1),
        ]);
        addMesh(tendril, trackGeo(ctx, new THREE.TubeGeometry(tCurve, 14, 0.06, 8, false)), i % 2 === 0 ? secondaryMat : accentMat);
        bodyGroup.add(tendril);
        tendrilGroups.push(tendril);
      }

      headGroup.position.set(0, 1.38, 0.04);
      rightArmGroup.position.set(-0.56, 1.18, 0.12);
      leftArmGroup.position.set(0.56, 1.18, 0.12);
      weaponPos = [-0.14, -0.24, 0.24];
      shieldPos = [0.2, -0.2, 0.26];
      break;
    }

    case 'cloud_puff': {
      baseHeight = 2.02;
      wingAnchorY = 1.18;
      wingAnchorZ = -0.48;
      wingScale = 0.88;
      tailAnchorY = 0.68;
      tailAnchorZ = -0.52;
      tailScale = 0.72;

      // Sturdy little legs under a billowing multi-sphere cotton-cloud wool torso!
      for (const s of [-1, 1] as const) {
        const leg = new THREE.Group();
        leg.position.set(s * 0.26, 0.46, 0.02);
        addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.18, 8, 10)), secondaryMat, [0, -0.18, 0]);
        addMesh(leg, trackGeo(ctx, new THREE.SphereGeometry(0.14, 12, 10)), accentMat, [0, -0.34, 0.06], [0, 0, 0], [1, 0.62, 1.25]);
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      // Billowing 8-puff fluffy wool/cloud body
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.54, 20, 16)), primaryMat, [0, 0.94, 0]);
      for (let i = 0; i < 7; i++) {
        const a = (i / 7) * Math.PI * 2;
        addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 14, 12)), primaryMat, [Math.cos(a) * 0.36, 0.88 + (i % 2) * 0.16, Math.sin(a) * 0.36]);
      }

      headGroup.position.set(0, 1.38, 0.16);
      rightArmGroup.position.set(-0.56, 1.06, 0.12);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.18, 12, 10)), primaryMat, [-0.08, -0.12, 0.06]);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.12, 12, 10)), secondaryMat, [-0.16, -0.26, 0.14]);

      leftArmGroup.position.set(0.56, 1.06, 0.12);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.18, 12, 10)), primaryMat, [0.08, -0.12, 0.06]);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.12, 12, 10)), secondaryMat, [0.16, -0.26, 0.14]);

      weaponPos = [-0.18, -0.26, 0.24];
      shieldPos = [0.24, -0.22, 0.26];
      weaponScale = 0.92;
      break;
    }

    case 'crystal_floating': {
      baseHeight = 2.3;
      wingAnchorY = 1.48;
      wingAnchorZ = -0.32;
      wingScale = 1.05;
      tailAnchorY = 0.62;
      tailAnchorZ = -0.32;
      tailScale = 0.9;

      // Hovering multi-shard geometric arcane/celestial construct with floating core crystal!
      addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.46, 0)), primaryMat, [0, 1.08, 0], [0, 0, 0], [0.95, 1.38, 0.95]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.24, 0)), emissiveMat, [0, 0.44, 0], [0, 0, 0], [0.7, 1.25, 0.7]);
      // Orbiting geometric crystal shards in haloGroup
      haloGroup.position.set(0, 1.18, 0);
      addMesh(haloGroup, trackGeo(ctx, new THREE.TorusGeometry(0.76, 0.036, 8, 28)), accentMat, [0, 0, 0], [Math.PI / 2, 0, 0]);
      for (let i = 0; i < 4; i++) {
        const a = (i / 4) * Math.PI * 2;
        addMesh(haloGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.13, 0)), i % 2 === 0 ? emissiveMat : secondaryMat, [Math.cos(a) * 0.76, 0, Math.sin(a) * 0.76]);
      }

      headGroup.position.set(0, 1.62, 0.04);

      // Floating detached crystal gauntlet arms
      rightArmGroup.position.set(-0.76, 1.26, 0.08);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.18, 0)), accentMat, [0, -0.06, 0], [0, 0, 0.3], [0.85, 1.35, 0.85]);

      leftArmGroup.position.set(0.76, 1.26, 0.08);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.18, 0)), accentMat, [0, -0.06, 0], [0, 0, -0.3], [0.85, 1.35, 0.85]);

      weaponPos = [-0.1, -0.22, 0.24];
      shieldPos = [0.2, -0.18, 0.28];
      break;
    }

    case 'centaur_dark': {
      baseHeight = 2.58;
      wingAnchorY = 1.64;
      wingAnchorZ = -0.16;
      wingScale = 1.24;
      tailAnchorY = 1.04;
      tailAnchorZ = -0.92;
      tailScale = 1.18;

      // Heavy four-legged armored dark-fantasy beast-taur chassis + towering warrior upper torso!
      addMesh(bodyGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.4, 0.92, 10, 18)), primaryMat, [0, 1.02, -0.18], [Math.PI / 2, 0, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.BoxGeometry(0.76, 0.56, 0.44)), secondaryMat, [0, 1.54, 0.24]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.16, 0)), emissiveMat, [0, 1.58, 0.48]);
      // Spiked shoulder armor plates
      for (const s of [-1, 1] as const) {
        addMesh(bodyGroup, trackGeo(ctx, new THREE.DodecahedronGeometry(0.24, 0)), accentMat, [s * 0.52, 1.74, 0.24]);
      }

      // 4 armored charging steed legs
      for (const [lx, lz] of [
        [-0.32, 0.28],
        [0.32, 0.28],
        [-0.32, -0.62],
        [0.32, -0.62],
      ] as [number, number][]) {
        const leg = new THREE.Group();
        leg.position.set(lx, 0.9, lz);
        addMesh(leg, trackGeo(ctx, new THREE.CapsuleGeometry(0.115, 0.36, 8, 10)), primaryMat, [0, -0.26, 0]);
        addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.085, 0.11, 0.42, 10)), secondaryMat, [0, -0.66, 0]);
        addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.1, 0.12, 0.16, 8)), accentMat, [0, -0.86, 0.04]);
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      headGroup.position.set(0, 1.88, 0.28);

      rightArmGroup.position.set(-0.56, 1.66, 0.24);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.42, 8, 10)), primaryMat, [-0.06, -0.26, 0.08], [0.34, 0, 0.16]);
      addClawHand(ctx, rightArmGroup, boneMat, [-0.1, -0.52, 0.22], 1.1);

      leftArmGroup.position.set(0.56, 1.66, 0.24);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.11, 0.42, 8, 10)), primaryMat, [0.06, -0.26, 0.08], [0.34, 0, -0.16]);
      addClawHand(ctx, leftArmGroup, boneMat, [0.1, -0.52, 0.22], 1.1);

      weaponPos = [-0.12, -0.52, 0.3];
      shieldPos = [0.24, -0.38, 0.38];
      weaponScale = 1.18;
      break;
    }

    case 'snail_shell': {
      baseHeight = 1.82;
      wingAnchorY = 1.08;
      wingAnchorZ = -0.36;
      wingScale = 0.85;
      tailAnchorY = 0.34;
      tailAnchorZ = -0.78;
      tailScale = 0.72;

      // Soft gliding mollusk foot + big coiled glossy spiral shell on back!
      addMesh(bodyGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.28, 0.86, 10, 16)), secondaryMat, [0, 0.28, 0.04], [Math.PI / 2, 0, 0], [1.18, 1, 0.65]);
      // Layered spiral shell (concentric torus rings!)
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.46, 0.24, 14, 24)), primaryMat, [0, 0.84, -0.16], [0, Math.PI / 2, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.26, 0.14, 12, 20)), accentMat, [0, 0.84, -0.16], [0, Math.PI / 2, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.18, 12, 10)), emissiveMat, [-0.26, 0.84, -0.16]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.18, 12, 10)), emissiveMat, [0.26, 0.84, -0.16]);

      headGroup.position.set(0, 0.52, 0.58);
      rightArmGroup.position.set(-0.42, 0.56, 0.36);
      leftArmGroup.position.set(0.42, 0.56, 0.36);
      weaponPos = [-0.14, 0.06, 0.26];
      shieldPos = [0.2, 0.04, 0.24];
      weaponScale = 0.85;
      break;
    }

    case 'mech_tank': {
      baseHeight = 2.24;
      wingAnchorY = 1.44;
      wingAnchorZ = -0.44;
      wingScale = 1.04;
      tailAnchorY = 0.74;
      tailAnchorZ = -0.64;
      tailScale = 0.88;

      // Armored clockwork/tank dual caterpillar treads + heavy riveted chassis!
      for (const s of [-1, 1] as const) {
        const leg = new THREE.Group();
        leg.position.set(s * 0.48, 0.34, 0);
        addMesh(leg, trackGeo(ctx, new THREE.BoxGeometry(0.28, 0.36, 1.12)), secondaryMat, [0, 0, 0]);
        for (const wz of [-0.36, 0, 0.36]) {
          addMesh(leg, trackGeo(ctx, new THREE.CylinderGeometry(0.16, 0.16, 0.32, 12)), accentMat, [0, -0.04, wz], [0, 0, Math.PI / 2]);
        }
        bodyGroup.add(leg);
        legGroups.push(leg);
      }

      // Riveted armored turret torso + glowing furnace core
      addMesh(bodyGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.58, 0.64, 0.94, 12)), primaryMat, [0, 1.06, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.6, 0.06, 8, 22)), accentMat, [0, 0.66, 0], [Math.PI / 2, 0, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.22, 14, 12)), emissiveMat, [0, 1.08, 0.54]);

      headGroup.position.set(0, 1.56, 0.08);

      // Heavy mechanical piston arms
      rightArmGroup.position.set(-0.74, 1.24, 0.08);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.14, 0.16, 0.54, 10)), secondaryMat, [-0.06, -0.22, 0.12], [0.42, 0, 0.18]);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.18, 0.18, 0.28, 12)), accentMat, [-0.1, -0.46, 0.28], [Math.PI * 0.5, 0, 0]);

      leftArmGroup.position.set(0.74, 1.24, 0.08);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.14, 0.16, 0.54, 10)), secondaryMat, [0.06, -0.22, 0.12], [0.42, 0, -0.18]);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.18, 0.18, 0.28, 12)), accentMat, [0.1, -0.46, 0.28], [Math.PI * 0.5, 0, 0]);

      weaponPos = [-0.12, -0.46, 0.4];
      shieldPos = [0.24, -0.36, 0.42];
      weaponScale = 1.1;
      break;
    }
  }

  // =========================================================================
  // 2. BESPOKE HEAD SCULPTURE (All 33 unique recognizable heads!)
  // =========================================================================
  switch (spec.head) {
    case 'axolotl': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.4, 24, 20)), primaryMat, [0, 0.26, 0], [0, 0, 0], [1.14, 0.92, 0.98]);
      addCuteFace(ctx, headGroup, { eyeX: 0.18, eyeY: 0.28, eyeZ: 0.35, eyeScale: 1.05, showSmile: true });
      // 6 iconic frilly feathery pink external gill plumes (3 per side)!
      for (const s of [-1, 1] as const) {
        for (let i = 0; i < 3; i++) {
          const ang = -0.35 + i * 0.42;
          addMesh(
            headGroup,
            trackGeo(ctx, new THREE.CapsuleGeometry(0.055, 0.28, 8, 10)),
            accentMat,
            [s * 0.46, 0.22 + i * 0.14, -0.02],
            [0, 0, s * (1.28 - ang * 0.65)]
          );
          addMesh(
            headGroup,
            trackGeo(ctx, new THREE.SphereGeometry(0.075, 10, 10)),
            pinkMat,
            [s * (0.58 - i * 0.03), 0.24 + i * 0.17, -0.02]
          );
        }
      }
      if (appearance.hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.11, 12, 10)), iceGlassMat, [0, 0.66, 0.06]);
      }
      break;
    }

    case 'frog': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.39, 22, 18)), primaryMat, [0, 0.22, 0.02], [0, 0, 0], [1.16, 0.84, 1.0]);
      // Twin iconic top-mounted frog eye mounds!
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.155, 16, 14)), primaryMat, [s * 0.21, 0.5, 0.14]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.21, eyeY: 0.5, eyeZ: 0.26, eyeScale: 1.02, blushY: 0.2, blushX: 0.3, showSmile: true });
      if (appearance.hasCrest) {
        // Jaunty bard beret + golden feather!
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.28, 16, 12)), accentMat, [-0.04, 0.62, -0.06], [0.1, 0, 0.24], [1.15, 0.45, 1.05]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.34, 8)), secondaryMat, [-0.26, 0.78, -0.08], [-0.2, 0, 0.55]);
      }
      break;
    }

    case 'penguin': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.38, 22, 18)), primaryMat, [0, 0.26, 0], [0, 0, 0], [1.04, 0.98, 1.02]);
      // Cream twin-lobe penguin face mask
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.24, 16, 14)), secondaryMat, [-0.1, 0.24, 0.18], [0, 0, 0], [0.85, 1.0, 0.75]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.24, 16, 14)), secondaryMat, [0.1, 0.24, 0.18], [0, 0, 0], [0.85, 1.0, 0.75]);
      // Bright orange triangular beak
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.24, 12)), orangeMat, [0, 0.18, 0.4], [Math.PI * 0.54, 0, 0]);
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.31, eyeZ: 0.34, eyeScale: 0.98, blushY: 0.19 });
      if (appearance.hasCrest) {
        // Cute snow-explorer goggles/helmet crest
        addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.32, 0.055, 8, 20)), accentMat, [0, 0.44, 0.02], [Math.PI * 0.42, 0, 0]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.09, 12, 10)), iceGlassMat, [-0.12, 0.48, 0.3]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.09, 12, 10)), iceGlassMat, [0.12, 0.48, 0.3]);
      }
      break;
    }

    case 'bear': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.4, 22, 18)), primaryMat, [0, 0.26, 0], [0, 0, 0], [1.08, 0.98, 1.0]);
      // Round plush bear ears
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.145, 14, 12)), primaryMat, [s * 0.32, 0.56, -0.02], [0, 0, 0], [1, 1, 0.65]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.085, 12, 10)), secondaryMat, [s * 0.32, 0.56, 0.05], [0, 0, 0], [1, 1, 0.55]);
      }
      // Soft muzzle + button nose
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.17, 16, 14)), secondaryMat, [0, 0.17, 0.34], [0, 0, 0], [1.18, 0.85, 0.85]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.062, 12, 10)), darkMat, [0, 0.22, 0.47], [0, 0, 0], [1.2, 0.82, 0.75]);
      addCuteFace(ctx, headGroup, { eyeX: 0.17, eyeY: 0.33, eyeZ: 0.34, eyeScale: 0.96, blushY: 0.2, blushX: 0.28 });
      if (appearance.hasCrest) {
        // Golden honey drip pot hat!
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.14, 0.18, 0.2, 14)), accentMat, [0.06, 0.68, -0.02], [0, 0, -0.18]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.14, 0.04, 8, 14)), emissiveMat, [0.08, 0.77, -0.02], [Math.PI / 2, 0, -0.18]);
      }
      break;
    }

    case 'rabbit': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.37, 22, 18)), primaryMat, [0, 0.24, 0], [0, 0, 0], [1.06, 0.96, 1.0]);
      // Super tall iconic bunny ears (one playfully tilted!)
      addMesh(headGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.095, 0.54, 10, 14)), primaryMat, [-0.18, 0.78, -0.04], [-0.1, 0, 0.18], [0.9, 1, 0.55]);
      addMesh(headGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.055, 0.42, 8, 10)), pinkMat, [-0.18, 0.78, 0.01], [-0.1, 0, 0.18], [0.9, 1, 0.45]);
      addMesh(headGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.095, 0.54, 10, 14)), primaryMat, [0.22, 0.72, -0.02], [0.16, 0, -0.45], [0.9, 1, 0.55]);
      addMesh(headGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.055, 0.42, 8, 10)), pinkMat, [0.22, 0.72, 0.03], [0.16, 0, -0.45], [0.9, 1, 0.45]);
      // Pink bunny nose
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.048, 10, 10)), pinkMat, [0, 0.21, 0.37]);
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.29, eyeZ: 0.33, eyeScale: 1.04, showSmile: true });
      if (appearance.hasCrest) {
        // Luminous golden crescent moon emblem on forehead!
        addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.11, 0.032, 8, 18, Math.PI * 1.35)), emissiveMat, [0, 0.46, 0.32], [0, 0, 0.65]);
      }
      break;
    }

    case 'turtle': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.29, 20, 16)), secondaryMat, [0, 0.14, 0.08], [0, 0, 0], [1.02, 0.94, 1.18]);
      addCuteFace(ctx, headGroup, { eyeX: 0.14, eyeY: 0.2, eyeZ: 0.34, eyeScale: 0.94, showSmile: true });
      if (appearance.hasCrest) {
        // Tiny cheerful leaf sprout on forehead
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.022, 0.028, 0.22, 8)), leafMat, [0, 0.44, 0.08]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.09, 10, 8)), leafMat, [-0.08, 0.54, 0.08], [0, 0, 0.4], [1.3, 0.45, 0.8]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.09, 10, 8)), leafMat, [0.08, 0.54, 0.08], [0, 0, -0.4], [1.3, 0.45, 0.8]);
      }
      break;
    }

    case 'cactus': {
      // Face sculpted directly onto the ribbed cactus crown + big blooming flower!
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: -0.02, eyeZ: 0.37, eyeScale: 0.98, showSmile: true });
      if (appearance.hasCrest) {
        // Vibrant 5-petal tropical desert flower on top!
        for (let i = 0; i < 5; i++) {
          const a = (i / 5) * Math.PI * 2;
          addMesh(
            headGroup,
            trackGeo(ctx, new THREE.SphereGeometry(0.14, 14, 12)),
            pinkMat,
            [Math.cos(a) * 0.18, 0.46, Math.sin(a) * 0.18],
            [0, -a, 0.35],
            [1.2, 0.42, 0.95]
          );
        }
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.11, 14, 12)), emissiveMat, [0, 0.5, 0]);
      }
      break;
    }

    case 'cat': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.38, 22, 18)), primaryMat, [0, 0.25, 0], [0, 0, 0], [1.1, 0.94, 1.0]);
      // Pointed kitty ears + pink inner triangles
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.32, 10)), primaryMat, [s * 0.24, 0.58, -0.02], [0, 0, -s * 0.28]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.2, 8)), pinkMat, [s * 0.24, 0.56, 0.06], [0, 0, -s * 0.28]);
        // 3 crisp whiskers per cheek!
        for (let w = -1; w <= 1; w++) {
          addMesh(
            headGroup,
            trackGeo(ctx, new THREE.CylinderGeometry(0.01, 0.01, 0.22, 6)),
            accentMat,
            [s * 0.4, 0.19 + w * 0.045, 0.26],
            [0, 0, Math.PI / 2 + s * w * 0.18]
          );
        }
      }
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.045, 10, 10)), pinkMat, [0, 0.21, 0.38]);
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.29, eyeZ: 0.34, eyeScale: 1.04, showSmile: true });
      if (appearance.hasCrest) {
        // Fluffy cloud puff curl on forehead
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.12, 12, 10)), secondaryMat, [0, 0.62, 0.12]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.09, 10, 10)), secondaryMat, [-0.1, 0.6, 0.1]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.09, 10, 10)), secondaryMat, [0.1, 0.6, 0.1]);
      }
      break;
    }

    case 'bee': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 20, 16)), primaryMat, [0, 0.18, 0.06], [0, 0, 0], [1.06, 0.96, 0.96]);
      addCuteFace(ctx, headGroup, { eyeX: 0.14, eyeY: 0.21, eyeZ: 0.33, eyeScale: 0.98, showSmile: true });
      // Twin bobbing honeybee antennae
      for (const s of [-1, 1] as const) {
        const antCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(s * 0.1, 0.44, 0.08),
          new THREE.Vector3(s * 0.2, 0.66, 0.18),
          new THREE.Vector3(s * 0.28, 0.74, 0.26),
        ]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(antCurve, 10, 0.022, 8, false)), secondaryMat);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.06, 10, 10)), emissiveMat, [s * 0.28, 0.74, 0.26]);
      }
      if (appearance.hasCrest) {
        // Tiny royal golden bee crown!
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.13, 0.11, 0.13, 12)), accentMat, [0, 0.54, 0.04]);
        for (let i = 0; i < 5; i++) {
          const a = (i / 5) * Math.PI * 2;
          addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.042, 0.12, 6)), accentMat, [Math.cos(a) * 0.11, 0.64, Math.sin(a) * 0.11 + 0.04]);
        }
      }
      break;
    }

    case 'pumpkin': {
      // Glowing carved triangular eyes + cheerful jack-o'-lantern smile!
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.16, 3)), emissiveMat, [-0.18, 0.1, 0.48], [0, 0, 0.1]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.16, 3)), emissiveMat, [0.18, 0.1, 0.48], [0, 0, -0.1]);
      const grinPts = [
        new THREE.Vector3(-0.24, -0.06, 0.46),
        new THREE.Vector3(-0.1, -0.16, 0.5),
        new THREE.Vector3(0, -0.12, 0.52),
        new THREE.Vector3(0.1, -0.16, 0.5),
        new THREE.Vector3(0.24, -0.06, 0.46),
      ];
      addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(grinPts), 14, 0.036, 8, false)), emissiveMat);
      // Leafy stem + crooked witch-lantern hat
      const stem = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0.42, 0),
        new THREE.Vector3(0.04, 0.64, -0.02),
        new THREE.Vector3(0.16, 0.76, -0.06),
      ]);
      addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(stem, 10, 0.055, 8, false)), leafMat);
      if (appearance.hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.46, 0.46, 0.05, 18)), secondaryMat, [0, 0.48, -0.02]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.32, 0.64, 14)), secondaryMat, [-0.04, 0.78, -0.04], [0, 0, 0.14]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.3, 0.04, 8, 18)), accentMat, [0, 0.54, -0.02], [Math.PI / 2, 0, 0]);
      }
      break;
    }

    case 'wolf': {
      // Heroic anime/Zelda storm-wolf head with sharp snout & swept ears
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.35, 20, 16)), primaryMat, [0, 0.26, 0], [0, 0, 0], [1.02, 0.94, 1.12]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.18, 0.44, 12)), secondaryMat, [0, 0.18, 0.4], [Math.PI * 0.5, 0, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.055, 10, 10)), darkMat, [0, 0.22, 0.6]);
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.13, 0.42, 10)), primaryMat, [s * 0.22, 0.6, -0.08], [-0.34, 0, -s * 0.26]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.07, 0.26, 8)), secondaryMat, [s * 0.22, 0.58, -0.02], [-0.34, 0, -s * 0.26]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.31, eyeZ: 0.31, eyeScale: 0.96, browTilt: -0.26, browMat: primaryMat });
      if (appearance.hasCrest) {
        // Jagged glowing lightning bolt crest on brow
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.44, 6)), emissiveMat, [0, 0.64, 0.12], [-0.55, 0, 0]);
      }
      break;
    }

    case 'shark': {
      // Bold stylized surfboard-warrior shark head + tall dorsal fin + wide toothy grin!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.38, 22, 18)), primaryMat, [0, 0.26, 0.04], [0, 0, 0], [1.08, 0.92, 1.24]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 16, 14)), secondaryMat, [0, 0.14, 0.18], [0, 0, 0], [1.0, 0.62, 1.05]);
      // Wide row of crisp white shark teeth!
      for (let i = -2; i <= 2; i++) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.036, 0.1, 6)), boneMat, [i * 0.075, 0.12, 0.46 - Math.abs(i) * 0.04], [Math.PI, 0, 0]);
      }
      // Iconic curved shark dorsal fin on top of head!
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.16, 0.56, 10)), primaryMat, [0, 0.66, -0.06], [-0.45, 0, 0], [0.42, 1, 1.15]);
      addCuteFace(ctx, headGroup, { eyeX: 0.2, eyeY: 0.31, eyeZ: 0.34, eyeScale: 0.96, browTilt: -0.28, browMat: accentMat });
      if (appearance.hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.28, 0.04, 8, 18)), emissiveMat, [0, 0.46, 0.16], [Math.PI * 0.4, 0, 0]);
      }
      break;
    }

    case 'owl': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.37, 22, 18)), primaryMat, [0, 0.26, 0], [0, 0, 0], [1.08, 0.98, 0.98]);
      // Owl heart-shaped facial disc + hooked golden beak
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.22, 16, 14)), secondaryMat, [-0.12, 0.28, 0.22], [0, 0, 0], [0.95, 1.0, 0.55]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.22, 16, 14)), secondaryMat, [0.12, 0.28, 0.22], [0, 0, 0], [0.95, 1.0, 0.55]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.2, 8)), accentMat, [0, 0.18, 0.38], [Math.PI * 0.62, 0, 0]);
      // Large round golden astral owl eyes
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.31, eyeZ: 0.34, eyeScale: 1.12, browTilt: -0.18, browMat: accentMat });
      // Feathered ear tufts
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.34, 8)), primaryMat, [s * 0.28, 0.52, -0.02], [-0.25, 0, -s * 0.48]);
      }
      if (appearance.hasCrest) {
        // Pointed Astral Wizard Hat with glowing star band!
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.46, 0.46, 0.045, 20)), primaryMat, [0, 0.56, 0]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.32, 0.68, 16)), primaryMat, [0.05, 0.88, -0.04], [-0.15, 0, -0.16]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.31, 0.04, 8, 20)), emissiveMat, [0, 0.6, 0], [Math.PI / 2, 0, 0]);
      }
      break;
    }

    case 'tiger': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.37, 22, 18)), primaryMat, [0, 0.26, 0], [0, 0, 0], [1.1, 0.96, 1.04]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.18, 16, 14)), secondaryMat, [0, 0.16, 0.32], [0, 0, 0], [1.22, 0.82, 0.85]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.055, 10, 10)), pinkMat, [0, 0.22, 0.45]);
      // Rounded tiger ears + crisp dark cheek stripes!
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.125, 14, 12)), primaryMat, [s * 0.28, 0.56, -0.02], [0, 0, 0], [1, 1, 0.6]);
        addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.16, 0.042, 0.06)), darkMat, [s * 0.34, 0.24, 0.18], [0, s * 0.4, s * 0.15]);
        addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.14, 0.04, 0.06)), darkMat, [s * 0.34, 0.16, 0.18], [0, s * 0.4, -s * 0.1]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.32, eyeZ: 0.34, eyeScale: 0.98, browTilt: -0.25, browMat: darkMat, showSmile: true, singleFang: true });
      if (appearance.hasCrest) {
        // Blazing flame crest tuft on forehead
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.42, 8)), emissiveMat, [0, 0.66, 0.06], [-0.35, 0, 0]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.3, 8)), accentMat, [-0.11, 0.6, 0.02], [-0.3, 0, 0.32]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.3, 8)), accentMat, [0.11, 0.6, 0.02], [-0.3, 0, -0.32]);
      }
      break;
    }

    case 'stag': {
      // Noble woodland stag head with slender snout & glowing branching antlers!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.28, 20, 16)), primaryMat, [0, 0.2, 0], [0, 0, 0], [0.95, 0.94, 1.24]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.15, 0.38, 12)), secondaryMat, [0, 0.14, 0.36], [Math.PI * 0.52, 0, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.05, 10, 10)), darkMat, [0, 0.18, 0.54]);
      // Expressive deer ears
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.065, 0.26, 8, 10)), primaryMat, [s * 0.28, 0.34, -0.1], [-0.2, 0, -s * 0.72], [0.85, 1, 0.45]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.15, eyeY: 0.25, eyeZ: 0.26, eyeScale: 0.94 });
      if (appearance.hasCrest) {
        // Magnificent branching golden crystal stag antlers!
        for (const s of [-1, 1] as const) {
          const mainAntler = new THREE.CatmullRomCurve3([
            new THREE.Vector3(s * 0.1, 0.42, 0),
            new THREE.Vector3(s * 0.28, 0.74, -0.06),
            new THREE.Vector3(s * 0.44, 1.08, -0.02),
            new THREE.Vector3(s * 0.38, 1.32, 0.08),
          ]);
          addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(mainAntler, 14, 0.042, 8, false)), accentMat);
          addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.036, 0.32, 6)), emissiveMat, [s * 0.24, 0.84, 0.1], [0.45, 0, -s * 0.42]);
          addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.032, 0.28, 6)), emissiveMat, [s * 0.52, 1.12, -0.02], [0, 0, -s * 0.65]);
        }
      }
      break;
    }

    case 'falcon': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.34, 20, 16)), primaryMat, [0, 0.25, 0.02], [0, 0, 0], [0.98, 0.94, 1.12]);
      // Sharp aerodynamic golden raptor beak
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.13, 0.38, 10)), accentMat, [0, 0.2, 0.4], [Math.PI * 0.55, 0, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.15, 8)), accentMat, [0, 0.12, 0.54], [Math.PI * 0.85, 0, 0]);
      // Swept aerodynamic side feathers
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.48, 8)), accentMat, [s * 0.28, 0.34, -0.22], [-0.88, 0, -s * 0.34]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.3, eyeZ: 0.3, eyeScale: 0.96, browTilt: -0.32, browMat: accentMat });
      if (appearance.hasCrest) {
        // Electric aero-visor crest
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.52, 6)), emissiveMat, [0, 0.62, -0.14], [-0.72, 0, 0]);
      }
      break;
    }

    case 'mantis': {
      // Iconic inverted-triangle praying mantis head + big faceted compound eyes!
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.32, 0.46, 3)), primaryMat, [0, 0.28, 0.04], [Math.PI, 0, 0], [1.18, 1, 0.88]);
      // Huge glossy slanted compound mantis eyes at top corners
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.145, 16, 14)), emissiveMat, [s * 0.24, 0.38, 0.16], [0, -s * 0.3, s * 0.2], [1.05, 1.22, 0.82]);
        // Long sweeping jade antennae
        const ant = new THREE.CatmullRomCurve3([
          new THREE.Vector3(s * 0.08, 0.48, 0.12),
          new THREE.Vector3(s * 0.26, 0.8, 0.08),
          new THREE.Vector3(s * 0.48, 0.96, -0.14),
        ]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(ant, 12, 0.02, 6, false)), accentMat);
      }
      if (appearance.hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.34, 6)), accentMat, [0, 0.62, 0.04], [-0.35, 0, 0]);
      }
      break;
    }

    case 'panda': {
      // Iconic white panda head + classic dark oval eye patches + round black ears + crimson martial headband!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.4, 22, 18)), primaryMat, [0, 0.26, 0], [0, 0, 0], [1.1, 0.96, 1.0]);
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.14, 14, 12)), secondaryMat, [s * 0.31, 0.56, -0.02], [0, 0, 0], [1, 1, 0.6]);
        // Iconic panda dark eye patches!
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.145, 14, 12)), secondaryMat, [s * 0.17, 0.3, 0.31], [0, 0, -s * 0.28], [1.12, 1.24, 0.48]);
      }
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.055, 10, 10)), secondaryMat, [0, 0.2, 0.4]);
      addCuteFace(ctx, headGroup, { eyeX: 0.17, eyeY: 0.3, eyeZ: 0.36, eyeScale: 0.9, browTilt: -0.18, browMat: secondaryMat, showSmile: true });
      if (appearance.hasCrest) {
        // Martial-arts crimson headband with twin flowing tails!
        addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.38, 0.05, 8, 22)), accentMat, [0, 0.44, 0], [Math.PI / 2, 0, 0]);
        addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.1, 0.46, 0.03)), accentMat, [-0.1, 0.28, -0.44], [0.4, 0, 0.24]);
        addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.1, 0.38, 0.03)), accentMat, [0.1, 0.32, -0.44], [0.45, 0, -0.28]);
      }
      break;
    }

    case 'crab': {
      // Wide coral crab brow + iconic twin tall upright eyestalks!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 18, 14)), primaryMat, [0, 0.1, 0], [0, 0, 0], [1.35, 0.72, 0.92]);
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.045, 0.055, 0.34, 10)), primaryMat, [s * 0.19, 0.34, 0.08], [0, 0, -s * 0.18]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.125, 14, 12)), primaryMat, [s * 0.22, 0.52, 0.1]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.22, eyeY: 0.52, eyeZ: 0.2, eyeScale: 0.95, blushY: 0.14, blushX: 0.28, showSmile: true });
      if (appearance.hasCrest) {
        // Branching coral crown
        for (let i = -1; i <= 1; i++) {
          addMesh(headGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.045, 0.28, 6, 8)), accentMat, [i * 0.14, 0.4, -0.1], [-0.2, 0, -i * 0.35]);
        }
      }
      break;
    }

    case 'dolphin': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 20, 16)), primaryMat, [0, 0.16, 0], [0, 0, 0], [1.0, 0.96, 1.12]);
      // Classic sleek dolphin rostrum/snout
      addMesh(headGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.095, 0.3, 8, 12)), primaryMat, [0, 0.06, 0.36], [Math.PI * 0.52, 0, 0]);
      addCuteFace(ctx, headGroup, { eyeX: 0.17, eyeY: 0.21, eyeZ: 0.25, eyeScale: 0.96, blushY: 0.12 });
      if (appearance.hasCrest) {
        // Shining comet star tiara on forehead
        addMesh(headGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.12, 0)), emissiveMat, [0, 0.44, 0.14]);
      }
      break;
    }

    case 'chameleon': {
      // Sculpted helmeted chameleon casque + independent turret-cone eyes!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.34, 20, 16)), primaryMat, [0, 0.24, 0.04], [0, 0, 0], [0.96, 0.95, 1.18]);
      // Sweeping cranial casque crest
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.24, 0.58, 10)), primaryMat, [0, 0.54, -0.14], [-0.55, 0, 0], [0.58, 1, 1.15]);
      // Iconic twin cone turret eyes!
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.22, 14)), accentMat, [s * 0.28, 0.3, 0.18], [0, 0, -s * 1.25]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.075, 12, 10)), emissiveMat, [s * 0.36, 0.32, 0.2]);
      }
      // Curled neon spiral tongue peeking out!
      addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.08, 0.025, 8, 14, Math.PI * 1.5)), pinkMat, [0, 0.12, 0.44], [0, Math.PI / 2, 0]);
      break;
    }

    case 'phoenix': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.34, 20, 16)), primaryMat, [0, 0.25, 0], [0, 0, 0], [0.98, 0.98, 1.08]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.12, 0.34, 10)), accentMat, [0, 0.2, 0.38], [Math.PI * 0.54, 0, 0]);
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.3, eyeZ: 0.3, eyeScale: 0.98, browTilt: -0.22, browMat: accentMat });
      if (appearance.hasCrest) {
        // Magnificent blazing 5-plume phoenix flame crown!
        for (let i = -2; i <= 2; i++) {
          const h = 0.62 - Math.abs(i) * 0.11;
          addMesh(
            headGroup,
            trackGeo(ctx, new THREE.ConeGeometry(0.078, h, 8)),
            i % 2 === 0 ? emissiveMat : accentMat,
            [i * 0.11, 0.58 + (2 - Math.abs(i)) * 0.06, -0.08 - Math.abs(i) * 0.04],
            [-0.45, 0, -i * 0.22]
          );
        }
      }
      break;
    }

    case 'pharaoh': {
      // Sculpted desert golem head with royal Pharaoh Nemes striped headdress + cobra crest!
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.42, 0.44, 0.42)), secondaryMat, [0, 0.26, 0]);
      // Nemes headdress sweeping flaps
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.84, 0.58, 0.18)), accentMat, [0, 0.28, -0.08]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.22, 0.64, 0.22)), primaryMat, [-0.36, 0.04, 0.02], [0, 0, 0.12]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.22, 0.64, 0.22)), primaryMat, [0.36, 0.04, 0.02], [0, 0, -0.12]);
      // Glowing turquoise desert guardian eyes
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.32, 0.085, 0.08)), emissiveMat, [0, 0.3, 0.21]);
      if (appearance.hasCrest) {
        // Golden uraeus cobra emblem
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.36, 8)), accentMat, [0, 0.64, 0.18], [0.25, 0, 0]);
        addMesh(headGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.08, 0)), emissiveMat, [0, 0.58, 0.26]);
      }
      break;
    }

    case 'mecha': {
      // Crisp beveled Chibi-Mecha helmet + luminous cyclops visor + V-fin antennas!
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.56, 0.48, 0.52)), primaryMat, [0, 0.28, 0]);
      // Glowing curved mecha visor bar
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.46, 0.16, 0.08)), emissiveMat, [0, 0.28, 0.25]);
      // Side ear sensor pods
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.11, 0.11, 0.1, 12)), accentMat, [s * 0.32, 0.28, 0], [0, 0, Math.PI / 2]);
      }
      if (appearance.hasCrest) {
        // Iconic Hero Mecha V-Fin Antenna!
        addMesh(headGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.08, 0)), accentMat, [0, 0.48, 0.28]);
        addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.06, 0.44, 0.04)), accentMat, [-0.18, 0.62, 0.26], [0, 0, 0.85]);
        addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.06, 0.44, 0.04)), accentMat, [0.18, 0.62, 0.26], [0, 0, -0.85]);
      }
      break;
    }

    case 'scorpion': {
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.44, 0.26, 0.38)), primaryMat, [0, 0.14, 0.04]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.075, 10, 10)), emissiveMat, [-0.14, 0.2, 0.22]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.075, 10, 10)), emissiveMat, [0.14, 0.2, 0.22]);
      // Sharp faceted sapphire chelicerae fangs
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.05, 0.22, 6)), accentMat, [s * 0.12, 0.06, 0.28], [Math.PI * 0.56, 0, -s * 0.35]);
      }
      if (appearance.hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.14, 0)), emissiveMat, [0, 0.34, 0.06], [0, 0, 0], [0.8, 1.4, 0.8]);
      }
      break;
    }

    case 'skull_hood': {
      // Deep ominous reaper cowl hood + pale bone skull + glowing ember sockets!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.4, 16, 14)), primaryMat, [0, 0.26, -0.04], [0, 0, 0], [1.06, 1.12, 1.15]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.32, 0.56, 10)), primaryMat, [0, 0.48, -0.32], [-0.82, 0, 0]);
      // Carved skull face inside shadow
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.24, 14, 12)), boneMat, [0, 0.24, 0.12], [0, 0, 0], [0.92, 1.04, 0.92]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.22, 0.14, 0.18)), boneMat, [0, 0.06, 0.18]);
      addDarkEyes(ctx, headGroup, emissiveMat, darkMat, 0.1, 0.26, 0.32, 1.0);
      if (appearance.hasCrest) {
        // Jagged crown of iron thorns
        for (let i = -2; i <= 2; i++) {
          addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.04, 0.28, 5)), accentMat, [i * 0.12, 0.62, 0.12 - Math.abs(i) * 0.05], [0.2, 0, -i * 0.18]);
        }
      }
      break;
    }

    case 'gargoyle': {
      // Snarling obsidian stone gargoyle head + bat ears + curved demonic horns + fangs!
      addMesh(headGroup, trackGeo(ctx, new THREE.DodecahedronGeometry(0.34, 0)), primaryMat, [0, 0.26, 0.02], [0, 0, 0], [1.05, 0.96, 1.1]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.32, 0.16, 0.26)), primaryMat, [0, 0.08, 0.24]);
      addDarkEyes(ctx, headGroup, emissiveMat, darkMat, 0.14, 0.3, 0.3, 1.08);
      // Pointed bat-stone ears & tusks
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.42, 6)), primaryMat, [s * 0.34, 0.42, -0.06], [-0.3, 0, -s * 0.72]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.036, 0.15, 5)), boneMat, [s * 0.12, 0.12, 0.36], [0.2, 0, 0]);
      }
      if (appearance.hasCrest) {
        for (const s of [-1, 1] as const) {
          const horn = new THREE.CatmullRomCurve3([
            new THREE.Vector3(s * 0.16, 0.46, 0.04),
            new THREE.Vector3(s * 0.34, 0.72, -0.14),
            new THREE.Vector3(s * 0.28, 0.94, -0.34),
          ]);
          addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(horn, 12, 0.052, 7, false)), boneMat);
        }
      }
      break;
    }

    case 'spider': {
      // Dread spider head with 6 glowing crimson malice eyes & venomous fangs!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 16, 14)), primaryMat, [0, 0.16, 0.02], [0, 0, 0], [1.14, 0.88, 1.06]);
      // 6 glowing spider eyes!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.068, 10, 10)), emissiveMat, [-0.1, 0.22, 0.32]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.068, 10, 10)), emissiveMat, [0.1, 0.22, 0.32]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.046, 8, 8)), emissiveMat, [-0.21, 0.24, 0.26]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.046, 8, 8)), emissiveMat, [0.21, 0.24, 0.26]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.042, 8, 8)), emissiveMat, [-0.14, 0.32, 0.28]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.042, 8, 8)), emissiveMat, [0.14, 0.32, 0.28]);
      // Curved venomous fangs
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.3, 6)), boneMat, [s * 0.14, -0.02, 0.32], [Math.PI * 0.82, 0, -s * 0.22]);
      }
      if (appearance.hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.38, 6)), boneMat, [0, 0.48, -0.02], [-0.4, 0, 0]);
      }
      break;
    }

    case 'minotaur': {
      // Hulking abyssal bull head + glowing metallic nose ring + GIANT sweeping bull horns!
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.46, 0.44, 0.56)), primaryMat, [0, 0.26, 0.08]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.36, 0.26, 0.34)), secondaryMat, [0, 0.14, 0.42]);
      // Metallic nose ring
      addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.11, 0.028, 8, 16)), accentMat, [0, 0.04, 0.59]);
      addDarkEyes(ctx, headGroup, emissiveMat, darkMat, 0.16, 0.32, 0.36, 1.15);
      // Giant curved bull horns!
      for (const s of [-1, 1] as const) {
        const bullHorn = new THREE.CatmullRomCurve3([
          new THREE.Vector3(s * 0.22, 0.42, 0.08),
          new THREE.Vector3(s * 0.58, 0.52, 0.14),
          new THREE.Vector3(s * 0.78, 0.82, 0.26),
          new THREE.Vector3(s * 0.64, 1.06, 0.34),
        ]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(bullHorn, 16, 0.072, 8, false)), boneMat);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.065, 0.24, 8)), emissiveMat, [s * 0.6, 1.14, 0.36], [0.2, 0, s * 0.45]);
      }
      break;
    }

    case 'hydra': {
      // Main crest jewel floating above the 3 animated serpentine necks
      if (appearance.hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.14, 0)), emissiveMat, [0, 0.22, -0.08]);
      }
      break;
    }

    case 'oni': {
      // Ferocious crimson Japanese Oni demon face + tusks + twin curved ivory horns + wild mane!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.38, 18, 16)), primaryMat, [0, 0.28, 0.02], [0, 0, 0], [1.08, 1.02, 0.98]);
      // Wild back demon mane
      for (let i = -2; i <= 2; i++) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.13, 0.52, 7)), secondaryMat, [i * 0.16, 0.36, -0.28], [-0.5, 0, -i * 0.24]);
      }
      addDarkEyes(ctx, headGroup, emissiveMat, darkMat, 0.16, 0.32, 0.34, 1.15);
      // Upward-curving ivory Oni tusks
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.045, 0.22, 7)), boneMat, [s * 0.15, 0.16, 0.36], [0.35, 0, -s * 0.22]);
      }
      if (appearance.hasCrest) {
        for (const s of [-1, 1] as const) {
          addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.085, 0.52, 8)), boneMat, [s * 0.18, 0.68, 0.12], [0.28, 0, -s * 0.28]);
        }
      }
      break;
    }

    case 'frost_lich': {
      // Gaunt icy lich skull + floating translucent glacial crystal crown!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.3, 16, 14)), boneMat, [0, 0.28, 0.02], [0, 0, 0], [0.9, 1.12, 0.96]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.18, 0.34, 6)), iceGlassMat, [0, -0.02, 0.16], [Math.PI, 0, 0]);
      addDarkEyes(ctx, headGroup, emissiveMat, darkMat, 0.11, 0.3, 0.28, 1.06);
      if (appearance.hasCrest) {
        for (let i = -2; i <= 2; i++) {
          const h = 0.52 - Math.abs(i) * 0.08;
          addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.06, h, 5)), iceGlassMat, [i * 0.13, 0.64, 0.02 - Math.abs(i) * 0.05], [-0.12, 0, -i * 0.22]);
        }
      }
      break;
    }

    case 'headless_flame': {
      // Iconic Headless Spectral Knight — cursed gorget collar with ROARING spectral flame head!
      addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.28, 0.075, 8, 16)), accentMat, [0, 0.04, 0], [Math.PI / 2, 0, 0]);
      // Layered blazing spectral flame vortex instead of a solid skull!
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.26, 0.72, 10)), emissiveMat, [0, 0.38, 0], [0, 0, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.18, 0.54, 8)), primaryMat, [-0.1, 0.42, -0.04], [-0.15, 0, 0.24]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.18, 0.54, 8)), primaryMat, [0.1, 0.42, -0.04], [-0.15, 0, -0.24]);
      // Twin hovering white-hot eyes suspended in the spectral fire!
      const whiteEye = trackMat(ctx, new THREE.MeshBasicMaterial({ color: '#ffffff' }));
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.055, 10, 10)), whiteEye, [-0.11, 0.34, 0.22]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.055, 10, 10)), whiteEye, [0.11, 0.34, 0.22]);
      if (appearance.hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.32, 0.032, 8, 18)), accentMat, [0, 0.72, 0], [Math.PI * 0.42, 0, 0]);
      }
      break;
    }

    default: {
      buildExtraParametricHead(ctx, spec.head, headGroup, appearance.hasCrest, {
        primaryMat,
        secondaryMat,
        accentMat,
        boneMat,
        emissiveMat,
        darkMat,
        leafMat,
        woodMat,
        pinkMat,
        orangeMat,
        iceGlassMat,
      });
      break;
    }
  }

  // =========================================================================
  // 3. SIGNATURE ACCESSORIES (12 bespoke 3D attachments)
  // =========================================================================
  switch (spec.accessory) {
    case 'scarf': {
      const y = spec.body === 'chubby_biped' ? 1.28 : 1.56;
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.32, 0.082, 10, 22)), accentMat, [0, y, 0.04], [Math.PI / 2, 0, 0]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.BoxGeometry(0.16, 0.44, 0.06)), accentMat, [0.18, y - 0.22, -0.28], [0.42, 0, -0.2]);
      break;
    }

    case 'cape': {
      const y = spec.body === 'agile_biped' ? 1.52 : 1.26;
      const capeGeo = trackGeo(ctx, new THREE.CylinderGeometry(0.36, 0.62, 1.05, 12, 1, true, Math.PI * 0.62, Math.PI * 0.76));
      addMesh(bodyGroup, capeGeo, secondaryMat, [0, y - 0.5, -0.12], [0.16, 0, 0]);
      break;
    }

    case 'palm_island': {
      // Iconic tropical palm tree growing right out of Tortuga Isla's domed shell!
      const trunkCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 1.12, -0.06),
        new THREE.Vector3(0.06, 1.44, -0.1),
        new THREE.Vector3(0.14, 1.76, -0.06),
      ]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.TubeGeometry(trunkCurve, 12, 0.075, 10, false)), woodMat);
      for (let i = 0; i < 5; i++) {
        const a = (i / 5) * Math.PI * 2;
        addMesh(
          bodyGroup,
          trackGeo(ctx, new THREE.CapsuleGeometry(0.08, 0.44, 8, 10)),
          leafMat,
          [0.14 + Math.cos(a) * 0.26, 1.78, -0.06 + Math.sin(a) * 0.26],
          [Math.sin(a) * 1.1, 0, -Math.cos(a) * 1.1],
          [1.2, 1, 0.35]
        );
      }
      // 2 cute golden coconuts!
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.075, 10, 10)), woodMat, [0.06, 1.7, 0.02]);
      addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.075, 10, 10)), woodMat, [0.2, 1.68, -0.12]);
      break;
    }

    case 'bubble_halo': {
      haloGroup.position.set(0, 1.45, 0);
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        const r = 0.085 + (i % 2) * 0.045;
        addMesh(haloGroup, trackGeo(ctx, new THREE.SphereGeometry(r, 14, 12)), iceGlassMat, [Math.cos(a) * 0.78, Math.sin(a * 2) * 0.18, Math.sin(a) * 0.78]);
      }
      break;
    }

    case 'star_halo': {
      haloGroup.position.set(0, 1.62, 0);
      for (let i = 0; i < 5; i++) {
        const a = (i / 5) * Math.PI * 2;
        addMesh(haloGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.11, 0)), emissiveMat, [Math.cos(a) * 0.86, Math.sin(a * 2) * 0.14, Math.sin(a) * 0.86]);
      }
      break;
    }

    case 'flame_mane': {
      const y = spec.body === 'agile_biped' ? 1.54 : 1.32;
      for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2;
        addMesh(
          bodyGroup,
          trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.34, 8)),
          i % 2 === 0 ? emissiveMat : accentMat,
          [Math.cos(a) * 0.42, y, Math.sin(a) * 0.42],
          [Math.sin(a) * 0.55, 0, -Math.cos(a) * 0.55]
        );
      }
      break;
    }

    case 'drum_halo': {
      // Iconic Raijin Oni thunder-drum ring behind the shoulders!
      haloGroup.position.set(0, 1.62, -0.44);
      addMesh(haloGroup, trackGeo(ctx, new THREE.TorusGeometry(0.84, 0.036, 8, 28)), accentMat);
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        addMesh(haloGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.14, 0.14, 0.11, 14)), boneMat, [Math.cos(a) * 0.84, Math.sin(a) * 0.84, 0], [Math.PI / 2, 0, 0]);
        addMesh(haloGroup, trackGeo(ctx, new THREE.TorusGeometry(0.14, 0.028, 6, 14)), primaryMat, [Math.cos(a) * 0.84, Math.sin(a) * 0.84, 0.04]);
      }
      break;
    }

    case 'jetpack': {
      // Twin chibi-mecha booster thrusters with glowing plasma cones!
      addMesh(bodyGroup, trackGeo(ctx, new THREE.BoxGeometry(0.56, 0.52, 0.28)), secondaryMat, [0, 1.28, -0.42]);
      for (const s of [-1, 1] as const) {
        addMesh(bodyGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.11, 0.14, 0.42, 12)), accentMat, [s * 0.2, 1.22, -0.52]);
        addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.1, 0.34, 10)), emissiveMat, [s * 0.2, 0.86, -0.52], [Math.PI, 0, 0]);
      }
      break;
    }

    case 'leaf_collar': {
      const y = spec.body === 'pumpkin_pod' ? 1.24 : spec.body === 'quadruped' ? 1.26 : 1.48;
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        addMesh(
          bodyGroup,
          trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.34, 8)),
          leafMat,
          [Math.cos(a) * 0.34, y, Math.sin(a) * 0.34],
          [Math.sin(a) * 1.15, 0, -Math.cos(a) * 1.15],
          [1, 1, 0.35]
        );
      }
      break;
    }

    case 'pincers': {
      // Huge glossy coral crab / sapphire scorpion pincer claws!
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.24, 14, 12)), accentMat, [-0.26, -0.02, 0.34], [0, 0.3, 0], [0.85, 0.72, 1.35]);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.34, 8)), primaryMat, [-0.18, 0.04, 0.56], [Math.PI * 0.45, 0, -0.25]);
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.28, 8)), primaryMat, [-0.34, -0.02, 0.54], [Math.PI * 0.48, 0, 0.32]);

      addMesh(leftArmGroup, trackGeo(ctx, new THREE.SphereGeometry(0.24, 14, 12)), accentMat, [0.26, -0.02, 0.34], [0, -0.3, 0], [0.85, 0.72, 1.35]);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.34, 8)), primaryMat, [0.18, 0.04, 0.56], [Math.PI * 0.45, 0, 0.25]);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.28, 8)), primaryMat, [0.34, -0.02, 0.54], [Math.PI * 0.48, 0, -0.32]);
      break;
    }

    case 'scythe_arms': {
      // Gleaming curved jade praying-mantis scythe forearms!
      addMesh(rightArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.78, 8)), emissiveMat, [-0.1, -0.54, 0.38], [Math.PI * 0.58, 0, 0.14], [0.38, 1, 1.15]);
      addMesh(leftArmGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.78, 8)), emissiveMat, [0.1, -0.54, 0.38], [Math.PI * 0.58, 0, -0.14], [0.38, 1, 1.15]);
      break;
    }

    case 'cloud_ring': {
      // Fluffy floating pastel cloud ring orbiting Gatito Nube / Ovejita / Serpiente Nube!
      haloGroup.position.set(0, 0.58, 0);
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        addMesh(haloGroup, trackGeo(ctx, new THREE.SphereGeometry(0.17, 14, 12)), secondaryMat, [Math.cos(a) * 0.72, Math.sin(a * 2) * 0.08, Math.sin(a) * 0.72], [0, 0, 0], [1.2, 0.8, 1.1]);
      }
      break;
    }

    case 'peacock_fan': {
      // Dazzling giant fanned peacock tail plumage arch with glowing eyespots!
      for (let i = -4; i <= 4; i++) {
        const a = i * 0.28;
        const fx = Math.sin(a) * 0.88;
        const fy = 1.24 + Math.cos(a) * 0.72;
        addMesh(bodyGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.085, 0.82, 6, 10)), i % 2 === 0 ? primaryMat : secondaryMat, [fx * 0.62, 1.12 + Math.cos(a) * 0.36, -0.44], [0, 0, -a], [1, 1, 0.32]);
        addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.11, 10, 10)), accentMat, [fx, fy, -0.42], [0, 0, 0], [1, 1.2, 0.35]);
        addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.058, 8, 8)), emissiveMat, [fx, fy, -0.38]);
      }
      break;
    }

    case 'wings_mini': {
      // Cute floating luminous fairy/angelic wings!
      for (const s of [-1, 1] as const) {
        addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.28, 14, 12)), emissiveMat, [s * 0.54, 1.48, -0.26], [0, -s * 0.3, s * 0.42], [1.25, 0.58, 0.25]);
        addMesh(bodyGroup, trackGeo(ctx, new THREE.SphereGeometry(0.2, 12, 10)), secondaryMat, [s * 0.44, 1.2, -0.28], [0, -s * 0.25, -s * 0.24], [1.15, 0.48, 0.22]);
      }
      break;
    }

    case 'cannon_back': {
      // Twin armored shoulder cannons with glowing muzzle rings!
      for (const s of [-1, 1] as const) {
        addMesh(bodyGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.14, 0.16, 0.78, 12)), secondaryMat, [s * 0.46, 1.72, -0.14], [Math.PI * 0.46, 0, 0]);
        addMesh(bodyGroup, trackGeo(ctx, new THREE.TorusGeometry(0.145, 0.036, 8, 14)), emissiveMat, [s * 0.46, 1.76, 0.24]);
      }
      break;
    }

    case 'tentacle_crown': {
      // Writhing abyssal back tentacles pushed into tendrilGroups for live animation!
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        const tendril = new THREE.Group();
        tendril.position.set(Math.cos(a) * 0.44, 1.32, Math.sin(a) * 0.2 - 0.28);
        const curve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(0, 0, 0),
          new THREE.Vector3(Math.cos(a) * 0.42, 0.24, -0.22),
          new THREE.Vector3(Math.cos(a) * 0.68, -0.14, -0.1),
        ]);
        addMesh(tendril, trackGeo(ctx, new THREE.TubeGeometry(curve, 12, 0.065, 8, false)), i % 2 === 0 ? primaryMat : secondaryMat);
        addMesh(tendril, trackGeo(ctx, new THREE.SphereGeometry(0.08, 8, 8)), emissiveMat, [Math.cos(a) * 0.68, -0.14, -0.1]);
        bodyGroup.add(tendril);
        tendrilGroups.push(tendril);
      }
      break;
    }

    case 'ring_gears': {
      // Rotating golden/arcane clockwork cogwheel halo behind the back!
      haloGroup.position.set(0, 1.46, -0.48);
      addMesh(haloGroup, trackGeo(ctx, new THREE.TorusGeometry(0.76, 0.055, 8, 28)), accentMat);
      for (let i = 0; i < 10; i++) {
        const a = (i / 10) * Math.PI * 2;
        addMesh(haloGroup, trackGeo(ctx, new THREE.BoxGeometry(0.14, 0.22, 0.08)), i % 2 === 0 ? accentMat : emissiveMat, [Math.cos(a) * 0.84, Math.sin(a) * 0.84, 0], [0, 0, a]);
      }
      break;
    }

    case 'ice_spikes': {
      // Dramatic crystalline glacier/malice spikes erupting from shoulders and spine!
      for (let i = -2; i <= 2; i++) {
        const h = 0.68 - Math.abs(i) * 0.1;
        addMesh(bodyGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, h, 6)), iceGlassMat, [i * 0.24, 1.56 - Math.abs(i) * 0.08, -0.34], [-0.42, 0, -i * 0.36]);
      }
      break;
    }

    case 'none':
    default:
      break;
  }

  // =========================================================================
  // 4. OPTIONAL EQUIPPED WEAPON & SHIELD
  // =========================================================================
  if (appearance.weapon !== 'none') {
    const w = isCharming
      ? buildToyWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive)
      : buildCursedWeapon(ctx, appearance.weapon, appearance.accentColor, elem.hex, elem.emissive);
    w.scale.setScalar(weaponScale);
    w.position.set(weaponPos[0], weaponPos[1], weaponPos[2]);
    w.rotation.set(Math.PI * 0.38, 0, 0);
    rightArmGroup.add(w);
  }

  if (appearance.hasShield) {
    const sh = isCharming
      ? buildToyShield(ctx, appearance.primaryColor, appearance.accentColor, elem.hex)
      : buildSpikedShield(ctx, true, appearance.primaryColor, appearance.accentColor, elem.emissive);
    sh.scale.setScalar(weaponScale * 0.96);
    sh.position.set(shieldPos[0], shieldPos[1], shieldPos[2]);
    sh.rotation.set(0, 0.42, 0);
    leftArmGroup.add(sh);
  }

  return {
    baseHeight,
    wingAnchorY,
    wingAnchorZ,
    wingScale,
    tailAnchorY,
    tailAnchorZ,
    tailScale,
  };
}
