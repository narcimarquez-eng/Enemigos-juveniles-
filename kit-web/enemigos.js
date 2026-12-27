// Cargador de enemigos para juegos web con Three.js.
//
//   import { loadCatalog } from './enemigos.js';
//   const catalog = await loadCatalog();              // fichas de todos los enemigos
//   const wolf = await catalog.load('hrodulf');       // descarga sus dos versiones
//   const e = wolf.spawn();  scene.add(e.root);
//   e.play('Walk');
//   e.play('SpecialSkill', { once: true, then: 'Idle' }); // movimiento y partículas a la vez
//   e.update(dt, camera);                             // en cada fotograma
//   e.dispose();                                      // al quitarlo de la escena
//
// Animaciones de todos: Idle, Walk, Attack, Hit, Death, SpecialSkill.
// Los realistas añaden JumpBite, StunCombo y Whirlwind; los demonios, Run; los juveniles
// pisables, Stomped (para plataformas: mira stompedBy y stomp más abajo).
//
// Los protagonistas (`catalog.heroes`) se cargan igual y traen 19 animaciones para el jugador.
//
// Todas las copias de un enemigo comparten malla y texturas. De cerca se ve la versión
// Medio (LOD1) y de lejos la Móvil (LOD2); al cambiar, la animación sigue por donde iba.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { SkillFx, SKILL_HIT } from './efectos.js';

/** Ajustes comunes. Baja maxEffects (o apaga effects) si el juego va justo en móviles. */
export const settings = { effects: true, maxEffects: 12 };
let activeEffects = 0;

const loader = new GLTFLoader();
// Las texturas se leen como imagen normal: funciona también en páginas que restringen fetch.
loader.register((parser) => {
  parser.textureLoader = new THREE.TextureLoader(parser.options.manager);
  return { name: 'texturas-como-imagen' };
});

/**
 * Lee catalogo.json. `enemies` y `heroes` son las fichas; `load(id)` descarga un personaje listo para usar.
 * Algunos personajes viven en otro repositorio (campo `repositorio`): se descargan de su web, sin hacer nada.
 * Si has copiado los GLB a tu juego, pasa `{ local: true }` y los buscará todos en `glb/`, junto al catálogo.
 */
export async function loadCatalog(url = new URL('catalogo.json', import.meta.url).href, { local = false } = {}) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`No se pudo leer ${url} (${res.status})`);
  const { enemigos, protagonistas = [], repositorios = {} } = await res.json(), todos = [...enemigos, ...protagonistas], base = new URL('.', new URL(url, location.href)).href, cache = new Map();
  return {
    enemies: enemigos,
    heroes: protagonistas,
    /** Dónde vive cada personaje: `repositories[ficha.repositorio]` da su GitHub y su web. */
    repositories: repositorios,
    get: (id) => todos.find((x) => x.id === id),
    /** `version: 'clasico'` carga el diseño anterior de los que lo conservan (campo `clasico` de la ficha). */
    load(id, { version = null, ...options } = {}) {
      let info = todos.find((x) => x.id === id);
      if (!info) return Promise.reject(new Error(`No existe el personaje ${id}`));
      if (version && !info[version]) return Promise.reject(new Error(`${id} no tiene versión ${version}`));
      const file = version ? `${id}_${version}` : id;
      if (!cache.has(file)) {
        if (version) {
          const { origen, ...rest } = info[version];
          info = { ...info, ...rest, habilidad: { ...info.habilidad, origen } };
        }
        const path = local ? `${base}glb/${file}` : new URL(info.archivos.medio, base).href.replace('_LOD1.glb', '');
        const job = loadEnemy(path, { skill: info.habilidad, info, ...options });
        cache.set(file, job);
        job.catch(() => cache.delete(file)); // permite reintentar si falló la red
      }
      return cache.get(file);
    },
  };
}

/** Carga un enemigo por su ruta. Sin `skill` (el campo habilidad de la ficha) no habrá partículas. */
export async function loadEnemy(path, { far = 9, levels = ['_LOD1.glb', '_LOD2.glb'], skill = null, info = null } = {}) {
  const files = await Promise.all(levels.map((suffix) => loader.loadAsync(path + suffix)));
  const kind = { files, far, skill, info, idle: [], clips: files[0].animations.map((c) => c.name) };
  return { ...kind, spawn: () => new Enemy(kind) };
}

const here = new THREE.Vector3(), eye = new THREE.Vector3(), size = new THREE.Vector3();

class Enemy {
  constructor(kind) {
    this.root = new THREE.Group();
    this.kind = kind;
    this.files = kind.files;
    this.far = kind.far;
    this.fx = null; // efecto en marcha
    this.onHit = null; // se llama en el momento del impacto de SpecialSkill: aplica ahí el daño
    this.forced = null; // 0 = siempre Medio, 1 = siempre Móvil, null = según la distancia
    this.bodies = [];
    this.level = -1;
    this.clip = 'Idle';
    this.time = Math.random() * 2; // para que un grupo no se mueva a la vez
    this.once = false;
    this.next = null;
    this.stomps = 0; // pisotones recibidos
    this.setLevel(this.files.length - 1);
  }

