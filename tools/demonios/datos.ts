import type { SkillLayer } from '../../src/engine/skillFx';
import { DEMONIOS2, PASOS2 } from './bestiario2';
import { fxBeam as beam, fxBolt as bolt, fxBurst as burst, fxDisc as disc, fxDome as dome, fxJet as jet, fxOrbit as orbit, fxRain as rain, fxRing as ring, fxShots as shots, fxSpikes as spikes, fxVortex as vortex, fxWave as wave } from '../../src/engine/skillKit';

/** Bestiario de los demonios: de qué animal salen, qué les pasa por fuera y qué saben hacer. */
export interface Aspecto {
  /** Paquete y clave en animaJS, m/s de paso y carrera, alto final a la cruz (m). */ base: [pack: string, key: string, paso: number, carrera: number, alto: number];
  /** Pelaje, carne (vientre, hocico y patas) y luz. */ col: [string, string, string];
  piel: 'pelo' | 'cuero' | 'escama'; bulto: number; costillas?: number; grietas?: number;
  cuernos?: 'carnero' | 'toro' | 'cabra' | 'recto' | 'corona'; astas?: boolean; craneo?: boolean; ojos?: number;
  puas?: number; colmillos?: number; garras?: boolean; llamas?: Array<'crin' | 'cola' | 'patas'>; alas?: number; cabezas?: number; colas?: number; collar?: boolean; aleta?: boolean; diablo?: boolean;
  /** Aves y murciélago: siempre en el aire, con las alas abiertas. */ vuela?: boolean; /** Tipo de cuerpo para el catálogo, si no es un cuadrúpedo. */ cuerpo?: string;
  ataque: 'cornada' | 'zarpazo';
}
type Pose = 'rugido' | 'pisoton' | 'salto' | 'carga' | 'giro';
type Rango = 'Comun' | 'Elite' | 'Minijefe' | 'Jefe';
export type Ficha = [nombre: string, titulo: string, rango: Rango, nivel: number, elemento: string, ia: string, botin: string[], aspecto: Aspecto, habilidad: [nombre: string, desc: string, pose: Pose, segundos: number, ...SkillLayer[]]];

const PEZ = ['walk', 'gallop', 'alert', 'rest'], CAZA = ['walk', 'run', 'idle', 'sleep'], SALTA = ['bound', 'run', 'alert', 'idle'], ANDA = ['walk', 'run', 'alert', 'rest'], NADA = ['walk', 'bound', 'alert', 'rest'];
/** Paso, carrera, quieto y tumbado de cada animal en animaJS. */
export const PASOS: Record<string, string[]> = { ciervo: PEZ, cierva: PEZ, corzo: PEZ, jabali: PEZ, cerdo: PEZ, caballo: PEZ, burro: PEZ, vaca: PEZ, oveja: PEZ, cabra: PEZ, reno: PEZ, alce: PEZ, bisonte: PEZ, rebeco: PEZ, ibice: PEZ, zorro: CAZA, lobo: CAZA, lince: CAZA, oso: CAZA, perro: ['walk', 'run', 'alert', 'rest'], conejo: SALTA, liebre: SALTA, ardilla: SALTA, tejon: ANDA, nutria: NADA, marmota: ANDA, ...PASOS2 };

