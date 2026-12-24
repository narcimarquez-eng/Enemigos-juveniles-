export type CreatureCategory = 'infantil' | 'juvenil' | 'oscuro';

export type EnemyArchetype =
  // 30 Infantil
  | 'puffy_dragon'
  | 'shroom_knight'
  | 'deku_sprout'
  | 'octorok_plush'
  | 'boo_lantern'
  | 'ajolote_burbuja'
  | 'ranita_bardo'
  | 'pingu_escudo'
  | 'osito_miel'
  | 'conejito_luna'
  | 'tortuga_isla'
  | 'cactus_sonriente'
  | 'gatito_nube'
  | 'abejita_real'
  | 'calabacita_luz'
  | 'ovejita_algodon'
  | 'pollito_sol'
  | 'caracol_arcoiris'
  | 'koala_hoja'
  | 'patito_marinero'
  | 'erizo_estrella'
  | 'perrito_brisa'
  | 'medusa_estrella'
  | 'estrellita_luz'
  | 'bellotita_bosque'
  | 'pastelito_fresa'
  | 'foquita_nieve'
  | 'hamster_nuez'
  | 'perezoso_flor'
  | 'unicornio_nube'
  // 90 Juvenil (los 50 primeros, esculpidos V2)
  | 'brasko_v2'
  | 'musgo_v2'
  | 'chispin_v2'
  | 'tundrin_v2'
  | 'pufo_v2'
  | 'noctul_v2'
  | 'petrin_v2'
  | 'gelino_v2'
  | 'tortugo_v2'
  | 'kuro_v2'
  | 'tenazas_v2'
  | 'calabrujo_v2'
  | 'bandu_v2'
  | 'pingo_v2'
  | 'octavio_v2'
  | 'pancho_v2'
  | 'champi_v2'
  | 'zumbi_v2'
  | 'croak_v2'
  | 'zorrin_v2'
  | 'leonzo_v2'
  | 'saltarin_v2'
  | 'melosin_v2'
  | 'kikiri_v2'
  | 'tocino_v2'
  | 'dentin_v2'
  | 'brillo_v2'
  | 'siestin_v2'
  | 'bolita_v2'
  | 'pinchin_v2'
  | 'tornilin_v2'
  | 'buuno_v2'
  | 'nevadin_v2'
  | 'vendi_v2'
  | 'colmillin_v2'
  | 'huesin_v2'
  | 'zorp_v2'
  | 'ojon_v2'
  | 'rexito_v2'
  | 'tricornio_v2'
  | 'foquin_v2'
  | 'caracolo_v2'
  | 'cornelio_v2'
  | 'bananin_v2'
  | 'ululo_v2'
  | 'cupi_v2'
  | 'nimbo_v2'
  | 'mordisca_v2'
  | 'mapachin_v2'
  | 'medusina_v2'
  | 'perezin_v2'
  | 'castorin_v2'
  | 'hipolita_v2'
  | 'jirafon_v2'
  | 'topin_v2'
  | 'ajolin_v2'
  | 'pavonio_v2'
  | 'cangurin_v2'
  | 'grifin_v2'
  | 'torete_v2'
  | 'tostin_v2'
  | 'sandion_v2'
  | 'aguacatin_v2'
  | 'relojin_v2'
  | 'gomin_v2'
  | 'yetin_v2'
  | 'farolin_v2'
  | 'fenixin_v2'
  | 'bombin_v2'
  | 'espantin_v2'
  | 'mariquin_v2'
  | 'bellotin_v2'
  | 'nuecin_v2'
  | 'donutin_v2'
  | 'hamburguin_v2'
  | 'quesin_v2'
  | 'tamborin_v2'
  | 'cojinin_v2'
  | 'muellin_v2'
  | 'cajin_v2'
  | 'barrilin_v2'
  | 'teterin_v2'
  | 'macaronin_v2'
  | 'flanin_v2'
  | 'escarabin_v2'
  | 'cochinin_v2'
  | 'orugin_v2'
  | 'almejin_v2'
  | 'zumbon_v2'
  | 'globin_v2'
  | 'platillin_v2'
  | 'sushin_v2'
  | 'latoncin_v2'
  | 'armadin_v2'
  | 'patatin_v2'
  | 'tomatin_v2'
  | 'babosin_v2'
  | 'huchin_v2'
  | 'dadin_v2'
  | 'regalin_v2'
  | 'volt_kitsune'
  | 'slime_samurai'
  | 'crystal_golem'
  | 'sky_griffin'
  | 'ember_beetle'
  | 'lobo_tempestad'
  | 'tiburon_oleaje'
  | 'buho_astral'
  | 'tigre_llama'
  | 'ciervo_bosque'
  | 'halcon_rayo'
  | 'mantis_jade'
  | 'panda_monje'
  | 'cangrejo_coral'
  | 'delfin_cometa'
  | 'camaleon_neon'
  | 'fennix_brasa'
  | 'golem_arena'
  | 'mecha_chibi'
  | 'escorpion_zafiro'
  | 'draco_caballero'
  | 'cobra_relampago'
  | 'rinoceronte_hierro'
  | 'gorila_trueno'
  | 'tucan_selva'
  | 'flamenco_brisa'
  | 'pavo_prisma'
  | 'morsa_glaciar'
  | 'murcielago_sonico'
  | 'cocodrilo_rio'
  | 'carnero_roca'
  | 'samurai_flama'
  | 'golem_vapor'
  | 'anguila_voltio'
  | 'chacal_solar'
  | 'tortuga_canon'
  | 'yeti_peluche'
  | 'caracol_magma'
  | 'golem_estelar'
  | 'serpiente_nube'
  // 30 Oscuro
  | 'darknut'
  | 'lynel'
  | 'gleeok'
  | 'bokoblin'
  | 'sentinel'
  | 'wizzrobe'
  | 'chuchu'
  | 'parca_ceniza'
  | 'gargola_obsidiana'
  | 'arana_malicia'
  | 'minotauro_abismo'
  | 'hidra_pantano'
  | 'oni_carmesi'
  | 'espectro_hielo'
  | 'caballero_espectral'
  | 'ojo_abisal'
  | 'cuervo_plaga'
  | 'manticora_abismo'
  | 'cerbero_ceniza'
  | 'wendigo_escarcha'
  | 'vampiro_carmesi'
  | 'kraken_sombra'
  | 'basilisco_malicia'
  | 'monolito_vacio'
  | 'bufon_maldito'
  | 'wyrm_ceniza'
  | 'demonio_cuerno'
  | 'espantapajaros_gris'
  | 'automata_maldito'
  | 'jinete_abismo';

