import type { AttackPattern, EnemyArchetype, StatusEffect } from '../types/enemy';
import type { SkillSpec } from '../engine/skillFx';
import { JUVENILE_HORDE_SKILLS } from './juvenileHorde';

export interface JuvenileSkill extends SkillSpec {
  /** Cómo golpea en la arena. */
  hit: { pattern: AttackPattern; dmg: number; range: number; arc: number; windup: number; status: StatusEffect };
}

/** Habilidad especial de cada juvenil V2. */
export const JUVENILE_SKILLS: Partial<Record<EnemyArchetype, JuvenileSkill>> = {
  brasko_v2: {
    name: 'Cometa de Brasa', desc: 'Salta, gira en el aire y cae como un cometa.', pose: 'leap', seconds: 2.2,
    layers: [
      { k: 'orbit', t: [0.04, 0.5], c: '#ffb52e', c2: '#ff4a1c', shape: 'rock', n: 5, r: 0.3, h: 2.2, w: 0.2 },
      { k: 'ring', t: [0.42, 0.8], c: '#ff8a1c', c2: '#ffe27a', n: 3, r: 3.4, w: 0.5 },
      { k: 'burst', t: [0.42, 0.95], c: '#ffd24a', c2: '#ff4a1c', r: 3, h: 1.6, n: 200 },
      { k: 'disc', t: [0.42, 1], c: '#ff7a1c', r: 2, art: 'crack' },
    ],
    hit: { pattern: 'radial_aoe', dmg: 2.5, range: 3.6, arc: 360, windup: 0.9, status: 'burn' },
  },
  musgo_v2: {
    name: 'Bosque Furioso', desc: 'Aporrea el suelo y brotan raíces en abanico.', pose: 'slam', seconds: 2.6,
    layers: [
      { k: 'disc', t: [0.08, 0.95], c: '#9be04a', r: 2, art: 'rune' },
      { k: 'spikes', t: [0.42, 1], c: '#6b4a2c', c2: '#3a5a1c', shape: 'root', lay: 'fan', n: 24, r: 4, h: 1.3 },
      { k: 'orbit', t: [0.2, 1], c: '#8fd04a', c2: '#d8f07a', shape: 'leaf', n: 12, r: 2.4, h: 1.8, w: 0.2 },
    ],
    hit: { pattern: 'melee_arc', dmg: 3, range: 4.8, arc: 95, windup: 1.1, status: 'heavy_knockback' },
  },
  chispin_v2: {
    name: 'Tormenta de Bellotas', desc: 'Carga la cola y descarga rayos a su alrededor.', pose: 'cast', seconds: 2.2,
    layers: [
      { k: 'orbit', t: [0.02, 0.62], c: '#c98a3a', c2: '#ffe95a', shape: 'gem', n: 6, r: 1.6, h: 2, w: 0.24 },
      { k: 'bolt', t: [0.4, 0.92], c: '#fff06a', c2: '#6ad8ff', lay: 'circle', n: 9, r: 2.8, h: 5, w: 0.6 },
      { k: 'ring', t: [0.42, 0.75], c: '#ffe95a', c2: '#6ad8ff', r: 3.2, w: 0.3 },
    ],
    hit: { pattern: 'radial_aoe', dmg: 2, range: 3.6, arc: 360, windup: 0.8, status: 'shock' },
  },
  tundrin_v2: {
    name: 'Ventisca de Trompa', desc: 'Barrita y sopla una ventisca que levanta hielo.', pose: 'roar', seconds: 2.6,
    layers: [
      { k: 'jet', t: [0.32, 0.98], c: '#ffffff', c2: '#7ad0ff', r: 4, w: 1.1, n: 320 },
      { k: 'spikes', t: [0.44, 1], c: '#b8ecff', c2: '#3a8ae0', shape: 'ice', lay: 'fan', n: 16, r: 3.8, h: 0.8 },
      { k: 'disc', t: [0.4, 1], c: '#a8e4ff', r: 1.5, h: 2.8, art: 'crack' },
    ],
    hit: { pattern: 'melee_arc', dmg: 2.5, range: 4.6, arc: 70, windup: 1, status: 'freeze' },
  },
  pufo_v2: {
    name: 'Súper Burbujón', desc: 'Se hincha dentro de una burbuja y estalla en agua.', pose: 'spin', seconds: 2.4,
    layers: [
      { k: 'dome', t: [0.04, 0.62], c: '#7ae8ff', r: 1.7 },
      { k: 'orbit', t: [0.06, 1], c: '#c8f8ff', c2: '#ff9ad0', shape: 'bubble', n: 12, r: 2.6, h: 2, w: 0.36 },
      { k: 'ring', t: [0.42, 0.85], c: '#7ae8ff', c2: '#ffffff', n: 3, r: 3.2, w: 0.7 },
      { k: 'burst', t: [0.42, 0.95], c: '#c8f8ff', c2: '#4ab8f0', r: 2.6, h: 1.8, n: 160 },
    ],
    hit: { pattern: 'radial_aoe', dmg: 2, range: 3.4, arc: 360, windup: 0.9, status: 'heavy_knockback' },
  },
  noctul_v2: {
    name: 'Grito de Medianoche', desc: 'Un chillido en ondas que marea a quien lo oye.', pose: 'roar', seconds: 2.2,
    layers: [
      { k: 'disc', t: [0.05, 0.8], c: '#b86aff', r: 1.5, art: 'rune' },
      { k: 'wave', t: [0.36, 0.98], c: '#c87aff', c2: '#ff7ae0', n: 6, r: 4.4, h: 2, w: 0.75 },
      { k: 'orbit', t: [0.1, 0.95], c: '#3a1a5a', c2: '#a04aff', shape: 'feather', lay: 'line', n: 6, r: 4, h: 2, w: 0.24 },
    ],
    hit: { pattern: 'melee_arc', dmg: 2, range: 4.8, arc: 60, windup: 0.8, status: 'shock' },
  },
  petrin_v2: {
    name: 'Jardín de Cristal', desc: 'Golpea la tierra y crece un anillo de gemas.', pose: 'slam', seconds: 2.6,
    layers: [
      { k: 'spikes', t: [0.42, 1], c: '#6af5e0', c2: '#1aa8a0', shape: 'gem', lay: 'circle', n: 26, r: 2.7, h: 1.1 },
      { k: 'ring', t: [0.42, 0.8], c: '#7affea', c2: '#ffffff', r: 3.6, w: 0.4 },
      { k: 'disc', t: [0.4, 1], c: '#4af0d8', r: 2.4, art: 'crack' },
      { k: 'burst', t: [0.42, 0.85], c: '#c8b89a', c2: '#7a6a5a', r: 2.6, h: 0.9, n: 110 },
    ],
    hit: { pattern: 'radial_aoe', dmg: 3, range: 3.5, arc: 360, windup: 1.2, status: 'heavy_knockback' },
  },
  gelino_v2: {
    name: 'Decreto Real', desc: 'Bota y aplasta: el charco del rey lo pega todo.', pose: 'leap', seconds: 2.4,
    layers: [
      { k: 'disc', t: [0.4, 1], c: '#a04af0', r: 2.7, art: 'pool' },
      { k: 'ring', t: [0.42, 0.75], c: '#ff9af0', c2: '#ffd24a', r: 3.4, w: 0.5 },
      { k: 'rain', t: [0.36, 1], c: '#ffc83a', c2: '#ff7ad8', shape: 'gem', n: 14, r: 2.4, h: 3.8, w: 0.34 },
      { k: 'burst', t: [0.42, 0.9], c: '#d88aff', c2: '#8a2ae0', r: 2.6, h: 1.4, n: 120 },
    ],
    hit: { pattern: 'radial_aoe', dmg: 2.5, range: 3.4, arc: 360, windup: 1, status: 'heavy_knockback' },
  },
  tortugo_v2: {
    name: 'Trompo de Acero', desc: 'Gira sobre el caparazón con los guantes por delante.', pose: 'spin', seconds: 2.2,
    layers: [
      { k: 'vortex', t: [0.3, 0.98], c: '#ffffff', c2: '#ffb03a', r: 0, h: 1.8, w: 1.3, n: 300 },
      { k: 'ring', t: [0.4, 0.95], c: '#ff4a3a', c2: '#ffd24a', n: 4, r: 3, w: 0.4 },
      { k: 'burst', t: [0.42, 0.8], c: '#ffe27a', c2: '#ff5a3a', r: 2.4, h: 0.6, n: 80 },
    ],
    hit: { pattern: 'radial_aoe', dmg: 2.5, range: 3.2, arc: 360, windup: 0.8, status: 'heavy_knockback' },
  },
  kuro_v2: {
    name: 'Mil Garras Carmesí', desc: 'Desaparece en humo y cruza el patio a zarpazos.', pose: 'charge', seconds: 1.9,
    layers: [
      { k: 'burst', t: [0.18, 0.5], c: '#8a7a9a', c2: '#ff5a3a', r: 1.4, h: 1.8, n: 170 },
      { k: 'wave', t: [0.38, 0.95], c: '#ff4a2a', c2: '#ffd86a', n: 5, r: 4.4, h: 1.2, w: 0.9 },
      { k: 'orbit', t: [0.1, 0.95], c: '#d8dce4', c2: '#ff5a3a', shape: 'gem', lay: 'line', n: 5, r: 4.6, h: 1.6, w: 0.2 },
    ],
    hit: { pattern: 'thrust', dmg: 2.5, range: 4.8, arc: 60, windup: 0.6, status: 'burn' },
  },
  tenazas_v2: {
    name: '¡Al Abordaje!', desc: 'Una ola gigante arrastra perlas y doblones.', pose: 'slam', seconds: 2.4,
    layers: [
      { k: 'wave', t: [0.36, 1], c: '#3ab8e8', c2: '#e8fbff', n: 5, r: 4.4, h: 0.8, w: 1.4 },
      { k: 'disc', t: [0.36, 1], c: '#2a90c8', r: 1.9, h: 2.6, art: 'pool' },
      { k: 'rain', t: [0.34, 1], c: '#ffc83a', c2: '#ffffff', shape: 'bubble', lay: 'fan', n: 16, r: 2, h: 3.4, w: 0.22 },
      { k: 'jet', t: [0.36, 0.9], c: '#e8fbff', c2: '#3ab8e8', r: 3.8, w: 1.2, n: 200 },
    ],
    hit: { pattern: 'melee_arc', dmg: 3, range: 4.8, arc: 80, windup: 1.1, status: 'heavy_knockback' },
  },
  calabrujo_v2: {
    name: 'Noche de Calabazas', desc: 'Invoca una lluvia de fuegos fatuos sobre el patio.', pose: 'cast', seconds: 2.8,
    layers: [
      { k: 'disc', t: [0.04, 0.95], c: '#b45aff', r: 2.3, art: 'rune' },
      { k: 'rain', t: [0.3, 1], c: '#ff8a1c', c2: '#ff5a10', shape: 'rock', n: 18, r: 3.2, h: 4.4, w: 0.34 },
      { k: 'beam', t: [0.38, 0.9], c: '#ff8a1c', c2: '#ffe88a', r: 4.6, w: 0.16 },
      { k: 'vortex', t: [0.2, 1], c: '#ffb04a', c2: '#8a2af0', r: 0, h: 2.6, w: 1.5, n: 220 },
    ],
    hit: { pattern: 'radial_aoe', dmg: 3, range: 4, arc: 360, windup: 1.2, status: 'burn' },
  },
  ...JUVENILE_HORDE_SKILLS,
};