export const DEMONIOS: Record<string, Ficha> = {
  lobo: ['Fenrok, Lobo del Averno', 'Rastreador de almas de pelaje en brasas', 'Elite', 34, 'Fuego Infernal', 'Pack Hunter', ['Colmillo de Fenrok', 'Ceniza Viva'],
    { base: ['predators', 'wolf', 1.1, 7, 1.25], col: ['#2a2224', '#7a2416', '#ff5a14'], piel: 'pelo', bulto: 0.32, grietas: 1, puas: 9, colmillos: 0.15, garras: true, llamas: ['crin'], cuernos: 'cabra', ataque: 'zarpazo' },
    ['Aullido de Brasas', 'Aúlla y el suelo se abre en un anillo de fuego.', 'rugido', 2.5, disc('crack', '#ff6a1a', 2.7), ring('#ffb03a', '#ff2a0a', 4.2, 4, 0.6), jet('#ffc04a', '#ff3a0a', 3.8, 0.8, 260), burst('#ffb84a', '#8a1a0a', 3, 1.6)]],
  perro: ['Cerbero, Guardián de las Tres Fauces', 'Tres cabezas, una sola hambre', 'Jefe', 52, 'Fuego Infernal', 'Territorial Guard', ['Collar del Umbral', 'Triple Colmillo', 'Llave del Averno'],
    { base: ['companions', 'shepherd-dog', 1.2, 7, 1.75], col: ['#1e191b', '#5a1c18', '#ff3a14'], piel: 'pelo', bulto: 0.36, grietas: 1, cabezas: 3, collar: true, colmillos: 0.13, garras: true, puas: 7, diablo: true, ataque: 'cornada' },
    ['Fuego de las Tres Gargantas', 'Las tres cabezas escupen fuego a la vez.', 'rugido', 3, jet('#ffd04a', '#ff2a0a', 5.6, 1.6, 380), wave('#ff8a2a', '#ff2a0a', 5.4, 5, 2.4, 1.6), disc('crack', '#ff5a1a', 3, 1.6), burst('#ffb03a', '#8a140a', 3.6, 2, 240), ring('#ff7a2a', '#ffd86a', 5, 3)]],
  caballo: ['Pesadilla, Corcel de Ceniza', 'Donde pisa no vuelve a crecer nada', 'Jefe', 50, 'Fuego Infernal', 'Relentless Charger', ['Herradura Candente', 'Crin de Llama', 'Ceniza Viva'],
    { base: ['equines', 'horse', 1.4, 9.5, 2.3], col: ['#19171c', '#38202a', '#ff6a1a'], piel: 'pelo', bulto: 0.12, grietas: 1, costillas: 1, llamas: ['crin', 'cola', 'patas'], cuernos: 'recto', colmillos: 0.05, ataque: 'zarpazo' },
    ['Galope del Fin', 'Embiste dejando un surco de llamas.', 'carga', 2.6, wave('#ffb03a', '#ff2a0a', 6, 5, 2, 1.8), spikes('rock', 'line', '#3a2a2a', '#ff5a1a', 6, 1.1, 24, 0.8), disc('crack', '#ff6a1a', 2.8, 2.4), burst('#ffd06a', '#ff3a0a', 3.6, 2.4, 280), ring('#ff8a2a', '#ffe08a', 4.6, 3)]],
  ciervo: ['Cernun, Astado Maldito', 'El bosque enterró su cuerpo, no su rabia', 'Minijefe', 44, 'Muerte / Naturaleza', 'Territorial Guard', ['Asta de Cernun', 'Musgo Fúnebre'],
    { base: ['deer', 'red-deer', 1.2, 8, 2.1], col: ['#33302a', '#4c4436', '#6aff5a'], piel: 'pelo', bulto: 0.08, costillas: 1, astas: true, craneo: true, grietas: 0.5, puas: 6, ataque: 'cornada' },
    ['Cementerio Verde', 'Las raíces de los muertos brotan a su llamada.', 'pisoton', 2.8, spikes('root', 'circle', '#5a4a34', '#2a8a2a', 3.8, 1.7, 28), disc('rune', '#7aff5a', 3), orbit('leaf', '#8aff6a', '#3a5a2a', 2.6, 18, 2.6), ring('#9aff7a', '#e0ffd0', 4.4, 4)]],
  cierva: ['Velada, Cierva de los Seis Ojos', 'Si te mira, ya te ha visto morir', 'Comun', 28, 'Espectral', 'Ambusher', ['Lágrima Negra', 'Pezuña Espectral'],
    { base: ['deer', 'red-hind', 1.1, 8, 1.55], col: ['#3c4654', '#1e2430', '#5ae0ff'], piel: 'pelo', bulto: 0, costillas: 1, ojos: 6, grietas: 0.6, cuernos: 'recto', ataque: 'cornada' },
    ['Mirada Vacía', 'Abre los seis ojos y congela el aire.', 'rugido', 2.4, beam('#a8f4ff', '#2a8aff', 5.4, 0.3), dome('#6ae4ff', 2.1), ring('#8af0ff', '#ffffff', 3.8, 4), disc('rune', '#5ad0ff', 2.4)]],
  corzo: ['Zarzal, Corzo Emponzoñado', 'Pequeño, rápido y lleno de espinas', 'Comun', 24, 'Veneno', 'Skirmisher', ['Espina Venenosa', 'Savia Negra'],
    { base: ['deer', 'roe-deer', 0.9, 6.5, 1.25], col: ['#3a4426', '#5a2a4a', '#c8ff2a'], piel: 'cuero', bulto: 0.06, puas: 14, astas: true, grietas: 0.7, colmillos: 0.06, ataque: 'cornada' },
    ['Salva de Espinas', 'Da un brinco y dispara las púas del lomo.', 'salto', 2.2, shots('root', '#5a6a2a', '#c8ff3a', 5, 16), disc('pool', '#a8e02a', 2.5), burst('#d8ff5a', '#5a8a1a', 2.8, 1.6), ring('#c8ff4a', '#5a2a5a', 3.8, 3)]],
  jabali: ['Gorgrun, Jabalí de Magma', 'Nació en la grieta de un volcán', 'Elite', 36, 'Magma', 'Relentless Charger', ['Colmillo Fundido', 'Costra de Magma'],
    { base: ['boars', 'wild-boar', 1, 6, 1.4], col: ['#2e2624', '#4a2a22', '#ff6a14'], piel: 'cuero', bulto: 0.42, grietas: 1.5, puas: 15, colmillos: 0.3, cuernos: 'toro', ataque: 'cornada' },
    ['Arado de Lava', 'Hunde los colmillos y abre la tierra en dos.', 'carga', 2.4, spikes('rock', 'line', '#3a2a26', '#ff5a14', 5.8, 1, 26, 0.7), disc('crack', '#ff7a1a', 2.6, 2), burst('#ffb03a', '#ff3a0a', 3.2, 2, 240), wave('#ff8a2a', '#5a1a0a', 5, 3, 1.8, 1)]],
  zorro: ['Kitsumaru, Zorro de Cinco Colas', 'Cada cola guarda una mentira', 'Minijefe', 42, 'Fuego Fatuo', 'Trickster', ['Cola de Fuego Fatuo', 'Máscara Rota'],
    { base: ['carnivores', 'red-fox', 0.8, 5.5, 1.15], col: ['#e8e0ea', '#5a2a7a', '#a05aff'], piel: 'pelo', bulto: 0.08, colas: 5, grietas: 0.8, llamas: ['cola'], ojos: 3, colmillos: 0.06, garras: true, ataque: 'zarpazo' },
    ['Danza de los Fuegos Fatuos', 'Gira y las colas sueltan llamas violetas.', 'giro', 2.7, orbit('gem', '#c89aff', '#6a2aff', 2.6, 20, 2.8), vortex('#d8b0ff', '#5a1ac8', 2, 2.8, 0, 420), disc('rune', '#a86aff', 2.8), ring('#c08aff', '#ffffff', 4.2, 4), shots('gem', '#e0c0ff', '#8a3aff', 5, 10)]],
  lince: ['Umbrax, Lince de la Penumbra', 'La sombra que se queda cuando apagas la luz', 'Elite', 35, 'Sombra', 'Ambusher', ['Garra de Umbrax', 'Retal de Sombra'],
    { base: ['predators', 'lynx', 0.8, 5.5, 1.15], col: ['#1c1a28', '#3a2050', '#d05aff'], piel: 'pelo', bulto: 0.2, ojos: 4, garras: true, colmillos: 0.13, puas: 10, grietas: 0.7, diablo: true, ataque: 'zarpazo' },
    ['Zarpa de Medianoche', 'Salta desde la nada y raja la oscuridad.', 'salto', 2.3, burst('#c86aff', '#2a0a4a', 3.2, 1.8, 240), wave('#d88aff', '#4a1a8a', 4.8, 5, 2, 1.6), vortex('#8a4ac8', '#1a0a2a', 1.9, 2.2), ring('#c87aff', '#2a1040', 4, 3)]],
  oso: ['Ursagor, Oso del Abismo', 'Hiberna bajo el infierno y despierta con hambre', 'Jefe', 54, 'Magma', 'Berserker', ['Corazón de Ursagor', 'Garra Abisal', 'Núcleo de Magma'],
    { base: ['predators', 'brown-bear', 1, 4.6, 2.2], col: ['#241c1e', '#4a1c16', '#ff4a10'], piel: 'pelo', bulto: 0.36, grietas: 1.3, puas: 13, cuernos: 'carnero', colmillos: 0.09, garras: true, ataque: 'zarpazo' },
    ['Derrumbe del Abismo', 'Se alza entero y cae con todo su peso.', 'pisoton', 3, spikes('rock', 'circle', '#2a2024', '#ff4a10', 4.2, 1.7, 30), disc('crack', '#ff5a14', 3.4), burst('#ffa03a', '#ff2a0a', 4, 2.6, 320), ring('#ff7a2a', '#ffd86a', 5.2, 4, 0.7), rain('rock', '#3a2a2a', '#ff6a1a', 3.8, 12, 0.4)]],
  conejo: ['Colmirrojo, Conejo Degollador', 'Nadie se ríe dos veces', 'Comun', 20, 'Sangre', 'Skirmisher', ['Pata de la Mala Suerte', 'Diente Rojo'],
    { base: ['woodlandEdge', 'wild-rabbit', 0.5, 4.5, 0.75], col: ['#d8d0ca', '#8a1a1e', '#ff2a2a'], piel: 'pelo', bulto: 0.1, colmillos: 0.2, grietas: 0.5, garras: true, cuernos: 'cabra', ataque: 'cornada' },
    ['Salto a la Yugular', 'Un brinco imposible y un tajo rojo.', 'salto', 1.9, wave('#ff4a4a', '#7a0a14', 4, 4, 1.4, 1.2), burst('#ff5a5a', '#5a0a10', 2.4, 1.4), disc('pool', '#c81a24', 2), ring('#ff6a6a', '#ffffff', 3.2, 2)]],
  liebre: ['Wolper, Liebre Quimera', 'Cuernos, alas y muy mala leche', 'Elite', 30, 'Tormenta', 'Trickster', ['Pluma Membranosa', 'Asta de Wolper'],
    { base: ['woodlandEdge', 'brown-hare', 0.7, 6.5, 0.95], col: ['#4a3a34', '#2a2a4a', '#ffe04a'], piel: 'pelo', bulto: 0.08, alas: 1, cuernos: 'corona', colmillos: 0.12, grietas: 0.6, ataque: 'cornada' },
    ['Aleteo de Tormenta', 'Bate las alas y los rayos le obedecen.', 'salto', 2.3, bolt('#fff4a0', '#6a8aff', 'circle', 12, 3), vortex('#d8e0ff', '#4a4a8a', 2, 2.6), ring('#ffe95a', '#ffffff', 3.8, 3), burst('#fff08a', '#5a6aff', 2.8, 1.8)]],
  ardilla: ['Pavesa, Ardilla Incendiaria', 'Empezó guardando nueces y acabó quemando bosques', 'Comun', 18, 'Fuego Infernal', 'Kiter', ['Nuez Ardiente', 'Pavesa'],
    { base: ['woodlandEdge', 'red-squirrel', 0.5, 3, 0.7], col: ['#5a1e14', '#2a1614', '#ffa01a'], piel: 'pelo', bulto: 0.05, llamas: ['cola'], cuernos: 'recto', colmillos: 0.14, garras: true, grietas: 0.8, ataque: 'zarpazo' },
    ['Lluvia de Nueces', 'Lanza al cielo su despensa en llamas.', 'giro', 2.3, rain('rock', '#5a2a1a', '#ff9a2a', 3, 18, 0.24), vortex('#ffc84a', '#ff4a0a', 1.6, 2.2), disc('crack', '#ff8a1a', 2.2), ring('#ffb84a', '#ffffff', 3.5, 3)]],
  tejon: ['Excavor, Tejón Sepulturero', 'Cava tumbas con dueño', 'Comun', 27, 'Muerte', 'Ambusher', ['Garra Sepulturera', 'Tierra de Tumba'],
    { base: ['mustelids', 'badger', 0.6, 3.2, 0.95], col: ['#26262a', '#3a2c2a', '#4affc0'], piel: 'pelo', bulto: 0.3, craneo: true, garras: true, colmillos: 0.12, puas: 11, grietas: 0.4, ataque: 'zarpazo' },
    ['Fosa Común', 'Golpea el suelo y asoman los huesos.', 'pisoton', 2.4, spikes('bone', 'circle', '#e0d4b8', '#4a6a5a', 3.2, 1.3, 26), disc('pool', '#2ac88a', 2.6), burst('#a8ffe0', '#2a4a3a', 2.8, 1.5), ring('#5affc0', '#ffffff', 3.7, 3)]],
  nutria: ['Abisal, Nutria de las Simas', 'Sube cuando baja la marea', 'Comun', 26, 'Agua Maldita', 'Skirmisher', ['Escama de Sima', 'Perla Turbia'],
    { base: ['mustelids', 'otter', 0.6, 3, 0.85], col: ['#1c3a42', '#4a6a5a', '#2affe0'], piel: 'escama', bulto: 0.15, aleta: true, colmillos: 0.14, ojos: 4, garras: true, grietas: 0.8, ataque: 'zarpazo' },
    ['Remolino de la Sima', 'Gira y arrastra a todos al fondo.', 'giro', 2.5, vortex('#8affea', '#0a5a6a', 2.3, 2, 0, 460), disc('pool', '#1ab8b0', 3), orbit('bubble', '#a8fff0', '#2a8a9a', 2.4, 16, 2, 0.28), ring('#5affea', '#ffffff', 3.9, 4)]],
  rebeco: ['Riscal, Rebeco Petrificado', 'Lleva la montaña en la espalda', 'Elite', 32, 'Piedra', 'Territorial Guard', ['Esquirla de Riscal', 'Cuerno de Granito'],
    { base: ['highlands', 'chamois', 0.9, 6.5, 1.4], col: ['#5a5852', '#3a3634', '#ffb84a'], piel: 'cuero', bulto: 0.24, grietas: 1.4, puas: 12, astas: true, cuernos: 'toro', ataque: 'cornada' },
    ['Alud', 'Patea la ladera y se viene abajo.', 'pisoton', 2.6, rain('rock', '#8a8478', '#4a4640', 3.8, 20, 0.45), spikes('rock', 'fan', '#7a7468', '#3a3630', 4.8, 1.3, 26), disc('crack', '#ffb84a', 2.8), burst('#c8c0b0', '#5a5448', 3.4, 1.8)]],
  ibice: ['Runacorno, Íbice del Sello', 'Sus cuernos son más viejos que los dioses', 'Minijefe', 43, 'Arcano', 'Spellcaster', ['Cuerno Rúnico', 'Sello Quebrado'],
    { base: ['highlands', 'alpine-ibex', 0.9, 6, 1.75], col: ['#2a2a40', '#4a3a5a', '#5a8aff'], piel: 'pelo', bulto: 0.18, astas: true, craneo: true, grietas: 1, puas: 6, ojos: 3, ataque: 'cornada' },
    ['Sello Roto', 'Las runas de los cuernos se liberan.', 'rugido', 2.9, disc('rune', '#5a9aff', 3.4), beam('#a8c8ff', '#2a4aff', 6, 0.42), orbit('gem', '#8ab0ff', '#3a4aff', 2.6, 14, 2.6), dome('#6a9aff', 2.5), ring('#8ac0ff', '#ffffff', 4.6, 4)]],
  reno: ['Krampal, Reno del Largo Invierno', 'El que llega cuando se apaga el hogar', 'Minijefe', 45, 'Hielo Oscuro', 'Relentless Charger', ['Cascabel Helado', 'Asta de Escarcha'],
    { base: ['highlands', 'reindeer', 1.1, 7, 2], col: ['#2e3a4c', '#1a2030', '#7ad8ff'], piel: 'pelo', bulto: 0.2, astas: true, grietas: 1, colmillos: 0.08, puas: 8, collar: true, ataque: 'cornada' },
    ['Noche Sin Fin', 'Brama y el invierno entero responde.', 'rugido', 2.9, spikes('ice', 'circle', '#c8f0ff', '#2a5a9a', 4, 1.8, 30), vortex('#e8f8ff', '#3a6aa8', 2.4, 2.8, 0, 420), rain('ice', '#d8f4ff', '#6aa8e0', 3.8, 14, 0.3), disc('rune', '#7ad8ff', 3), ring('#a8e8ff', '#ffffff', 4.8, 4)]],
  alce: ['Wendral, Alce Wendigo', 'Cuanto más come, más hambre tiene', 'Jefe', 55, 'Muerte / Hielo', 'Berserker', ['Cráneo de Wendral', 'Asta Colosal', 'Hambre Embotellada'],
    { base: ['highlands', 'eurasian-elk', 1.3, 7.5, 2.7], col: ['#2c2826', '#3c3634', '#ff3a3a'], piel: 'pelo', bulto: 0, costillas: 0.9, craneo: true, astas: true, puas: 10, grietas: 0.5, colmillos: 0.06, ataque: 'zarpazo' },
    ['Hambre Eterna', 'Un bramido que arranca el calor del cuerpo.', 'rugido', 3.1, wave('#ff6a6a', '#3a1014', 6.2, 6, 2.6, 2), spikes('bone', 'fan', '#e8dcc8', '#6a2a2a', 5.6, 1.9, 28), vortex('#c8c0c0', '#4a1a1e', 2.5, 3), disc('rune', '#ff3a3a', 3.4), ring('#ff5a5a', '#ffffff', 5.4, 4)]],
  bisonte: ['Behemar, Bisonte del Cataclismo', 'Cuando corre, los mapas cambian', 'Jefe', 53, 'Magma', 'Relentless Charger', ['Cuerno de Behemar', 'Núcleo de Magma', 'Cuero Volcánico'],
    { base: ['highlands', 'european-bison', 1, 5.5, 2.4], col: ['#2a2220', '#1c1818', '#ff7a14'], piel: 'pelo', bulto: 0.34, grietas: 1.6, cuernos: 'toro', puas: 12, llamas: ['crin'], ataque: 'cornada' },
    ['Cataclismo', 'Un pisotón y revienta el volcán que lleva dentro.', 'pisoton', 3.1, disc('crack', '#ff7a14', 3.8), spikes('rock', 'circle', '#2a2020', '#ff6a14', 4.6, 1.5, 30), burst('#ffc04a', '#ff3a0a', 4.4, 3.4, 360), rain('rock', '#3a2824', '#ff8a2a', 4.2, 16, 0.5), ring('#ffa03a', '#ff2a0a', 5.6, 5, 0.8)]],
  marmota: ['Morrak, Marmota del Mal Sueño', 'Quien la despierta no vuelve a dormir', 'Comun', 19, 'Pesadilla', 'Kiter', ['Bostezo Embotellado', 'Diente de Morrak'],
    { base: ['burrows', 'alpine-marmot', 0.45, 2.4, 0.85], col: ['#3a2a44', '#6a3a5a', '#ff5ad8'], piel: 'pelo', bulto: 0.22, ojos: 3, colmillos: 0.18, cuernos: 'cabra', garras: true, grietas: 0.7, ataque: 'zarpazo' },
    ['Chillido Nocturno', 'Un silbido que deshace los sueños.', 'rugido', 2.3, wave('#ff8ae4', '#5a1a6a', 4.8, 6, 1.8, 1.4), dome('#e06aff', 1.9), disc('rune', '#ff6ad8', 2.3), ring('#ffa0ec', '#ffffff', 3.6, 4)]],
  burro: ['Penitente, Asno de las Cadenas', 'Carga con los pecados de todo un pueblo', 'Elite', 33, 'Espectral', 'Defensive Bruiser', ['Eslabón Maldito', 'Campana Muda'],
    { base: ['equines', 'donkey', 1.1, 7, 1.65], col: ['#4a4a50', '#2a2830', '#9affea'], piel: 'pelo', bulto: 0.04, costillas: 1.4, collar: true, craneo: true, grietas: 0.7, llamas: ['patas'], ataque: 'zarpazo' },
    ['Rebuzno del Juicio', 'Un lamento que arrastra a los culpables.', 'rugido', 2.7, wave('#b8fff0', '#2a5a5a', 5.6, 6, 2.2, 1.8), orbit('bone', '#d8e0d8', '#5affda', 2.4, 14, 2.4), disc('rune', '#7affe0', 2.8), ring('#a8fff0', '#ffffff', 4.4, 5)]],
  vaca: ['Molokha, Vaca del Matadero', 'La que volvió a por el carnicero', 'Minijefe', 41, 'Sangre / Fuego', 'Berserker', ['Cencerro Roto', 'Cuerno de Molokha'],
    { base: ['cattle', 'cow', 1.1, 5.5, 2], col: ['#7a1e1a', '#1e1618', '#ffb01a'], piel: 'cuero', bulto: 0.2, cuernos: 'toro', costillas: 0.8, alas: 0.85, grietas: 0.9, collar: true, colmillos: 0.05, diablo: true, ataque: 'cornada' },
    ['Venganza del Rebaño', 'Embiste con mil cuernos a su espalda.', 'carga', 2.6, spikes('bone', 'fan', '#e8d8b8', '#8a1a14', 5.4, 1.5, 26), wave('#ff6a3a', '#7a0a0a', 5.6, 4, 2.2, 1.4), burst('#ff8a3a', '#8a0a0a', 3.4, 2, 240), disc('pool', '#b81a14', 2.8, 1.6)]],
  oveja: ['Lucera, Oveja Negra', 'La única del rebaño que dijo que no', 'Comun', 23, 'Sombra', 'Swarm', ['Lana Negra', 'Balido Prohibido'],
    { base: ['flock', 'sheep', 0.9, 5, 1.1], col: ['#1a171c', '#5a4a4a', '#ff2a4a'], piel: 'pelo', bulto: 0.1, cuernos: 'carnero', craneo: true, grietas: 0.3, colmillos: 0.06, ataque: 'cornada' },
    ['Contar Ovejas', 'Una, dos, tres… y la oscuridad.', 'pisoton', 2.4, disc('pool', '#3a1a4a', 2.8), vortex('#5a3a6a', '#0a060e', 2, 2, 0, 420), orbit('feather', '#2a2230', '#ff4a6a', 2.3, 18), ring('#ff5a7a', '#2a1a2a', 3.8, 4)]],
  cabra: ['Bafomar, Macho Cabrío', 'Preside la misa que nadie recuerda', 'Jefe', 56, 'Infernal / Arcano', 'Spellcaster', ['Cuerno de Bafomar', 'Vela Invertida', 'Contrato Firmado'],
    { base: ['flock', 'goat', 0.9, 5.5, 1.9], col: ['#1e1a1c', '#5a1a1e', '#ff2a1a'], piel: 'pelo', bulto: 0.22, cuernos: 'corona', alas: 1.15, ojos: 3, grietas: 1, llamas: ['patas'], colmillos: 0.08, diablo: true, ataque: 'zarpazo' },
    ['Misa Negra', 'Abre las alas sobre el círculo y pronuncia tu nombre.', 'pisoton', 3.2, disc('rune', '#ff2a1a', 3.8), vortex('#ff6a4a', '#3a0408', 2.4, 3.6, 0, 460), bolt('#ff8a6a', '#ff1a1a', 'circle', 14, 3.6), orbit('bone', '#e8d8c0', '#ff3a2a', 2.8, 16, 3), ring('#ff4a3a', '#ffd0a0', 5.4, 5, 0.6)]],
  cerdo: ['Legión, Cerdo Poseído', 'Somos muchos', 'Elite', 31, 'Carne Maldita', 'Swarm', ['Carne Cosida', 'Ojo de Legión'],
    { base: ['farmyard', 'pig', 0.9, 4.5, 1.35], col: ['#b87a72', '#6a2a2e', '#c8ff4a'], piel: 'cuero', bulto: 0.28, ojos: 8, colmillos: 0.16, cuernos: 'cabra', grietas: 0.8, puas: 6, garras: true, ataque: 'cornada' },
    ['Somos Muchos', 'Todos los ojos se abren y la carne estalla.', 'giro', 2.6, burst('#d8ff6a', '#8a2a2e', 3.4, 2.2, 280), disc('pool', '#a8d82a', 2.9), shots('bubble', '#d8ff5a', '#7a2a2e', 4.8, 14), ring('#c8ff4a', '#ff8a7a', 4, 4)]],
  ...DEMONIOS2,
};

