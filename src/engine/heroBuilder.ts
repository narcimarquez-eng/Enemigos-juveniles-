import * as THREE from 'three';
import { HERO_WEAPON_META } from '../data/heroPresets';
import {
  HeroArmorSet,
  HeroCapeStyle,
  HeroConfig,
  HeroHeadgearType,
  HeroShieldType,
  HeroWeaponType,
} from '../types/hero';
import { addMesh, BuildContext, trackGeo, trackMat } from './enemyBuilder';
import { ProceduralTextureSet } from './textures';

export interface HeroRig {
  root: THREE.Group;
  bodyGroup: THREE.Group;
  headGroup: THREE.Group;
  rightArmGroup: THREE.Group;
  leftArmGroup: THREE.Group;
  legGroups: THREE.Group[];
  capeGroup: THREE.Group;
  parryDome: THREE.Mesh;
  hitFlashMaterials: THREE.MeshStandardMaterial[];
  emissiveMaterials: THREE.MeshStandardMaterial[];
  baseHeight: number;
  dispose: () => void;
}

interface HeroPalette {
  tunicMat: THREE.MeshStandardMaterial;
  trimMat: THREE.MeshStandardMaterial;
  steelMat: THREE.MeshStandardMaterial;
  darkMetalMat: THREE.MeshStandardMaterial;
  leatherMat: THREE.MeshStandardMaterial;
  underclothMat: THREE.MeshStandardMaterial;
  skinMat: THREE.MeshStandardMaterial;
  hairMat: THREE.MeshStandardMaterial;
  capeMat: THREE.MeshStandardMaterial;
  glowMat: THREE.MeshStandardMaterial;
  boneMat: THREE.MeshStandardMaterial;
}

function createHeroPalette(ctx: BuildContext, config: HeroConfig): HeroPalette {
  const isMetalArmor =
    config.armorSet === 'knight_plate' ||
    config.armorSet === 'flame_goron' ||
    config.armorSet === 'zora_scale';
  const isDark = config.armorSet === 'dark_link';
  const weaponMeta = HERO_WEAPON_META[config.weapon];

  const tunicMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: config.tunicColor,
      roughness: isMetalArmor ? 0.28 : isDark ? 0.65 : 0.72,
      metalness: isMetalArmor ? 0.76 : config.armorSet === 'ancient_zonai' ? 0.35 : 0.08,
      bumpMap: isMetalArmor ? ctx.textures.armorBump : undefined,
      bumpScale: isMetalArmor ? 0.025 : 0,
    }),
    { flashable: true }
  );

  const trimMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: config.trimColor,
      roughness: 0.26,
      metalness: 0.78,
      bumpMap: ctx.textures.armorBump,
      bumpScale: 0.015,
    }),
    { flashable: true }
  );

  const steelMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: isDark ? '#2a303c' : '#d8e1ec',
      roughness: 0.2,
      metalness: 0.88,
      bumpMap: ctx.textures.armorBump,
      bumpScale: 0.014,
    }),
    { flashable: true }
  );

  const darkMetalMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: '#1f2530',
      roughness: 0.34,
      metalness: 0.74,
    }),
    { flashable: true }
  );

  const leatherMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: isDark ? '#1a1820' : config.armorSet === 'stealth_sheikah' ? '#202433' : '#5e3c23',
      roughness: 0.78,
      metalness: 0.08,
    }),
    { flashable: true }
  );

  const underclothMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: isDark
        ? '#14151c'
        : config.armorSet === 'stealth_sheikah'
          ? '#1a1f33'
          : config.armorSet === 'barbarian_wild'
            ? '#3c291f'
            : '#dfd7c3',
      roughness: 0.84,
      metalness: 0.02,
    }),
    { flashable: true }
  );

  const skinMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: isDark ? '#232632' : '#f2c7a2',
      roughness: 0.62,
      metalness: 0.02,
    }),
    { flashable: true }
  );

  const hairMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: config.hairColor,
      roughness: 0.56,
      metalness: 0.08,
    })
  );

  const capeMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: config.capeColor,
      roughness: 0.82,
      metalness: 0.04,
      side: THREE.DoubleSide,
    }),
    { flashable: true }
  );

  const glowColor = isDark
    ? '#ff2a4b'
    : config.armorSet === 'ancient_zonai'
      ? '#2dd4bf'
      : config.armorSet === 'flame_goron'
        ? '#ff6b2b'
        : weaponMeta.glowHex;

  const glowMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: glowColor,
      emissive: glowColor,
      emissiveIntensity: 2.1,
      roughness: 0.18,
      metalness: 0.12,
    }),
    { emissive: true }
  );

  const boneMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: '#e8dec8',
      roughness: 0.58,
      metalness: 0.05,
    }),
    { flashable: true }
  );

  return {
    tunicMat,
    trimMat,
    steelMat,
    darkMetalMat,
    leatherMat,
    underclothMat,
    skinMat,
    hairMat,
    capeMat,
    glowMat,
    boneMat,
  };
}

