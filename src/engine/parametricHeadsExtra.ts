import * as THREE from 'three';
import { ParametricHeadStyle } from '../data/extraCreatures';
import {
  addCuteFace,
  addMesh,
  BuildContext,
  buildDragonHead,
  trackGeo,
} from './enemyBuilder';

export interface ExtraHeadMaterials {
  primaryMat: THREE.Material;
  secondaryMat: THREE.Material;
  accentMat: THREE.Material;
  boneMat: THREE.Material;
  emissiveMat: THREE.Material;
  darkMat: THREE.Material;
  leafMat: THREE.Material;
  woodMat: THREE.Material;
  pinkMat: THREE.Material;
  orangeMat: THREE.Material;
  iceGlassMat: THREE.Material;
}

function addFierceEyes(
  ctx: BuildContext,
  parent: THREE.Object3D,
  emissiveMat: THREE.Material,
  darkMat: THREE.Material,
  eyeX: number,
  eyeY: number,
  eyeZ: number,
  scale = 1.0
) {
  const eyeGeo = trackGeo(ctx, new THREE.SphereGeometry(0.068 * scale, 10, 10));
  const browGeo = trackGeo(ctx, new THREE.BoxGeometry(0.16 * scale, 0.042 * scale, 0.08 * scale));
  for (const side of [-1, 1] as const) {
    addMesh(parent, eyeGeo, emissiveMat, [side * eyeX, eyeY, eyeZ], [0, 0, 0], [1.15, 0.72, 0.7]);
    addMesh(
      parent,
      browGeo,
      darkMat,
      [side * eyeX, eyeY + 0.068 * scale, eyeZ + 0.02 * scale],
      [0.12, 0, -side * 0.34]
    );
  }
}

