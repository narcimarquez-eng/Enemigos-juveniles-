import {
  HeroArmorSet,
  HeroArmorStats,
  HeroCapeStyle,
  HeroConfig,
  HeroHeadgearType,
  HeroShieldType,
  HeroWeaponStats,
  HeroWeaponType,
} from '../types/hero';

export const HERO_ARMOR_META: Record<HeroArmorSet, HeroArmorStats> = {
  hero_tunic: {
    label: 'Túnica Clásica del Héroe',
    defense: 12,
    speedMult: 1.05,
    styleTag: 'Clásico',
  },
  champion_blue: {
    label: 'Túnica del Campeón',
    defense: 16,
    speedMult: 1.08,
    styleTag: 'Campeón',
  },
  knight_plate: {
    label: 'Armadura Caballero Real',
    defense: 28,
    speedMult: 0.94,
    styleTag: 'Pesada',
  },
  stealth_sheikah: {
    label: 'Traje Sigilo Sheikah',
    defense: 11,
    speedMult: 1.2,
    styleTag: 'Sigilo',
  },
  barbarian_wild: {
    label: 'Armadura Bárbara Salvaje',
    defense: 14,
    speedMult: 1.12,
    styleTag: 'Furia',
  },
  zora_scale: {
    label: 'Armadura Escama Zora',
    defense: 18,
    speedMult: 1.1,
    styleTag: 'Acuática',
  },
  flame_goron: {
    label: 'Armadura Ignífuga Goron',
    defense: 30,
    speedMult: 0.9,
    styleTag: 'Volcánica',
  },
  ancient_zonai: {
    label: 'Armadura Ancestral Zonnan',
    defense: 24,
    speedMult: 1.04,
    styleTag: 'Ancestral',
  },
  dark_link: {
    label: 'Armadura Sombra Oscura',
    defense: 20,
    speedMult: 1.14,
    styleTag: 'Sombra',
  },
};

export const HERO_HEADGEAR_LABELS: Record<HeroHeadgearType, string> = {
  pointed_cap: 'Gorro Puntiagudo',
  none: 'Cabello libre',
  hood: 'Capucha Hyliana',
  knight_helm: 'Yelmo de Caballero',
  sheikah_mask: 'Máscara Sheikah',
  horned_skull: 'Casco Bárbaro',
  zonai_crown: 'Corona Zonnan',
  royal_circlet: 'Diadema Real',
};

export const HERO_WEAPON_META: Record<HeroWeaponType, HeroWeaponStats> = {
  master_sword: {
    label: 'Espada Maestra',
    damage: 42,
    range: 3.1,
    isRanged: false,
    element: 'lightning',
    glowHex: '#5eead4',
    category: 'Espada',
  },
  claymore: {
    label: 'Mandoble Real',
    damage: 58,
    range: 3.7,
    isRanged: false,
    element: 'physical',
    glowHex: '#fde047',
    category: 'Mandoble',
  },
  katana: {
    label: 'Katana Sheikah',
    damage: 38,
    range: 3.0,
    isRanged: false,
    element: 'shadow',
    glowHex: '#38bdf8',
    category: 'Filo ágil',
  },
  battle_axe: {
    label: 'Hacha de Guerra',
    damage: 54,
    range: 3.2,
    isRanged: false,
    element: 'physical',
    glowHex: '#fb923c',
    category: 'Hacha',
  },
  halberd: {
    label: 'Alabarda Real',
    damage: 44,
    range: 4.3,
    isRanged: false,
    element: 'physical',
    glowHex: '#facc15',
    category: 'Lanza',
  },
  hammer: {
    label: 'Martillo Megatón',
    damage: 62,
    range: 3.3,
    isRanged: false,
    element: 'fire',
    glowHex: '#f97316',
    category: 'Martillo',
  },
  bow: {
    label: 'Arco del Crepúsculo',
    damage: 34,
    range: 11.5,
    isRanged: true,
    element: 'lightning',
    glowHex: '#fef08a',
    category: 'Arco',
  },
  boomerang: {
    label: 'Bumerán Vendaval',
    damage: 30,
    range: 9.0,
    isRanged: true,
    element: 'physical',
    glowHex: '#34d399',
    category: 'Arrojadiza',
  },
  fire_rod: {
    label: 'Cetro de Fuego',
    damage: 46,
    range: 10.5,
    isRanged: true,
    element: 'fire',
    glowHex: '#ff5a36',
    category: 'Magia',
  },
  ice_rod: {
    label: 'Cetro de Hielo',
    damage: 44,
    range: 10.5,
    isRanged: true,
    element: 'ice',
    glowHex: '#38bdf8',
    category: 'Magia',
  },
  lightning_spear: {
    label: 'Lanza del Rayo',
    damage: 48,
    range: 4.5,
    isRanged: false,
    element: 'lightning',
    glowHex: '#facc15',
    category: 'Lanza elemental',
  },
  dual_daggers: {
    label: 'Dagas Gemelas',
    damage: 40,
    range: 2.7,
    isRanged: false,
    element: 'shadow',
    glowHex: '#c084fc',
    category: 'Dobles',
  },
};