function buildHeroHeadAndGear(
  ctx: BuildContext,
  headGroup: THREE.Group,
  config: HeroConfig,
  pal: HeroPalette
) {
  const isDark = config.armorSet === 'dark_link';
  const headgear: HeroHeadgearType = config.headgear;
  const fullHelmet = headgear === 'knight_helm';

  // Neck
  addMesh(
    headGroup,
    trackGeo(ctx, new THREE.CylinderGeometry(0.068, 0.078, 0.12, 10)),
    pal.skinMat,
    [0, 0.04, 0]
  );

  // Stylized Link head (oval heroic anime proportions)
  addMesh(
    headGroup,
    trackGeo(ctx, new THREE.SphereGeometry(0.165, 16, 14)),
    pal.skinMat,
    [0, 0.21, 0],
    [0, 0, 0],
    [0.95, 1.04, 0.96]
  );
  // Soft jawline chin sculpt
  addMesh(
    headGroup,
    trackGeo(ctx, new THREE.ConeGeometry(0.095, 0.11, 10)),
    pal.skinMat,
    [0, 0.095, 0.045],
    [Math.PI, 0, 0],
    [1.0, 0.72, 0.85]
  );

  // Iconic Pointed Hylian Ears (unless fully hidden in enclosed knight helm)
  if (!fullHelmet) {
    const earGeo = trackGeo(ctx, new THREE.ConeGeometry(0.036, 0.16, 7));
    addMesh(headGroup, earGeo, pal.skinMat, [-0.175, 0.21, -0.01], [0.1, -0.2, 1.25]);
    addMesh(headGroup, earGeo, pal.skinMat, [0.175, 0.21, -0.01], [0.1, 0.2, -1.25]);
  }

  // Stylized Expressive Eyes, Brows & Nose (visible unless full enclosed knight visor)
  if (!fullHelmet) {
    const scleraMat = trackMat(
      ctx,
      new THREE.MeshStandardMaterial({
        color: isDark ? '#1a0910' : '#f8fafc',
        roughness: 0.25,
      })
    );
    const irisMat = trackMat(
      ctx,
      new THREE.MeshStandardMaterial({
        color: isDark ? '#ff1e42' : '#2563eb',
        emissive: isDark ? '#ff1e42' : '#1d4ed8',
        emissiveIntensity: isDark ? 2.6 : 0.45,
        roughness: 0.2,
      })
    );
    const catchlightMat = trackMat(
      ctx,
      new THREE.MeshBasicMaterial({ color: '#ffffff' })
    );

    const eyeWhiteGeo = trackGeo(ctx, new THREE.SphereGeometry(0.034, 10, 8));
    const irisGeo = trackGeo(ctx, new THREE.SphereGeometry(0.024, 10, 8));
    const glintGeo = trackGeo(ctx, new THREE.SphereGeometry(0.008, 6, 6));
    const browGeo = trackGeo(ctx, new THREE.BoxGeometry(0.068, 0.016, 0.02));

    for (const side of [-1, 1] as const) {
      addMesh(headGroup, eyeWhiteGeo, scleraMat, [side * 0.062, 0.215, 0.138], [0, side * 0.14, 0], [1.05, 1.15, 0.55]);
      addMesh(headGroup, irisGeo, irisMat, [side * 0.06, 0.213, 0.154], [0, 0, 0], [0.95, 1.15, 0.45]);
      if (!isDark) {
        addMesh(headGroup, glintGeo, catchlightMat, [side * 0.052, 0.224, 0.164]);
      }
      addMesh(
        headGroup,
        browGeo,
        pal.hairMat,
        [side * 0.064, 0.262, 0.148],
        [0, side * 0.12, side * 0.16]
      );
    }

    // Subtle sculpted nose
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.ConeGeometry(0.016, 0.042, 6)),
      pal.skinMat,
      [0, 0.18, 0.164],
      [Math.PI * 0.35, 0, 0]
    );
  }

  // Sculpted Windswept Link Hair (crown + iconic parted side bangs + back locks)
  if (!fullHelmet) {
    // Hair base cap
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.SphereGeometry(0.174, 14, 12, 0, Math.PI * 2, 0, Math.PI * 0.62)),
      pal.hairMat,
      [0, 0.225, -0.012],
      [-0.18, 0, 0]
    );
    // Iconic swept front bangs parted in center (Link silhouette!)
    const bangGeo = trackGeo(ctx, new THREE.ConeGeometry(0.052, 0.19, 6));
    addMesh(headGroup, bangGeo, pal.hairMat, [-0.078, 0.235, 0.135], [0.35, 0.2, 2.55], [1.0, 1.0, 0.65]);
    addMesh(headGroup, bangGeo, pal.hairMat, [0.078, 0.235, 0.135], [0.35, -0.2, -2.55], [1.0, 1.0, 0.65]);
    // Sideburns framing cheeks
    const sideLockGeo = trackGeo(ctx, new THREE.ConeGeometry(0.036, 0.2, 6));
    addMesh(headGroup, sideLockGeo, pal.hairMat, [-0.142, 0.165, 0.075], [0.15, 0, 2.95], [0.85, 1.0, 0.65]);
    addMesh(headGroup, sideLockGeo, pal.hairMat, [0.142, 0.165, 0.075], [0.15, 0, -2.95], [0.85, 1.0, 0.65]);
    // Back windswept spikes / ponytail
    const backLockGeo = trackGeo(ctx, new THREE.ConeGeometry(0.058, 0.22, 6));
    addMesh(headGroup, backLockGeo, pal.hairMat, [0, 0.17, -0.155], [-2.55, 0, 0]);
    addMesh(headGroup, backLockGeo, pal.hairMat, [-0.085, 0.19, -0.135], [-2.45, -0.35, 0.25], [0.82, 0.9, 0.8]);
    addMesh(headGroup, backLockGeo, pal.hairMat, [0.085, 0.19, -0.135], [-2.45, 0.35, -0.25], [0.82, 0.9, 0.8]);

    if (headgear === 'none' || headgear === 'sheikah_mask') {
      // BotW / TotK tied-back heroic ponytail + hair tie
      addMesh(
        headGroup,
        trackGeo(ctx, new THREE.TorusGeometry(0.042, 0.012, 6, 10)),
        pal.trimMat,
        [0, 0.18, -0.175],
        [Math.PI / 2 - 0.35, 0, 0]
      );
      addMesh(
        headGroup,
        trackGeo(ctx, new THREE.ConeGeometry(0.052, 0.28, 7)),
        pal.hairMat,
        [0, 0.09, -0.23],
        [-2.72, 0, 0]
      );
    }
  }

  // Headgear / Helmets (8 Distinct Models!)
  if (headgear === 'pointed_cap') {
    // Iconic Link drooping green/custom pointed hero cap!
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.168, 0.036, 8, 18)),
      pal.tunicMat,
      [0, 0.29, -0.015],
      [Math.PI / 2 - 0.25, 0, 0]
    );
    // Curved segmented tail drooping back
    const capCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, 0.31, -0.02),
      new THREE.Vector3(0, 0.39, -0.14),
      new THREE.Vector3(0, 0.33, -0.34),
      new THREE.Vector3(0, 0.18, -0.49),
    ]);
    // Tapered cap base cone + curved drooping tip
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.ConeGeometry(0.175, 0.38, 12)),
      pal.tunicMat,
      [0, 0.39, -0.12],
      [-0.75, 0, 0]
    );
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.TubeGeometry(capCurve, 12, 0.055, 8, false)),
      pal.tunicMat
    );
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.ConeGeometry(0.056, 0.2, 8)),
      pal.tunicMat,
      [0, 0.12, -0.53],
      [-2.35, 0, 0]
    );
    // Gold/trim edge band on cap
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.162, 0.012, 6, 16)),
      pal.trimMat,
      [0, 0.28, -0.01],
      [Math.PI / 2 - 0.25, 0, 0]
    );
  } else if (headgear === 'hood') {
    // Hylian Traveler Hood draped around head and shoulders
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.SphereGeometry(0.215, 14, 12, 0, Math.PI * 2, 0, Math.PI * 0.72)),
      pal.capeMat,
      [0, 0.23, -0.025],
      [-0.28, 0, 0]
    );
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.ConeGeometry(0.17, 0.36, 10)),
      pal.capeMat,
      [0, 0.31, -0.17],
      [-1.12, 0, 0]
    );
    // Hood rim framing forehead
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.185, 0.026, 8, 16)),
      pal.capeMat,
      [0, 0.21, 0.075],
      [0.24, 0, 0]
    );
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.188, 0.008, 6, 16)),
      pal.trimMat,
      [0, 0.21, 0.088],
      [0.24, 0, 0]
    );
  } else if (headgear === 'knight_helm') {
    // Royal Knight Great Helm with articulated visor, brow crest & sweeping plume
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.SphereGeometry(0.195, 14, 12)),
      pal.steelMat,
      [0, 0.23, 0],
      [0, 0, 0],
      [0.98, 1.08, 1.04]
    );
    // Pointed armored visor
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.ConeGeometry(0.145, 0.24, 6)),
      pal.steelMat,
      [0, 0.19, 0.145],
      [Math.PI * 0.48, Math.PI / 6, 0],
      [1.0, 1.0, 0.75]
    );
    // Dark eye slit with glowing inner glint
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.22, 0.032, 0.05)),
      pal.darkMetalMat,
      [0, 0.22, 0.175]
    );
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.16, 0.012, 0.02)),
      pal.glowMat,
      [0, 0.22, 0.195]
    );
    // Golden ridge crest & dramatic red/cape-colored plume
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.042, 0.12, 0.34)),
      pal.trimMat,
      [0, 0.42, -0.02]
    );
    const plumeCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, 0.45, 0.04),
      new THREE.Vector3(0, 0.56, -0.14),
      new THREE.Vector3(0, 0.42, -0.34),
      new THREE.Vector3(0, 0.18, -0.4),
    ]);
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.TubeGeometry(plumeCurve, 14, 0.045, 7, false)),
      pal.capeMat
    );
  } else if (headgear === 'sheikah_mask') {
    // Sleek Sheikah Ninja Face Wrap + Glowing Forehead Crest Plate
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.CylinderGeometry(0.155, 0.125, 0.13, 12)),
      pal.tunicMat,
      [0, 0.145, 0.03]
    );
    // Forehead headband & eye-symbol metal plate
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.168, 0.024, 6, 16)),
      pal.capeMat,
      [0, 0.285, 0],
      [Math.PI / 2, 0, 0]
    );
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.13, 0.052, 0.026)),
      pal.steelMat,
      [0, 0.285, 0.165]
    );
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.OctahedronGeometry(0.022, 0)),
      pal.glowMat,
      [0, 0.285, 0.182]
    );
  } else if (headgear === 'horned_skull') {
    // Barbarian Beast Skull Helm with sweeping curved horns
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.SphereGeometry(0.19, 12, 10, 0, Math.PI * 2, 0, Math.PI * 0.58)),
      pal.boneMat,
      [0, 0.26, 0.01],
      [-0.12, 0, 0]
    );
    // Bone snout brow guard
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.24, 0.075, 0.12)),
      pal.boneMat,
      [0, 0.285, 0.135]
    );
    // Fierce curved beast horns
    for (const side of [-1, 1] as const) {
      const hornCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(side * 0.14, 0.31, 0.04),
        new THREE.Vector3(side * 0.29, 0.38, 0.06),
        new THREE.Vector3(side * 0.36, 0.54, 0.12),
      ]);
      addMesh(
        headGroup,
        trackGeo(ctx, new THREE.TubeGeometry(hornCurve, 10, 0.036, 7, false)),
        pal.boneMat
      );
      addMesh(
        headGroup,
        trackGeo(ctx, new THREE.ConeGeometry(0.032, 0.13, 7)),
        pal.darkMetalMat,
        [side * 0.38, 0.6, 0.14],
        [0.25, 0, -side * 0.35]
      );
    }
    // Red war paint band across forehead
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.16, 0.022, 0.02)),
      pal.capeMat,
      [0, 0.29, 0.195]
    );
  } else if (headgear === 'zonai_crown') {
    // Ancient Zonai Golden-Jade Crown with levitating radiant third-eye gem
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.172, 0.022, 8, 16)),
      pal.trimMat,
      [0, 0.305, 0],
      [Math.PI / 2 - 0.12, 0, 0]
    );
    // Sculpted Winged Fin Plates
    for (const side of [-1, 1] as const) {
      addMesh(
        headGroup,
        trackGeo(ctx, new THREE.BoxGeometry(0.028, 0.22, 0.11)),
        pal.trimMat,
        [side * 0.185, 0.38, -0.02],
        [-0.22, side * 0.2, -side * 0.28]
      );
      addMesh(
        headGroup,
        trackGeo(ctx, new THREE.BoxGeometry(0.016, 0.16, 0.06)),
        pal.glowMat,
        [side * 0.195, 0.38, 0.0],
        [-0.22, side * 0.2, -side * 0.28]
      );
    }
    // Central Zonai tall crest + glowing cyan gem
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.OctahedronGeometry(0.055, 0)),
      pal.glowMat,
      [0, 0.44, 0.12],
      [0, 0, 0],
      [0.85, 1.45, 0.65]
    );
  } else if (headgear === 'royal_circlet') {
    // Gilded Royal Hyrule Circlet with faceted ruby/cyan jewel
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.168, 0.015, 8, 18)),
      pal.trimMat,
      [0, 0.295, 0.005],
      [Math.PI / 2 - 0.15, 0, 0]
    );
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.ConeGeometry(0.042, 0.095, 4)),
      pal.trimMat,
      [0, 0.335, 0.162],
      [0.18, Math.PI / 4, 0]
    );
    addMesh(
      headGroup,
      trackGeo(ctx, new THREE.OctahedronGeometry(0.028, 0)),
      pal.glowMat,
      [0, 0.315, 0.182]
    );
  }
}