export function buildExtraParametricHead(
  ctx: BuildContext,
  headStyle: ParametricHeadStyle,
  headGroup: THREE.Group,
  hasCrest: boolean,
  mats: ExtraHeadMaterials
): void {
  const {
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
  } = mats;

  switch (headStyle) {
    // ==================== 15 NEW INFANTIL HEADS ====================
    case 'sheep': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.35, 20, 16)), secondaryMat, [0, 0.24, 0.04], [0, 0, 0], [1.02, 0.96, 1.04]);
      // Fluffy wool forehead puff cloud!
      for (const [wx, wy, wz, r] of [
        [0, 0.54, 0.08, 0.16],
        [-0.14, 0.5, 0.04, 0.13],
        [0.14, 0.5, 0.04, 0.13],
        [0, 0.52, -0.06, 0.15],
      ] as [number, number, number, number][]) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(r, 12, 10)), primaryMat, [wx, wy, wz]);
      }
      // Drooping plush sheep ears
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.08, 0.22, 8, 10)), secondaryMat, [s * 0.36, 0.28, -0.02], [0, 0, s * 0.65]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.15, eyeY: 0.28, eyeZ: 0.34, eyeScale: 0.96, showSmile: true });
      if (hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.085, 12, 10)), accentMat, [0, -0.04, 0.34]);
      }
      break;
    }

    case 'chick': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.35, 22, 18)), primaryMat, [0, 0.24, 0], [0, 0, 0], [1.06, 0.98, 1.02]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.095, 0.2, 10)), orangeMat, [0, 0.18, 0.37], [Math.PI * 0.54, 0, 0]);
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.28, eyeZ: 0.31, eyeScale: 1.02 });
      // Cute 3-feather tuft & cracked eggshell hat!
      for (let i = -1; i <= 1; i++) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.22, 8)), primaryMat, [i * 0.08, 0.62, 0.02], [0, 0, -i * 0.35]);
      }
      if (hasCrest) {
        addMesh(
          headGroup,
          trackGeo(ctx, new THREE.SphereGeometry(0.28, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.55)),
          secondaryMat,
          [0.06, 0.42, -0.04],
          [-0.18, 0, -0.22]
        );
      }
      break;
    }

    case 'snail': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.3, 20, 16)), secondaryMat, [0, 0.16, 0.04], [0, 0, 0], [1.08, 0.92, 1.12]);
      // Twin bobbing snail eyestalks with glossy eyes at the tips!
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.042, 0.052, 0.36, 10)), secondaryMat, [s * 0.15, 0.44, 0.12], [0.18, 0, -s * 0.24]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.115, 14, 12)), secondaryMat, [s * 0.2, 0.62, 0.18]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.2, eyeY: 0.62, eyeZ: 0.27, eyeScale: 0.9, blushY: 0.16, blushX: 0.24, showSmile: true });
      break;
    }

    case 'koala': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.39, 22, 18)), primaryMat, [0, 0.26, 0], [0, 0, 0], [1.1, 0.96, 0.98]);
      // Giant round fuzzy koala ears!
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.21, 16, 14)), primaryMat, [s * 0.39, 0.42, -0.02], [0, 0, 0], [1, 1, 0.55]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.13, 14, 12)), secondaryMat, [s * 0.39, 0.42, 0.06], [0, 0, 0], [1, 1, 0.45]);
      }
      // Iconic wide oval dark koala nose!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.105, 14, 12)), darkMat, [0, 0.22, 0.38], [0, 0, 0], [0.85, 1.32, 0.72]);
      addCuteFace(ctx, headGroup, { eyeX: 0.18, eyeY: 0.3, eyeZ: 0.34, eyeScale: 0.94, showSmile: true });
      if (hasCrest) {
        // Eucalyptus leaf sprout on top!
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.14, 12, 10)), leafMat, [0.1, 0.64, 0.06], [0, 0, -0.4], [1.4, 0.38, 0.8]);
      }
      break;
    }

    case 'duck': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.36, 22, 18)), primaryMat, [0, 0.24, 0], [0, 0, 0], [1.04, 0.98, 1.04]);
      // Wide flat orange duck bill!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.17, 16, 12)), orangeMat, [0, 0.16, 0.38], [0, 0, 0], [1.28, 0.46, 1.15]);
      addCuteFace(ctx, headGroup, { eyeX: 0.17, eyeY: 0.3, eyeZ: 0.31, eyeScale: 1.0 });
      if (hasCrest) {
        // Crisp white & navy sailor cap!
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.24, 0.22, 0.16, 16)), secondaryMat, [0, 0.58, -0.02]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.23, 0.045, 8, 18)), accentMat, [0, 0.52, -0.02], [Math.PI / 2, 0, 0]);
      }
      break;
    }

    case 'hedgehog': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.36, 20, 16)), secondaryMat, [0, 0.24, 0.06], [0, 0, 0], [1.06, 0.96, 1.08]);
      // Pointy cute nose
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.22, 12)), secondaryMat, [0, 0.19, 0.42], [Math.PI / 2, 0, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.045, 10, 10)), darkMat, [0, 0.2, 0.53]);
      // Radiant crown of swept glossy hedgehog quills!
      for (let i = -3; i <= 3; i++) {
        const a = i * 0.42;
        addMesh(
          headGroup,
          trackGeo(ctx, new THREE.ConeGeometry(0.12, 0.48, 10)),
          i % 2 === 0 ? primaryMat : accentMat,
          [Math.sin(a) * 0.28, 0.38 + Math.cos(a) * 0.22, -0.22],
          [-0.78, 0, -a]
        );
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.29, eyeZ: 0.34, eyeScale: 1.02, showSmile: true });
      break;
    }

    case 'puppy': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 20, 16)), primaryMat, [0, 0.22, 0], [0, 0, 0], [1.04, 0.96, 1.12]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.15, 14, 12)), secondaryMat, [0, 0.14, 0.3], [0, 0, 0], [1.1, 0.82, 0.95]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.055, 10, 10)), darkMat, [0, 0.2, 0.43]);
      // Cute long floppy spaniel puppy ears!
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.095, 0.32, 8, 12)), primaryMat, [s * 0.32, 0.16, -0.02], [0.1, 0, s * 0.22], [0.85, 1, 0.5]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.15, eyeY: 0.27, eyeZ: 0.28, eyeScale: 0.96, showSmile: true });
      if (hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.09, 10, 10)), accentMat, [0, 0.54, 0.04]);
      }
      break;
    }

    case 'jellyfish': {
      // Smiling cute jellyfish face right on the translucent glowing bell!
      addCuteFace(ctx, headGroup, { eyeX: 0.18, eyeY: 0.1, eyeZ: 0.46, eyeScale: 1.06, showSmile: true });
      if (hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.14, 0)), emissiveMat, [0, 0.56, 0]);
      }
      break;
    }

    case 'star_sprite': {
      // Iconic 5-pointed plump golden star sprite!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 18, 16)), primaryMat, [0, 0.24, 0], [0, 0, 0], [1.05, 1.05, 0.65]);
      for (let i = 0; i < 5; i++) {
        const a = (i / 5) * Math.PI * 2 + Math.PI / 2;
        addMesh(
          headGroup,
          trackGeo(ctx, new THREE.ConeGeometry(0.19, 0.44, 10)),
          primaryMat,
          [Math.cos(a) * 0.36, 0.24 + Math.sin(a) * 0.36, 0],
          [0, 0, a - Math.PI / 2],
          [1, 1, 0.58]
        );
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.14, eyeY: 0.26, eyeZ: 0.23, eyeScale: 0.94, showSmile: true });
      break;
    }

    case 'acorn': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.38, 22, 18)), secondaryMat, [0, 0.24, 0], [0, 0, 0], [1.04, 1.0, 1.0]);
      // Iconic glossy wooden acorn beret cap with curled stem!
      addMesh(
        headGroup,
        trackGeo(ctx, new THREE.SphereGeometry(0.43, 20, 14, 0, Math.PI * 2, 0, Math.PI * 0.5)),
        primaryMat,
        [0, 0.34, 0],
        [0, 0, 0],
        [1.06, 0.85, 1.06]
      );
      addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.43, 0.055, 8, 22)), primaryMat, [0, 0.35, 0], [Math.PI / 2, 0, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.045, 0.055, 0.24, 10)), woodMat, [0.04, 0.78, 0], [0, 0, -0.22]);
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.22, eyeZ: 0.35, eyeScale: 1.0, showSmile: true });
      break;
    }

    case 'cupcake': {
      addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.4, 0.34, 0.34, 20)), primaryMat, [0, 0.18, 0]);
      // Layered swirled whipped-cream frosting dome!
      addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.34, 0.11, 10, 22)), secondaryMat, [0, 0.38, 0], [Math.PI / 2, 0, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.24, 0.1, 10, 20)), secondaryMat, [0, 0.52, 0], [Math.PI / 2, 0, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.22, 0.28, 14)), secondaryMat, [0, 0.68, 0]);
      // Glossy red cherry on top!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.115, 14, 12)), accentMat, [0, 0.86, 0.02]);
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.2, eyeZ: 0.36, eyeScale: 0.96, showSmile: true });
      break;
    }

    case 'seal': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.34, 20, 16)), primaryMat, [0, 0.18, 0], [0, 0, 0], [1.06, 0.94, 1.06]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.13, 12, 10)), secondaryMat, [-0.08, 0.12, 0.32]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.13, 12, 10)), secondaryMat, [0.08, 0.12, 0.32]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.055, 10, 10)), darkMat, [0, 0.18, 0.39]);
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.24, eyeZ: 0.3, eyeScale: 0.98 });
      if (hasCrest) {
        // Balancing sparkling ice-pearl ball on nose!
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.14, 14, 12)), iceGlassMat, [0, 0.38, 0.44]);
      }
      break;
    }

    case 'hamster': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.36, 22, 18)), primaryMat, [0, 0.24, 0], [0, 0, 0], [1.14, 0.94, 1.0]);
      // Super chubby puffy hamster cheeks!
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.2, 16, 14)), secondaryMat, [s * 0.26, 0.16, 0.24]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.11, 12, 10)), primaryMat, [s * 0.26, 0.54, 0], [0, 0, 0], [1, 1, 0.55]);
      }
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.048, 10, 10)), pinkMat, [0, 0.21, 0.37]);
      addCuteFace(ctx, headGroup, { eyeX: 0.16, eyeY: 0.3, eyeZ: 0.33, eyeScale: 0.98, showSmile: true });
      break;
    }

    case 'sloth': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.39, 22, 18)), primaryMat, [0, 0.24, 0], [0, 0, 0], [1.12, 0.94, 0.96]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.31, 18, 14)), secondaryMat, [0, 0.22, 0.16], [0, 0, 0], [1.08, 0.88, 0.72]);
      // Classic gentle brown sloth eye masks
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.125, 14, 12)), woodMat, [s * 0.18, 0.26, 0.31], [0, 0, s * 0.35], [1.3, 0.82, 0.45]);
      }
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.055, 10, 10)), darkMat, [0, 0.2, 0.39]);
      addCuteFace(ctx, headGroup, { eyeX: 0.17, eyeY: 0.26, eyeZ: 0.35, eyeScale: 0.88, showSmile: true });
      if (hasCrest) {
        // Pastel flower crown!
        for (let i = -1; i <= 1; i++) {
          addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.1, 12, 10)), i === 0 ? pinkMat : accentMat, [i * 0.18, 0.58, 0.12]);
        }
      }
      break;
    }

    case 'unicorn': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.3, 20, 16)), primaryMat, [0, 0.22, 0], [0, 0, 0], [0.98, 0.96, 1.16]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.17, 16, 14)), secondaryMat, [0, 0.14, 0.32], [0, 0, 0], [1.05, 0.84, 1.05]);
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.085, 0.28, 10)), primaryMat, [s * 0.2, 0.5, -0.06], [-0.18, 0, -s * 0.25]);
      }
      // Iconic spiraling golden unicorn horn!
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.54, 12)), accentMat, [0, 0.64, 0.18], [0.32, 0, 0]);
      for (let i = 0; i < 3; i++) {
        addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.068 - i * 0.015, 0.016, 6, 14)), emissiveMat, [0, 0.48 + i * 0.12, 0.12 + i * 0.04], [Math.PI * 0.62, 0, 0]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.15, eyeY: 0.27, eyeZ: 0.27, eyeScale: 0.98, showSmile: true });
      break;
    }

    // ==================== 15 NEW JUVENIL HEADS ====================
    case 'dragon_knight': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.35, 20, 16)), primaryMat, [0, 0.26, 0], [0, 0, 0], [1.02, 0.98, 1.15]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.18, 0.42, 6)), primaryMat, [0, 0.18, 0.36], [Math.PI * 0.5, 0, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.38, 0.11, 0.12)), emissiveMat, [0, 0.3, 0.28]);
      for (const s of [-1, 1] as const) {
        const h = new THREE.CatmullRomCurve3([
          new THREE.Vector3(s * 0.16, 0.44, 0),
          new THREE.Vector3(s * 0.32, 0.68, -0.24),
          new THREE.Vector3(s * 0.36, 0.92, -0.52),
        ]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(h, 12, 0.046, 8, false)), accentMat);
      }
      break;
    }

    case 'cobra': {
      // Wide dramatic flared cobra hood behind fanged serpent head!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.46, 18, 14)), primaryMat, [0, 0.2, -0.14], [0, 0, 0], [1.32, 1.12, 0.26]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.11, 12, 10)), emissiveMat, [-0.28, 0.24, -0.02], [0, 0, 0], [1, 1.3, 0.4]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.11, 12, 10)), emissiveMat, [0.28, 0.24, -0.02], [0, 0, 0], [1, 1.3, 0.4]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.22, 0.52, 8)), secondaryMat, [0, 0.24, 0.24], [Math.PI * 0.5, 0, 0]);
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.12, 0.32, 0.3, 0.95);
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.03, 0.16, 6)), boneMat, [s * 0.09, 0.1, 0.42], [Math.PI, 0, 0]);
      }
      break;
    }

    case 'rhino': {
      // Armored rhino head + massive forward-curving nasal horn!
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.48, 0.44, 0.62)), primaryMat, [0, 0.24, 0.1]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.36, 0.1, 0.12)), emissiveMat, [0, 0.32, 0.38]);
      // Giant front rhino horn + secondary horn!
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.12, 0.62, 10)), accentMat, [0, 0.44, 0.54], [0.52, 0, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.32, 8)), secondaryMat, [0, 0.52, 0.24], [0.22, 0, 0]);
      break;
    }

    case 'gorilla': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.38, 18, 16)), primaryMat, [0, 0.28, 0], [0, 0, 0], [1.08, 1.04, 1.0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.48, 0.14, 0.24)), secondaryMat, [0, 0.42, 0.22]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.24, 14, 12)), secondaryMat, [0, 0.14, 0.26], [0, 0, 0], [1.18, 0.85, 0.82]);
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.15, 0.33, 0.34, 1.0);
      if (hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.16, 0.34, 8)), accentMat, [0, 0.7, -0.02]);
      }
      break;
    }

    case 'toucan': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 20, 16)), primaryMat, [0, 0.24, 0]);
      // Huge iconic colorful curved toucan beak!
      addMesh(headGroup, trackGeo(ctx, new THREE.CapsuleGeometry(0.13, 0.44, 10, 14)), orangeMat, [0, 0.2, 0.46], [Math.PI * 0.54, 0, 0], [0.78, 1.0, 1.2]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.135, 12, 10)), secondaryMat, [0, 0.22, 0.3], [0, 0, 0], [0.82, 1.05, 0.8]);
      addCuteFace(ctx, headGroup, { eyeX: 0.17, eyeY: 0.29, eyeZ: 0.24, eyeScale: 0.96 });
      break;
    }

    case 'flamingo': {
      // Graceful curved neck + downturned pink-and-black flamingo beak!
      const neck = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, -0.08, 0),
        new THREE.Vector3(0, 0.22, -0.08),
        new THREE.Vector3(0, 0.5, 0.08),
      ]);
      addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(neck, 12, 0.095, 10, false)), primaryMat);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.24, 18, 14)), primaryMat, [0, 0.56, 0.12]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.085, 0.3, 10)), darkMat, [0, 0.46, 0.36], [Math.PI * 0.78, 0, 0]);
      addCuteFace(ctx, headGroup, { eyeX: 0.14, eyeY: 0.6, eyeZ: 0.3, eyeScale: 0.86 });
      break;
    }

    case 'peacock': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.3, 20, 16)), primaryMat, [0, 0.26, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.26, 10)), accentMat, [0, 0.22, 0.34], [Math.PI * 0.54, 0, 0]);
      addCuteFace(ctx, headGroup, { eyeX: 0.15, eyeY: 0.3, eyeZ: 0.26, eyeScale: 0.94 });
      // Royal 3-pin peacock crown with glowing tips!
      for (let i = -1; i <= 1; i++) {
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.016, 0.016, 0.32, 6)), accentMat, [i * 0.09, 0.66, 0], [0, 0, -i * 0.28]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.055, 10, 10)), emissiveMat, [i * 0.14, 0.82, 0]);
      }
      break;
    }

    case 'walrus': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.4, 20, 16)), primaryMat, [0, 0.26, 0.02], [0, 0, 0], [1.12, 0.96, 1.02]);
      // Thick moustached snout + twin long curving ivory walrus tusks!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.16, 14, 12)), secondaryMat, [-0.12, 0.16, 0.36]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.16, 14, 12)), secondaryMat, [0.12, 0.16, 0.36]);
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.068, 0.56, 10)), boneMat, [s * 0.16, -0.1, 0.38], [Math.PI, 0, s * 0.12]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.17, eyeY: 0.34, eyeZ: 0.35, eyeScale: 0.92, browTilt: -0.22, browMat: secondaryMat });
      if (hasCrest) {
        // Viking arctic helm horns!
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.38, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.5)), secondaryMat, [0, 0.36, 0]);
        for (const s of [-1, 1] as const) {
          addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.34, 8)), accentMat, [s * 0.38, 0.58, 0], [0, 0, -s * 0.65]);
        }
      }
      break;
    }

    case 'bat_hero': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.34, 20, 16)), primaryMat, [0, 0.24, 0]);
      // Giant sonar radar bat ears!
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.16, 0.58, 10)), primaryMat, [s * 0.26, 0.64, -0.02], [-0.15, 0, -s * 0.32]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.42, 8)), accentMat, [s * 0.26, 0.62, 0.06], [-0.15, 0, -s * 0.32]);
      }
      addCuteFace(ctx, headGroup, { eyeX: 0.15, eyeY: 0.28, eyeZ: 0.31, eyeScale: 0.98, browTilt: -0.26, browMat: accentMat, showSmile: true, singleFang: true });
      break;
    }

    case 'crocodile': {
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.42, 0.28, 0.44)), primaryMat, [0, 0.24, 0.04]);
      // Long armored toothy crocodile snout!
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.32, 0.18, 0.52)), primaryMat, [0, 0.18, 0.44]);
      for (let i = 0; i < 3; i++) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.032, 0.1, 6)), boneMat, [-0.15, 0.12, 0.32 + i * 0.14], [Math.PI, 0, 0]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.032, 0.1, 6)), boneMat, [0.15, 0.12, 0.32 + i * 0.14], [Math.PI, 0, 0]);
      }
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.16, 0.34, 0.24, 0.98);
      break;
    }

    case 'ram': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.3, 18, 16)), primaryMat, [0, 0.22, 0.04], [0, 0, 0], [0.96, 0.96, 1.2]);
      addCuteFace(ctx, headGroup, { eyeX: 0.15, eyeY: 0.26, eyeZ: 0.32, eyeScale: 0.92, browTilt: -0.24, browMat: secondaryMat });
      // Massive coiled spiral ram horns wrapping both sides!
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.24, 0.078, 10, 22, Math.PI * 1.65)), accentMat, [s * 0.32, 0.3, -0.02], [0, s * Math.PI * 0.5, 0.4]);
      }
      break;
    }

    case 'samurai_oni': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.36, 18, 16)), secondaryMat, [0, 0.24, 0]);
      // Kabuto samurai helmet dome + flared neck guard + blazing golden crescent!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.41, 18, 14, 0, Math.PI * 2, 0, Math.PI * 0.55)), primaryMat, [0, 0.3, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.42, 0.52, 0.2, 16, 1, true)), primaryMat, [0, 0.2, -0.06]);
      addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.26, 0.045, 8, 18, Math.PI * 1.15)), accentMat, [0, 0.62, 0.28], [0, 0, Math.PI * 0.92]);
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.14, 0.26, 0.34, 1.0);
      break;
    }

    case 'clockwork': {
      // Brass steampunk automaton head + spinning monocle + twin smokestacks!
      addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.32, 0.34, 0.48, 16)), primaryMat, [0, 0.28, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.14, 0.036, 8, 16)), accentMat, [0.14, 0.32, 0.33]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.095, 12, 10)), emissiveMat, [0.14, 0.32, 0.31]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.075, 10, 10)), emissiveMat, [-0.14, 0.32, 0.31]);
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.06, 0.08, 0.36, 10)), secondaryMat, [s * 0.24, 0.64, -0.06]);
      }
      break;
    }

    case 'eel': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.3, 18, 14)), primaryMat, [0, 0.22, 0.06], [0, 0, 0], [0.92, 0.88, 1.35]);
      // Crackling jagged electric dorsal head fins!
      for (let i = 0; i < 4; i++) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.065, 0.38 - i * 0.04, 6)), emissiveMat, [0, 0.52 - i * 0.04, 0.12 - i * 0.16], [-0.45, 0, 0]);
      }
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.14, 0.26, 0.32, 1.0);
      break;
    }

    case 'anubis': {
      // Iconic tall vertical Egyptian jackal ears + golden collar + glowing eyes!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 18, 16)), primaryMat, [0, 0.24, 0], [0, 0, 0], [0.96, 1.0, 1.15]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.15, 0.44, 8)), primaryMat, [0, 0.16, 0.38], [Math.PI * 0.52, 0, 0]);
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.095, 0.68, 8)), primaryMat, [s * 0.18, 0.72, -0.04]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.055, 0.5, 6)), secondaryMat, [s * 0.18, 0.7, 0.04]);
      }
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.14, 0.28, 0.29, 1.0);
      break;
    }

    // ==================== 15 NEW OSCURO HEADS ====================
    case 'beholder': {
      // Giant floating cyclops malice eyeball + 6 radiating eyestalks!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.56, 24, 20)), primaryMat, [0, 0.24, 0]);
      // Huge glaring central malice eye!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.28, 18, 16)), emissiveMat, [0, 0.28, 0.42], [0, 0, 0], [1.1, 0.92, 0.55]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.07, 0.32, 0.12)), darkMat, [0, 0.28, 0.54]);
      // 6 sinister radial eyestalks
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.036, 0.052, 0.46, 8)), secondaryMat, [Math.cos(a) * 0.56, 0.46 + Math.sin(a) * 0.32, -0.06], [0, 0, a - Math.PI / 2]);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.09, 10, 10)), emissiveMat, [Math.cos(a) * 0.78, 0.54 + Math.sin(a) * 0.44, -0.06]);
      }
      break;
    }

    case 'crow_plague': {
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.34, 18, 14)), primaryMat, [0, 0.24, 0]);
      // Long sinister curved plague-doctor / raven mask beak!
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.62, 8)), boneMat, [0, 0.16, 0.46], [Math.PI * 0.58, 0, 0]);
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.15, 0.3, 0.28, 1.05);
      if (hasCrest) {
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.48, 0.48, 0.05, 16)), primaryMat, [0, 0.52, 0]);
        addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.24, 0.28, 0.28, 12)), primaryMat, [0, 0.66, 0]);
      }
      break;
    }

    case 'manticore': {
      addMesh(headGroup, trackGeo(ctx, new THREE.DodecahedronGeometry(0.36, 0)), primaryMat, [0, 0.26, 0.04]);
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.15, 0.32, 0.32, 1.1);
      // Spiked demonic lion mane + curved horns + 4 tusks
      for (let i = 0; i < 10; i++) {
        const a = (i / 10) * Math.PI * 2;
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.12, 0.42, 6)), secondaryMat, [Math.cos(a) * 0.42, 0.26 + Math.sin(a) * 0.42, -0.08], [0, 0, a - Math.PI / 2]);
      }
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.54, 7)), boneMat, [s * 0.24, 0.62, -0.06], [-0.45, 0, -s * 0.4]);
      }
      break;
    }

    case 'cerberus': {
      // Three-headed hellhound cluster (center + 2 flanking snarling hound heads!)
      for (const [hx, hy, hz, yaw, sc] of [
        [0, 0.24, 0.12, 0, 0.92],
        [-0.38, 0.14, 0.02, -0.35, 0.72],
        [0.38, 0.14, 0.02, 0.35, 0.72],
      ] as [number, number, number, number, number][]) {
        const sub = buildDragonHead(ctx, primaryMat, boneMat, emissiveMat, sc);
        sub.position.set(hx, hy, hz);
        sub.rotation.y = yaw;
        headGroup.add(sub);
      }
      break;
    }

    case 'wendigo': {
      // Gaunt bleached deer skull + huge jagged cursed antlers!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.28, 14, 12)), boneMat, [0, 0.24, 0], [0, 0, 0], [0.85, 1.02, 1.28]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.16, 0.44, 6)), boneMat, [0, 0.12, 0.38], [Math.PI * 0.54, 0, 0]);
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.13, 0.28, 0.28, 1.05);
      for (const s of [-1, 1] as const) {
        const ant = new THREE.CatmullRomCurve3([
          new THREE.Vector3(s * 0.12, 0.44, -0.02),
          new THREE.Vector3(s * 0.38, 0.82, -0.1),
          new THREE.Vector3(s * 0.52, 1.22, -0.04),
        ]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(ant, 12, 0.045, 6, false)), boneMat);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.04, 0.36, 5)), iceGlassMat, [s * 0.36, 0.94, 0.12], [0.5, 0, -s * 0.45]);
      }
      break;
    }

    case 'vampire_lord': {
      // High spiked crimson-obsidian collar + pale fanged face + bat crown!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 18, 16)), boneMat, [0, 0.26, 0.02], [0, 0, 0], [0.92, 1.06, 0.95]);
      // Towering dramatic gothic vampire collar behind head
      addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.56, 0.3, 0.64, 12, 1, true, Math.PI * 0.58, Math.PI * 0.84)), secondaryMat, [0, 0.34, -0.08]);
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.13, 0.3, 0.29, 1.0);
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.026, 0.14, 6)), boneMat, [s * 0.08, 0.12, 0.31], [Math.PI, 0, 0]);
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.36, 6)), primaryMat, [s * 0.28, 0.54, 0], [0, 0, -s * 0.48]);
      }
      break;
    }

    case 'kraken': {
      // Domed abyssal squid/kraken head with glowing bio-vein eyes + mandible beak!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.44, 18, 16)), primaryMat, [0, 0.4, -0.06], [-0.2, 0, 0], [0.95, 1.38, 1.05]);
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.22, 0.24, 0.38, 1.2);
      for (let i = -2; i <= 2; i++) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.06, 0.34, 6)), secondaryMat, [i * 0.12, -0.04, 0.34], [Math.PI * 0.9, 0, i * 0.18]);
      }
      break;
    }

    case 'basilisk': {
      const dHead = buildDragonHead(ctx, primaryMat, boneMat, emissiveMat, 1.12);
      dHead.position.set(0, 0.24, 0.1);
      headGroup.add(dHead);
      // Venomous fanned frill spikes around basilisk neck!
      for (let i = -2; i <= 2; i++) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.48, 6)), i % 2 === 0 ? emissiveMat : accentMat, [i * 0.18, 0.32, -0.08], [-0.25, 0, -i * 0.45]);
      }
      break;
    }

    case 'golem_void': {
      // Floating split obsidian monolith halves orbiting a raging purple void eye!
      addMesh(headGroup, trackGeo(ctx, new THREE.OctahedronGeometry(0.24, 0)), emissiveMat, [0, 0.32, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.22, 0.62, 0.32)), primaryMat, [-0.36, 0.34, 0], [0, 0, 0.16]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.22, 0.62, 0.32)), primaryMat, [0.36, 0.34, 0], [0, 0, -0.16]);
      addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.46, 0.04, 8, 20)), accentMat, [0, 0.32, 0], [0.5, 0.4, 0]);
      break;
    }

    case 'jester_dark': {
      // Cracked sinister porcelain mask + twin curling cursed jester horns with glowing bells!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.32, 18, 16)), boneMat, [0, 0.24, 0.04], [0, 0, 0], [0.95, 1.05, 0.9]);
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.13, 0.28, 0.3, 1.0);
      for (const s of [-1, 1] as const) {
        const jCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(s * 0.12, 0.5, 0),
          new THREE.Vector3(s * 0.44, 0.72, -0.06),
          new THREE.Vector3(s * 0.64, 0.44, 0.08),
        ]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(jCurve, 14, 0.085, 8, false)), s < 0 ? primaryMat : secondaryMat);
        addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.085, 10, 10)), emissiveMat, [s * 0.64, 0.42, 0.08]);
      }
      break;
    }

    case 'wyrm': {
      const dHead = buildDragonHead(ctx, primaryMat, boneMat, emissiveMat, 1.28);
      dHead.position.set(0, 0.28, 0.14);
      headGroup.add(dHead);
      // Blazing magma jaw spines
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.42, 6)), emissiveMat, [s * 0.28, 0.52, -0.12], [-0.5, 0, -s * 0.4]);
      }
      break;
    }

    case 'baphomet': {
      // Horned ram-demon skull + floating inverted malice halo!
      addMesh(headGroup, trackGeo(ctx, new THREE.DodecahedronGeometry(0.34, 0)), boneMat, [0, 0.26, 0.06], [0, 0, 0], [0.94, 1.08, 1.18]);
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.15, 0.32, 0.34, 1.15);
      for (const s of [-1, 1] as const) {
        const hCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(s * 0.18, 0.48, 0.02),
          new THREE.Vector3(s * 0.52, 0.76, -0.14),
          new THREE.Vector3(s * 0.64, 0.52, -0.36),
          new THREE.Vector3(s * 0.74, 0.88, -0.22),
        ]);
        addMesh(headGroup, trackGeo(ctx, new THREE.TubeGeometry(hCurve, 16, 0.064, 8, false)), primaryMat);
      }
      addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.34, 0.036, 8, 18)), emissiveMat, [0, 0.84, 0], [Math.PI / 2, 0, 0]);
      break;
    }

    case 'scarecrow': {
      // Stitched burlap horror sack head + crooked tattered hat + glowing stitched eyes!
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.34, 14, 12)), secondaryMat, [0, 0.24, 0], [0, 0, 0], [0.96, 1.14, 0.96]);
      addFierceEyes(ctx, headGroup, emissiveMat, darkMat, 0.13, 0.28, 0.3, 1.02);
      addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.54, 0.54, 0.05, 14)), primaryMat, [0, 0.52, 0], [0.1, 0, 0.12]);
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.32, 0.68, 10)), primaryMat, [-0.08, 0.84, -0.02], [0.1, 0, 0.24]);
      break;
    }

    case 'sentinel_eye': {
      // Angular floating dark-iron pyramid prism with giant scanning crimson laser eye!
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.46, 0.68, 4)), primaryMat, [0, 0.34, 0], [0, Math.PI / 4, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.SphereGeometry(0.2, 16, 14)), emissiveMat, [0, 0.28, 0.28]);
      addMesh(headGroup, trackGeo(ctx, new THREE.TorusGeometry(0.24, 0.036, 8, 18)), accentMat, [0, 0.28, 0.3]);
      break;
    }

    case 'knight_abyss': {
      // Cracked jagged dark-fantasy greathelm with glowing visor slit & sweeping abyssal crest!
      addMesh(headGroup, trackGeo(ctx, new THREE.CylinderGeometry(0.3, 0.34, 0.54, 8)), primaryMat, [0, 0.28, 0]);
      addMesh(headGroup, trackGeo(ctx, new THREE.BoxGeometry(0.4, 0.08, 0.1)), emissiveMat, [0, 0.32, 0.31]);
      for (const s of [-1, 1] as const) {
        addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.52, 6)), accentMat, [s * 0.26, 0.62, -0.04], [-0.32, 0, -s * 0.42]);
      }
      addMesh(headGroup, trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.62, 6)), secondaryMat, [0, 0.62, -0.22], [-0.8, 0, 0]);
      break;
    }

    default:
      break;
  }
}
