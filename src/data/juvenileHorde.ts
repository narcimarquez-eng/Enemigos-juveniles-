import type { AttackPattern, CombatStyle, ElementType, EnemyArchetype, StatusEffect } from '../types/enemy';
import type { SkillLayer, SkillPose } from '../engine/skillFx';
import { fxBeam as beam, fxBolt as bolt, fxBurst as burst, fxDisc as disc, fxDome as dome, fxJet as jet, fxOrbit as orbit, fxRain as rain, fxRing as ring, fxShots as shots, fxSpikes as spikes, fxVortex as vortex, fxWave as wave } from '../engine/skillKit';
import type { ParametricCreatureSpec } from './extraCreatures';
import type { JuvenileSkill } from './juvenileSkills';

type Rank = ParametricCreatureSpec['rank'];
type Hit = [pattern: AttackPattern, range: number, arc: number, status: StatusEffect];
type Atk = [name: string, pattern: AttackPattern, status?: StatusEffect];
type Skill = [name: string, desc: string, pose: SkillPose, seconds: number, hit: Hit, ...layers: SkillLayer[]];
type Row = [
  name: string, rank: Rank, element: ElementType, motion: ParametricCreatureSpec['motion'], style: CombatStyle, scale: number,
  colors: [primary: string, secondary: string, accent: string], attacks: [Atk, Atk], skill: Skill, noTail?: boolean,
];

const around = (range: number, status: StatusEffect = 'none'): Hit => ['radial_aoe', range, 360, status];
const front = (range: number, arc: number, status: StatusEffect = 'none'): Hit => ['melee_arc', range, arc, status];
const ray = (range: number, status: StatusEffect = 'none'): Hit => ['beam', range, 30, status];
const KO: StatusEffect = 'heavy_knockback';