function buildHeroArmorTorso(
  ctx: BuildContext,
  bodyGroup: THREE.Group,
  config: HeroConfig,
  pal: HeroPalette
) {
  const set: HeroArmorSet = config.armorSet;

  // Base Athletic Torso (chest + tapered waist)
  addMesh(
    bodyGroup,
    trackGeo(ctx, new THREE.CylinderGeometry(0.21, 0.165, 0.52, 12)),
    set === 'barbarian_wild' ? pal.skinMat : pal.tunicMat,
    [0, 1.02, 0],
    [0, 0, 0],
    [1.08, 1.0, 0.78]
  );

  // Tunic lower skirt / tassets covering hips (iconic Link silhouette!)
  const skirtHeight =
    set === 'knight_plate' || set === 'flame_goron'
      ? 0.26
      : set === 'stealth_sheikah'
        ? 0.24
        : 0.32;
  addMesh(
    bodyGroup,
    trackGeo(ctx, new THREE.CylinderGeometry(0.172, 0.235, skirtHeight, 12)),
    set === 'barbarian_wild' ? pal.leatherMat : pal.tunicMat,
    [0, 0.76 - skirtHeight * 0.25, 0],
    [0, 0, 0],
    [1.06, 1.0, 0.84]
  );

  // Trim hem around bottom of tunic skirt
  addMesh(
    bodyGroup,
    trackGeo(ctx, new THREE.TorusGeometry(0.228, 0.015, 6, 16)),
    pal.trimMat,
    [0, 0.76 - skirtHeight * 0.74, 0],
    [Math.PI / 2, 0, 0],
    [1.06, 0.84, 1.0]
  );

  // Iconic Hero Belt & Buckle + Diagonal Leather Bandolier
  addMesh(
    bodyGroup,
    trackGeo(ctx, new THREE.CylinderGeometry(0.182, 0.186, 0.085, 12)),
    pal.leatherMat,
    [0, 0.79, 0],
    [0, 0, 0],
    [1.08, 1.0, 0.84]
  );
  addMesh(
    bodyGroup,
    trackGeo(ctx, new THREE.BoxGeometry(0.09, 0.088, 0.045)),
    pal.trimMat,
    [0, 0.79, 0.155]
  );
  // Belt pouches on sides
  addMesh(
    bodyGroup,
    trackGeo(ctx, new THREE.BoxGeometry(0.075, 0.095, 0.09)),
    pal.leatherMat,
    [0.195, 0.76, 0.04]
  );
  addMesh(
    bodyGroup,
    trackGeo(ctx, new THREE.BoxGeometry(0.065, 0.085, 0.08)),
    pal.leatherMat,
    [-0.195, 0.76, 0.05]
  );

  // Armor Set Specific Sculpted Details!
  if (set === 'hero_tunic' || set === 'dark_link') {
    // Classic V-neck under-tunic collar + diagonal leather chest strap + triangular crest
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.16, 6)),
      pal.underclothMat,
      [0, 1.24, 0.085],
      [Math.PI, 0, 0],
      [1.0, 1.0, 0.55]
    );
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.062, 0.56, 0.34)),
      pal.leatherMat,
      [0, 1.04, 0],
      [0, 0, -0.58]
    );
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.075, 0.06, 0.035)),
      pal.trimMat,
      [-0.08, 1.12, 0.165],
      [0, 0, -0.58]
    );
  } else if (set === 'champion_blue') {
    // BotW/TotK Champion's Tunic with silver woven chest embroidery & leather harness
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.13, 0.022, 6, 12)),
      pal.trimMat,
      [0, 1.24, 0.02],
      [Math.PI / 2 + 0.15, 0, 0]
    );
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.048, 0.55, 0.34)),
      pal.leatherMat,
      [0, 1.04, 0],
      [0, 0, -0.55]
    );
    // Woven Hylian chest emblem
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.OctahedronGeometry(0.068, 0)),
      pal.trimMat,
      [0, 1.08, 0.162],
      [0, 0, 0],
      [1.2, 1.0, 0.22]
    );
    // Single right-shoulder champion leather pauldron
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.SphereGeometry(0.115, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.55)),
      pal.leatherMat,
      [-0.25, 1.25, 0],
      [0, 0, 0.45]
    );
  } else if (set === 'knight_plate' || set === 'flame_goron') {
    // Heavy Sculpted Breastplate, Gorget & Layered Pauldrons
    const plateMat = set === 'flame_goron' ? pal.tunicMat : pal.steelMat;
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.42, 0.44, 0.32)),
      plateMat,
      [0, 1.06, 0.02],
      [0.06, 0, 0]
    );
    // Central breastplate ridge + crest
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.ConeGeometry(0.14, 0.32, 4)),
      pal.trimMat,
      [0, 1.07, 0.165],
      [Math.PI / 2, Math.PI / 4, 0],
      [1.0, 0.35, 1.25]
    );
    // Gorget neck guard
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.145, 0.036, 8, 14)),
      plateMat,
      [0, 1.29, 0.01],
      [Math.PI / 2, 0, 0]
    );
    // Heavy Layered Shoulder Pauldrons
    for (const side of [-1, 1] as const) {
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.SphereGeometry(0.148, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.6)),
        plateMat,
        [side * 0.275, 1.24, 0],
        [0, 0, -side * 0.48]
      );
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.TorusGeometry(0.138, 0.016, 6, 12)),
        pal.trimMat,
        [side * 0.275, 1.23, 0],
        [Math.PI / 2, side * 0.48, 0]
      );
      // Armored hip tasset plates
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.BoxGeometry(0.14, 0.26, 0.24)),
        plateMat,
        [side * 0.225, 0.68, 0.02],
        [0, 0, -side * 0.18]
      );
    }
    if (set === 'flame_goron') {
      // Glowing magma furnace vents on chest
      for (const side of [-1, 1] as const) {
        addMesh(
          bodyGroup,
          trackGeo(ctx, new THREE.CylinderGeometry(0.035, 0.035, 0.06, 8)),
          pal.glowMat,
          [side * 0.11, 1.12, 0.18],
          [Math.PI / 2, 0, 0]
        );
      }
    }
  } else if (set === 'stealth_sheikah') {
    // Sleek Ninja Wraps, Crossed Kunai Straps & Glowing Turquoise Sheikah Chest Rune
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.045, 0.54, 0.34)),
      pal.capeMat,
      [0, 1.04, 0],
      [0, 0, 0.55]
    );
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.045, 0.54, 0.34)),
      pal.capeMat,
      [0, 1.04, 0],
      [0, 0, -0.55]
    );
    // Glowing Sheikah emblem on chest
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.055, 0.012, 6, 12)),
      pal.glowMat,
      [0, 1.08, 0.165]
    );
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.OctahedronGeometry(0.024, 0)),
      pal.glowMat,
      [0, 1.08, 0.172]
    );
    // Compact angular shinobi shoulder guards
    for (const side of [-1, 1] as const) {
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.BoxGeometry(0.15, 0.045, 0.19)),
        pal.darkMetalMat,
        [side * 0.25, 1.28, 0],
        [0, 0, -side * 0.32]
      );
    }
  } else if (set === 'barbarian_wild') {
    // Tribal Fur Mantle, Bone Necklace & Tribal Chest Harness
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.21, 0.072, 8, 14)),
      pal.capeMat,
      [0, 1.26, -0.02],
      [Math.PI / 2 + 0.1, 0, 0]
    );
    // Bone fangs necklace
    for (let i = -2; i <= 2; i++) {
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.ConeGeometry(0.018, 0.085, 5)),
        pal.boneMat,
        [i * 0.048, 1.19 - Math.abs(i) * 0.01, 0.165],
        [Math.PI - 0.2, 0, i * 0.14]
      );
    }
    // Crossed leather war straps
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.055, 0.52, 0.33)),
      pal.leatherMat,
      [0, 1.03, 0],
      [0, 0, -0.52]
    );
  } else if (set === 'zora_scale') {
    // Iridescent Aquatic Scale Chestplate with Finned Pauldrons & Sapphire Core
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.OctahedronGeometry(0.082, 0)),
      pal.glowMat,
      [0, 1.09, 0.168],
      [0, 0, 0],
      [0.9, 1.35, 0.35]
    );
    for (const side of [-1, 1] as const) {
      // Swept Zora fin pauldrons
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.ConeGeometry(0.095, 0.34, 5)),
        pal.trimMat,
        [side * 0.28, 1.3, -0.04],
        [-0.35, 0, -side * 0.92],
        [0.45, 1.0, 1.1]
      );
    }
  } else if (set === 'ancient_zonai') {
    // Golden-Jade Zonai Tech Cuirass with Glowing Cyan Energy Coils
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.38, 0.38, 0.3)),
      pal.trimMat,
      [0, 1.06, 0.01],
      [0, 0, 0]
    );
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.095, 0.018, 8, 16)),
      pal.glowMat,
      [0, 1.08, 0.165]
    );
    addMesh(
      bodyGroup,
      trackGeo(ctx, new THREE.OctahedronGeometry(0.045, 0)),
      pal.glowMat,
      [0, 1.08, 0.175]
    );
    for (const side of [-1, 1] as const) {
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.BoxGeometry(0.18, 0.09, 0.22)),
        pal.trimMat,
        [side * 0.26, 1.26, 0],
        [0, 0, -side * 0.25]
      );
      addMesh(
        bodyGroup,
        trackGeo(ctx, new THREE.BoxGeometry(0.14, 0.025, 0.24)),
        pal.glowMat,
        [side * 0.26, 1.27, 0],
        [0, 0, -side * 0.25]
      );
    }
  }
}