export type ElementType = 'physical' | 'fire' | 'ice' | 'lightning' | 'shadow';

export type WeaponType = 'sword' | 'axe' | 'spear' | 'staff' | 'bow' | 'none';

export type AttackPattern = 'melee_arc' | 'thrust' | 'projectile' | 'radial_aoe' | 'beam';

export type StatusEffect = 'none' | 'burn' | 'freeze' | 'shock' | 'heavy_knockback';

export type PatrolPattern = 'guard' | 'circle' | 'back_and_forth' | 'wander';

export type CombatStyle = 'aggressive' | 'tactical' | 'defensive' | 'ranged' | 'ambush';

export type ParryReaction = 'stagger' | 'counter' | 'retreat';

export type AffinityModifier = 'weak' | 'normal' | 'resist' | 'immune';

export type LootDrop =
  | 'green_rupee'
  | 'blue_rupee'
  | 'red_rupee'
  | 'heart'
  | 'arrows'
  | 'ancient_core';

export type CameraPreset = 'hero' | 'front' | 'tactical' | 'closeup';

export type WorkspaceMode = 'studio' | 'hero' | 'arena';

export type SceneAtmosphere = 'sanctuary' | 'studio' | 'sunset';

export type AIStateName =
  | 'Patrulla'
  | 'Alerta'
  | 'Persecución'
  | 'Flanqueo'
  | 'Telegrafía'
  | 'Ataque'
  | 'Recuperación'
  | 'Aturdido'
  | 'Retirada';

export interface EnemyAppearance {
  archetype: EnemyArchetype;
  element: ElementType;
  primaryColor: string;
  secondaryColor: string;
  accentColor: string;
  scale: number; // 0.65 - 1.75
  weapon: WeaponType;
  hasShield: boolean;
  hasCrest: boolean;
  hasWings: boolean;
  hasTail: boolean;
  corruption: number; // 0 - 100 Malice/Gloom vein intensity
}

export interface EnemyAttack {
  id: string;
  name: string;
  pattern: AttackPattern;
  damageHearts: number; // 0.5 to 6.0 Zelda hearts
  range: number; // meters (1.5 - 12)
  arcDegrees: number; // 20 - 360
  windupSec: number; // 0.25 - 2.0
  cooldownSec: number; // 0.8 - 8.0
  element: ElementType;
  statusEffect: StatusEffect;
  /** Habilidad especial: clave de JUVENILE_SKILLS. */
  skill?: EnemyArchetype;
}

export interface EnemyAI {
  patrolPattern: PatrolPattern;
  detectionRadius: number; // 3 - 15m
  visionAngle: number; // 45 - 360 deg
  combatStyle: CombatStyle;
  preferredRange: number; // 1.5 - 9m
  enrageThresholdPct: number; // 0 - 60% HP
  fleeThresholdPct: number; // 0 - 40% HP
  parryReaction: ParryReaction;
  showOverlays: boolean;
}

export interface EnemyStats {
  maxHp: number; // 20 - 600
  moveSpeed: number; // 1.5 - 8.0 m/s
  defense: number; // 0 - 40
  poise: number; // 0 - 100 (stagger resistance)
  attackCadence: number; // 0.6 - 1.8 multiplier
  lootDrop: LootDrop;
  affinities: Record<ElementType, AffinityModifier>;
}

export interface EnemyConfig {
  id: string;
  name: string;
  rank: 'Común' | 'Élite' | 'Minijefe' | 'Jefe';
  appearance: EnemyAppearance;
  stats: EnemyStats;
  attacks: EnemyAttack[];
  ai: EnemyAI;
}

export interface LiveArenaTelemetry {
  enemyHp: number;
  enemyMaxHp: number;
  enraged: boolean;
  aiState: AIStateName;
  activeAttackName: string | null;
  distanceToHero: number;
  heroHitsTaken: number;
  lastDamageHearts: number | null;
  playerDetected: boolean;
}