export const HERO_SHIELD_LABELS: Record<HeroShieldType, string> = {
  hylian: 'Escudo Hyliano',
  wooden: 'Escudo del Bosque',
  mirror: 'Escudo Espejo',
  ancient_energy: 'Escudo Ancestral',
  royal_tower: 'Escudo Torre Real',
  spiked_iron: 'Escudo Bárbaro',
  none: 'Sin escudo',
};

export const HERO_CAPE_LABELS: Record<HeroCapeStyle, string> = {
  quiver_scabbard: 'Vaina y Carcaj',
  traveler_cape: 'Capa de Viajero',
  royal_cloak: 'Manto Real',
  sheikah_scarf: 'Bufanda Sheikah',
  none: 'Ninguno',
};

export const HERO_PRESETS: HeroConfig[] = [
  {
    id: 'hero-classic',
    name: 'Héroe del Tiempo',
    armorSet: 'hero_tunic',
    headgear: 'pointed_cap',
    weapon: 'master_sword',
    shield: 'hylian',
    cape: 'quiver_scabbard',
    tunicColor: '#257a44',
    trimColor: '#e2c06b',
    hairColor: '#e8c45e',
    capeColor: '#1d5e35',
    scale: 1.0,
  },
  {
    id: 'hero-champion',
    name: 'Campeón de Hyrule',
    armorSet: 'champion_blue',
    headgear: 'none',
    weapon: 'master_sword',
    shield: 'hylian',
    cape: 'traveler_cape',
    tunicColor: '#1b82b8',
    trimColor: '#e8edf2',
    hairColor: '#e4be5b',
    capeColor: '#224163',
    scale: 1.0,
  },
  {
    id: 'hero-knight',
    name: 'Caballero Real',
    armorSet: 'knight_plate',
    headgear: 'knight_helm',
    weapon: 'claymore',
    shield: 'royal_tower',
    cape: 'royal_cloak',
    tunicColor: '#98a6b8',
    trimColor: '#e5b94c',
    hairColor: '#d9b555',
    capeColor: '#8c1d2e',
    scale: 1.05,
  },
  {
    id: 'hero-sheikah',
    name: 'Sombra Sheikah',
    armorSet: 'stealth_sheikah',
    headgear: 'sheikah_mask',
    weapon: 'katana',
    shield: 'none',
    cape: 'sheikah_scarf',
    tunicColor: '#252b45',
    trimColor: '#38bdf8',
    hairColor: '#e5d5a8',
    capeColor: '#9b1d35',
    scale: 0.98,
  },
  {
    id: 'hero-zonai',
    name: 'Guerrero Zonnan',
    armorSet: 'ancient_zonai',
    headgear: 'zonai_crown',
    weapon: 'lightning_spear',
    shield: 'ancient_energy',
    cape: 'royal_cloak',
    tunicColor: '#2c6e63',
    trimColor: '#f2c85b',
    hairColor: '#ebd07a',
    capeColor: '#19453e',
    scale: 1.02,
  },
  {
    id: 'hero-barbarian',
    name: 'Bárbaro Salvaje',
    armorSet: 'barbarian_wild',
    headgear: 'horned_skull',
    weapon: 'battle_axe',
    shield: 'spiked_iron',
    cape: 'traveler_cape',
    tunicColor: '#6b3a2b',
    trimColor: '#e6d7b8',
    hairColor: '#e0b84f',
    capeColor: '#4c2c1d',
    scale: 1.06,
  },
  {
    id: 'hero-mage',
    name: 'Sabio Elemental',
    armorSet: 'zora_scale',
    headgear: 'royal_circlet',
    weapon: 'fire_rod',
    shield: 'mirror',
    cape: 'royal_cloak',
    tunicColor: '#1e6e8c',
    trimColor: '#f4c762',
    hairColor: '#d9e5f0',
    capeColor: '#9e2636',
    scale: 1.0,
  },
  {
    id: 'hero-dark',
    name: 'Héroe Oscuro',
    armorSet: 'dark_link',
    headgear: 'pointed_cap',
    weapon: 'dual_daggers',
    shield: 'none',
    cape: 'traveler_cape',
    tunicColor: '#14151c',
    trimColor: '#ef4444',
    hairColor: '#cfd6e3',
    capeColor: '#111218',
    scale: 1.0,
  },
];

