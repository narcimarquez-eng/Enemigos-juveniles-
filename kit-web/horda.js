import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { loadCatalog, settings } from './enemigos.js';

const KINDS = ['hrodulf', 'leonzo', 'asteron', 'bandu', 'tharrox', 'zumbi', 'demonio_lobo', 'medusina', 'demonio_caballo', 'tornilin', 'demonio_cabra', 'rexito'];
const STEPS = [10, 25, 50, 100], EDGE = 13, CENTER = 2.6;
const $ = (id) => document.getElementById(id), stage = $('stage'), say = (t) => { $('note').textContent = t; $('note').hidden = !t; };
const num = (n) => Math.round(n).toLocaleString('es');

async function start() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  stage.prepend(renderer.domElement);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#7cc4c0');
  scene.fog = new THREE.Fog('#7cc4c0', 20, 42);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.55;
  const sun = new THREE.DirectionalLight('#fff0d6', 2.8); sun.position.set(4, 8, 5); scene.add(sun);
  const ground = new THREE.Mesh(new THREE.CircleGeometry(60, 48).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#1f6663', roughness: 1 })); scene.add(ground);
  const ring = new THREE.Mesh(new THREE.RingGeometry(1.5, 1.62, 64).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ffd23f' })); ring.position.y = 0.01; scene.add(ring);
  const shadowGeo = new THREE.CircleGeometry(0.62, 24).rotateX(-Math.PI / 2), shadowMat = new THREE.MeshBasicMaterial({ color: '#0b2b2a', transparent: true, opacity: 0.45, depthWrite: false });
  const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 80), controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.enablePan = false; controls.minDistance = 5; controls.maxDistance = 24; controls.maxPolarAngle = 1.45; controls.target.set(0, 0.9, 0);
  const resize = () => {
    const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5)); renderer.setSize(w, h); camera.aspect = w / h; camera.fov = w < h ? 58 : 42; camera.updateProjectionMatrix();
  };
  new ResizeObserver(resize).observe(stage); resize(); camera.position.set(0, 8, 15);

  const catalog = await loadCatalog();
  let ready = 0; say(`Cargando enemigos: 0 de ${KINDS.length}`);
  const kinds = await Promise.all(KINDS.map(async (k) => { const e = await catalog.load(k, { far: 13 }); say(`Cargando enemigos: ${++ready} de ${KINDS.length}`); return e; }));
  say('');

  const horde = []; let forced = null, seq = 0;
  const place = (m) => { const a = seq++ * 2.39996; m.angle = a; m.dist = CENTER + 0.6 + ((seq * 0.618) % 1) * (EDGE - CENTER); m.stop = CENTER + (seq % 5) * 0.75; m.speed = 0.55 + (seq % 7) * 0.06; m.wait = 0; m.dead = 0; m.busy = 0; };
  const setCount = (n) => {
    while (horde.length > n) { const m = horde.pop(); m.e.dispose(); m.shadow.removeFromParent(); }
    while (horde.length < n) {
      const e = kinds[horde.length % kinds.length].spawn(), m = { e, shadow: new THREE.Mesh(shadowGeo, shadowMat) };
      place(m); m.shadow.position.y = 0.012; e.forced = forced; e.play('Walk'); scene.add(e.root, m.shadow); horde.push(m);
    }
    document.querySelectorAll('[data-n]').forEach((b) => b.setAttribute('aria-pressed', String(+b.dataset.n === n)));
  };
  const step = (m, dt) => {
    const { e } = m;
    if (m.dead) { m.dead -= dt; if (m.dead <= 0) { place(m); m.dist = EDGE; e.play('Walk'); } }
    else if (m.busy > 0) m.busy -= dt;
    else if (m.dist > m.stop) { m.dist -= m.speed * dt; e.play('Walk'); }
    else if ((m.wait -= dt) <= 0) {
      const skill = Math.random() < 0.25; e.play(skill ? 'SpecialSkill' : 'Attack', { once: true, then: 'Idle' });
      m.busy = e.duration; m.wait = 0.6 + Math.random() * 2;
    }
    e.root.position.set(Math.sin(m.angle) * m.dist, 0, Math.cos(m.angle) * m.dist);
    e.root.rotation.y = m.angle + Math.PI;
    m.shadow.position.x = e.root.position.x; m.shadow.position.z = e.root.position.z;
    e.update(dt, camera);
  };

  // Un toque derrota al enemigo más cercano al dedo; arrastrar solo gira la cámara
  let down = null, beaten = 0; const p = new THREE.Vector3();
  renderer.domElement.addEventListener('pointerdown', (ev) => { down = [ev.clientX, ev.clientY]; });
  renderer.domElement.addEventListener('pointerup', (ev) => {
    if (!down || Math.hypot(ev.clientX - down[0], ev.clientY - down[1]) > 8) return;
    const r = renderer.domElement.getBoundingClientRect(); let best = null, near = 70;
    for (const m of horde) {
      if (m.dead) continue;
      p.copy(m.e.root.position).setY(0.9).project(camera); if (p.z > 1) continue;
      const d = Math.hypot((p.x + 1) / 2 * r.width - (ev.clientX - r.left), (1 - p.y) / 2 * r.height - (ev.clientY - r.top));
      if (d < near) { near = d; best = m; }
    }
    if (best) { best.e.play('Death', { once: true }); best.dead = best.e.duration + 1; beaten++; if (!test) $('result').textContent = `Derrotados: ${beaten}`; }
  });

  // Medición: sube de 10 a 100 enemigos y se queda con el mayor grupo que va fluido
  let test = null;
  const stopTest = () => { test = null; $('test').textContent = 'Medir este navegador'; };
  $('test').addEventListener('click', () => {
    if (test) { stopTest(); $('result').textContent = 'Medición cancelada.'; return; }
    test = { i: 0, t: -1, frames: 0, out: [] }; setCount(STEPS[0]); $('test').textContent = 'Cancelar medición'; $('result').textContent = `Midiendo con ${STEPS[0]} enemigos…`;
  });
  const measure = (dt) => {
    test.t += dt; if (test.t <= 0) return; test.frames++;
    if (test.t < 3) return;
    test.out.push([STEPS[test.i], Math.round(test.frames / test.t)]);
    if (++test.i < STEPS.length) { test.t = -1; test.frames = 0; setCount(STEPS[test.i]); $('result').textContent = `Midiendo con ${STEPS[test.i]} enemigos…`; return; }
    const good = test.out.filter(([, f]) => f >= 50), ok = good.length ? `Fluido hasta con ${good[good.length - 1][0]} enemigos.` : 'No llega a 50 FPS ni con 10 enemigos.';
    $('result').textContent = `${ok} ${test.out.map(([n, f]) => `${n}: ${f} FPS`).join(', ')}.`; stopTest();
  };
  document.querySelectorAll('[data-n]').forEach((b) => b.addEventListener('click', () => { if (test) { stopTest(); $('result').textContent = ''; } setCount(+b.dataset.n); }));
  document.querySelectorAll('[data-l]').forEach((b) => b.addEventListener('click', () => {
    forced = b.dataset.l === '' ? null : +b.dataset.l; for (const m of horde) m.e.forced = forced;
    document.querySelectorAll('[data-l]').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
  }));

  $('fx').addEventListener('click', () => { settings.effects = !settings.effects; $('fx').setAttribute('aria-pressed', String(settings.effects)); });

  setCount(25);
  let last = performance.now(), frames = 0, since = last;
  renderer.setAnimationLoop(() => {
    const now = performance.now(), real = (now - last) / 1000, dt = Math.min(real, 0.1); last = now;
    if (test) { if (real > 1) test.t = -1, test.frames = 0; else measure(real); } // si la pestaña se oculta, repite el tramo
    for (const m of horde) step(m, dt);
    controls.update(); renderer.render(scene, camera); frames++;
    if (now - since > 500) {
      $('fps').textContent = num(frames * 1000 / (now - since)); $('tris').textContent = num(renderer.info.render.triangles); $('draws').textContent = num(renderer.info.render.calls);
      frames = 0; since = now; document.documentElement.dataset.ready = '1';
    }
  });
}
start().catch((e) => { console.error(e); say('No se pudo iniciar la prueba 3D en este navegador. Recarga la página para intentarlo de nuevo.'); });