function buildHeroLegs(
  ctx: BuildContext,
  bodyGroup: THREE.Group,
  config: HeroConfig,
  pal: HeroPalette
): THREE.Group[] {
  const legs: THREE.Group[] = [];
  const isArmoredGreaves =
    config.armorSet === 'knight_plate' ||
    config.armorSet === 'flame_goron' ||
    config.armorSet === 'ancient_zonai' ||
    config.armorSet === 'zora_scale';

  const bootMat = isArmoredGreaves
    ? config.armorSet === 'knight_plate'
      ? pal.steelMat
      : config.armorSet === 'ancient_zonai'
        ? pal.trimMat
        : pal.tunicMat
    : pal.leatherMat;

  for (const side of [-1, 1] as const) {
    const leg = new THREE.Group();
    leg.position.set(side * 0.115, 0.72, 0);

    // Thigh (undercloth / trousers)
    addMesh(
      leg,
      trackGeo(ctx, new THREE.CylinderGeometry(0.082, 0.068, 0.34, 10)),
      pal.underclothMat,
      [0, -0.17, 0]
    );
    // Knee guard / boot cuff
    addMesh(
      leg,
      trackGeo(ctx, new THREE.CylinderGeometry(0.084, 0.075, 0.1, 10)),
      isArmoredGreaves ? pal.trimMat : pal.leatherMat,
      [0, -0.35, 0.01]
    );
    // Shin / Hero Boot Shaft
    addMesh(
      leg,
      trackGeo(ctx, new THREE.CylinderGeometry(0.072, 0.064, 0.28, 10)),
      bootMat,
      [0, -0.5, 0]
    );
    // Boot Foot (flush at y = 0 in world space -> local y = -0.72 + 0.05 = -0.67)
    addMesh(
      leg,
      trackGeo(ctx, new THREE.BoxGeometry(0.125, 0.1, 0.24)),
      bootMat,
      [0, -0.67, 0.052]
    );

    bodyGroup.add(leg);
    legs.push(leg);
  }
  return legs;
}

