import { ElementType } from './enemy';

export type HeroArmorSet =
  | 'hero_tunic'
  | 'champion_blue'
  | 'knight_plate'
  | 'stealth_sheikah'
  | 'barbarian_wild'
  | 'zora_scale'
  | 'flame_goron'
  | 'ancient_zonai'
  | 'dark_link';

export type HeroHeadgearType =
  | 'pointed_cap'
  | 'none'
  | 'hood'
  | 'knight_helm'
  | 'sheikah_mask'
  | 'horned_skull'
  | 'zonai_crown'
  | 'royal_circlet';

export type HeroWeaponType =
  | 'master_sword'
  | 'claymore'
  | 'katana'
  | 'battle_axe'
  | 'halberd'
  | 'hammer'
  | 'bow'
  | 'boomerang'
  | 'fire_rod'
  | 'ice_rod'
  | 'lightning_spear'
  | 'dual_daggers';

export type HeroShieldType =
  | 'hylian'
  | 'wooden'
  | 'mirror'
  | 'ancient_energy'
  | 'royal_tower'
  | 'spiked_iron'
  | 'none';

export type HeroCapeStyle =
  | 'quiver_scabbard'
  | 'traveler_cape'
  | 'royal_cloak'
  | 'sheikah_scarf'
  | 'none';

export interface HeroConfig {
  id: string;
  name: string;
  armorSet: HeroArmorSet;
  headgear: HeroHeadgearType;
  weapon: HeroWeaponType;
  shield: HeroShieldType;
  cape: HeroCapeStyle;
  tunicColor: string;
  trimColor: string;
  hairColor: string;
  capeColor: string;
  scale: number;
}

export interface HeroWeaponStats {
  label: string;
  damage: number;
  range: number;
  isRanged: boolean;
  element: ElementType;
  glowHex: string;
  category: string;
}

export interface HeroArmorStats {
  label: string;
  defense: number;
  speedMult: number;
  styleTag: string;
}
