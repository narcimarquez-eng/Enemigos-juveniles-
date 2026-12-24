import type { ParametricCreatureSpec } from './extraCreatures';

/** Fichas de los diez juveniles esculpidos (la figura vive en engine/juvenileCrew.ts). */
export const JUVENILE_CREW_LIST: ParametricCreatureSpec[] = [
  {
    archetype: 'chispin_v2', name: 'Chispín, Ardilla Relámpago (V2)', category: 'juvenil', rank: 'Élite',
    body: 'chubby_biped', head: 'dragon_knight', accessory: 'none', motion: 'athletic', wingStyle: 'cute', element: 'lightning',
    primaryColor: '#f2b51d', secondaryColor: '#fff2cf', accentColor: '#2f7de0', scale: 1.05,
    weapon: 'none', hasShield: false, hasCrest: true, hasWings: false, hasTail: true, corruption: 0,
    hp: 170, speed: 6.2, defense: 8, poise: 30, cadence: 1.5, loot: 'blue_rupee',
    patrol: 'wander', style: 'aggressive', preferredRange: 2.6, parry: 'retreat',
    attacks: [
      { name: 'Coletazo Voltio', pattern: 'melee_arc', dmg: 1.5, range: 2.6, arc: 150, windup: 0.4, cd: 1.5, status: 'shock' },
      { name: 'Bellota Cargada', pattern: 'projectile', dmg: 1.5, range: 8.5, arc: 30, windup: 0.55, cd: 2.6, status: 'shock' },
    ],
  },
  {
    archetype: 'tundrin_v2', name: 'Tundrín, Mamut de Nieve (V2)', category: 'juvenil', rank: 'Minijefe',
    body: 'chubby_biped', head: 'dragon_knight', accessory: 'none', motion: 'heavy', wingStyle: 'cute', element: 'ice',
    primaryColor: '#7a93b8', secondaryColor: '#e8d8c4', accentColor: '#e0483e', scale: 1.2,
    weapon: 'none', hasShield: false, hasCrest: true, hasWings: false, hasTail: true, corruption: 0,
    hp: 360, speed: 3.0, defense: 26, poise: 82, cadence: 0.85, loot: 'ancient_core',
    patrol: 'circle', style: 'defensive', preferredRange: 2.8, parry: 'stagger',
    attacks: [
      { name: 'Colmillada', pattern: 'thrust', dmg: 2.5, range: 3.4, arc: 40, windup: 0.8, cd: 2.4, status: 'heavy_knockback' },
      { name: 'Bola de Nieve', pattern: 'projectile', dmg: 2, range: 8, arc: 30, windup: 0.8, cd: 3.2, status: 'freeze' },
    ],
  },
  {
    archetype: 'pufo_v2', name: 'Pufo, Pez Globo Gruñón (V2)', category: 'juvenil', rank: 'Común',
    body: 'chubby_biped', head: 'dragon_knight', accessory: 'none', motion: 'hover', wingStyle: 'cute', element: 'ice',
    primaryColor: '#ffb02e', secondaryColor: '#fff3d6', accentColor: '#ff6a8a', scale: 1.05,
    weapon: 'none', hasShield: false, hasCrest: true, hasWings: false, hasTail: true, corruption: 0,
    hp: 140, speed: 4.2, defense: 10, poise: 28, cadence: 1.1, loot: 'heart',
    patrol: 'wander', style: 'tactical', preferredRange: 2.6, parry: 'retreat',
    attacks: [
      { name: 'Pinchazo', pattern: 'radial_aoe', dmg: 1.5, range: 2.4, arc: 360, windup: 0.6, cd: 2.2, status: 'none' },
      { name: 'Chorro de Burbujas', pattern: 'beam', dmg: 1.5, range: 6, arc: 30, windup: 0.7, cd: 3, status: 'freeze' },
    ],
  },
  {
    archetype: 'noctul_v2', name: 'Noctul, Murciélago Travieso (V2)', category: 'juvenil', rank: 'Élite',
    body: 'chubby_biped', head: 'dragon_knight', accessory: 'none', motion: 'hover', wingStyle: 'cute', element: 'shadow',
    primaryColor: '#5b3a8c', secondaryColor: '#e6c8f0', accentColor: '#c0468c', scale: 1.1,
    weapon: 'none', hasShield: false, hasCrest: true, hasWings: false, hasTail: true, corruption: 0,
    hp: 165, speed: 5.8, defense: 8, poise: 32, cadence: 1.35, loot: 'blue_rupee',
    patrol: 'circle', style: 'ambush', preferredRange: 2.6, parry: 'retreat',
    attacks: [
      { name: 'Picado', pattern: 'thrust', dmg: 1.5, range: 3.6, arc: 40, windup: 0.45, cd: 1.8, status: 'none' },
      { name: 'Orbe Nocturno', pattern: 'projectile', dmg: 1.5, range: 9, arc: 30, windup: 0.6, cd: 2.6, status: 'shock' },
    ],
  },
  {
    archetype: 'petrin_v2', name: 'Petrín, Gólem de Cristal (V2)', category: 'juvenil', rank: 'Minijefe',
    body: 'chubby_biped', head: 'dragon_knight', accessory: 'none', motion: 'heavy', wingStyle: 'cute', element: 'physical',
    primaryColor: '#8d8578', secondaryColor: '#b5a68e', accentColor: '#35e0c8', scale: 1.2,
    weapon: 'none', hasShield: false, hasCrest: true, hasWings: false, hasTail: false, corruption: 0,
    hp: 420, speed: 2.6, defense: 34, poise: 95, cadence: 0.75, loot: 'ancient_core',
    patrol: 'guard', style: 'defensive', preferredRange: 2.6, parry: 'stagger',
    attacks: [
      { name: 'Puño Pedrusco', pattern: 'melee_arc', dmg: 2.5, range: 3, arc: 110, windup: 0.9, cd: 2.6, status: 'heavy_knockback' },
      { name: 'Lanzarroca', pattern: 'projectile', dmg: 2, range: 8, arc: 30, windup: 1, cd: 3.6, status: 'heavy_knockback' },
    ],
  },
  {
    archetype: 'gelino_v2', name: 'Gelino I, Rey Slime (V2)', category: 'juvenil', rank: 'Minijefe',
    body: 'chubby_biped', head: 'dragon_knight', accessory: 'none', motion: 'bounce', wingStyle: 'cute', element: 'shadow',
    primaryColor: '#8a3fe0', secondaryColor: '#f0a8ff', accentColor: '#35e0c8', scale: 1.2,
    weapon: 'none', hasShield: false, hasCrest: true, hasWings: false, hasTail: false, corruption: 0,
    hp: 310, speed: 3.8, defense: 16, poise: 60, cadence: 1, loot: 'red_rupee',
    patrol: 'wander', style: 'aggressive', preferredRange: 2.4, parry: 'counter',
    attacks: [
      { name: 'Barrigazo', pattern: 'radial_aoe', dmg: 2, range: 2.8, arc: 360, windup: 0.8, cd: 2.6, status: 'heavy_knockback' },
      { name: 'Salpicón Real', pattern: 'projectile', dmg: 1.5, range: 8, arc: 30, windup: 0.6, cd: 2.6, status: 'none' },
    ],
  },
  {
    archetype: 'tortugo_v2', name: 'Tortugo, Campeón del Ring (V2)', category: 'juvenil', rank: 'Élite',
    body: 'chubby_biped', head: 'dragon_knight', accessory: 'none', motion: 'bounce', wingStyle: 'cute', element: 'physical',
    primaryColor: '#4fae5a', secondaryColor: '#f4dfa0', accentColor: '#9a5a2c', scale: 1.1,
    weapon: 'none', hasShield: false, hasCrest: true, hasWings: false, hasTail: true, corruption: 0,
    hp: 260, speed: 4.4, defense: 28, poise: 66, cadence: 1.3, loot: 'heart',
    patrol: 'back_and_forth', style: 'aggressive', preferredRange: 2.2, parry: 'counter',
    attacks: [
      { name: 'Uno-Dos', pattern: 'melee_arc', dmg: 1.5, range: 2.4, arc: 100, windup: 0.35, cd: 1.2, status: 'none' },
      { name: 'Gancho Tortuga', pattern: 'thrust', dmg: 2.5, range: 2.8, arc: 45, windup: 0.7, cd: 2.4, status: 'heavy_knockback' },
    ],
  },
  {
    archetype: 'kuro_v2', name: 'Kuro, Tigre Ninja (V2)', category: 'juvenil', rank: 'Élite',
    body: 'chubby_biped', head: 'dragon_knight', accessory: 'none', motion: 'athletic', wingStyle: 'cute', element: 'fire',
    primaryColor: '#f08a24', secondaryColor: '#fff1dc', accentColor: '#3a2f5e', scale: 1.08,
    weapon: 'none', hasShield: false, hasCrest: true, hasWings: false, hasTail: true, corruption: 0,
    hp: 190, speed: 6.6, defense: 12, poise: 36, cadence: 1.6, loot: 'red_rupee',
    patrol: 'back_and_forth', style: 'ambush', preferredRange: 2.4, parry: 'counter',
    attacks: [
      { name: 'Zarpa Veloz', pattern: 'melee_arc', dmg: 1.5, range: 2.5, arc: 140, windup: 0.32, cd: 1.2, status: 'none' },
      { name: 'Shuriken Ígneo', pattern: 'projectile', dmg: 1.5, range: 9.5, arc: 30, windup: 0.5, cd: 2.4, status: 'burn' },
    ],
  },
  {
    archetype: 'tenazas_v2', name: 'Capitán Tenazas, Cangrejo Pirata (V2)', category: 'juvenil', rank: 'Minijefe',
    body: 'chubby_biped', head: 'dragon_knight', accessory: 'none', motion: 'crawl', wingStyle: 'cute', element: 'physical',
    primaryColor: '#e0402e', secondaryColor: '#ffd9a8', accentColor: '#26386e', scale: 1.2,
    weapon: 'none', hasShield: false, hasCrest: true, hasWings: false, hasTail: false, corruption: 0,
    hp: 330, speed: 3.6, defense: 30, poise: 74, cadence: 0.95, loot: 'red_rupee',
    patrol: 'back_and_forth', style: 'tactical', preferredRange: 2.6, parry: 'stagger',
    attacks: [
      { name: 'Tijeretazo', pattern: 'melee_arc', dmg: 2.5, range: 3, arc: 110, windup: 0.7, cd: 2.2, status: 'heavy_knockback' },
      { name: 'Cañonazo de Perla', pattern: 'projectile', dmg: 2, range: 9, arc: 30, windup: 0.9, cd: 3.2, status: 'none' },
    ],
  },
  {
    archetype: 'calabrujo_v2', name: 'Calabrujo, Hechicera Calabaza (V2)', category: 'juvenil', rank: 'Jefe',
    body: 'chubby_biped', head: 'dragon_knight', accessory: 'none', motion: 'hover', wingStyle: 'cute', element: 'fire',
    primaryColor: '#f07a1a', secondaryColor: '#6aa83c', accentColor: '#5a2f94', scale: 1.2,
    weapon: 'none', hasShield: false, hasCrest: true, hasWings: false, hasTail: false, corruption: 0,
    hp: 480, speed: 3.4, defense: 18, poise: 70, cadence: 1, loot: 'ancient_core',
    patrol: 'circle', style: 'ranged', preferredRange: 3.2, parry: 'retreat',
    attacks: [
      { name: 'Farolazo', pattern: 'melee_arc', dmg: 2, range: 2.8, arc: 120, windup: 0.6, cd: 2, status: 'burn' },
      { name: 'Fuego Fatuo', pattern: 'projectile', dmg: 2, range: 10, arc: 30, windup: 0.7, cd: 2.2, status: 'burn' },
    ],
  },
];