function buildHeroArmGeometry(
  ctx: BuildContext,
  armGroup: THREE.Group,
  config: HeroConfig,
  pal: HeroPalette
) {
  const isArmored =
    config.armorSet === 'knight_plate' ||
    config.armorSet === 'flame_goron' ||
    config.armorSet === 'zora_scale' ||
    config.armorSet === 'ancient_zonai';

  const sleeveMat =
    config.armorSet === 'barbarian_wild'
      ? pal.skinMat
      : config.armorSet === 'knight_plate'
        ? pal.steelMat
        : pal.tunicMat;
  const bracerMat = isArmored
    ? config.armorSet === 'knight_plate'
      ? pal.steelMat
      : pal.trimMat
    : pal.leatherMat;

  // Shoulder joint
  addMesh(armGroup, trackGeo(ctx, new THREE.SphereGeometry(0.075, 10, 8)), sleeveMat, [0, 0, 0]);
  // Upper arm sleeve
  addMesh(
    armGroup,
    trackGeo(ctx, new THREE.CylinderGeometry(0.066, 0.056, 0.27, 10)),
    sleeveMat,
    [0, -0.15, 0]
  );
  // Gauntlet / leather bracer
  addMesh(
    armGroup,
    trackGeo(ctx, new THREE.CylinderGeometry(0.062, 0.054, 0.24, 10)),
    bracerMat,
    [0, -0.38, 0.04],
    [0.24, 0, 0]
  );
  // Hand (holding grip at [0, -0.52, 0.09])
  addMesh(
    armGroup,
    trackGeo(ctx, new THREE.SphereGeometry(0.056, 8, 8)),
    config.armorSet === 'knight_plate' || config.armorSet === 'stealth_sheikah'
      ? pal.darkMetalMat
      : pal.skinMat,
    [0, -0.52, 0.085]
  );
}

