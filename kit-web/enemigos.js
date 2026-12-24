// Cargador de enemigos para juegos web con Three.js.
//
//   import { loadEnemy } from './enemigos.js';
//   const wolf = await loadEnemy('glb/hrodulf');      // usa hrodulf_LOD1.glb y hrodulf_LOD2.glb
//   const e = wolf.spawn();  scene.add(e.root);
//   e.play('Walk');                                   // Idle, Walk, Attack, Hit, Death, SpecialSkill
//   e.play('SpecialSkill', { once: true, then: 'Idle' });
//   e.update(dt, camera);                             // en cada fotograma
//   e.dispose();                                      // al quitarlo de la escena
//
// Todas las copias de un enemigo comparten malla y texturas. De cerca se ve la versión
// Medio (LOD1) y de lejos la Móvil (LOD2); al cambiar, la animación sigue por donde iba.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';

const loader = new GLTFLoader();
// Las texturas se leen como imagen normal: funciona también en páginas que restringen fetch.
loader.register((parser) => {
  parser.textureLoader = new THREE.TextureLoader(parser.options.manager);
  return { name: 'texturas-como-imagen' };
});

/** Carga un enemigo una sola vez. Después, spawn() crea tantas copias como quieras. */
export async function loadEnemy(path, { far = 9, levels = ['_LOD1.glb', '_LOD2.glb'] } = {}) {
  const files = await Promise.all(levels.map((suffix) => loader.loadAsync(path + suffix)));
  return { files, clips: files[0].animations.map((c) => c.name), spawn: () => new Enemy(files, far) };
}

const here = new THREE.Vector3(), eye = new THREE.Vector3();

class Enemy {
  constructor(files, far) {
    this.root = new THREE.Group();
    this.files = files;
    this.far = far;
    this.forced = null; // 0 = siempre Medio, 1 = siempre Móvil, null = según la distancia
    this.bodies = [];
    this.level = -1;
    this.clip = 'Idle';
    this.time = Math.random() * 2; // para que un grupo no se mueva a la vez
    this.once = false;
    this.next = null;
    this.setLevel(files.length - 1);
  }

  /** Cambia de animación con un fundido corto. */
  play(name, { once = false, then = null } = {}) {
    if (name === this.clip && !once) return;
    const body = this.bodies[this.level], from = body.actions[this.clip], to = body.actions[name];
    if (!to) throw new Error(`Este enemigo no tiene la animación ${name}`);
    this.clip = name; this.once = once; this.next = then; this.time = 0;
    to.reset().setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, once ? 1 : Infinity);
    to.clampWhenFinished = once;
    to.play();
    if (from && from !== to) from.crossFadeTo(to, 0.18, false);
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
    if (this.once && this.next && this.time >= this.duration - 0.18) this.play(this.next);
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
    this.root.removeFromParent();
    for (const b of this.bodies) if (b) {
      b.mixer.stopAllAction();
      b.scene.traverse((o) => { if (o.isSkinnedMesh) o.skeleton.dispose(); });
    }
  }
}