/** Los juveniles 13 a 70: ficha, ataques y habilidad especial en una sola tabla. */
const ROWS: Partial<Record<EnemyArchetype, Row>> = {
  bandu_v2: ['Bandú, Panda Luchador', 'Élite', 'physical', 'athletic', 'aggressive', 1.15, ['#fbf8f2', '#ffffff', '#24262f'], [['Bambú Giratorio', 'melee_arc'], ['Estocada de Caña', 'thrust', KO]],
    ['Danza del Bambú', 'Gira con la caña y brota un cañaveral a su alrededor.', 'spin', 2.4, around(3.6, KO), spikes('root', 'circle', '#8ad84a', '#2a7a2a', 2.7, 1.7, 24), orbit('leaf', '#a8f06a', '#3a9a3a', 2.3, 14), ring('#c8ff8a', '#ffffff', 3.6, 3)]],
  pingo_v2: ['Pingo, Pingüino Caballero', 'Élite', 'ice', 'athletic', 'defensive', 1.05, ['#2f4a80', '#ffffff', '#ff9a1a'], [['Espadazo Polar', 'melee_arc', 'freeze'], ['Golpe de Escudo', 'thrust', KO]],
    ['Tobogán de Hielo', 'Se lanza de barriga y deja una pista de cristales.', 'charge', 2.1, front(5, 60, 'freeze'), spikes('ice', 'line', '#e8fbff', '#3a9af0', 5.4, 0.9, 18, 0.5), wave('#8ae4ff', '#ffffff', 5, 4, 1.2, 0.9), burst('#ffffff', '#a8e4ff', 2.6, 1.2)]],
  octavio_v2: ['Octavio, Pulpo Chef', 'Minijefe', 'fire', 'bounce', 'tactical', 1.2, ['#f0683e', '#ffd0a8', '#ffffff'], [['Sartenazo', 'melee_arc', KO], ['Salsa Picante', 'projectile', 'burn']],
    ['Flambeado Maestro', 'Prende la sartén y sirve un incendio al punto.', 'cast', 2.8, front(4.8, 80, 'burn'), jet('#ffe08a', '#ff5a1a', 4.6, 1.2, 380), disc('pool', '#ff7a2a', 1.9, 2.8), orbit('gem', '#e0382e', '#8ad84a', 1.8, 9, 2, 0.22), burst('#ffd24a', '#ff4a1a', 2.6, 1.8)], true],
  pancho_v2: ['Pancho, Cactus Mariachi', 'Élite', 'physical', 'bounce', 'ranged', 1.15, ['#4fae48', '#a8dc6a', '#e0382e'], [['Maracazo', 'melee_arc'], ['Lluvia de Espinas', 'projectile']],
    ['Serenata Espinosa', 'Agita las maracas y dispara notas y púas.', 'roar', 2.6, around(4), wave('#ffd24a', '#ff7a3a', 4.6, 5, 1.8, 1), spikes('root', 'circle', '#8ad85a', '#fff4c0', 3, 0.9, 30), orbit('gem', '#e0382e', '#ffd24a', 2.4, 12), ring('#ff5a3a', '#ffe08a', 3.8, 3)], true],
  champi_v2: ['Champi, Seta Encantada', 'Común', 'shadow', 'bounce', 'ranged', 1, ['#f8e2c4', '#fff6e4', '#e0344a'], [['Varazo', 'melee_arc'], ['Espora Mágica', 'projectile', 'shock']],
    ['Corro de Hadas', 'Un anillo de setas suelta esporas que marean.', 'cast', 2.7, around(3.4, 'shock'), spikes('gem', 'circle', '#ff5a6a', '#fff0e0', 2.6, 0.9, 20), vortex('#ff9ae0', '#8a4aff', 2.2, 2.2), disc('rune', '#ff8ae0', 2.6), orbit('bubble', '#ffc0f0', '#c08aff', 2, 14, 2, 0.16)], true],
  zumbi_v2: ['Zumbi, Abeja Reina', 'Élite', 'lightning', 'hover', 'aggressive', 1, ['#ffc21e', '#fff2c0', '#2a2024'], [['Aguijonazo', 'thrust', 'shock'], ['Dardo de Cera', 'projectile']],
    ['Enjambre Real', 'Llama a su enjambre y pica desde todos lados.', 'cast', 2.4, around(3.6, 'shock'), orbit('gem', '#ffc21e', '#3a2a1a', 2.4, 26, 2.2, 0.15), vortex('#ffe95a', '#ff9a1a', 1.8, 2.4), shots('gem', '#ffe95a', '#ffffff', 4.4, 8), disc('pool', '#ffb01a', 1.9)], true],
  croak_v2: ['Croak, Rana Maga', 'Minijefe', 'shadow', 'bounce', 'ranged', 1.15, ['#4cb84a', '#e8f4a0', '#5a3ab0'], [['Lengüetazo', 'thrust'], ['Burbuja Arcana', 'projectile', 'shock']],
    ['Charca Hechizada', 'Salta y convierte el suelo en un pantano mágico.', 'leap', 2.6, around(3.8, 'shock'), disc('pool', '#6ad85a', 2.9), orbit('bubble', '#c87aff', '#a8ff8a', 2.3, 16, 2.2, 0.3), disc('rune', '#c87aff', 2.6), burst('#a8f07a', '#5a3ab0', 2.8, 1.8)], true],
  zorrin_v2: ['Zorrín, Zorro Ladrón', 'Élite', 'physical', 'athletic', 'ambush', 1.05, ['#f07a22', '#fff4e2', '#33303a'], [['Doble Daga', 'melee_arc'], ['Puñalada', 'thrust']],
    ['Golpe y Fuga', 'Cruza como un rayo y las monedas vuelan.', 'charge', 1.9, front(5.2, 50), wave('#ffb06a', '#ffffff', 5.4, 5, 1.2, 0.6), rain('gem', '#ffd24a', '#ffffff', 2.4, 16, 0.2), vortex('#5a4a7a', '#1a1420', 1.4, 2), burst('#ffd24a', '#ff8a2a', 2.4, 1.4)]],
  leonzo_v2: ['Leonzo, León Rey', 'Jefe', 'fire', 'heavy', 'aggressive', 1.3, ['#f4b04a', '#fff0cc', '#b4501c'], [['Zarpazo Real', 'melee_arc', KO], ['Cetro Solar', 'projectile', 'burn']],
    ['Rugido del Sol', 'Un rugido en llamas que hace temblar la sabana.', 'roar', 2.8, front(5.4, 100, 'burn'), wave('#ffc83a', '#ff5a1a', 5.4, 6, 2.4, 1.2), disc('rune', '#ffc83a', 2.8), spikes('gem', 'fan', '#ffd86a', '#ff5a1a', 4.6, 1.1, 18), burst('#ffe08a', '#ff6a1a', 3.2, 1.8)]],
  saltarin_v2: ['Saltarín, Conejo Karateka', 'Élite', 'physical', 'athletic', 'aggressive', 1, ['#e8e4ee', '#ffc8d8', '#e0382e'], [['Zanahoriazo', 'melee_arc'], ['Patada Voladora', 'thrust', KO]],
    ['Patada Luna Llena', 'Salta hasta la luna y cae con el pie por delante.', 'leap', 2.1, around(3.6, KO), ring('#ffffff', '#ffd24a', 4, 4), disc('crack', '#ffe08a', 2.2), burst('#ffffff', '#ff8a8a', 2.8, 1.6, 180), orbit('leaf', '#ff8a2a', '#6ad84a', 1.7, 8)]],
  melosin_v2: ['Melosín, Oso Mielero', 'Minijefe', 'physical', 'heavy', 'defensive', 1.25, ['#a8683a', '#f0cfa0', '#d8382e'], [['Cucharonazo', 'melee_arc', KO], ['Pegote de Miel', 'projectile', 'freeze']],
    ['Marea de Miel', 'Derrama la olla: todo queda pegado.', 'slam', 2.8, around(3.9, 'freeze'), disc('pool', '#ffb01a', 3), spikes('gem', 'fan', '#ffc84a', '#ff8a0a', 3.8, 0.7, 20), ring('#ffd86a', '#fff4c0', 3.8, 2, 0.8), burst('#ffd24a', '#e07a0a', 2.8, 1.3)]],
  kikiri_v2: ['Kikirí, Pollito Boxeador', 'Común', 'fire', 'bounce', 'aggressive', 0.95, ['#ffd83a', '#fff4c0', '#e8402a'], [['Uno-Dos', 'melee_arc'], ['Gancho', 'thrust', KO]],
    ['Quiquiriquí Atómico', 'Canta al alba y le salen puñetazos de fuego.', 'roar', 2.2, front(4.4, 80, 'burn'), wave('#ffe95a', '#ff5a2a', 4.6, 5, 1.6, 0.9), shots('rock', '#ff5a2a', '#ffd24a', 4.4, 7), orbit('feather', '#ffe95a', '#ffffff', 1.9, 14), burst('#ffd24a', '#ff6a2a', 2.2, 1.4)]],
  tocino_v2: ['Tocino, Cerdo Vikingo', 'Minijefe', 'physical', 'heavy', 'aggressive', 1.2, ['#ffa8b4', '#ffd4d8', '#ff7a92'], [['Hachazo', 'melee_arc', KO], ['Cabezazo', 'thrust', KO]],
    ['Martillo del Norte', 'Clava el hacha y responde el trueno.', 'slam', 2.5, around(4, 'shock'), bolt('#fff4a8', '#6ac8ff', 'circle', 9, 2.9), disc('crack', '#8ad8ff', 2.5), spikes('rock', 'circle', '#8a8490', '#4a4450', 2.7, 0.8, 24), ring('#a8e4ff', '#ffffff', 4, 2)]],
  dentin_v2: ['Dentín, Tiburón Socorrista', 'Élite', 'ice', 'athletic', 'aggressive', 1.15, ['#4a8ac0', '#f0f8ff', '#e0382e'], [['Mordisco', 'melee_arc'], ['Tridente', 'thrust', 'freeze']],
    ['Ola Gigante', 'Surfea una ola que arrastra a todos.', 'charge', 2.4, front(5.2, 90, KO), wave('#4ab8f0', '#ffffff', 5.2, 5, 2.4, 1.8), jet('#ffffff', '#4ab8f0', 4.6, 1.5, 380), disc('pool', '#3aa8e8', 2.4, 2.4), orbit('bubble', '#c8f4ff', '#6ad0ff', 2.2, 12)]],
  brillo_v2: ['Brillo, Unicornio Arcoíris', 'Minijefe', 'lightning', 'athletic', 'ranged', 1.1, ['#fdf4ff', '#ffe0f0', '#c88aff'], [['Cornada', 'thrust'], ['Chispa de Color', 'projectile', 'shock']],
    ['Rayo Arcoíris', 'El cuerno dispara todos los colores a la vez.', 'cast', 2.7, ray(6, 'shock'), beam('#ff6ad0', '#ffd85a', 6, 0.14), beam('#5ac8ff', '#a85aff', 6, 0.28), disc('rune', '#ff9af0', 2.4), orbit('gem', '#ffe95a', '#8af0ff', 2.1, 14, 2.2, 0.18), ring('#ff9af0', '#ffffff', 3.4, 3)]],
  siestin_v2: ['Siestín, Koala Dormilón', 'Común', 'shadow', 'heavy', 'defensive', 1.05, ['#9aa4b8', '#f0ecf8', '#3a3444'], [['Almohadazo', 'melee_arc', KO], ['Bostezo', 'projectile', 'freeze']],
    ['Siesta Contagiosa', 'Bosteza tan fuerte que duerme al que mira.', 'roar', 3, around(3.8, 'freeze'), wave('#a8b8ff', '#e8e0ff', 4.4, 5, 1.8, 1.2), orbit('bubble', '#c8d0ff', '#8a9aff', 2.2, 14, 2.4, 0.3), vortex('#c8c0ff', '#5a5ad8', 2, 2.6), disc('rune', '#8a9aff', 2.6)], true],
  bolita_v2: ['Bolita, Hámster Escudero', 'Común', 'physical', 'bounce', 'tactical', 1, ['#e8a04a', '#fff4e0', '#ff9aa0'], [['Lancita', 'thrust'], ['Pipazo', 'projectile']],
    ['Rueda Girasol', 'Rueda como una bola y dispara pipas.', 'spin', 2.2, around(3.4), orbit('leaf', '#ffd42a', '#ff9a1a', 2.2, 22), shots('gem', '#5a4a3a', '#fff4d8', 4.4, 12), ring('#ffe04a', '#ffffff', 3.4, 3), dome('#ffe08a', 1.5)]],
  pinchin_v2: ['Pinchín, Erizo Punk', 'Élite', 'lightning', 'athletic', 'ambush', 1.05, ['#8a5a3a', '#ffe4c0', '#2ad07a'], [['Porrazo', 'melee_arc'], ['Púa Voladora', 'projectile', 'shock']],
    ['Solo de Púas', 'Se hace bola y las púas salen disparadas.', 'spin', 2.2, around(4, 'shock'), spikes('root', 'circle', '#fff0d0', '#6a4028', 3, 1.2, 40), wave('#3aff9a', '#ffffff', 4.4, 4, 1.4, 0.8), shots('gem', '#fff0d0', '#3aff9a', 4.8, 10), ring('#3aff9a', '#e8ff8a', 3.8, 3)], true],
  tornilin_v2: ['Tornilín, Robot Manitas', 'Élite', 'lightning', 'athletic', 'ranged', 1.1, ['#e8e4da', '#ffffff', '#2a8ad8'], [['Llavazo', 'melee_arc'], ['Láser de Mano', 'beam', 'shock']],
    ['Sobrecarga', 'Abre el pecho y suelta un cañón de energía.', 'cast', 2.5, ray(6.2, 'shock'), beam('#3ad0ff', '#2a8aff', 6.2, 0.3), bolt('#a8f4ff', '#2a8aff', 'circle', 7, 2.2), disc('rune', '#5ae8ff', 2.4), dome('#5ae8ff', 1.6)], true],
  buuno_v2: ['Buuno, Fantasma Elegante', 'Común', 'shadow', 'hover', 'ambush', 1.05, ['#f4f2ff', '#d8d4ff', '#8a4ae0'], [['Susto', 'melee_arc'], ['Lamento', 'projectile', 'freeze']],
    ['¡BUUU!', 'Desaparece en un remolino y asusta por sorpresa.', 'roar', 2.3, around(3.8, 'freeze'), vortex('#d8d0ff', '#6a4ae0', 1.8, 2.8), wave('#b8a8ff', '#ffffff', 4.2, 5, 2, 1), orbit('bubble', '#e8e4ff', '#8a9aff', 2.2, 9, 2.4, 0.34), disc('rune', '#a88aff', 2.4)]],
  nevadin_v2: ['Nevadín, Muñeco de Nieve', 'Élite', 'ice', 'bounce', 'ranged', 1.15, ['#f4faff', '#d8ecff', '#e0382e'], [['Mazazo Helado', 'melee_arc', 'freeze'], ['Bola de Nieve', 'projectile', 'freeze']],
    ['Nevada de Bolazos', 'El cielo se llena de bolas de nieve.', 'cast', 2.8, around(4, 'freeze'), rain('rock', '#ffffff', '#c8e8ff', 3.2, 22, 0.42), spikes('ice', 'circle', '#d8f4ff', '#4aa8f0', 2.8, 0.9, 22), disc('rune', '#8ae4ff', 2.7), burst('#ffffff', '#a8dcff', 3, 1.2)], true],
  vendi_v2: ['Vendi, Momia Faraona', 'Élite', 'shadow', 'heavy', 'tactical', 1.1, ['#efe2bc', '#cbb98a', '#2a8a9a'], [['Latigazo de Venda', 'melee_arc'], ['Escarabajo Azul', 'projectile', 'shock']],
    ['Tormenta de Vendas', 'Se desenrolla en un remolino de arena.', 'spin', 2.6, around(3.8, KO), vortex('#ffe8b0', '#c8944a', 2, 2.8, 0, 420), orbit('feather', '#fff4d8', '#cbb98a', 2.3, 16), disc('rune', '#5affd0', 2.6), ring('#ffd86a', '#5affd0', 3.8, 3)], true],
  colmillin_v2: ['Colmillín, Vampirito Conde', 'Minijefe', 'shadow', 'athletic', 'ambush', 1.05, ['#d8c4ea', '#f0e4ff', '#2a2038'], [['Mordisquito', 'thrust'], ['Orbe Carmesí', 'projectile', 'shock']],
    ['Capa de Murciélagos', 'Abre la capa y sale una bandada entera.', 'cast', 2.5, around(4, 'shock'), orbit('feather', '#2a1a3a', '#ff4a6a', 2.5, 24, 2.6), vortex('#ff7a9a', '#5a1a6a', 1.8, 2.8), disc('rune', '#ff4a6a', 2.6), shots('feather', '#3a1a4a', '#ff4a6a', 4.6, 9)], true],
  huesin_v2: ['Huesín, Esqueleto Pirata', 'Común', 'physical', 'athletic', 'aggressive', 1.05, ['#fbf2dc', '#e8d8b4', '#e0382e'], [['Huesazo', 'melee_arc'], ['Hueso Bumerán', 'projectile']],
    ['Fiesta de Huesos', 'Los huesos brotan y bailan a su son.', 'slam', 2.4, around(3.8, KO), spikes('bone', 'circle', '#fff4d8', '#a87a5a', 2.7, 1.3, 26), rain('bone', '#fff4d8', '#a86aff', 2.8, 12, 0.4), disc('rune', '#a86aff', 2.5), ring('#c89aff', '#ffffff', 3.6, 2)], true],
  zorp_v2: ['Zorp, Alien del Platillo', 'Minijefe', 'lightning', 'hover', 'ranged', 1.15, ['#7ae05a', '#c8ffa0', '#5a4ae0'], [['Embestida Orbital', 'thrust', KO], ['Rayo de Plasma', 'beam', 'shock']],
    ['Abducción', 'Un cono de luz levanta todo lo que pilla.', 'cast', 2.9, around(3.6, 'shock'), vortex('#a8fff4', '#5a4ae0', 1.5, 3.4, 0, 420), dome('#7affea', 2), orbit('rock', '#8a8494', '#5affea', 2, 10, 2.6, 0.26), ring('#5affea', '#ff8ae0', 3.8, 4), disc('rune', '#5affea', 2.6)], true],
  ojon_v2: ['Ojón, Cíclope Peludo', 'Jefe', 'physical', 'heavy', 'aggressive', 1.35, ['#7a5ae0', '#ffd8b8', '#ffa82a'], [['Garrotazo', 'melee_arc', KO], ['Mirada Láser', 'beam', 'burn']],
    ['Superojo', 'Abre el ojo del todo y lanza un rayo enorme.', 'roar', 2.8, ray(6.4, 'burn'), beam('#ff9a2a', '#ff3a0a', 6.4, 0.36), disc('crack', '#ffa82a', 2.2, 2.4), ring('#ffc84a', '#ffffff', 4, 3), burst('#ffd86a', '#8a5aff', 3, 1.6)], true],
  rexito_v2: ['Rexito, Tiranosaurio Bebé', 'Minijefe', 'fire', 'heavy', 'aggressive', 1.2, ['#4cc06a', '#fff0b8', '#ff7a2a'], [['Dentellada', 'melee_arc'], ['Coletazo', 'radial_aoe', KO]],
    ['Pisotón Jurásico', 'Un pisotón y despierta un volcán en miniatura.', 'slam', 2.6, around(4, 'burn'), spikes('rock', 'circle', '#6a4a3a', '#5a2414', 2.7, 0.7, 20), burst('#ffb03a', '#ff3a0a', 3, 2.4, 220), rain('rock', '#5a3424', '#ff6a1a', 3, 10, 0.34), disc('crack', '#ff8a2a', 2.6)]],
  tricornio_v2: ['Tricornio, Triceratops', 'Jefe', 'physical', 'heavy', 'defensive', 1.3, ['#5a9ae0', '#fff0d0', '#ff8a5a'], [['Triple Cornada', 'thrust', KO], ['Pisotón', 'radial_aoe']],
    ['Estampida', 'Baja los cuernos y arrasa en línea recta.', 'charge', 2.2, front(5.6, 60, KO), spikes('rock', 'line', '#b89a7a', '#6a4a34', 5.6, 0.8, 20, 0.6), wave('#ffb08a', '#ffffff', 5.4, 4, 1.8, 1.4), burst('#d8b88a', '#8a6a4a', 3, 1), disc('crack', '#ffc84a', 1.9, 2)]],
  foquin_v2: ['Foquín, Foca Malabarista', 'Común', 'ice', 'bounce', 'ranged', 1.05, ['#7a94b4', '#f4f8ff', '#e0382e'], [['Aletazo', 'melee_arc'], ['Pelotazo', 'projectile', KO]],
    ['Gran Circo Polar', 'Hace llover pelotas de colores.', 'cast', 2.6, around(3.8, KO), rain('bubble', '#ff6a5a', '#ffd84a', 3, 16, 0.55), orbit('bubble', '#6ad0ff', '#ff9ad0', 2, 8, 2.4, 0.4), ring('#ffd84a', '#ff5a5a', 3.8, 4), disc('rune', '#8ae4ff', 2.4)]],
  caracolo_v2: ['Caracolo, Caracol Lancero', 'Élite', 'physical', 'heavy', 'defensive', 1.15, ['#f0c89a', '#fff0d8', '#d8683a'], [['Lanzada', 'thrust'], ['Baba Resbaladiza', 'projectile', 'freeze']],
    ['Espiral Infinita', 'Se mete en la concha y gira como una peonza.', 'spin', 2.7, around(3.6, KO), vortex('#ffd8a0', '#e0683a', 1.9, 1.8, 0, 380), disc('pool', '#a8f0b0', 2.7), ring('#ffb06a', '#fff0d0', 3.8, 5), orbit('gem', '#8affc0', '#ffffff', 2, 10)]],
  cornelio_v2: ['Cornelio, Escarabajo Rinoceronte', 'Minijefe', 'fire', 'heavy', 'aggressive', 1.15, ['#e0382e', '#ffe0b0', '#2a2430'], [['Martillazo', 'melee_arc', KO], ['Cuerno al Frente', 'thrust', KO]],
    ['Aterrizaje Forzoso', 'Vuela, cierra las alas y cae a plomo.', 'leap', 2.4, around(4, 'burn'), disc('crack', '#ff8a2a', 2.7), spikes('rock', 'circle', '#4a3a40', '#5a1a14', 2.9, 0.75, 24), ring('#ffb03a', '#ffffff', 4.2, 3, 0.6), burst('#ffc84a', '#e0382e', 3, 1.8)], true],
  bananin_v2: ['Bananín, Mono Bromista', 'Común', 'physical', 'athletic', 'ambush', 1, ['#9a5a34', '#ffdcb4', '#2a8ad8'], [['Bananazo', 'melee_arc'], ['Cáscara Traicionera', 'projectile', KO]],
    ['Bananas para Todos', 'Lanza el cesto al aire y llueve fruta.', 'spin', 2.4, around(3.8, KO), rain('leaf', '#ffe03a', '#ffb01a', 3, 22, 0.42), orbit('leaf', '#ffe95a', '#8ad84a', 2.2, 12), ring('#ffe03a', '#ffffff', 3.6, 3), burst('#ffe95a', '#ffa01a', 2.6, 1.6)]],
  ululo_v2: ['Ululo, Búho Archimago', 'Minijefe', 'shadow', 'athletic', 'ranged', 1.15, ['#9a7050', '#fff0d8', '#4a3ab0'], [['Bastonazo', 'melee_arc'], ['Runa Voladora', 'projectile', 'shock']],
    ['Lección Magistral', 'Lee el libro y bajan estrellas del techo.', 'cast', 3, around(4.2, 'shock'), rain('gem', '#ffe08a', '#a88aff', 3.2, 18, 0.36), disc('rune', '#a88aff', 3), orbit('feather', '#c89a6a', '#ffe8b0', 2.2, 12), ring('#c8b0ff', '#ffffff', 4, 3)]],
  cupi_v2: ['Cupi, Cupcake Glotón', 'Común', 'physical', 'bounce', 'tactical', 1, ['#ffd89a', '#ffb87a', '#ff8ac0'], [['Piruletazo', 'melee_arc'], ['Pegote de Crema', 'projectile', 'freeze']],
    ['Lluvia de Azúcar', 'Estalla en crema y confeti de colores.', 'slam', 2.5, around(3.6, 'freeze'), disc('pool', '#ff9ad0', 2.7), rain('gem', '#ffe04a', '#6ae0ff', 2.8, 24, 0.2), burst('#ffc0e0', '#ff6ab0', 2.8, 2, 220), orbit('bubble', '#fff0f8', '#ff9ad0', 2, 10)], true],
  nimbo_v2: ['Nimbo, Nube Gruñona', 'Élite', 'lightning', 'hover', 'ranged', 1.1, ['#eef4ff', '#a8bce0', '#4a5a8a'], [['Chispazo', 'melee_arc', 'shock'], ['Rayito', 'projectile', 'shock']],
    ['Berrinche Eléctrico', 'Se enfada y descarga la tormenta entera.', 'roar', 2.6, around(4.2, 'shock'), bolt('#ffffa8', '#7ac8ff', 'circle', 14, 3.2), vortex('#e8f0ff', '#5a6aa8', 2.2, 2.4), disc('crack', '#ffe95a', 2.4), ring('#fff48a', '#ffffff', 4, 2)]],
  mordisca_v2: ['Mordisca, Planta Carnívora', 'Minijefe', 'physical', 'bounce', 'aggressive', 1.2, ['#e0304a', '#4aa83a', '#c8683a'], [['Bocado', 'melee_arc'], ['Semilla Bomba', 'projectile', KO]],
    ['Jardín Hambriento', 'Las raíces atrapan y la boca hace el resto.', 'slam', 2.7, front(4.8, 100, KO), spikes('root', 'fan', '#5ac04a', '#1a5a2a', 4.4, 1.6, 28), jet('#e8ff8a', '#7ac83a', 3.8, 1, 260), disc('pool', '#a8e84a', 2.2, 1.6), orbit('leaf', '#8ae05a', '#ff6a8a', 2.2, 14)], true],
  mapachin_v2: ['Mapachín, Mapache Chatarrero', 'Élite', 'physical', 'athletic', 'tactical', 1.05, ['#98a0ac', '#f8f4ec', '#33343f'], [['Llave Inglesa', 'melee_arc'], ['Tapa Bumerán', 'projectile', KO]],
    ['Avalancha de Trastos', 'Vuelca la mochila y cae media chatarrería.', 'cast', 2.5, around(3.8, KO), rain('rock', '#a8b4c0', '#e0883a', 3, 20, 0.36), shots('gem', '#c8d0da', '#ffb03a', 4.4, 8), burst('#ffd08a', '#7a8494', 2.8, 1.4), ring('#c8d4e0', '#ffb03a', 3.6, 3)]],
  medusina_v2: ['Medusina, Medusa Princesa', 'Jefe', 'ice', 'hover', 'ranged', 1.2, ['#8ac8ff', '#e0f8ff', '#ff8ad0'], [['Latigazo Marino', 'melee_arc', 'shock'], ['Burbuja Helada', 'projectile', 'freeze']],
    ['Vals de las Mareas', 'Baila y el mar entero baila con ella.', 'spin', 3, around(4.2, 'freeze'), orbit('bubble', '#c8f8ff', '#ff9ae0', 2.6, 20, 2.8, 0.34), vortex('#a8f0ff', '#4a7aff', 2.1, 3, 0, 380), ring('#8ae8ff', '#ffc0f0', 4.2, 5, 0.6), disc('pool', '#6ad0ff', 2.8)], true],
  perezin_v2: ['Perezín, Perezoso Ninja', 'Élite', 'physical', 'athletic', 'ambush', 1.05, ['#a88a68', '#f4e4c8', '#4a3424'], [['Zarpazo Lento', 'melee_arc'], ['Shuriken Doble', 'projectile']],
    ['Siesta Relámpago', 'Bosteza, desaparece y reaparece en mil cortes.', 'spin', 2.5, around(3.8, KO), vortex('#d8dcf0', '#4a5078', 2, 2.2, 0, 460), shots('gem', '#e8f0ff', '#8a94b8', 4.6, 12), orbit('leaf', '#8ad84a', '#d8263a', 2.3, 14), ring('#ff5a6a', '#ffffff', 3.8, 3)]],
  castorin_v2: ['Castorín, Castor Constructor', 'Común', 'physical', 'heavy', 'tactical', 1.05, ['#a8663a', '#f4d8b0', '#4a2c1c'], [['Martillazo de Obra', 'melee_arc', KO], ['Coletazo', 'radial_aoe']],
    ['Presa Exprés', 'Clava un dique de troncos en un golpe.', 'slam', 2.4, front(5, 80, KO), spikes('root', 'fan', '#c88a4a', '#5a3418', 4.8, 1.5, 26), burst('#e8c890', '#8a5a30', 2.8, 1.4), wave('#8ad8ff', '#ffffff', 5, 4, 1.8, 1.4), disc('crack', '#ffb84a', 2.3)]],
  hipolita_v2: ['Hipólita, Hipopótama Bailarina', 'Minijefe', 'physical', 'heavy', 'aggressive', 1.2, ['#b09ad0', '#f4c8dc', '#ff5ab0'], [['Pirueta Pesada', 'radial_aoe', KO], ['Lazo Volador', 'thrust']],
    ['El Lago de los Golpes', 'Gira de puntillas y tiembla el escenario.', 'spin', 2.8, around(4, KO), ring('#ff9ad4', '#ffffff', 4, 5, 0.5), orbit('feather', '#ffd0ec', '#ff5ab0', 2.4, 18), vortex('#ffc8e8', '#b07ae0', 1.9, 2.2, 0, 360), disc('rune', '#ff8ac8', 2.7)]],
  jirafon_v2: ['Jirafón, Jirafa Bombera', 'Élite', 'ice', 'athletic', 'ranged', 1.15, ['#ffc85a', '#fff0d0', '#a85a24'], [['Cabezazo Largo', 'thrust', KO], ['Chorro a Presión', 'beam', 'freeze']],
    ['Manguera al Máximo', 'Abre la boca de riego y barre todo el patio.', 'cast', 2.7, front(5.6, 60, 'freeze'), jet('#8ae4ff', '#2a8ae0', 5.2, 0.8, 300), wave('#a8ecff', '#ffffff', 5.6, 4, 1.7, 1.4), rain('bubble', '#c8f4ff', '#6ac0ff', 3, 14, 0.3), disc('pool', '#6ad0ff', 2.3, 1.8)]],
  topin_v2: ['Topín, Topo Minero', 'Común', 'physical', 'heavy', 'ambush', 1.05, ['#6a5a74', '#ffb8b0', '#ffc81a'], [['Picotazo', 'thrust'], ['Pedrusco', 'projectile', KO]],
    ['Túnel Sorpresa', 'Excava, y las gemas revientan el suelo.', 'leap', 2.5, around(3.9, KO), spikes('ice', 'circle', '#7affea', '#2a7ac8', 2.8, 1.1, 24), burst('#c89a6a', '#6a4a30', 3, 2), disc('crack', '#7affea', 2.6), ring('#ffe06a', '#ffffff', 3.9, 3)]],
  ajolin_v2: ['Ajolín, Ajolote Mago', 'Élite', 'ice', 'athletic', 'ranged', 1, ['#ffb8cc', '#ffe4ec', '#ff5a8a'], [['Toque de Bastón', 'melee_arc'], ['Burbuja Arcana', 'projectile', 'freeze']],
    ['Canal de Xochimilco', 'Inunda el campo y se llena de flores.', 'cast', 2.9, around(4, 'freeze'), disc('pool', '#6ae0e8', 3), orbit('bubble', '#c8f8ff', '#ff9ac8', 2.4, 18, 2.6, 0.32), rain('leaf', '#ff8ac0', '#ffd84a', 3, 20, 0.34), ring('#8af0ff', '#ffc0dc', 4, 4), dome('#ffb0d8', 2)]],
  pavonio_v2: ['Pavonio, Pavo Real Príncipe', 'Minijefe', 'lightning', 'athletic', 'tactical', 1.2, ['#2a5ae0', '#e8f4ff', '#1ab88a'], [['Estocada Real', 'thrust'], ['Mirada de Plumas', 'projectile', 'shock']],
    ['Mil Ojos', 'Abre la cola y cada pluma dispara un destello.', 'roar', 2.8, around(4.2, 'shock'), shots('feather', '#3ae0b0', '#ffd24a', 5, 16), orbit('feather', '#2ac8d8', '#2a3ac8', 2.5, 20, 2.8), disc('rune', '#5affd0', 2.8), ring('#ffd86a', '#5affea', 4.2, 4), bolt('#c8fff0', '#2ac8d8', 'circle', 8, 3)]],
  cangurin_v2: ['Cangurín, Canguro Boxeador', 'Élite', 'physical', 'athletic', 'aggressive', 1.15, ['#d8925a', '#fff0d8', '#4a2a1c'], [['Uno, Dos', 'melee_arc'], ['Gancho Saltarín', 'thrust', KO]],
    ['Campanazo Final', 'Salta hasta el techo y cae con los dos guantes.', 'leap', 2.3, around(3.9, KO), burst('#ffd84a', '#e02a3a', 3, 2), ring('#ff5a5a', '#ffffff', 4, 4, 0.5), disc('crack', '#ffb84a', 2.6), orbit('gem', '#ffe06a', '#ffffff', 2, 10, 2.2)]],
  grifin_v2: ['Grifín, Grifo de la Guardia', 'Jefe', 'lightning', 'heavy', 'defensive', 1.3, ['#d8a05a', '#fff8ec', '#7a4a24'], [['Zarpa Heráldica', 'melee_arc'], ['Aletazo', 'radial_aoe', KO]],
    ['Vendaval Dorado', 'Bate las alas y levanta un ciclón de plumas.', 'roar', 2.9, around(4.3, KO), vortex('#fff0b0', '#d89a3a', 2.4, 3.2, 0, 480), orbit('feather', '#fff8e0', '#c8863a', 2.7, 24, 3), bolt('#fff4a8', '#ffb02a', 'circle', 10, 3.2), ring('#ffd86a', '#ffffff', 4.3, 4)]],
  torete_v2: ['Torete, Minotauro Aprendiz', 'Jefe', 'fire', 'heavy', 'aggressive', 1.35, ['#9a5a3a', '#f4d0a8', '#3a2018'], [['Hachazo', 'melee_arc', KO], ['Embestida', 'thrust', KO]],
    ['Laberinto de Fuego', 'Embiste y deja muros ardiendo a su paso.', 'charge', 2.5, front(5.8, 60, 'burn'), spikes('rock', 'line', '#6a4038', '#5a1a0a', 5.6, 1.2, 24, 0.7), wave('#ff9a3a', '#ff3a0a', 5.6, 4, 1.9, 1.2), burst('#ffc04a', '#ff4a0a', 3, 1.8, 200), disc('crack', '#ff7a1a', 2.6, 2)]],
  tostin_v2: ['Tostín, Tostadora Chiflada', 'Común', 'fire', 'bounce', 'ranged', 1.05, ['#e8483a', '#fff0d8', '#2e2a3a'], [['Sartenazo', 'melee_arc'], ['Tostada Voladora', 'projectile', 'burn']],
    ['Desayuno Explosivo', 'Sube la palanca y salta todo el pan.', 'slam', 2.4, around(3.8, 'burn'), shots('rock', '#e8b060', '#8a4a1a', 4.4, 10), rain('rock', '#f0c078', '#a86a2a', 2.8, 12, 0.32), burst('#ffb03a', '#ff4a1a', 2.8, 2.2, 220), disc('crack', '#ff8a2a', 2.3), ring('#ffd06a', '#ffffff', 3.8, 3)], true],
  sandion_v2: ['Sandión, Sandía Samurái', 'Élite', 'physical', 'athletic', 'tactical', 1.1, ['#7ad05a', '#ff4a5a', '#1e6a34'], [['Corte Refrescante', 'melee_arc'], ['Pepitas', 'projectile']],
    ['Tajada Perfecta', 'Un solo corte y vuelan las pepitas.', 'charge', 2.2, front(5.2, 80), wave('#ff6a7a', '#ffffff', 5.2, 5, 2, 1.8), shots('rock', '#2a1a1e', '#ff5a6a', 5, 14), disc('pool', '#ff6a7a', 2.4, 1.6), burst('#ffb0b8', '#e02a3a', 2.8, 1.6), ring('#8ae06a', '#ffffff', 3.8, 3)], true],
  aguacatin_v2: ['Aguacatín, Aguacate Karateka', 'Común', 'physical', 'bounce', 'aggressive', 1.05, ['#3e6a2a', '#d8ec8a', '#2a3a1a'], [['Nunchaku', 'melee_arc'], ['Huesazo', 'projectile', KO]],
    ['Puño del Guacamole', 'Un golpe al suelo y todo resbala.', 'slam', 2.4, around(3.7, KO), disc('pool', '#a8d84a', 2.8), burst('#d8f07a', '#5a9a2a', 2.9, 1.8), ring('#c8f06a', '#ffffff', 3.7, 4, 0.5), orbit('leaf', '#a0e85a', '#3a8a2a', 2.1, 14), spikes('leaf', 'circle', '#8ad04a', '#2a6a1a', 2.6, 0.8, 18)], true],
  relojin_v2: ['Relojín, Despertador Gruñón', 'Élite', 'lightning', 'bounce', 'tactical', 1.1, ['#3a7ae0', '#fffaf0', '#2a2a4a'], [['Minutero', 'thrust', 'shock'], ['¡Ring!', 'radial_aoe', 'shock']],
    ['Hora Punta', 'Suena la alarma y el tiempo se para.', 'roar', 2.8, around(4.2, 'freeze'), ring('#ffe06a', '#8ae4ff', 4.2, 7, 0.4), disc('rune', '#ffd24a', 3), bolt('#d8f4ff', '#5aa8ff', 'circle', 12, 3), dome('#8ad8ff', 2.2), orbit('gem', '#ffd24a', '#ffffff', 2.4, 12, 2.4)], true],
  gomin_v2: ['Gomín, Osito de Goma', 'Común', 'physical', 'bounce', 'defensive', 1, ['#ff3a5a', '#ff8a9a', '#ffd84a'], [['Rebote Pegajoso', 'radial_aoe'], ['Piruletón', 'melee_arc', KO]],
    ['Bote Gigante', 'Rebota altísimo y salpica gelatina.', 'leap', 2.4, around(3.7, 'freeze'), disc('pool', '#ff5a7a', 2.8), burst('#ff9ab0', '#ff2a5a', 2.9, 2.2), rain('gem', '#ffd84a', '#6ae07a', 3, 22, 0.26), orbit('bubble', '#ff9ab8', '#ffffff', 2.1, 10, 2.2, 0.34), ring('#ffb0c4', '#ffffff', 3.7, 4)]],
  yetin_v2: ['Yetín, Yeti Heladero', 'Jefe', 'ice', 'heavy', 'aggressive', 1.4, ['#f0f8ff', '#a8c8f0', '#e04a7a'], [['Cucurucho Doble', 'melee_arc', 'freeze'], ['Bola de Helado', 'projectile', 'freeze']],
    ['Avalancha de Tres Sabores', 'Ruge y baja media montaña de helado.', 'roar', 3, around(4.4, 'freeze'), rain('bubble', '#ff9ac8', '#a8f0d0', 3.3, 18, 0.55), spikes('ice', 'circle', '#c8f4ff', '#6ab0e8', 3.2, 1.5, 28), vortex('#ffffff', '#a8d8ff', 2.4, 2.8, 0, 420), disc('pool', '#ffc0dc', 3), ring('#c8f4ff', '#ffffff', 4.4, 4)], true],
  farolin_v2: ['Farolín, Luciérnaga Farolero', 'Común', 'lightning', 'hover', 'ranged', 0.95, ['#e0482e', '#ffe8c0', '#33303f'], [['Farolazo', 'melee_arc'], ['Chispa Verde', 'projectile', 'shock']],
    ['Noche de San Juan', 'Apaga la luz y encienden mil luciérnagas.', 'cast', 2.8, around(4, 'shock'), orbit('gem', '#e8ff5a', '#8aff5a', 2.4, 28, 2.8), dome('#d8ff7a', 2.1), rain('gem', '#f8ffa0', '#a8ff5a', 3, 20, 0.2), disc('rune', '#c8ff4a', 2.6), ring('#e8ff8a', '#ffffff', 4, 4)]],
  fenixin_v2: ['Fenixín, Polluelo de Fénix', 'Minijefe', 'fire', 'hover', 'ranged', 1.15, ['#ff5a24', '#ffe08a', '#e88a1a'], [['Picotazo Ardiente', 'thrust', 'burn'], ['Pluma de Fuego', 'projectile', 'burn']],
    ['Renacer', 'Se envuelve en llamas y estalla como nuevo.', 'roar', 3, around(4.3, 'burn'), vortex('#ffd84a', '#ff3a0a', 2.1, 3.4, 0, 460), burst('#fff0a0', '#ff5a1a', 3.2, 2.8, 260), orbit('feather', '#ffc83a', '#ff3a1a', 2.6, 20, 3), disc('crack', '#ff8a1a', 2.8), ring('#ffb02a', '#ffffff', 4.3, 4)]],
  bombin_v2: ['Bombín, Bomba Nerviosa', 'Élite', 'fire', 'bounce', 'aggressive', 1.1, ['#3a4258', '#ff8a4a', '#ff4a2a'], [['Cabezazo Chispeante', 'thrust', 'burn'], ['Petardo', 'projectile', 'burn']],
    ['¡Bum!', 'Tiembla, se hincha y explota sin despeinarse.', 'slam', 2.5, around(4.2, 'burn'), burst('#fff4a0', '#ff5a0a', 3.8, 3.2, 320), ring('#ffd84a', '#ff4a1a', 4.2, 4, 0.7), disc('crack', '#ff6a1a', 3), shots('rock', '#4a4450', '#ff8a2a', 4.8, 14), dome('#ffb04a', 2.2)], true],
  espantin_v2: ['Espantín, Espantapájaros', 'Minijefe', 'shadow', 'athletic', 'ambush', 1.15, ['#a83a3a', '#f0d08a', '#4a3a6a'], [['Horcazo', 'thrust'], ['Bandada', 'projectile', 'shock']],
    ['Cosecha de Medianoche', 'Silba, y el campo entero echa a volar.', 'cast', 2.9, around(4.2, KO), orbit('feather', '#2a2438', '#8a5ad0', 2.6, 26, 3), spikes('leaf', 'circle', '#ffd86a', '#a87a1a', 2.9, 1.5, 28), vortex('#ffe08a', '#6a3a9a', 2, 2.6, 0, 400), disc('rune', '#ff9a3a', 2.7), ring('#c89aff', '#ffe08a', 4.2, 3)]],
};

