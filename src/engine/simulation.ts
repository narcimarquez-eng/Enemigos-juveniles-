import * as THREE from 'three';
import { EXTRA_CREATURE_SPECS } from '../data/extraCreatures';
import { computeHeroCombatSummary } from '../data/heroPresets';
import { ELEMENT_META, isCharmingArchetype } from '../data/presets';
import {
  AIStateName,
  EnemyAttack,
  EnemyConfig,
  LiveArenaTelemetry,
  WorkspaceMode,
} from '../types/enemy';
import { HeroConfig } from '../types/hero';
import { ArenaObjects } from './arenaBuilder';
import { sfx } from './audio';
import { EnemyRig } from './enemyBuilder';
import { HeroRig } from './heroBuilder';
import { JUVENILE_SKILLS } from '../data/juvenileSkills';
import { endJuvenileSkill, poseJuvenileSkill } from './juvenileSkillPose';
import { SKILL_HIT, SkillFx } from './skillFx';
import { PISABLES, STOMP_SECONDS } from '../data/pisables';
import { endStomp, poseStomp } from './juvenileStomp';

// Pre-allocated scratch math objects (zero GC in render loop)
const _v1 = new THREE.Vector3();
const _v2 = new THREE.Vector3();
const _v3 = new THREE.Vector3();
const _color = new THREE.Color();

interface ActiveVfx {
  mesh: THREE.Object3D;
  kind: 'slash' | 'projectile' | 'hero_projectile' | 'shockwave' | 'beam' | 'spark';
  age: number;
  duration: number;
  velocity?: THREE.Vector3;
  maxScale?: number;
  damageHearts?: number;
  heroDamage?: number;
  hasHit?: boolean;
  geometries: THREE.BufferGeometry[];
  materials: THREE.Material[];
}

export class CombatSimulation {
  private scene: THREE.Scene;
  private arena: ArenaObjects;
  private enemyRig: EnemyRig;
  private heroRig: HeroRig;
  private config: EnemyConfig;
  private heroConfig: HeroConfig;
  private mode: WorkspaceMode = 'studio';

  // Live actors state
  public enemyPos = new THREE.Vector3(0, 0, 0);
  public enemyYaw = 0;
  public heroPos = new THREE.Vector3(2.3, 0, 4.4);
  public heroYaw = Math.PI;
  public heroTargetPos: THREE.Vector3 | null = null;
  public keysPressed: Record<string, boolean> = {};

  // Enemy AI Finite State Machine
  private enemyHp = 100;
  private aiState: AIStateName = 'Patrulla';
  private stateTimer = 0;
  private patrolAngle = 0;
  private patrolDir = 1;
  private wanderTarget = new THREE.Vector3(2, 0, -2);
  private strafeDir = 1;
  private activeAttack: EnemyAttack | null = null;
  private attackCooldowns = new Map<string, number>();
  private skillFx: SkillFx | null = null;
  private skillU = 0;
  /** Segundos desde que el héroe saltó para pisar; -1 = no hay pisotón. */
  private stompT = -1;
  private attackExecutedInCycle = false;
  private enemyHitFlash = 0;
  private heroHitFlash = 0;
  private heroWobble = 0;
  private heroMoving = false;
  private heroAttackAnim = 0;
  private heroParryAnim = 0;
  private heroHitsTaken = 0;
  private lastDamageHearts: number | null = null;
  private playerDetected = false;
  private elapsed = 0;

  // Tactical Floor Overlays & Telegraph Group
  private overlayGroup = new THREE.Group();
  private detectionRing: THREE.Mesh;
  private visionCone: THREE.Mesh;
  private telegraphGroup = new THREE.Group();
  private telegraphFill: THREE.Mesh | null = null;
  private telegraphBorder: THREE.Mesh | null = null;
  private overlayGeometries: THREE.BufferGeometry[] = [];
  private overlayMaterials: THREE.Material[] = [];

  // Active 3D VFX
  private vfxList: ActiveVfx[] = [];
  private telemetryCallback?: (t: LiveArenaTelemetry) => void;
  private lastTelemetryTime = 0;

  constructor(
    scene: THREE.Scene,
    arena: ArenaObjects,
    enemyRig: EnemyRig,
    heroRig: HeroRig,
    config: EnemyConfig,
    heroConfig: HeroConfig,
    onTelemetry?: (t: LiveArenaTelemetry) => void
  ) {
    this.scene = scene;
    this.arena = arena;
    this.enemyRig = enemyRig;
    this.heroRig = heroRig;
    this.config = config;
    this.heroConfig = heroConfig;
    this.enemyHp = config.stats.maxHp;
    this.telemetryCallback = onTelemetry;

    this.scene.add(this.overlayGroup);
    this.scene.add(this.telegraphGroup);

    // Initialize placeholders
    const ringGeo = new THREE.RingGeometry(1, 1.08, 48);
    ringGeo.rotateX(-Math.PI / 2);
    const ringMat = new THREE.MeshBasicMaterial({
      color: '#73b3a6',
      transparent: true,
      opacity: 0.28,
      side: THREE.DoubleSide,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -1,
      polygonOffsetUnits: -1,
    });
    this.detectionRing = new THREE.Mesh(ringGeo, ringMat);
    this.detectionRing.position.y = 0.025;
    this.overlayGroup.add(this.detectionRing);

    const coneGeo = new THREE.CircleGeometry(1, 32, 0, Math.PI / 2);
    coneGeo.rotateX(-Math.PI / 2);
    const coneMat = new THREE.MeshBasicMaterial({
      color: '#73b3a6',
      transparent: true,
      opacity: 0.14,
      side: THREE.DoubleSide,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -1,
      polygonOffsetUnits: -1,
    });
    this.visionCone = new THREE.Mesh(coneGeo, coneMat);
    this.visionCone.position.y = 0.022;
    this.overlayGroup.add(this.visionCone);

    this.overlayGeometries.push(ringGeo, coneGeo);
    this.overlayMaterials.push(ringMat, coneMat);

    this.rebuildAIOverlays();
    this.syncPositions();
  }

  public setEnemyRig(rig: EnemyRig) {
    this.stompT = -1;
    this.endSkill();
    this.enemyRig = rig;
    this.syncPositions();
  }

  public setHeroRig(rig: HeroRig) {
    this.heroRig = rig;
    this.syncPositions();
  }

  public setHeroConfig(cfg: HeroConfig) {
    this.heroConfig = cfg;
    this.syncPositions();
  }

  public setConfig(config: EnemyConfig) {
    const prevMax = this.config.stats.maxHp;
    const prevRad = this.config.ai.detectionRadius;
    const prevAng = this.config.ai.visionAngle;
    this.config = config;
    if (prevMax !== config.stats.maxHp) {
      this.enemyHp = Math.min(config.stats.maxHp, Math.max(1, this.enemyHp + (config.stats.maxHp - prevMax)));
    }
    if (prevRad !== config.ai.detectionRadius || prevAng !== config.ai.visionAngle) {
      this.rebuildAIOverlays();
    }
    this.overlayGroup.visible = this.mode !== 'hero' && config.ai.showOverlays;
    this.emitTelemetry(true);
  }

  public setMode(mode: WorkspaceMode) {
    this.mode = mode;
    this.resetArena();
  }

  public resetArena() {
    this.enemyPos.set(0, 0, 0);
    this.enemyYaw = 0;
    if (this.mode === 'hero') {
      this.heroPos.set(0, 0, 0);
      this.heroYaw = 0;
    } else if (this.mode === 'studio') {
      this.heroPos.set(2.3, 0, 4.4);
      this.heroYaw = Math.atan2(-2.3, -4.4);
    } else {
      this.heroPos.set(0, 0, 6.4);
      this.heroYaw = Math.PI;
    }
    this.heroTargetPos = null;
    this.heroAttackAnim = 0;
    this.heroParryAnim = 0;
    this.enemyHp = this.config.stats.maxHp;
    this.aiState = 'Patrulla';
    this.stateTimer = 0;
    this.activeAttack = null;
    this.attackCooldowns.clear();
    for (const a of this.config.attacks) if (a.skill) this.attackCooldowns.set(a.id, 4); // no abre el combate con la especial
    this.heroHitsTaken = 0;
    this.lastDamageHearts = null;
    this.playerDetected = false;
    this.clearTelegraph();
    this.clearAllVfx();
    this.syncPositions();
    this.emitTelemetry(true);
  }

  public setHeroDestination(point: THREE.Vector3) {
    if (this.mode !== 'arena') return;
    const len = Math.hypot(point.x, point.z);
    const maxR = 11.1;
    const tx = len > maxR ? (point.x / len) * maxR : point.x;
    const tz = len > maxR ? (point.z / len) * maxR : point.z;
    this.heroTargetPos = new THREE.Vector3(tx, 0, tz);
    this.arena.waypointRing.position.set(tx, 0.03, tz);
    (this.arena.waypointRing.material as THREE.MeshBasicMaterial).opacity = 0.85;
  }