const TABLA = { Comun: [3400, 260, 140, 6, 900], Elite: [9800, 520, 340, 12, 3200], Minijefe: [26000, 880, 560, 18, 11000], Jefe: [62000, 1350, 820, 24, 32000] } as const;
const RANGO = { Comun: 'Comun', Elite: 'Elite', Minijefe: 'Mini-Boss', Jefe: 'Raid Boss' } as const; // mismos nombres que los realistas
/** Ficha del catálogo, en la misma escala que los realistas. */
export function ficha(id: string) {
  const [nombre, titulo, rango, nivel, elemento, comportamiento, botin, a, [hn, hd, , segundos, ...capas]] = DEMONIOS[id], [vida, ataque, defensa, critico, xp] = TABLA[rango], k = 0.7 + (nivel % 10) * 0.05, duro = 1 + a.bulto * 0.5;
  return { id: `demonio_${id}`, nombre, clase: 'demonio', titulo, animal: id, rango: RANGO[rango], nivel, elemento, cuerpo: a.cuerpo ? a.cuerpo + (a.alas ? ' alada' : '') : a.vuela ? 'ave voladora' : a.alas ? 'cuadrúpedo alado' : 'cuadrúpedo', comportamiento, stats: { vida: Math.round((vida * k * duro) / 100) * 100, ataque: Math.round((ataque * k) / 10) * 10, defensa: Math.round((defensa * k * duro) / 10) * 10, velocidad: Math.round(90 + a.base[3] * 9), critico, deteccion: rango === 'Jefe' ? 22 : 16, alcance: +(1.2 + a.base[4] * 0.8).toFixed(1), experiencia: Math.round((xp * k) / 100) * 100 }, vuela: !!a.vuela, velocidadMs: { paso: a.base[2], carrera: a.base[3] }, botin, habilidad: { nombre: hn, descripcion: hd, segundos, capas } };
}