function buildHeroWeapon(
  ctx: BuildContext,
  weaponType: HeroWeaponType,
  pal: HeroPalette
): THREE.Group {
  const w = new THREE.Group();
  // Anchor weapon grip at local origin, blade pointing forward/up (+Z / +Y)
  w.rotation.x = Math.PI * 0.42;

  const masterBlueMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: '#344799',
      roughness: 0.28,
      metalness: 0.68,
    })
  );
  const goldMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: '#eab848',
      roughness: 0.24,
      metalness: 0.85,
    })
  );
  const woodMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({
      color: '#6b4528',
      roughness: 0.8,
      metalness: 0.06,
    })
  );

  if (weaponType === 'master_sword') {
    // Iconic Master Sword!
    // Pommel + wrapped grip
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.024, 0.022, 0.26, 8)), masterBlueMat, [0, -0.05, 0]);
    addMesh(w, trackGeo(ctx, new THREE.SphereGeometry(0.036, 8, 8)), goldMat, [0, -0.19, 0]);
    // Winged crossguard
    addMesh(w, trackGeo(ctx, new THREE.BoxGeometry(0.14, 0.065, 0.065)), masterBlueMat, [0, 0.09, 0]);
    for (const side of [-1, 1] as const) {
      addMesh(
        w,
        trackGeo(ctx, new THREE.ConeGeometry(0.042, 0.22, 5)),
        masterBlueMat,
        [side * 0.14, 0.13, 0],
        [0, 0, -side * 1.12]
      );
    }
    // Golden jewel at guard center
    addMesh(w, trackGeo(ctx, new THREE.OctahedronGeometry(0.036, 0)), goldMat, [0, 0.1, 0.035]);
    // Radiant Sky-Silver Blade with tapered fuller & glowing edge aura
    addMesh(w, trackGeo(ctx, new THREE.BoxGeometry(0.088, 0.88, 0.024)), pal.steelMat, [0, 0.56, 0]);
    addMesh(w, trackGeo(ctx, new THREE.BoxGeometry(0.03, 0.78, 0.03)), pal.glowMat, [0, 0.56, 0]);
    addMesh(
      w,
      trackGeo(ctx, new THREE.ConeGeometry(0.062, 0.22, 4)),
      pal.steelMat,
      [0, 1.11, 0],
      [0, Math.PI / 4, 0],
      [1.0, 1.0, 0.35]
    );
  } else if (weaponType === 'claymore') {
    // Huge Royal Two-Handed Claymore
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.028, 0.026, 0.36, 8)), pal.leatherMat, [0, -0.1, 0]);
    addMesh(w, trackGeo(ctx, new THREE.OctahedronGeometry(0.048, 0)), goldMat, [0, -0.3, 0]);
    addMesh(w, trackGeo(ctx, new THREE.BoxGeometry(0.42, 0.065, 0.075)), goldMat, [0, 0.1, 0]);
    addMesh(w, trackGeo(ctx, new THREE.BoxGeometry(0.155, 1.18, 0.032)), pal.steelMat, [0, 0.72, 0]);
    addMesh(w, trackGeo(ctx, new THREE.BoxGeometry(0.042, 1.05, 0.04)), goldMat, [0, 0.7, 0]);
    addMesh(
      w,
      trackGeo(ctx, new THREE.ConeGeometry(0.11, 0.28, 4)),
      pal.steelMat,
      [0, 1.45, 0],
      [0, Math.PI / 4, 0],
      [1.0, 1.0, 0.3]
    );
  } else if (weaponType === 'katana') {
    // Sleek Curved Sheikah Katana with Glowing Cyan Edge
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.022, 0.022, 0.32, 8)), pal.darkMetalMat, [0, -0.08, 0]);
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.068, 0.068, 0.018, 12)), goldMat, [0, 0.09, 0]);
    const bladeCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, 0.1, 0),
      new THREE.Vector3(0, 0.55, 0.02),
      new THREE.Vector3(0, 1.08, 0.09),
    ]);
    addMesh(w, trackGeo(ctx, new THREE.TubeGeometry(bladeCurve, 14, 0.024, 5, false)), pal.steelMat, [0, 0, 0], [0, 0, 0], [0.42, 1.0, 1.45]);
    addMesh(w, trackGeo(ctx, new THREE.TubeGeometry(bladeCurve, 12, 0.012, 5, false)), pal.glowMat, [0, 0, 0.018], [0, 0, 0], [0.35, 1.0, 1.0]);
  } else if (weaponType === 'battle_axe') {
    // Heavy Double-Bladed Barbarian/Royal Battle Axe
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.028, 0.032, 1.28, 8)), woodMat, [0, 0.45, 0]);
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.055, 0.055, 0.24, 8)), pal.darkMetalMat, [0, 0.92, 0]);
    for (const side of [-1, 1] as const) {
      addMesh(
        w,
        trackGeo(ctx, new THREE.BoxGeometry(0.28, 0.34, 0.035)),
        pal.steelMat,
        [side * 0.17, 0.92, 0],
        [0, 0, side * 0.12]
      );
      addMesh(
        w,
        trackGeo(ctx, new THREE.BoxGeometry(0.05, 0.38, 0.02)),
        pal.trimMat,
        [side * 0.3, 0.92, 0],
        [0, 0, side * 0.12]
      );
    }
    addMesh(w, trackGeo(ctx, new THREE.ConeGeometry(0.048, 0.22, 6)), pal.steelMat, [0, 1.18, 0]);
  } else if (weaponType === 'halberd') {
    // Long Gilded Royal Halberd
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.024, 0.026, 1.75, 8)), woodMat, [0, 0.6, 0]);
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.044, 0.044, 0.26, 8)), goldMat, [0, 1.32, 0]);
    addMesh(w, trackGeo(ctx, new THREE.ConeGeometry(0.068, 0.44, 4)), pal.steelMat, [0, 1.66, 0], [0, Math.PI / 4, 0], [0.65, 1.0, 1.0]);
    // Side axe crescent & rear beak
    addMesh(w, trackGeo(ctx, new THREE.BoxGeometry(0.22, 0.28, 0.028)), pal.steelMat, [0.14, 1.34, 0], [0, 0, 0.18]);
    addMesh(w, trackGeo(ctx, new THREE.ConeGeometry(0.036, 0.2, 5)), goldMat, [-0.12, 1.35, 0], [0, 0, Math.PI * 0.58]);
  } else if (weaponType === 'hammer') {
    // Colossal Crimson & Gold Megaton Warhammer
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.032, 0.036, 1.24, 8)), pal.darkMetalMat, [0, 0.42, 0]);
    const headMat = trackMat(
      ctx,
      new THREE.MeshStandardMaterial({ color: '#9e2626', roughness: 0.35, metalness: 0.65 })
    );
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.18, 0.18, 0.5, 10)), headMat, [0, 0.98, 0], [0, 0, Math.PI / 2]);
    addMesh(w, trackGeo(ctx, new THREE.TorusGeometry(0.185, 0.026, 6, 12)), goldMat, [0.22, 0.98, 0], [0, Math.PI / 2, 0]);
    addMesh(w, trackGeo(ctx, new THREE.TorusGeometry(0.185, 0.026, 6, 12)), goldMat, [-0.22, 0.98, 0], [0, Math.PI / 2, 0]);
    addMesh(w, trackGeo(ctx, new THREE.SphereGeometry(0.095, 8, 8)), pal.glowMat, [0, 0.98, 0.16], [0, 0, 0], [1, 1, 0.45]);
  } else if (weaponType === 'bow') {
    // Ornate Twilight Recurve Bow + Bowstring + Glowing Light Arrow
    w.rotation.x = Math.PI * 0.05;
    const bowCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, -0.62, -0.14),
      new THREE.Vector3(0, -0.32, 0.12),
      new THREE.Vector3(0, 0, 0.18),
      new THREE.Vector3(0, 0.32, 0.12),
      new THREE.Vector3(0, 0.62, -0.14),
    ]);
    addMesh(w, trackGeo(ctx, new THREE.TubeGeometry(bowCurve, 18, 0.028, 7, false)), goldMat);
    // Bowstring
    addMesh(
      w,
      trackGeo(ctx, new THREE.CylinderGeometry(0.006, 0.006, 1.24, 5)),
      pal.boneMat,
      [0, 0, -0.14]
    );
    // Nocked Glowing Light Arrow pointing forward (+Z)
    addMesh(
      w,
      trackGeo(ctx, new THREE.CylinderGeometry(0.012, 0.012, 0.86, 6)),
      pal.glowMat,
      [0.03, 0.04, 0.25],
      [Math.PI / 2, 0, 0]
    );
    addMesh(
      w,
      trackGeo(ctx, new THREE.ConeGeometry(0.035, 0.14, 4)),
      pal.glowMat,
      [0.03, 0.04, 0.72],
      [Math.PI / 2, 0, 0]
    );
  } else if (weaponType === 'boomerang') {
    // Aerodynamic Gale Boomerang
    const boomCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-0.32, 0.52, 0),
      new THREE.Vector3(-0.04, 0.26, 0),
      new THREE.Vector3(0.12, 0.0, 0),
      new THREE.Vector3(0.46, 0.16, 0),
    ]);
    addMesh(w, trackGeo(ctx, new THREE.TubeGeometry(boomCurve, 16, 0.036, 6, false)), pal.trimMat, [0, 0, 0], [0, 0, 0], [1, 1, 0.38]);
    addMesh(w, trackGeo(ctx, new THREE.OctahedronGeometry(0.055, 0)), pal.glowMat, [0.06, 0.14, 0.02]);
  } else if (weaponType === 'fire_rod' || weaponType === 'ice_rod') {
    // Elemental Magic Rod with Ornate Crown & Floating Crystal Core
    const isFire = weaponType === 'fire_rod';
    const crystalMat = trackMat(
      ctx,
      new THREE.MeshStandardMaterial({
        color: isFire ? '#ff5a26' : '#38bdf8',
        emissive: isFire ? '#ff3b14' : '#0ea5e9',
        emissiveIntensity: 2.5,
        roughness: 0.12,
      }),
      { emissive: true }
    );
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.026, 0.024, 1.12, 8)), goldMat, [0, 0.38, 0]);
    // Ornate cradle prongs
    for (let i = 0; i < 4; i++) {
      const a = (i / 4) * Math.PI * 2;
      addMesh(
        w,
        trackGeo(ctx, new THREE.BoxGeometry(0.025, 0.22, 0.025)),
        goldMat,
        [Math.cos(a) * 0.095, 1.04, Math.sin(a) * 0.095],
        [Math.sin(a) * 0.32, 0, -Math.cos(a) * 0.32]
      );
    }
    addMesh(
      w,
      trackGeo(ctx, new THREE.OctahedronGeometry(0.115, 0)),
      crystalMat,
      [0, 1.12, 0],
      [0, 0.5, 0],
      [0.9, 1.35, 0.9]
    );
    addMesh(
      w,
      trackGeo(ctx, new THREE.TorusGeometry(0.16, 0.014, 6, 14)),
      crystalMat,
      [0, 1.12, 0],
      [Math.PI / 3, 0.4, 0]
    );
  } else if (weaponType === 'lightning_spear') {
    // Crackling Golden Storm Trident / Spear
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.024, 0.024, 1.65, 8)), pal.darkMetalMat, [0, 0.55, 0]);
    addMesh(w, trackGeo(ctx, new THREE.BoxGeometry(0.28, 0.06, 0.04)), goldMat, [0, 1.32, 0]);
    // Center lightning prong + twin side tines
    addMesh(w, trackGeo(ctx, new THREE.ConeGeometry(0.048, 0.5, 4)), pal.glowMat, [0, 1.62, 0]);
    for (const side of [-1, 1] as const) {
      addMesh(
        w,
        trackGeo(ctx, new THREE.ConeGeometry(0.032, 0.32, 4)),
        goldMat,
        [side * 0.13, 1.5, 0],
        [0, 0, -side * 0.16]
      );
    }
  } else if (weaponType === 'dual_daggers') {
    // Agile Curved Rogue Dagger (also mirrored to offhand when shield === 'none')
    addMesh(w, trackGeo(ctx, new THREE.CylinderGeometry(0.02, 0.02, 0.22, 8)), pal.darkMetalMat, [0, -0.04, 0]);
    addMesh(w, trackGeo(ctx, new THREE.BoxGeometry(0.14, 0.032, 0.04)), pal.trimMat, [0, 0.07, 0]);
    addMesh(w, trackGeo(ctx, new THREE.ConeGeometry(0.046, 0.56, 4)), pal.steelMat, [0, 0.37, 0], [0, Math.PI / 4, 0], [0.95, 1.0, 0.32]);
    addMesh(w, trackGeo(ctx, new THREE.ConeGeometry(0.02, 0.46, 4)), pal.glowMat, [0, 0.35, 0.01]);
  }

  return w;
}