  public triggerTestAttack(attackId?: string) {
    const atk =
      (attackId ? this.config.attacks.find((a) => a.id === attackId) : null) ||
      this.config.attacks[0];
    if (!atk) return;

    // Face the hero dummy immediately for clear inspection
    const dx = this.heroPos.x - this.enemyPos.x;
    const dz = this.heroPos.z - this.enemyPos.z;
    this.enemyYaw = Math.atan2(dx, dz);

    this.activeAttack = atk;
    this.aiState = 'Telegrafía';
    this.stateTimer = atk.windupSec / Math.max(0.5, this.config.stats.attackCadence);
    this.attackExecutedInCycle = false;
    this.buildTelegraph(atk);
    this.beginSkill(atk);
    sfx.playWindup(atk.element);
    this.emitTelemetry(true);
  }

  /** El héroe salta, cae encima del enemigo y rebota. Solo en los pisables. */
  public triggerStomp() {
    if (!PISABLES[this.config.appearance.archetype] || !this.enemyRig.skillRoot || this.stompT >= 0) return;
    this.endSkill();
    this.clearTelegraph();
    this.stompT = 0;
    this.aiState = 'Aturdido';
    this.stateTimer = 2.4;
    this.emitTelemetry(true);
  }

  private updateStomp(dt: number) {
    const spec = PISABLES[this.config.appearance.archetype];
    if (this.stompT < 0 || !spec) return;
    const LAND = 0.45, before = this.stompT, t = (this.stompT += dt), top = this.enemyRig.baseHeight * this.config.appearance.scale;
    if (before < LAND && t >= LAND) {
      sfx.playHit(true);
      this.enemyHitFlash = 0.18;
      this.spawnImpactSparks(_v1.set(this.enemyPos.x, top, this.enemyPos.z), '#ffe18a');
    }
    if (t >= LAND) poseStomp(this.enemyRig, spec.effect, Math.min(1, (t - LAND) / STOMP_SECONDS), EXTRA_CREATURE_SPECS[this.config.appearance.archetype]?.motion === 'hover' ? 0.38 : 0);
    // Parábolas de ida y de vuelta
    const back = (t - LAND) / 0.75, k = t < LAND ? t / LAND : Math.max(0, 1 - back), up = t < LAND ? top * k + 2.4 * k * (1 - k) : back < 1 ? top * k + spec.bounce * 0.62 * k * (1 - k) : 0, hero = this.heroRig.root.position;
    hero.x += (this.enemyPos.x - hero.x) * k; hero.z += (this.enemyPos.z - hero.z) * k; hero.y += up;
    if (t > 2.2) { this.stompT = -1; endStomp(this.enemyRig); }
  }

  public damageEnemy(amount: number) {
    const mitigated = Math.max(4, Math.round(amount * (1 - this.config.stats.defense / 90)));
    this.enemyHp = Math.max(0, this.enemyHp - mitigated);
    this.enemyHitFlash = 0.22;
    sfx.playHit(true);

    // Spawn hit sparks on enemy
    this.spawnImpactSparks(
      _v1.set(this.enemyPos.x, this.enemyRig.baseHeight * 0.55, this.enemyPos.z),
      '#ffe18a'
    );

    if (this.enemyHp <= 0) {
      // Respawn smoothly after brief stagger
      this.enemyHp = this.config.stats.maxHp;
      this.aiState = 'Aturdido';
      this.stateTimer = 1.2;
      this.clearTelegraph();
    } else if (this.config.stats.poise < 45 && this.aiState !== 'Aturdido') {
      this.aiState = 'Aturdido';
      this.stateTimer = 0.65;
      this.clearTelegraph();
    }

    this.emitTelemetry(true);
  }