  /** Cambia de animación con un fundido corto. */
  play(name, { once = false, then = null } = {}) {
    if (name === this.clip && !once) return;
    const body = this.bodies[this.level], from = body.actions[this.clip], to = body.actions[name];
    if (!to) throw new Error(`Este personaje no tiene la animación ${name}`);
    this.clip = name; this.once = once; this.next = then; this.time = 0;
    to.reset().setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, once ? 1 : Infinity);
    to.clampWhenFinished = once;
    to.play();
    if (from && from !== to) from.crossFadeTo(to, 0.18, false);
    this.stopEffect();
    if (name === 'SpecialSkill') { this.hitDone = false; this.startEffect(); }
  }

  get duration() { return this.bodies[this.level].actions[this.clip].getClip().duration; }

  update(dt, camera) {
    let level = this.forced;
    if (level === null) {
      const d = eye.setFromMatrixPosition(camera.matrixWorld).distanceTo(this.root.getWorldPosition(here));
      // Margen de un 10 % para que no parpadee entre versiones justo en el límite
      level = d > this.far * (this.level === 1 ? 0.9 : 1.1) ? 1 : 0;
    }
    this.setLevel(Math.min(level, this.files.length - 1));
    this.time += dt;
    this.bodies[this.level].mixer.update(dt);
    if (this.clip === 'SpecialSkill') {
      const u = this.time / this.duration;
      if (this.fx) { if (u < 1) this.fx.update(u); else this.stopEffect(); }
      if (!this.hitDone && u >= SKILL_HIT) { this.hitDone = true; this.onHit?.(this); }
    }
    if (this.once && this.next && this.time >= this.duration - 0.18) this.play(this.next);
  }

  /**
   * ¿El jugador le está cayendo encima? `feet` es la posición de sus pies en el mundo (THREE.Vector3),
   * `velocityY` su velocidad vertical (negativa al caer) y `radius` lo ancho que es. Solo para `info.pisable`.
   */
  stompedBy(feet, velocityY, radius = 0.25) {
    const p = this.kind.info?.pisable;
    if (!p || velocityY >= 0 || this.squashed || this.clip === 'Death' || (this.clip === 'Stomped' && this.time < 0.2)) return false;
    this.root.getWorldPosition(here); const s = this.root.getWorldScale(size), top = here.y + p.alturaM * s.y;
    // Vale desde la mitad del cuerpo hacia arriba: así no se escapa ninguno en una caída rápida
    return feet.y <= top + 0.05 && feet.y >= top - p.alturaM * s.y * 0.5 && Math.hypot(feet.x - here.x, feet.z - here.z) <= p.radioM * s.x + radius;
  }

  /** Lo pisa. Devuelve `{ rebound, defeated }`: la velocidad vertical para el jugador (m/s) y si ha caído. */
  stomp() {
    const p = this.kind.info?.pisable;
    if (!p) throw new Error('Este enemigo no es pisable');
    const defeated = ++this.stomps >= p.golpes;
    this.squashed = defeated; // vencido: se queda aplastado hasta que lo quites con dispose()
    this.play('Stomped', { once: true, then: defeated ? null : 'Idle' });
    return { rebound: p.reboteMs, defeated };
  }

  /** Los efectos se reutilizan entre copias: crearlos es lo caro, moverlos no. */
  startEffect() {
    const { skill, idle } = this.kind;
    if (!skill || !settings.effects || activeEffects >= settings.maxEffects) return;
    this.fx = idle.pop() ?? new SkillFx({ layers: skill.capas }, new THREE.Vector3(...skill.origen));
    this.fx.group.scale.setScalar(skill.escala);
    this.root.add(this.fx.group);
    activeEffects++;
  }

  stopEffect() {
    if (!this.fx) return;
    this.fx.update(-1);
    this.fx.group.removeFromParent();
    this.kind.idle.push(this.fx);
    this.fx = null;
    activeEffects--;
  }

  setLevel(level) {
    if (level === this.level) return;
    if (this.level >= 0) this.root.remove(this.bodies[this.level].scene);
    let body = this.bodies[level];
    if (!body) {
      const scene = clone(this.files[level].scene), mixer = new THREE.AnimationMixer(scene), actions = {};
      for (const c of this.files[level].animations) actions[c.name] = mixer.clipAction(c);
      body = this.bodies[level] = { scene, mixer, actions };
    }
    this.level = level;
    body.mixer.stopAllAction();
    const a = body.actions[this.clip].reset().setLoop(this.once ? THREE.LoopOnce : THREE.LoopRepeat, this.once ? 1 : Infinity);
    a.clampWhenFinished = this.once;
    a.play();
    const length = a.getClip().duration;
    a.time = this.once ? Math.min(this.time, length) : this.time % length;
    this.root.add(body.scene);
  }

  dispose() {
    this.stopEffect();
    this.root.removeFromParent();
    for (const b of this.bodies) if (b) {
      b.mixer.stopAllAction();
      b.scene.traverse((o) => { if (o.isSkinnedMesh) o.skeleton.dispose(); });
    }
  }
}