function buildHeroShield(
  ctx: BuildContext,
  shieldType: HeroShieldType,
  pal: HeroPalette
): THREE.Group | null {
  if (shieldType === 'none') return null;

  const s = new THREE.Group();
  const royalBlueMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({ color: '#1d4d9c', roughness: 0.34, metalness: 0.52 }),
    { flashable: true }
  );
  const crimsonMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({ color: '#b91c1c', roughness: 0.36, metalness: 0.48 }),
    { flashable: true }
  );
  const goldMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({ color: '#eab848', roughness: 0.22, metalness: 0.85 })
  );
  const woodMat = trackMat(
    ctx,
    new THREE.MeshStandardMaterial({ color: '#784c27', roughness: 0.84, metalness: 0.04 }),
    { flashable: true }
  );

  if (shieldType === 'hylian') {
    // Iconic Hylian Shield (royal blue kite silhouette, silver border, Triforce triangle & crimson bird crest)
    const shape = new THREE.Shape();
    shape.moveTo(-0.24, 0.32);
    shape.lineTo(0.24, 0.32);
    shape.lineTo(0.27, 0.05);
    shape.lineTo(0.18, -0.22);
    shape.lineTo(0, -0.36);
    shape.lineTo(-0.18, -0.22);
    shape.lineTo(-0.27, 0.05);
    shape.closePath();

    const shieldGeo = trackGeo(
      ctx,
      new THREE.ExtrudeGeometry(shape, { depth: 0.045, bevelEnabled: true, bevelThickness: 0.015, bevelSize: 0.014, bevelSegments: 2 })
    );
    shieldGeo.center();
    addMesh(s, shieldGeo, royalBlueMat, [0, 0, 0]);
    // Outer silver rim slightly scaled up behind
    addMesh(s, shieldGeo, pal.steelMat, [0, 0, -0.01], [0, 0, 0], [1.09, 1.07, 0.78]);
    // Golden Triforce triangle at top
    addMesh(s, trackGeo(ctx, new THREE.ConeGeometry(0.09, 0.12, 3)), goldMat, [0, 0.16, 0.042], [0, 0, 0], [1, 1, 0.25]);
    // Crimson Winged Crest Emblem
    addMesh(s, trackGeo(ctx, new THREE.BoxGeometry(0.26, 0.065, 0.025)), crimsonMat, [0, -0.02, 0.04]);
    addMesh(s, trackGeo(ctx, new THREE.ConeGeometry(0.08, 0.18, 3)), crimsonMat, [0, -0.1, 0.04], [0, 0, Math.PI], [1, 1, 0.25]);
    // Silver rivets
    for (const [rx, ry] of [[-0.21, 0.25], [0.21, 0.25], [0, -0.29]]) {
      addMesh(s, trackGeo(ctx, new THREE.SphereGeometry(0.022, 6, 6)), pal.steelMat, [rx, ry, 0.042]);
    }
  } else if (shieldType === 'wooden') {
    // Deku / Forest Carved Round Wooden Shield with Emerald Swirl Crest
    addMesh(s, trackGeo(ctx, new THREE.CylinderGeometry(0.29, 0.29, 0.05, 16)), woodMat, [0, 0, 0], [Math.PI / 2, 0, 0]);
    addMesh(s, trackGeo(ctx, new THREE.TorusGeometry(0.29, 0.026, 7, 18)), pal.leatherMat, [0, 0, 0.01]);
    const leafMat = trackMat(
      ctx,
      new THREE.MeshStandardMaterial({ color: '#22c55e', roughness: 0.48, metalness: 0.1 })
    );
    addMesh(s, trackGeo(ctx, new THREE.OctahedronGeometry(0.11, 0)), leafMat, [0, 0, 0.035], [0, 0, 0], [0.85, 1.35, 0.25]);
  } else if (shieldType === 'mirror') {
    // Ornate Crimson-Gold Gleaming Mirror Shield
    addMesh(s, trackGeo(ctx, new THREE.CylinderGeometry(0.32, 0.32, 0.05, 18)), crimsonMat, [0, 0, 0], [Math.PI / 2, 0, 0]);
    addMesh(s, trackGeo(ctx, new THREE.TorusGeometry(0.32, 0.032, 8, 20)), goldMat, [0, 0, 0.015]);
    const mirrorMat = trackMat(
      ctx,
      new THREE.MeshStandardMaterial({ color: '#eef6ff', roughness: 0.06, metalness: 0.98 })
    );
    addMesh(s, trackGeo(ctx, new THREE.CylinderGeometry(0.22, 0.22, 0.02, 18)), mirrorMat, [0, 0, 0.03], [Math.PI / 2, 0, 0]);
    addMesh(s, trackGeo(ctx, new THREE.TorusGeometry(0.11, 0.014, 6, 14)), goldMat, [0, 0.04, 0.042]);
  } else if (shieldType === 'ancient_energy') {
    // Holographic Cyan Ancient Energy Shield projecting from golden emitter core!
    const holoMat = trackMat(
      ctx,
      new THREE.MeshStandardMaterial({
        color: '#38bdf8',
        emissive: '#06b6d4',
        emissiveIntensity: 1.85,
        transparent: true,
        opacity: 0.62,
        roughness: 0.1,
        metalness: 0.2,
        side: THREE.DoubleSide,
      }),
      { emissive: true }
    );
    addMesh(s, trackGeo(ctx, new THREE.CylinderGeometry(0.35, 0.35, 0.024, 6)), holoMat, [0, 0, 0.03], [Math.PI / 2, 0, 0]);
    addMesh(s, trackGeo(ctx, new THREE.TorusGeometry(0.34, 0.018, 6, 6)), pal.glowMat, [0, 0, 0.035]);
    addMesh(s, trackGeo(ctx, new THREE.CylinderGeometry(0.095, 0.11, 0.06, 8)), goldMat, [0, 0, 0.01], [Math.PI / 2, 0, 0]);
  } else if (shieldType === 'royal_tower') {
    // Tall Gilded Paladin Tower Shield
    addMesh(s, trackGeo(ctx, new THREE.BoxGeometry(0.46, 0.78, 0.055)), pal.steelMat, [0, -0.04, 0]);
    addMesh(s, trackGeo(ctx, new THREE.BoxGeometry(0.5, 0.82, 0.03)), goldMat, [0, -0.04, -0.015]);
    addMesh(s, trackGeo(ctx, new THREE.BoxGeometry(0.08, 0.62, 0.03)), goldMat, [0, -0.04, 0.03]);
    addMesh(s, trackGeo(ctx, new THREE.BoxGeometry(0.34, 0.08, 0.03)), goldMat, [0, 0.08, 0.03]);
  } else if (shieldType === 'spiked_iron') {
    // Fierce Barbarian Iron Buckler with Perimeter Spikes
    addMesh(s, trackGeo(ctx, new THREE.CylinderGeometry(0.3, 0.3, 0.055, 10)), pal.darkMetalMat, [0, 0, 0], [Math.PI / 2, 0, 0]);
    addMesh(s, trackGeo(ctx, new THREE.ConeGeometry(0.075, 0.18, 6)), pal.steelMat, [0, 0, 0.09], [Math.PI / 2, 0, 0]);
    const spikeGeo = trackGeo(ctx, new THREE.ConeGeometry(0.034, 0.13, 5));
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2;
      addMesh(
        s,
        spikeGeo,
        pal.boneMat,
        [Math.cos(a) * 0.34, Math.sin(a) * 0.34, 0.01],
        [0, 0, a - Math.PI / 2]
      );
    }
  }

  return s;
}