  public triggerHeroAttack() {
    const combat = computeHeroCombatSummary(this.heroConfig);
    this.heroAttackAnim = 0.42;

    if (this.mode === 'arena') {
      const dx = this.enemyPos.x - this.heroPos.x;
      const dz = this.enemyPos.z - this.heroPos.z;
      this.heroYaw = Math.atan2(dx, dz);
    }

    sfx.playAttack(combat.isRanged ? 'projectile' : 'melee_arc', combat.element);

    if (combat.isRanged) {
      // Spawn arrow, boomerang, or elemental orb projectile!
      const group = new THREE.Group();
      const isBoomerang = this.heroConfig.weapon === 'boomerang';
      const isArrow = this.heroConfig.weapon === 'bow';
      const mainGeo = isArrow
        ? new THREE.CylinderGeometry(0.035, 0.035, 0.95, 6)
        : isBoomerang
          ? new THREE.TorusGeometry(0.28, 0.06, 6, 12, Math.PI * 1.1)
          : new THREE.OctahedronGeometry(0.24, 1);
      if (isArrow) mainGeo.rotateX(Math.PI / 2);
      const mainMat = new THREE.MeshStandardMaterial({
        color: '#ffffff',
        emissive: combat.glowHex,
        emissiveIntensity: 2.4,
        roughness: 0.15,
      });
      const mesh = new THREE.Mesh(mainGeo, mainMat);
      group.add(mesh);
      group.position.set(
        this.heroPos.x + Math.sin(this.heroYaw) * 0.65,
        1.15 * this.heroConfig.scale,
        this.heroPos.z + Math.cos(this.heroYaw) * 0.65
      );
      group.rotation.y = this.heroYaw;
      this.scene.add(group);

      const speed = isArrow ? 16.5 : 13.0;
      this.vfxList.push({
        mesh: group,
        kind: 'hero_projectile',
        age: 0,
        duration: Math.max(0.55, combat.range / speed),
        velocity: new THREE.Vector3(Math.sin(this.heroYaw) * speed, 0, Math.cos(this.heroYaw) * speed),
        heroDamage: combat.attackDamage,
        hasHit: false,
        geometries: [mainGeo],
        materials: [mainMat],
      });
    } else {
      // Crisp Heroic Sword / Axe / Spear Slash Arc!
      const arcRad = THREE.MathUtils.degToRad(125);
      const reach = Math.min(3.6, combat.range * 0.88);
      const geo = new THREE.RingGeometry(reach * 0.45, reach, 24, 1, Math.PI / 2 - arcRad / 2, arcRad);
      geo.rotateX(-Math.PI / 2);
      const mat = new THREE.MeshBasicMaterial({
        color: combat.glowHex,
        transparent: true,
        opacity: 0.9,
        side: THREE.DoubleSide,
        depthWrite: false,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(this.heroPos.x, 1.08 * this.heroConfig.scale, this.heroPos.z);
      mesh.rotation.y = this.heroYaw;
      this.scene.add(mesh);
      this.vfxList.push({
        mesh,
        kind: 'slash',
        age: 0,
        duration: 0.28,
        geometries: [geo],
        materials: [mat],
      });

      if (this.mode === 'arena') {
        const dist = Math.hypot(this.enemyPos.x - this.heroPos.x, this.enemyPos.z - this.heroPos.z);
        if (dist <= combat.range + 1.35) {
          this.damageEnemy(combat.attackDamage);
        }
      }
    }
  }

  public triggerParryTest() {
    this.heroParryAnim = 0.58;
    sfx.playHit(false);
    this.spawnImpactSparks(
      _v1.set(
        this.heroPos.x + Math.sin(this.heroYaw) * 0.5,
        1.12 * this.heroConfig.scale,
        this.heroPos.z + Math.cos(this.heroYaw) * 0.5
      ),
      '#6ce8ff'
    );

    if (this.mode === 'hero') return;

    this.clearTelegraph();
    this.spawnImpactSparks(
      _v1.set(this.enemyPos.x, this.enemyRig.baseHeight * 0.5, this.enemyPos.z),
      '#6ce8ff'
    );
    const reaction = this.config.ai.parryReaction;
    if (reaction === 'stagger') {
      this.aiState = 'Aturdido';
      this.stateTimer = 1.65;
    } else if (reaction === 'counter') {
      this.triggerTestAttack(this.config.attacks[0]?.id);
    } else {
      // Retreat hop backward
      this.enemyPos.x -= Math.sin(this.enemyYaw) * 2.2;
      this.enemyPos.z -= Math.cos(this.enemyYaw) * 2.2;
      this.clampToCourtyard(this.enemyPos);
      this.aiState = 'Recuperación';
      this.stateTimer = 0.7;
    }
    this.emitTelemetry(true);
  }

  private rebuildAIOverlays() {
    const rad = this.config.ai.detectionRadius;
    const angleRad = THREE.MathUtils.degToRad(this.config.ai.visionAngle);

    this.detectionRing.geometry.dispose();
    const newRing = new THREE.RingGeometry(Math.max(0.4, rad - 0.08), rad, 56);
    newRing.rotateX(-Math.PI / 2);
    this.detectionRing.geometry = newRing;

    this.visionCone.geometry.dispose();
    const newCone = new THREE.CircleGeometry(rad, 40, Math.PI / 2 - angleRad / 2, angleRad);
    newCone.rotateX(-Math.PI / 2);
    this.visionCone.geometry = newCone;
  }

  private clearTelegraph() {
    if (this.telegraphFill) {
      this.telegraphGroup.remove(this.telegraphFill);
      this.telegraphFill.geometry.dispose();
      (this.telegraphFill.material as THREE.Material).dispose();
      this.telegraphFill = null;
    }
    if (this.telegraphBorder) {
      this.telegraphGroup.remove(this.telegraphBorder);
      this.telegraphBorder.geometry.dispose();
      (this.telegraphBorder.material as THREE.Material).dispose();
      this.telegraphBorder = null;
    }
  }

  private buildTelegraph(attack: EnemyAttack) {
    this.clearTelegraph();
    const elemHex = ELEMENT_META[attack.element].emissive;

    const fillMat = new THREE.MeshBasicMaterial({
      color: elemHex,
      transparent: true,
      opacity: 0.32,
      side: THREE.DoubleSide,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -3,
      polygonOffsetUnits: -3,
    });

    const borderMat = new THREE.MeshBasicMaterial({
      color: '#ffdf9e',
      transparent: true,
      opacity: 0.78,
      side: THREE.DoubleSide,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -4,
      polygonOffsetUnits: -4,
    });

    if (attack.pattern === 'radial_aoe') {
      const fillGeo = new THREE.CircleGeometry(attack.range, 40);
      fillGeo.rotateX(-Math.PI / 2);
      const borderGeo = new THREE.RingGeometry(Math.max(0.2, attack.range - 0.08), attack.range, 40);
      borderGeo.rotateX(-Math.PI / 2);
      this.telegraphFill = new THREE.Mesh(fillGeo, fillMat);
      this.telegraphBorder = new THREE.Mesh(borderGeo, borderMat);
    } else if (attack.pattern === 'melee_arc') {
      const arc = THREE.MathUtils.degToRad(Math.max(25, attack.arcDegrees));
      const fillGeo = new THREE.CircleGeometry(attack.range, 32, Math.PI / 2 - arc / 2, arc);
      fillGeo.rotateX(-Math.PI / 2);
      const borderGeo = new THREE.RingGeometry(
        Math.max(0.2, attack.range - 0.08),
        attack.range,
        32,
        1,
        Math.PI / 2 - arc / 2,
        arc
      );
      borderGeo.rotateX(-Math.PI / 2);
      this.telegraphFill = new THREE.Mesh(fillGeo, fillMat);
      this.telegraphBorder = new THREE.Mesh(borderGeo, borderMat);
    } else {
      // thrust, projectile, beam -> forward rectangular lane
      const width = attack.pattern === 'beam' ? 0.85 : attack.pattern === 'projectile' ? 0.9 : 1.2;
      const fillGeo = new THREE.PlaneGeometry(width, attack.range);
      fillGeo.rotateX(-Math.PI / 2);
      fillGeo.translate(0, 0, attack.range / 2);
      const borderGeo = new THREE.PlaneGeometry(width + 0.12, attack.range);
      borderGeo.rotateX(-Math.PI / 2);
      borderGeo.translate(0, 0, attack.range / 2);
      borderMat.wireframe = true;
      this.telegraphFill = new THREE.Mesh(fillGeo, fillMat);
      this.telegraphBorder = new THREE.Mesh(borderGeo, borderMat);
    }

    this.telegraphFill.position.y = 0.04;
    this.telegraphBorder.position.y = 0.045;
    this.telegraphGroup.add(this.telegraphFill, this.telegraphBorder);
    this.telegraphGroup.position.copy(this.enemyPos);
    this.telegraphGroup.rotation.y = this.enemyYaw;
  }

  /** Prepara los efectos de la habilidad especial; se reproducen desde la telegrafía. */
  private beginSkill(attack: EnemyAttack) {
    this.endSkill();
    const spec = attack.skill && JUVENILE_SKILLS[attack.skill];
    if (!spec) return;
    const h = this.enemyRig.baseHeight / this.enemyRig.root.scale.y;
    this.skillFx = new SkillFx(spec, new THREE.Vector3(0, h * 0.58, 0.42));
    this.enemyRig.root.add(this.skillFx.group);
    this.skillU = 0;
  }

  private endSkill() {
    if (!this.skillFx) return;
    this.skillFx.dispose();
    this.skillFx = null;
    endJuvenileSkill(this.enemyRig);
  }

  private updateSkill(dt: number) {
    if (!this.skillFx) return;
    if (this.aiState === 'Telegrafía' && this.activeAttack?.skill) {
      const total = this.activeAttack.windupSec / Math.max(0.5, this.config.stats.attackCadence);
      this.skillU = Math.min(SKILL_HIT - 0.02, SKILL_HIT * (1 - this.stateTimer / Math.max(0.1, total)));
    } else if (this.aiState === 'Ataque' || this.skillU >= SKILL_HIT) {
      this.skillU = Math.max(SKILL_HIT, this.skillU) + dt / this.skillFx.spec.seconds;
    } else return this.endSkill(); // parada o aturdido antes del golpe
    if (this.skillU >= 1) return this.endSkill();
    this.skillFx.update(this.skillU);
    poseJuvenileSkill(this.enemyRig, this.skillFx.spec.pose, this.skillU, dt);
  }

  /** Duración del estado de ataque: la especial aguanta la pose hasta que acaban sus efectos. */
  private attackSeconds(attack: EnemyAttack): number {
    return attack.skill && this.skillFx ? this.skillFx.spec.seconds * (1 - SKILL_HIT) * 0.9 : 0.36;
  }

  private executeAttack(attack: EnemyAttack) {
    this.clearTelegraph();
    sfx.playAttack(attack.pattern, attack.element);
    const elemHex = ELEMENT_META[attack.element].emissive;

    const dx = this.heroPos.x - this.enemyPos.x;
    const dz = this.heroPos.z - this.enemyPos.z;
    const dist = Math.hypot(dx, dz);
    const angleToHero = Math.atan2(dx, dz);
    const angleDiff = Math.abs(this.normalizeAngle(angleToHero - this.enemyYaw));

    if (attack.skill && this.skillFx) {
      const inArc = attack.pattern === 'radial_aoe' || angleDiff <= THREE.MathUtils.degToRad(attack.arcDegrees) * 0.55;
      if (inArc && dist <= attack.range + 0.4) this.applyHeroHit(attack.damageHearts, elemHex);
      return;
    }

    if (attack.pattern === 'melee_arc') {
      const arcRad = THREE.MathUtils.degToRad(Math.max(40, attack.arcDegrees));
      const geo = new THREE.RingGeometry(attack.range * 0.42, attack.range, 28, 1, Math.PI / 2 - arcRad / 2, arcRad);
      geo.rotateX(-Math.PI / 2);
      const mat = new THREE.MeshBasicMaterial({
        color: elemHex,
        transparent: true,
        opacity: 0.88,
        side: THREE.DoubleSide,
        depthWrite: false,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(this.enemyPos.x, 1.05 * this.config.appearance.scale, this.enemyPos.z);
      mesh.rotation.y = this.enemyYaw;
      this.scene.add(mesh);
      this.vfxList.push({
        mesh,
        kind: 'slash',
        age: 0,
        duration: 0.34,
        geometries: [geo],
        materials: [mat],
      });

      if (dist <= attack.range + 0.45 && angleDiff <= arcRad * 0.58) {
        this.applyHeroHit(attack.damageHearts, elemHex);
      }
    } else if (attack.pattern === 'thrust') {
      // Lunge enemy forward slightly
      this.enemyPos.x += Math.sin(this.enemyYaw) * Math.min(1.6, attack.range * 0.38);
      this.enemyPos.z += Math.cos(this.enemyYaw) * Math.min(1.6, attack.range * 0.38);
      this.clampToCourtyard(this.enemyPos);

      const geo = new THREE.ConeGeometry(0.42, attack.range * 0.85, 10, 1, true);
      geo.rotateX(Math.PI / 2);
      geo.translate(0, 0, attack.range * 0.45);
      const mat = new THREE.MeshBasicMaterial({
        color: elemHex,
        transparent: true,
        opacity: 0.82,
        side: THREE.DoubleSide,
        depthWrite: false,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(this.enemyPos.x, 1.0 * this.config.appearance.scale, this.enemyPos.z);
      mesh.rotation.y = this.enemyYaw;
      this.scene.add(mesh);
      this.vfxList.push({
        mesh,
        kind: 'slash',
        age: 0,
        duration: 0.32,
        geometries: [geo],
        materials: [mat],
      });

      if (dist <= attack.range + 0.5 && angleDiff <= 0.48) {
        this.applyHeroHit(attack.damageHearts, elemHex);
      }
    } else if (attack.pattern === 'radial_aoe') {
      const geo = new THREE.TorusGeometry(0.4, 0.14, 10, 32);
      geo.rotateX(Math.PI / 2);
      const mat = new THREE.MeshBasicMaterial({
        color: elemHex,
        transparent: true,
        opacity: 0.9,
        depthWrite: false,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(this.enemyPos.x, 0.25, this.enemyPos.z);
      this.scene.add(mesh);
      this.vfxList.push({
        mesh,
        kind: 'shockwave',
        age: 0,
        duration: 0.52,
        maxScale: attack.range / 0.4,
        geometries: [geo],
        materials: [mat],
      });

      if (dist <= attack.range + 0.4) {
        this.applyHeroHit(attack.damageHearts, elemHex);
      }
    } else if (attack.pattern === 'beam') {
      const geo = new THREE.CylinderGeometry(0.18, 0.28, attack.range, 12);
      geo.rotateX(Math.PI / 2);
      geo.translate(0, 0, attack.range / 2);
      const mat = new THREE.MeshBasicMaterial({
        color: elemHex,
        transparent: true,
        opacity: 0.92,
        depthWrite: false,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(this.enemyPos.x, this.enemyRig.baseHeight * 0.72, this.enemyPos.z);
      mesh.rotation.y = this.enemyYaw;
      this.scene.add(mesh);
      this.vfxList.push({
        mesh,
        kind: 'beam',
        age: 0,
        duration: 0.48,
        geometries: [geo],
        materials: [mat],
      });

      if (dist <= attack.range + 0.4 && angleDiff <= 0.28) {
        this.applyHeroHit(attack.damageHearts, elemHex);
      }
    } else {
      // Projectile orb
      const group = new THREE.Group();
      const coreGeo = new THREE.OctahedronGeometry(0.28, 1);
      const coreMat = new THREE.MeshStandardMaterial({
        color: '#ffffff',
        emissive: elemHex,
        emissiveIntensity: 2.5,
        roughness: 0.1,
      });
      const haloGeo = new THREE.SphereGeometry(0.42, 12, 10);
      const haloMat = new THREE.MeshBasicMaterial({
        color: elemHex,
        transparent: true,
        opacity: 0.42,
        depthWrite: false,
      });
      group.add(new THREE.Mesh(coreGeo, coreMat), new THREE.Mesh(haloGeo, haloMat));
      group.position.set(
        this.enemyPos.x + Math.sin(this.enemyYaw) * 0.7,
        this.enemyRig.baseHeight * 0.62,
        this.enemyPos.z + Math.cos(this.enemyYaw) * 0.7
      );
      this.scene.add(group);
      const speed = 11.5;
      this.vfxList.push({
        mesh: group,
        kind: 'projectile',
        age: 0,
        duration: Math.max(0.7, attack.range / speed + 0.15),
        velocity: new THREE.Vector3(Math.sin(this.enemyYaw) * speed, 0, Math.cos(this.enemyYaw) * speed),
        damageHearts: attack.damageHearts,
        hasHit: false,
        geometries: [coreGeo, haloGeo],
        materials: [coreMat, haloMat],
      });
    }
  }

  private applyHeroHit(damageHearts: number, colorHex: string) {
    this.heroHitsTaken += 1;
    this.lastDamageHearts = damageHearts;
    this.heroHitFlash = 0.25;
    this.heroWobble = 0.42;
    sfx.playHit(damageHearts >= 2.0);
    this.spawnImpactSparks(_v1.set(this.heroPos.x, 1.15, this.heroPos.z), colorHex);
    this.emitTelemetry(true);
  }

  private spawnImpactSparks(origin: THREE.Vector3, colorHex: string) {
    const group = new THREE.Group();
    const geo = new THREE.OctahedronGeometry(0.11, 0);
    const mat = new THREE.MeshBasicMaterial({
      color: colorHex,
      transparent: true,
      opacity: 0.95,
    });
    for (let i = 0; i < 6; i++) {
      const m = new THREE.Mesh(geo, mat);
      const a = (i / 6) * Math.PI * 2;
      m.userData.vx = Math.cos(a) * (2.2 + (i % 2) * 1.1);
      m.userData.vy = 1.6 + (i % 3) * 0.9;
      m.userData.vz = Math.sin(a) * (2.2 + (i % 2) * 1.1);
      group.add(m);
    }
    group.position.copy(origin);
    this.scene.add(group);
    this.vfxList.push({
      mesh: group,
      kind: 'spark',
      age: 0,
      duration: 0.42,
      geometries: [geo],
      materials: [mat],
    });
  }

  private isEnraged(): boolean {
    if (this.config.ai.enrageThresholdPct <= 0) return false;
    return (this.enemyHp / this.config.stats.maxHp) * 100 <= this.config.ai.enrageThresholdPct;
  }

  private normalizeAngle(a: number): number {
    while (a > Math.PI) a -= Math.PI * 2;
    while (a < -Math.PI) a += Math.PI * 2;
    return a;
  }

  private clampToCourtyard(v: THREE.Vector3) {
    const maxR = 10.9;
    const len = Math.hypot(v.x, v.z);
    if (len > maxR) {
      v.x = (v.x / len) * maxR;
      v.z = (v.z / len) * maxR;
    }
  }

  public update(dt: number) {
    const clampedDt = Math.min(dt, 0.08);
    this.elapsed += clampedDt;

    // Cooldown ticks
    this.attackCooldowns.forEach((val, key) => {
      if (val > 0) this.attackCooldowns.set(key, Math.max(0, val - clampedDt));
    });

    // Update Hero manual movement in Arena mode
    if (this.mode === 'arena') {
      this.updateHeroMovement(clampedDt);
    } else {
      this.heroMoving = false;
    }

    // Update Enemy FSM
    if (this.mode === 'studio') {
      this.updateStudioMode(clampedDt);
    } else if (this.mode === 'arena') {
      this.updateArenaAI(clampedDt);
    }

    // Update active 3D VFX
    this.updateVfx(clampedDt);

    // Procedural body/limb animations & hit flashes
    if (this.mode !== 'hero') {
      this.animateRig(clampedDt);
      this.updateSkill(clampedDt);
    }
    this.animateHeroRig(clampedDt);

    // Sync world transforms
    this.syncPositions();
    this.updateStomp(clampedDt);

    // Periodic UI telemetry sync (max ~8Hz unless forced)
    if (this.elapsed - this.lastTelemetryTime > 0.14) {
      this.emitTelemetry(false);
    }
  }

  private updateHeroMovement(dt: number) {
    const moveSpeed = computeHeroCombatSummary(this.heroConfig).moveSpeed;
    let mx = 0;
    let mz = 0;
    if (this.keysPressed['KeyW'] || this.keysPressed['ArrowUp']) mz -= 1;
    if (this.keysPressed['KeyS'] || this.keysPressed['ArrowDown']) mz += 1;
    if (this.keysPressed['KeyA'] || this.keysPressed['ArrowLeft']) mx -= 1;
    if (this.keysPressed['KeyD'] || this.keysPressed['ArrowRight']) mx += 1;

    this.heroMoving = false;
    if (mx !== 0 || mz !== 0) {
      this.heroTargetPos = null;
      const len = Math.hypot(mx, mz);
      this.heroPos.x += (mx / len) * moveSpeed * dt;
      this.heroPos.z += (mz / len) * moveSpeed * dt;
      this.clampToCourtyard(this.heroPos);
      const targetYaw = Math.atan2(mx, mz);
      this.heroYaw += this.normalizeAngle(targetYaw - this.heroYaw) * Math.min(1, dt * 12);
      this.heroMoving = true;
    } else if (this.heroTargetPos) {
      const dx = this.heroTargetPos.x - this.heroPos.x;
      const dz = this.heroTargetPos.z - this.heroPos.z;
      const d = Math.hypot(dx, dz);
      if (d < 0.18) {
        this.heroTargetPos = null;
      } else {
        this.heroPos.x += (dx / d) * moveSpeed * dt;
        this.heroPos.z += (dz / d) * moveSpeed * dt;
        const targetYaw = Math.atan2(dx, dz);
        this.heroYaw += this.normalizeAngle(targetYaw - this.heroYaw) * Math.min(1, dt * 12);
        this.heroMoving = true;
      }
    }

    // Fade waypoint ring
    const wpMat = this.arena.waypointRing.material as THREE.MeshBasicMaterial;
    if (wpMat.opacity > 0) {
      wpMat.opacity = Math.max(0, wpMat.opacity - dt * 1.1);
    }
  }

  private updateStudioMode(dt: number) {
    // Allow triggered attack tests in Studio Mode
    if (this.aiState === 'Telegrafía' && this.activeAttack) {
      this.stateTimer -= dt;
      this.updateTelegraphProgress(this.activeAttack);
      if (this.stateTimer <= 0) {
        this.aiState = 'Ataque';
        this.stateTimer = this.attackSeconds(this.activeAttack);
        this.executeAttack(this.activeAttack);
      }
    } else if (this.aiState === 'Ataque') {
      this.stateTimer -= dt;
      if (this.stateTimer <= 0) {
        this.aiState = 'Recuperación';
        this.stateTimer = 0.45;
      }
    } else if (this.aiState === 'Recuperación' || this.aiState === 'Aturdido') {
      this.stateTimer -= dt;
      if (this.stateTimer <= 0) {
        this.aiState = 'Patrulla';
        this.activeAttack = null;
      }
    } else {
      // Gently return to center facing front
      this.enemyPos.lerp(_v2.set(0, 0, 0), 1 - Math.exp(-5 * dt));
      this.enemyYaw = THREE.MathUtils.damp(this.enemyYaw, 0, 5, dt);
    }
  }

  private updateArenaAI(dt: number) {
    const enraged = this.isEnraged();
    const speedMult = enraged ? 1.32 : 1.0;
    const cadenceMult = (enraged ? 1.28 : 1.0) * this.config.stats.attackCadence;
    const moveSpeed = this.config.stats.moveSpeed * speedMult;

    const dx = this.heroPos.x - this.enemyPos.x;
    const dz = this.heroPos.z - this.enemyPos.z;
    const dist = Math.hypot(dx, dz);
    const angleToHero = Math.atan2(dx, dz);
    const angleDiff = Math.abs(this.normalizeAngle(angleToHero - this.enemyYaw));
    const halfFov = THREE.MathUtils.degToRad(this.config.ai.visionAngle) * 0.5;

    const seesHero = dist <= this.config.ai.detectionRadius && (angleDiff <= halfFov || dist < 2.4);
    if (seesHero) this.playerDetected = true;
    else if (dist > this.config.ai.detectionRadius * 1.45) this.playerDetected = false;

    // Update vision cone color based on detection
    const coneMat = this.visionCone.material as THREE.MeshBasicMaterial;
    const ringMat = this.detectionRing.material as THREE.MeshBasicMaterial;
    _color.set(this.playerDetected ? '#e86843' : '#6dbda9');
    coneMat.color.lerp(_color, 1 - Math.exp(-8 * dt));
    ringMat.color.lerp(_color, 1 - Math.exp(-8 * dt));

    // Check low HP flee threshold
    const hpPct = (this.enemyHp / this.config.stats.maxHp) * 100;
    const shouldFlee =
      this.config.ai.fleeThresholdPct > 0 && hpPct <= this.config.ai.fleeThresholdPct && dist < 8.5;

    // Handle locked combat states first
    if (this.aiState === 'Aturdido') {
      this.stateTimer -= dt;
      if (this.stateTimer <= 0) this.aiState = this.playerDetected ? 'Persecución' : 'Patrulla';
      return;
    }

    if (this.aiState === 'Telegrafía' && this.activeAttack) {
      // Slight tracking during early telegraph
      this.enemyYaw += this.normalizeAngle(angleToHero - this.enemyYaw) * Math.min(1, dt * 2.2);
      this.telegraphGroup.position.copy(this.enemyPos);
      this.telegraphGroup.rotation.y = this.enemyYaw;
      this.updateTelegraphProgress(this.activeAttack);
      this.stateTimer -= dt;
      if (this.stateTimer <= 0) {
        this.aiState = 'Ataque';
        this.stateTimer = this.attackSeconds(this.activeAttack);
        this.attackExecutedInCycle = false;
      }
      return;
    }

    if (this.aiState === 'Ataque' && this.activeAttack) {
      if (!this.attackExecutedInCycle) {
        this.attackExecutedInCycle = true;
        this.executeAttack(this.activeAttack);
        this.attackCooldowns.set(
          this.activeAttack.id,
          this.activeAttack.cooldownSec / Math.max(0.5, cadenceMult)
        );
      }
      this.stateTimer -= dt;
      if (this.stateTimer <= 0) {
        this.aiState = 'Recuperación';
        this.stateTimer = 0.55 / Math.max(0.5, cadenceMult);
      }
      return;
    }

    if (this.aiState === 'Recuperación') {
      this.stateTimer -= dt;
      if (this.stateTimer <= 0) {
        this.activeAttack = null;
        this.aiState = this.playerDetected ? 'Flanqueo' : 'Patrulla';
        this.stateTimer = 0.9 + Math.random() * 0.7;
        this.strafeDir = Math.random() > 0.5 ? 1 : -1;
      }
      return;
    }

    if (shouldFlee) {
      this.aiState = 'Retirada';
      const awayX = -dx / Math.max(0.1, dist);
      const awayZ = -dz / Math.max(0.1, dist);
      this.enemyPos.x += awayX * moveSpeed * 1.05 * dt;
      this.enemyPos.z += awayZ * moveSpeed * 1.05 * dt;
      this.clampToCourtyard(this.enemyPos);
      const targetYaw = Math.atan2(awayX, awayZ);
      this.enemyYaw += this.normalizeAngle(targetYaw - this.enemyYaw) * Math.min(1, dt * 7);
      return;
    }

    if (!this.playerDetected) {
      this.aiState = 'Patrulla';
      this.runPatrol(dt, moveSpeed * 0.52);
      return;
    }

    // Player detected -> face hero
    this.enemyYaw += this.normalizeAngle(angleToHero - this.enemyYaw) * Math.min(1, dt * 6.5);

    // Check if any off-cooldown attack is in range
    const ready = this.config.attacks.filter((atk) => {
      const cd = this.attackCooldowns.get(atk.id) || 0;
      return cd <= 0 && dist <= atk.range * 0.95;
    });
    const readyAttack = ready.find((atk) => atk.skill) ?? ready[0];

    if (readyAttack && (this.aiState !== 'Flanqueo' || this.stateTimer <= 0 || this.config.ai.combatStyle === 'aggressive')) {
      this.activeAttack = readyAttack;
      this.aiState = 'Telegrafía';
      this.stateTimer = readyAttack.windupSec / Math.max(0.5, cadenceMult);
      this.buildTelegraph(readyAttack);
      this.beginSkill(readyAttack);
      sfx.playWindup(readyAttack.element);
      this.emitTelemetry(true);
      return;
    }

    // Movement according to CombatStyle
    const pref = this.config.ai.preferredRange;
    const style = this.config.ai.combatStyle;

    if (style === 'ranged' && dist < pref * 0.72) {
      this.aiState = 'Retirada';
      this.enemyPos.x -= (dx / Math.max(0.1, dist)) * moveSpeed * 0.8 * dt;
      this.enemyPos.z -= (dz / Math.max(0.1, dist)) * moveSpeed * 0.8 * dt;
      this.clampToCourtyard(this.enemyPos);
    } else if (dist > pref + 0.55) {
      this.aiState = 'Persecución';
      const sprint = style === 'ambush' ? 1.25 : 1.0;
      this.enemyPos.x += (dx / Math.max(0.1, dist)) * moveSpeed * sprint * dt;
      this.enemyPos.z += (dz / Math.max(0.1, dist)) * moveSpeed * sprint * dt;
      this.clampToCourtyard(this.enemyPos);
    } else {
      // Strafe / flank around hero
      this.aiState = 'Flanqueo';
      this.stateTimer -= dt;
      const strafeSpeed = style === 'defensive' ? moveSpeed * 0.48 : moveSpeed * 0.72;
      const perpX = (-dz / Math.max(0.1, dist)) * this.strafeDir;
      const perpZ = (dx / Math.max(0.1, dist)) * this.strafeDir;
      this.enemyPos.x += perpX * strafeSpeed * dt;
      this.enemyPos.z += perpZ * strafeSpeed * dt;
      this.clampToCourtyard(this.enemyPos);
    }
  }

  private runPatrol(dt: number, speed: number) {
    const pattern = this.config.ai.patrolPattern;
    if (pattern === 'guard') {
      // Gently scan left and right
      const targetYaw = Math.sin(this.elapsed * 0.75) * 0.9;
      this.enemyYaw += this.normalizeAngle(targetYaw - this.enemyYaw) * Math.min(1, dt * 2.5);
    } else if (pattern === 'circle') {
      this.patrolAngle += dt * 0.45;
      const radius = 3.2;
      const tx = Math.cos(this.patrolAngle) * radius;
      const tz = Math.sin(this.patrolAngle) * radius - 1.5;
      const dx = tx - this.enemyPos.x;
      const dz = tz - this.enemyPos.z;
      const d = Math.hypot(dx, dz);
      if (d > 0.05) {
        this.enemyPos.x += (dx / d) * Math.min(d, speed * dt);
        this.enemyPos.z += (dz / d) * Math.min(d, speed * dt);
        const yaw = Math.atan2(dx, dz);
        this.enemyYaw += this.normalizeAngle(yaw - this.enemyYaw) * Math.min(1, dt * 4);
      }
    } else if (pattern === 'back_and_forth') {
      const targetX = this.patrolDir * 4.2;
      const dx = targetX - this.enemyPos.x;
      const dz = -1.6 - this.enemyPos.z;
      const d = Math.hypot(dx, dz);
      if (d < 0.3) {
        this.patrolDir *= -1;
      } else {
        this.enemyPos.x += (dx / d) * speed * dt;
        this.enemyPos.z += (dz / d) * speed * dt;
        const yaw = Math.atan2(dx, dz);
        this.enemyYaw += this.normalizeAngle(yaw - this.enemyYaw) * Math.min(1, dt * 5);
      }
    } else {
      // wander
      const dx = this.wanderTarget.x - this.enemyPos.x;
      const dz = this.wanderTarget.z - this.enemyPos.z;
      const d = Math.hypot(dx, dz);
      if (d < 0.4) {
        const a = Math.random() * Math.PI * 2;
        const r = 1.5 + Math.random() * 4.5;
        this.wanderTarget.set(Math.cos(a) * r, 0, Math.sin(a) * r - 1.0);
      } else {
        this.enemyPos.x += (dx / d) * speed * dt;
        this.enemyPos.z += (dz / d) * speed * dt;
        const yaw = Math.atan2(dx, dz);
        this.enemyYaw += this.normalizeAngle(yaw - this.enemyYaw) * Math.min(1, dt * 4.5);
      }
    }
  }

  private updateTelegraphProgress(attack: EnemyAttack) {
    if (!this.telegraphFill) return;
    const total = Math.max(0.1, attack.windupSec / Math.max(0.5, this.config.stats.attackCadence));
    const progress = THREE.MathUtils.clamp(1 - this.stateTimer / total, 0.05, 1);
    if (attack.pattern === 'radial_aoe' || attack.pattern === 'melee_arc') {
      this.telegraphFill.scale.set(progress, 1, progress);
    } else {
      this.telegraphFill.scale.set(1, 1, progress);
    }
    (this.telegraphFill.material as THREE.MeshBasicMaterial).opacity = 0.22 + progress * 0.38;
  }

  private updateVfx(dt: number) {
    for (let i = this.vfxList.length - 1; i >= 0; i--) {
      const fx = this.vfxList[i];
      fx.age += dt;
      const t = THREE.MathUtils.clamp(fx.age / fx.duration, 0, 1);

      if (fx.kind === 'slash') {
        fx.mesh.rotation.y += dt * 5.2;
        fx.mesh.scale.setScalar(0.85 + t * 0.35);
        for (const m of fx.materials) {
          if ('opacity' in m) (m as THREE.MeshBasicMaterial).opacity = (1 - t) * 0.88;
        }
      } else if (fx.kind === 'shockwave') {
        const sc = 1 + t * ((fx.maxScale || 5) - 1);
        fx.mesh.scale.set(sc, 1 + t * 0.5, sc);
        for (const m of fx.materials) {
          if ('opacity' in m) (m as THREE.MeshBasicMaterial).opacity = (1 - t) * 0.9;
        }
      } else if (fx.kind === 'beam') {
        const pulse = 1 + Math.sin(this.elapsed * 42) * 0.2;
        fx.mesh.scale.set(pulse * (1 - t * 0.5), pulse * (1 - t * 0.5), 1);
        for (const m of fx.materials) {
          if ('opacity' in m) (m as THREE.MeshBasicMaterial).opacity = (1 - t) * 0.92;
        }
      } else if (fx.kind === 'projectile' && fx.velocity) {
        fx.mesh.position.addScaledVector(fx.velocity, dt);
        fx.mesh.rotation.y += dt * 6;
        fx.mesh.rotation.x += dt * 4;
        if (!fx.hasHit) {
          const d = Math.hypot(
            fx.mesh.position.x - this.heroPos.x,
            fx.mesh.position.z - this.heroPos.z
          );
          if (d < 0.85) {
            fx.hasHit = true;
            fx.age = fx.duration;
            this.applyHeroHit(fx.damageHearts || 1, ELEMENT_META[this.config.appearance.element].emissive);
          }
        }
      } else if (fx.kind === 'hero_projectile' && fx.velocity) {
        fx.mesh.position.addScaledVector(fx.velocity, dt);
        if (this.heroConfig.weapon === 'boomerang') {
          fx.mesh.rotation.y += dt * 18;
        }
        if (!fx.hasHit && this.mode === 'arena') {
          const d = Math.hypot(
            fx.mesh.position.x - this.enemyPos.x,
            fx.mesh.position.z - this.enemyPos.z
          );
          if (d < 1.15) {
            fx.hasHit = true;
            fx.age = fx.duration;
            this.damageEnemy(fx.heroDamage || 35);
          }
        }
      } else if (fx.kind === 'spark') {
        fx.mesh.children.forEach((child) => {
          child.position.x += (child.userData.vx || 0) * dt;
          child.position.y += (child.userData.vy || 0) * dt;
          child.position.z += (child.userData.vz || 0) * dt;
          child.userData.vy = (child.userData.vy || 0) - 9.2 * dt;
          child.scale.setScalar(Math.max(0.01, 1 - t));
        });
      }

      if (fx.age >= fx.duration) {
        this.scene.remove(fx.mesh);
        fx.geometries.forEach((g) => g.dispose());
        fx.materials.forEach((m) => m.dispose());
        this.vfxList.splice(i, 1);
      }
    }
  }

  private animateRig(dt: number) {
    const t = this.elapsed;
    const arch = this.config.appearance.archetype;
    const enraged = this.isEnraged();
    const isMoving =
      this.mode === 'arena' &&
      (this.aiState === 'Persecución' ||
        this.aiState === 'Flanqueo' ||
        this.aiState === 'Retirada' ||
        (this.aiState === 'Patrulla' && this.config.ai.patrolPattern !== 'guard'));

    const isCharming = isCharmingArchetype(arch);
    const extraSpec = EXTRA_CREATURE_SPECS[arch];
    const isYouthfulAthletic =
      arch === 'volt_kitsune' ||
      arch === 'crystal_golem' ||
      arch === 'sky_griffin' ||
      arch === 'ember_beetle' ||
      extraSpec?.motion === 'athletic';
    const isHovering =
      arch === 'wizzrobe' ||
      arch === 'boo_lantern' ||
      extraSpec?.motion === 'hover';
    const isBounce = extraSpec ? extraSpec.motion === 'bounce' : isCharming;

    // Base breathing / bouncy squash-and-stretch / athletic adventure hover motion
    if (isHovering) {
      this.enemyRig.bodyGroup.position.y = Math.sin(t * 2.8) * 0.14;
      this.enemyRig.bodyGroup.scale.set(1, 1, 1);
    } else if (arch === 'chuchu' || arch === 'slime_samurai') {
      const squash = 1 + Math.sin(t * (arch === 'slime_samurai' ? 4.2 : 4.6)) * 0.068;
      this.enemyRig.bodyGroup.position.y = isMoving ? Math.abs(Math.sin(t * 9.0)) * 0.09 : 0;
      this.enemyRig.bodyGroup.scale.set(1 / Math.sqrt(squash), squash, 1 / Math.sqrt(squash));
    } else if (arch === 'gleeok' || arch === 'crystal_golem') {
      this.enemyRig.bodyGroup.position.y = Math.sin(t * 2.4) * 0.075;
      this.enemyRig.bodyGroup.scale.set(1, 1, 1);
    } else if (extraSpec?.motion === 'crawl') {
      const scuttleSpeed = isMoving ? 11.5 : 3.2;
      this.enemyRig.bodyGroup.position.y = Math.abs(Math.sin(t * scuttleSpeed)) * (isMoving ? 0.05 : 0.018);
      this.enemyRig.bodyGroup.scale.set(1, 1, 1);
    } else if (isYouthfulAthletic) {
      const bobSpeed = isMoving ? 10.2 : 3.6;
      const bobAmp = isMoving ? 0.085 : 0.04;
      this.enemyRig.bodyGroup.position.y = Math.abs(Math.sin(t * bobSpeed)) * bobAmp;
      this.enemyRig.bodyGroup.scale.set(1, 1, 1);
    } else if (isBounce) {
      // Lively Pixar / Link's Awakening bouncy squash-and-stretch idle & hop!
      const hopSpeed = isMoving ? 10.5 : 4.2;
      const hopHeight = isMoving ? 0.11 : 0.05;
      const wave = Math.sin(t * hopSpeed);
      this.enemyRig.bodyGroup.position.y = Math.abs(wave) * hopHeight;
      const squash = 1 + wave * (isMoving ? 0.06 : 0.032);
      this.enemyRig.bodyGroup.scale.set(1 / Math.sqrt(squash), squash, 1 / Math.sqrt(squash));
    } else {
      const bobSpeed = isMoving ? 9.5 : 3.2;
      const bobAmp = isMoving ? 0.065 : 0.032;
      this.enemyRig.bodyGroup.position.y = Math.abs(Math.sin(t * bobSpeed)) * bobAmp;
      this.enemyRig.bodyGroup.scale.set(1, 1, 1);
    }

    // Rotate halo / jagged rune crystals / flower crown / bubbles / thunder drums / clockwork gears
    const orbitYHalo =
      extraSpec?.accessory !== 'ring_gears' &&
      (arch === 'wizzrobe' ||
        arch === 'boo_lantern' ||
        arch === 'deku_sprout' ||
        arch === 'octorok_plush' ||
        extraSpec?.body === 'floating_wisp' ||
        extraSpec?.body === 'dolphin_float' ||
        extraSpec?.body === 'crystal_floating' ||
        extraSpec?.accessory === 'bubble_halo' ||
        extraSpec?.accessory === 'star_halo' ||
        extraSpec?.accessory === 'cloud_ring');
    if (orbitYHalo) {
      this.enemyRig.haloGroup.rotation.y += dt * (enraged ? 3.5 : arch === 'deku_sprout' ? 1.8 : 1.5);
      this.enemyRig.haloGroup.rotation.z = 0;
    } else {
      this.enemyRig.haloGroup.rotation.z += dt * (enraged ? 3.2 : 1.25);
    }

    // Arm & torso pose based on AI state
    let targetRightArmX = 0;
    let targetLeftArmX = 0;
    let targetBodyPitch = 0;

    if (this.aiState === 'Telegrafía') {
      targetRightArmX = -1.42;
      targetLeftArmX = -0.38;
      targetBodyPitch = -0.16;
    } else if (this.aiState === 'Ataque') {
      targetRightArmX = 1.22;
      targetLeftArmX = 0.28;
      targetBodyPitch = 0.22;
    } else if (this.aiState === 'Aturdido') {
      targetBodyPitch = -0.24;
      this.enemyRig.headGroup.rotation.y = Math.sin(t * 17) * 0.3;
    } else if (this.aiState === 'Persecución' || this.aiState === 'Flanqueo') {
      targetRightArmX = Math.sin(t * 8.5) * 0.28;
      targetLeftArmX = this.config.ai.combatStyle === 'defensive' ? -0.48 : -Math.sin(t * 8.5) * 0.28;
    } else {
      const idleHeadTilt = isCharming ? Math.sin(t * 1.9) * 0.14 : 0;
      this.enemyRig.headGroup.rotation.y = THREE.MathUtils.damp(this.enemyRig.headGroup.rotation.y, idleHeadTilt, 6, dt);
    }

    this.enemyRig.rightArmGroup.rotation.x = THREE.MathUtils.damp(
      this.enemyRig.rightArmGroup.rotation.x,
      targetRightArmX,
      12,
      dt
    );
    this.enemyRig.leftArmGroup.rotation.x = THREE.MathUtils.damp(
      this.enemyRig.leftArmGroup.rotation.x,
      targetLeftArmX,
      10,
      dt
    );
    this.enemyRig.bodyGroup.rotation.x = THREE.MathUtils.damp(
      this.enemyRig.bodyGroup.rotation.x,
      targetBodyPitch,
      10,
      dt
    );

    // Articulated Wings (happy flutter on charming creatures, sweeping flap on dark bosses)
    if (this.enemyRig.leftWingGroup && this.enemyRig.rightWingGroup) {
      const flapFreq = isCharming ? (enraged ? 7.5 : 5.4) : enraged ? 4.8 : arch === 'gleeok' ? 3.2 : 2.6;
      const baseSweep = Math.sin(t * flapFreq) * (isCharming ? 0.38 : 0.32);
      let wingTargetY = 0.28 + baseSweep;
      let wingTargetZ = Math.cos(t * flapFreq) * (isCharming ? 0.18 : 0.12);
      if (this.aiState === 'Telegrafía') {
        wingTargetY = -0.25;
        wingTargetZ = 0.28;
      } else if (this.aiState === 'Ataque') {
        wingTargetY = 0.72;
        wingTargetZ = -0.22;
      }
      this.enemyRig.leftWingGroup.rotation.y = THREE.MathUtils.damp(
        this.enemyRig.leftWingGroup.rotation.y,
        wingTargetY,
        9,
        dt
      );
      this.enemyRig.rightWingGroup.rotation.y = THREE.MathUtils.damp(
        this.enemyRig.rightWingGroup.rotation.y,
        -wingTargetY,
        9,
        dt
      );
      this.enemyRig.leftWingGroup.rotation.z = THREE.MathUtils.damp(
        this.enemyRig.leftWingGroup.rotation.z,
        wingTargetZ,
        9,
        dt
      );
      this.enemyRig.rightWingGroup.rotation.z = THREE.MathUtils.damp(
        this.enemyRig.rightWingGroup.rotation.z,
        -wingTargetZ,
        9,
        dt
      );
    }

    // Articulated Tail (cheerful wag on charming creatures, whip-lash on attack)
    if (this.enemyRig.tailGroup) {
      const tailFreq = this.aiState === 'Ataque' ? 14.0 : isCharming ? 4.6 : enraged ? 4.6 : 2.8;
      const tailAmp = this.aiState === 'Ataque' ? 0.65 : isCharming ? 0.34 : 0.24;
      this.enemyRig.tailGroup.rotation.y = THREE.MathUtils.damp(
        this.enemyRig.tailGroup.rotation.y,
        Math.sin(t * tailFreq) * tailAmp,
        10,
        dt
      );
      this.enemyRig.tailGroup.rotation.x = THREE.MathUtils.damp(
        this.enemyRig.tailGroup.rotation.x,
        Math.cos(t * (tailFreq * 0.7)) * 0.14 + (this.aiState === 'Telegrafía' ? 0.24 : 0),
        8,
        dt
      );
    }

    // 3 Independent Serpentine Dragon Necks (Gleeok)
    if (this.enemyRig.neckGroups.length > 0) {
      for (let i = 0; i < this.enemyRig.neckGroups.length; i++) {
        const neck = this.enemyRig.neckGroups[i];
        const phase = i * 1.95;
        let targetPitch = Math.sin(t * 2.7 + phase) * 0.12;
        const targetYaw = Math.cos(t * 2.1 + phase) * 0.16;
        if (this.aiState === 'Telegrafía') {
          targetPitch = -0.34;
        } else if (this.aiState === 'Ataque') {
          targetPitch = 0.42;
        }
        neck.rotation.x = THREE.MathUtils.damp(neck.rotation.x, targetPitch, 10, dt);
        neck.rotation.y = THREE.MathUtils.damp(neck.rotation.y, targetYaw, 8, dt);
      }
    }

    // Multi-leg Locomotion (2-leg waddle/stride, 4-leg Lynel gallop, 6-leg arachnid/Octorok tentacles)
    if (this.enemyRig.legGroups.length > 0) {
      const count = this.enemyRig.legGroups.length;
      const strideSpeed = count === 6 ? (isCharming ? 7.2 : 11.5) : count === 4 ? 10.5 : 9.0;
      const strideAmp = isMoving
        ? count === 6
          ? 0.26
          : 0.44
        : arch === 'octorok_plush'
          ? 0.12
          : 0;
      for (let i = 0; i < count; i++) {
        const leg = this.enemyRig.legGroups[i];
        const phase = i % 2 === 0 ? 0 : Math.PI;
        if (count === 6) {
          const lift = Math.sin(t * strideSpeed + phase + i * 0.65) * strideAmp;
          leg.rotation.z = THREE.MathUtils.damp(leg.rotation.z, lift, 12, dt);
        } else {
          const swing = Math.sin(t * strideSpeed + phase) * strideAmp;
          leg.rotation.x = THREE.MathUtils.damp(leg.rotation.x, swing, 12, dt);
        }
      }
    }

    // Writhing Malice Tendrils
    if (this.enemyRig.tendrilGroups.length > 0) {
      for (let i = 0; i < this.enemyRig.tendrilGroups.length; i++) {
        const tendril = this.enemyRig.tendrilGroups[i];
        const freq = enraged ? 6.0 : 3.4;
        tendril.rotation.z = Math.sin(t * freq + i * 1.4) * 0.22;
        tendril.rotation.x = Math.cos(t * (freq * 0.85) + i * 1.1) * 0.18;
      }
    }

    // Enrage & Malice base aura visibility
    const auraMat = this.enemyRig.auraRing.material as THREE.MeshBasicMaterial;
    const corruptionNorm = THREE.MathUtils.clamp((this.config.appearance.corruption ?? 75) / 100, 0, 1);
    const targetAuraOpacity = enraged
      ? 0.62 + Math.sin(t * 7.5) * 0.18
      : this.aiState === 'Telegrafía'
        ? 0.42
        : corruptionNorm > 0.65
          ? 0.16 + Math.sin(t * 3.2) * 0.06
          : 0;
    auraMat.opacity = THREE.MathUtils.damp(auraMat.opacity, targetAuraOpacity, 6, dt);
    if (enraged || targetAuraOpacity > 0.05) {
      auraMat.color.set(enraged ? '#ff2a4b' : ELEMENT_META[this.config.appearance.element].emissive);
      this.enemyRig.auraRing.rotation.z -= dt * (enraged ? 2.6 : 0.8);
    }

    // Live Malice Vein Emissive Pulse (preserves glowing cracks when not hit-flashing!)
    const elemEmissive = ELEMENT_META[this.config.appearance.element].emissive;
    const pulseBoost =
      this.aiState === 'Telegrafía'
        ? 1.65
        : enraged
          ? 1.45 + Math.sin(t * 8.0) * 0.35
          : 0.92 + Math.sin(t * 2.8) * 0.18;
    const baseVeinIntensity = corruptionNorm * 2.0 * pulseBoost;

    const veinSet = new Set(this.enemyRig.maliceVeinMaterials);

    if (this.enemyHitFlash > 0) {
      this.enemyHitFlash = Math.max(0, this.enemyHitFlash - dt);
      const intensity = this.enemyHitFlash / 0.22;
      for (const m of this.enemyRig.hitFlashMaterials) {
        m.emissive.setRGB(intensity * 0.95, intensity * 0.32, intensity * 0.24);
        if (veinSet.has(m)) m.emissiveIntensity = 2.4;
      }
    } else {
      for (const m of this.enemyRig.hitFlashMaterials) {
        if (veinSet.has(m)) {
          m.emissive.set(elemEmissive);
          m.emissiveIntensity = baseVeinIntensity;
        } else {
          m.emissive.setRGB(0, 0, 0);
        }
      }
      for (const m of this.enemyRig.maliceVeinMaterials) {
        if (!this.enemyRig.hitFlashMaterials.includes(m)) {
          m.emissive.set(elemEmissive);
          m.emissiveIntensity = baseVeinIntensity * 0.85;
        }
      }
    }

    // Enemy hit flash done above; hero rig animation is handled in animateHeroRig
  }

  private animateHeroRig(dt: number) {
    const t = this.elapsed;
    const hr = this.heroRig;

    // Breathing & stride bob
    const bob = this.heroMoving ? Math.abs(Math.sin(t * 11.0)) * 0.075 : Math.sin(t * 2.6) * 0.018;
    hr.bodyGroup.position.y = bob;

    // Legs stride animation
    const legAmp = this.heroMoving ? 0.56 : 0;
    for (let i = 0; i < hr.legGroups.length; i++) {
      const phase = i === 0 ? 0 : Math.PI;
      const target = Math.sin(t * 11.0 + phase) * legAmp;
      hr.legGroups[i].rotation.x = THREE.MathUtils.damp(hr.legGroups[i].rotation.x, target, 14, dt);
    }

    // Hero attack swing & shield parry animations
    let rightArmX = this.heroMoving ? Math.sin(t * 11.0) * 0.35 - 0.18 : -0.18 + Math.sin(t * 2.4) * 0.04;
    let rightArmZ = -0.1;
    let leftArmX = this.heroMoving ? -Math.sin(t * 11.0) * 0.32 - 0.22 : -0.22 - Math.sin(t * 2.4) * 0.04;
    let leftArmY = 0;
    let bodyPitch = this.heroMoving ? 0.08 : 0;
    let bodyYaw = 0;

    if (this.heroAttackAnim > 0) {
      this.heroAttackAnim = Math.max(0, this.heroAttackAnim - dt);
      const p = 1 - this.heroAttackAnim / 0.42; // 0 -> 1
      if (p < 0.28) {
        // Wind-up pull back
        rightArmX = -1.65;
        rightArmZ = -0.45;
        bodyYaw = -0.28;
      } else if (p < 0.72) {
        // Sweeping heroic cleave forward!
        rightArmX = 1.05;
        rightArmZ = 0.55;
        bodyPitch = 0.18;
        bodyYaw = 0.34;
      } else {
        rightArmX = 0.25;
        bodyYaw = 0.08;
      }
    }

    if (this.heroParryAnim > 0) {
      this.heroParryAnim = Math.max(0, this.heroParryAnim - dt);
      leftArmX = -1.15;
      leftArmY = -0.42;
      bodyPitch = -0.06;
    }

    hr.rightArmGroup.rotation.x = THREE.MathUtils.damp(hr.rightArmGroup.rotation.x, rightArmX, 18, dt);
    hr.rightArmGroup.rotation.z = THREE.MathUtils.damp(hr.rightArmGroup.rotation.z, rightArmZ, 16, dt);
    hr.leftArmGroup.rotation.x = THREE.MathUtils.damp(hr.leftArmGroup.rotation.x, leftArmX, 16, dt);
    hr.leftArmGroup.rotation.y = THREE.MathUtils.damp(hr.leftArmGroup.rotation.y, leftArmY, 16, dt);
    hr.bodyGroup.rotation.x = THREE.MathUtils.damp(hr.bodyGroup.rotation.x, bodyPitch, 14, dt);
    hr.bodyGroup.rotation.y = THREE.MathUtils.damp(hr.bodyGroup.rotation.y, bodyYaw, 14, dt);

    // Subtle heroic head look + cape billow
    hr.headGroup.rotation.y = Math.sin(t * 1.4) * 0.06;
    const capeSway = this.heroMoving
      ? 0.48 + Math.sin(t * 11.0) * 0.12
      : this.heroAttackAnim > 0
        ? 0.38
        : 0.08 + Math.sin(t * 2.2) * 0.05;
    hr.capeGroup.rotation.x = THREE.MathUtils.damp(hr.capeGroup.rotation.x, capeSway, 10, dt);

    // Parry cyan dome glow fade
    const domeMat = hr.parryDome.material as THREE.MeshBasicMaterial;
    const targetDomeOp = this.heroParryAnim > 0 ? Math.min(0.45, (this.heroParryAnim / 0.58) * 0.55) : 0;
    domeMat.opacity = THREE.MathUtils.damp(domeMat.opacity, targetDomeOp, 18, dt);
    hr.parryDome.scale.setScalar(1 + (1 - Math.min(1, this.heroParryAnim / 0.58)) * 0.25);

    // Hit flash & wobble on Hero
    if (this.heroHitFlash > 0) {
      this.heroHitFlash = Math.max(0, this.heroHitFlash - dt);
      const intensity = this.heroHitFlash / 0.25;
      for (const m of hr.hitFlashMaterials) {
        m.emissive.setRGB(intensity * 0.85, intensity * 0.18, intensity * 0.12);
      }
    } else {
      for (const m of hr.hitFlashMaterials) {
        m.emissive.setRGB(0, 0, 0);
      }
    }

    if (this.heroWobble > 0) {
      this.heroWobble = Math.max(0, this.heroWobble - dt);
      hr.root.rotation.z = Math.sin(t * 36) * this.heroWobble * 0.38;
    } else {
      hr.root.rotation.z = THREE.MathUtils.damp(hr.root.rotation.z, 0, 12, dt);
    }
  }

  private syncPositions() {
    const showEnemy = this.mode !== 'hero';
    this.enemyRig.root.visible = showEnemy;
    this.arena.enemyShadow.visible = showEnemy;
    this.enemyRig.root.position.copy(this.enemyPos);
    this.enemyRig.root.rotation.y = this.enemyYaw;

    this.arena.enemyShadow.position.set(this.enemyPos.x, 0.015, this.enemyPos.z);
    this.arena.enemyShadow.scale.setScalar(this.config.appearance.scale * 0.95);

    this.heroRig.root.position.copy(this.heroPos);
    this.heroRig.root.rotation.y = this.heroYaw;
    this.arena.heroShadow.position.set(this.heroPos.x, 0.015, this.heroPos.z);
    this.arena.heroShadow.scale.setScalar(this.heroConfig.scale * 0.75);

    this.overlayGroup.position.copy(this.enemyPos);
    this.overlayGroup.rotation.y = this.enemyYaw;
    this.overlayGroup.visible = showEnemy && this.config.ai.showOverlays;
  }

  private emitTelemetry(force: boolean) {
    if (!this.telemetryCallback) return;
    if (!force && this.elapsed - this.lastTelemetryTime < 0.14) return;
    this.lastTelemetryTime = this.elapsed;
    const dist = _v3.copy(this.heroPos).distanceTo(this.enemyPos);
    this.telemetryCallback({
      enemyHp: this.enemyHp,
      enemyMaxHp: this.config.stats.maxHp,
      enraged: this.isEnraged(),
      aiState: this.aiState,
      activeAttackName: this.activeAttack ? this.activeAttack.name : null,
      distanceToHero: Number(dist.toFixed(1)),
      heroHitsTaken: this.heroHitsTaken,
      lastDamageHearts: this.lastDamageHearts,
      playerDetected: this.playerDetected,
    });
  }

  private clearAllVfx() {
    this.endSkill();
    for (const fx of this.vfxList) {
      this.scene.remove(fx.mesh);
      fx.geometries.forEach((g) => g.dispose());
      fx.materials.forEach((m) => m.dispose());
    }
    this.vfxList = [];
  }

  public dispose() {
    this.clearTelegraph();
    this.clearAllVfx();
    this.scene.remove(this.overlayGroup);
    this.scene.remove(this.telegraphGroup);
    this.overlayGeometries.forEach((g) => g.dispose());
    this.overlayMaterials.forEach((m) => m.dispose());
  }
}