const TIER: Record<Rank, [hp: number, dmg: number, poise: number, loot: ParametricCreatureSpec['loot'], skill: number]> = {
  Común: [135, 1, 26, 'heart', 2], Élite: [190, 1.5, 42, 'blue_rupee', 2.5], Minijefe: [340, 2, 78, 'red_rupee', 3], Jefe: [520, 2.5, 110, 'ancient_core', 3.5],
};
const PATROL = { aggressive: 'wander', tactical: 'back_and_forth', defensive: 'guard', ranged: 'circle', ambush: 'circle' } as const;
const REACH: Record<AttackPattern, [range: number, arc: number, windup: number, cd: number]> = {
  melee_arc: [2.6, 130, 0.5, 1.7], thrust: [3.4, 40, 0.5, 2], projectile: [8.5, 30, 0.6, 2.7], radial_aoe: [2.8, 360, 0.7, 2.6], beam: [6, 28, 0.8, 3.1],
};
const entries = Object.entries(ROWS) as Array<[EnemyArchetype, Row]>;

/** Fichas completas; la vida, el daño y el botín salen del rango, y el ritmo de cómo se mueve. */
export const JUVENILE_HORDE_LIST: ParametricCreatureSpec[] = entries.map(([archetype, [name, rank, element, motion, style, scale, [primaryColor, secondaryColor, accentColor], attacks, skill, noTail]]) => {
  const [hp, dmg, poise, loot] = TIER[rank], heavy = motion === 'heavy', defensive = style === 'defensive';
  // Los que atacan de lejos se quedan donde también alcanza su habilidad
  const near = Math.min(5.5, Math.floor((skill[4][1] * 0.95 - 0.6) * 10) / 10);
  return {
    archetype, name: `${name} (V2)`, category: 'juvenil', rank, body: 'chubby_biped', head: 'dragon_knight', accessory: 'none', motion, wingStyle: 'cute', element,
    primaryColor, secondaryColor, accentColor, scale, weapon: 'none', hasShield: false, hasCrest: true, hasWings: false, hasTail: !noTail, corruption: 0,
    hp: Math.round((hp * (heavy ? 1.15 : 1) * (defensive ? 1.1 : 1)) / 5) * 5, speed: heavy ? 3.2 : motion === 'athletic' ? 5.8 : 4.6, defense: Math.round(poise * (defensive ? 0.36 : 0.24)), poise, cadence: heavy ? 0.85 : 1.25, loot,
    patrol: PATROL[style], style, preferredRange: style === 'ranged' ? near : 2.6, parry: heavy ? 'stagger' : style === 'tactical' || defensive ? 'counter' : 'retreat',
    attacks: attacks.map(([atk, pattern, status = 'none']) => { const [range, arc, windup, cd] = REACH[pattern]; return { name: atk, pattern, dmg, range, arc, windup: windup + (heavy ? 0.2 : 0), cd: cd + (heavy ? 0.4 : 0), status }; }),
  };
});

export const JUVENILE_HORDE_SKILLS = Object.fromEntries(entries.map(([id, [, rank, , , , , , , [name, desc, pose, seconds, [pattern, range, arc, status], ...layers]]]) =>
  [id, { name, desc, pose, seconds, layers, hit: { pattern, dmg: TIER[rank][4], range, arc, windup: Math.round(seconds * 0.4 * 10) / 10, status } }])) as Partial<Record<EnemyArchetype, JuvenileSkill>>;