export const DEFAULT_HERO: HeroConfig = HERO_PRESETS[0];

export function computeHeroCombatSummary(hero: HeroConfig) {
  const armor = HERO_ARMOR_META[hero.armorSet];
  const weapon = HERO_WEAPON_META[hero.weapon];
  const shieldDef =
    hero.shield === 'none'
      ? 0
      : hero.shield === 'royal_tower'
        ? 14
        : hero.shield === 'ancient_energy'
          ? 12
          : hero.shield === 'hylian' || hero.shield === 'mirror'
            ? 10
            : 6;
  const dmgBonus = hero.armorSet === 'barbarian_wild' ? 1.2 : hero.armorSet === 'dark_link' ? 1.12 : 1.0;
  return {
    attackDamage: Math.round(weapon.damage * dmgBonus),
    totalDefense: armor.defense + shieldDef,
    moveSpeed: Number((5.6 * armor.speedMult).toFixed(1)),
    range: weapon.range,
    isRanged: weapon.isRanged,
    element: weapon.element,
    glowHex: weapon.glowHex,
  };
}

export function normalizeHeroConfig(raw: Partial<HeroConfig> | null | undefined): HeroConfig {
  if (!raw || typeof raw !== 'object') return structuredClone(DEFAULT_HERO);
  return {
    id: typeof raw.id === 'string' ? raw.id : DEFAULT_HERO.id,
    name: typeof raw.name === 'string' && raw.name.trim() ? raw.name : DEFAULT_HERO.name,
    armorSet: raw.armorSet && raw.armorSet in HERO_ARMOR_META ? raw.armorSet : DEFAULT_HERO.armorSet,
    headgear: raw.headgear && raw.headgear in HERO_HEADGEAR_LABELS ? raw.headgear : DEFAULT_HERO.headgear,
    weapon: raw.weapon && raw.weapon in HERO_WEAPON_META ? raw.weapon : DEFAULT_HERO.weapon,
    shield: raw.shield && raw.shield in HERO_SHIELD_LABELS ? raw.shield : DEFAULT_HERO.shield,
    cape: raw.cape && raw.cape in HERO_CAPE_LABELS ? raw.cape : DEFAULT_HERO.cape,
    tunicColor: typeof raw.tunicColor === 'string' ? raw.tunicColor : DEFAULT_HERO.tunicColor,
    trimColor: typeof raw.trimColor === 'string' ? raw.trimColor : DEFAULT_HERO.trimColor,
    hairColor: typeof raw.hairColor === 'string' ? raw.hairColor : DEFAULT_HERO.hairColor,
    capeColor: typeof raw.capeColor === 'string' ? raw.capeColor : DEFAULT_HERO.capeColor,
    scale: typeof raw.scale === 'number' && Number.isFinite(raw.scale) ? Math.min(1.3, Math.max(0.75, raw.scale)) : 1.0,
  };
}