function buildHeroBackAndCape(
  ctx: BuildContext,
  capeGroup: THREE.Group,
  config: HeroConfig,
  pal: HeroPalette
) {
  const style: HeroCapeStyle = config.cape;
  if (style === 'none') return;

  if (style === 'quiver_scabbard') {
    // Classic Link Diagonal Scabbard + Leather Quiver with Fletched Arrows!
    addMesh(
      capeGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.085, 0.86, 0.045)),
      pal.leatherMat,
      [0.02, -0.26, -0.04],
      [0, 0, 0.56]
    );
    addMesh(
      capeGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.098, 0.08, 0.055)),
      pal.trimMat,
      [-0.18, 0.08, -0.04],
      [0, 0, 0.56]
    );
    addMesh(
      capeGroup,
      trackGeo(ctx, new THREE.BoxGeometry(0.095, 0.09, 0.052)),
      pal.trimMat,
      [0.24, -0.58, -0.04],
      [0, 0, 0.56]
    );
    // Quiver with 3 feathered arrows peeking out
    addMesh(
      capeGroup,
      trackGeo(ctx, new THREE.CylinderGeometry(0.068, 0.052, 0.48, 8)),
      pal.leatherMat,
      [0.14, -0.22, -0.06],
      [0, 0, -0.32]
    );
    for (let i = -1; i <= 1; i++) {
      addMesh(
        capeGroup,
        trackGeo(ctx, new THREE.CylinderGeometry(0.008, 0.008, 0.22, 5)),
        pal.boneMat,
        [0.2 + i * 0.032, 0.08, -0.06 + i * 0.014],
        [0, 0, -0.32]
      );
      addMesh(
        capeGroup,
        trackGeo(ctx, new THREE.ConeGeometry(0.022, 0.065, 4)),
        pal.trimMat,
        [0.23 + i * 0.032, 0.17, -0.06 + i * 0.014],
        [Math.PI, 0, -0.32]
      );
    }
  } else if (style === 'traveler_cape' || style === 'royal_cloak') {
    // Sweeping Draped Cape / Broad Regal Cloak
    const isRoyal = style === 'royal_cloak';
    const topW = isRoyal ? 0.52 : 0.4;
    const botW = isRoyal ? 0.86 : 0.66;
    const len = isRoyal ? 1.05 : 0.84;

    const shape = new THREE.Shape();
    shape.moveTo(-topW * 0.5, 0);
    shape.lineTo(topW * 0.5, 0);
    shape.lineTo(botW * 0.5, -len);
    shape.lineTo(0, -len - 0.08);
    shape.lineTo(-botW * 0.5, -len);
    shape.closePath();

    const capeGeo = trackGeo(ctx, new THREE.ShapeGeometry(shape, 4));
    addMesh(capeGroup, capeGeo, pal.capeMat, [0, 0, -0.02], [0.14, 0, 0]);

    if (isRoyal) {
      // Gold shoulder clasp medallions
      for (const side of [-1, 1] as const) {
        addMesh(
          capeGroup,
          trackGeo(ctx, new THREE.SphereGeometry(0.044, 8, 8)),
          pal.trimMat,
          [side * 0.22, 0.0, 0.04]
        );
      }
      // Gold trim bar across bottom hem
      addMesh(
        capeGroup,
        trackGeo(ctx, new THREE.BoxGeometry(botW * 0.88, 0.04, 0.015)),
        pal.trimMat,
        [0, -len + 0.05, -0.16],
        [0.14, 0, 0]
      );
    }
  } else if (style === 'sheikah_scarf') {
    // Flowing Crimson/Custom Shinobi Scarf with Twin Trailing Ribbons
    addMesh(
      capeGroup,
      trackGeo(ctx, new THREE.TorusGeometry(0.155, 0.048, 8, 16)),
      pal.capeMat,
      [0, 0.02, 0.14],
      [Math.PI / 2, 0, 0]
    );
    for (const side of [-1, 1] as const) {
      const tailCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(side * 0.08, 0.0, 0.02),
        new THREE.Vector3(side * 0.16, -0.28, -0.18),
        new THREE.Vector3(side * 0.11, -0.58, -0.34),
        new THREE.Vector3(side * 0.22, -0.82, -0.44),
      ]);
      addMesh(
        capeGroup,
        trackGeo(ctx, new THREE.TubeGeometry(tailCurve, 12, 0.044, 5, false)),
        pal.capeMat,
        [0, 0, 0],
        [0, 0, 0],
        [1.0, 1.0, 0.35]
      );
    }
  }
}

export function buildHeroModel(
  config: HeroConfig,
  textures: ProceduralTextureSet,
  isSoftwareGl = false
): HeroRig {
  const ctx: BuildContext = {
    geometries: [],
    materials: [],
    emissiveMaterials: [],
    maliceVeinMaterials: [],
    hitFlashMaterials: [],
    textures,
    isSoftwareGl,
  };

  const pal = createHeroPalette(ctx, config);

  const root = new THREE.Group();
  const bodyGroup = new THREE.Group();
  const headGroup = new THREE.Group();
  const rightArmGroup = new THREE.Group();
  const leftArmGroup = new THREE.Group();
  const capeGroup = new THREE.Group();

  root.add(bodyGroup);

  // 1. Torso & Armor Set
  buildHeroArmorTorso(ctx, bodyGroup, config, pal);

  // 2. Articulated Legs
  const legGroups = buildHeroLegs(ctx, bodyGroup, config, pal);

  // 3. Head, Hylian Ears, Hair & Helmet
  headGroup.position.set(0, 1.32, 0);
  buildHeroHeadAndGear(ctx, headGroup, config, pal);
  bodyGroup.add(headGroup);

  // 4. Right Arm (Weapon Hand at -X when facing +Z)
  rightArmGroup.position.set(-0.26, 1.24, 0);
  buildHeroArmGeometry(ctx, rightArmGroup, config, pal);
  const mainWeapon = buildHeroWeapon(ctx, config.weapon, pal);
  mainWeapon.position.set(0, -0.52, 0.09);
  rightArmGroup.add(mainWeapon);
  // Heroic ready pose
  rightArmGroup.rotation.set(-0.18, 0, -0.1);
  bodyGroup.add(rightArmGroup);

  // 5. Left Arm (Shield Hand or Offhand Dual Dagger at +X when facing +Z)
  leftArmGroup.position.set(0.26, 1.24, 0);
  buildHeroArmGeometry(ctx, leftArmGroup, config, pal);
  const shieldMesh = buildHeroShield(ctx, config.shield, pal);
  if (shieldMesh) {
    shieldMesh.position.set(0.11, -0.4, 0.14);
    shieldMesh.rotation.set(0.12, 0.58, 0.05);
    leftArmGroup.add(shieldMesh);
  } else if (config.weapon === 'dual_daggers') {
    const offDagger = buildHeroWeapon(ctx, 'dual_daggers', pal);
    offDagger.position.set(0, -0.52, 0.09);
    leftArmGroup.add(offDagger);
  }
  leftArmGroup.rotation.set(-0.22, 0, 0.12);
  bodyGroup.add(leftArmGroup);

  // 6. Cape / Scabbard / Scarf
  capeGroup.position.set(0, 1.27, -0.15);
  buildHeroBackAndCape(ctx, capeGroup, config, pal);
  bodyGroup.add(capeGroup);

  // 7. Parry Shield Aura Dome (normally invisible, flares bright cyan on Parry!)
  const parryGeo = trackGeo(ctx, new THREE.SphereGeometry(0.68, 16, 12, 0, Math.PI));
  const parryMat = trackMat(
    ctx,
    new THREE.MeshBasicMaterial({
      color: '#5eead4',
      transparent: true,
      opacity: 0,
      side: THREE.DoubleSide,
      depthWrite: false,
    })
  );
  const parryDome = new THREE.Mesh(parryGeo, parryMat);
  parryDome.position.set(0, 1.05, 0.35);
  bodyGroup.add(parryDome);

  // Apply Hero Scale cleanly
  root.scale.setScalar(config.scale);

  return {
    root,
    bodyGroup,
    headGroup,
    rightArmGroup,
    leftArmGroup,
    legGroups,
    capeGroup,
    parryDome,
    hitFlashMaterials: ctx.hitFlashMaterials,
    emissiveMaterials: ctx.emissiveMaterials,
    baseHeight: 1.78 * config.scale,
    dispose: () => {
      for (const g of ctx.geometries) g.dispose();
      for (const m of ctx.materials) m.dispose();
    },
  };
}
