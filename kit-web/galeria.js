// Galería: elige una clase, mira el modelo en 3D, prueba sus animaciones y descárgalo.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { loadCatalog } from './enemigos.js';

const $ = (id) => document.getElementById(id), stage = $('stage'), say = (t) => { $('note').textContent = t; $('note').hidden = !t; };
const CLASES = [['', 'Todos'], ['realista', 'Realistas'], ['juvenil', 'Juveniles'], ['demonio', 'Demonios'], ['pisable', 'Pisables'], ['protagonista', 'Protagonistas']], es = (e, c) => !c || e.clase === c || (c === 'pisable' && !!e.pisable);
const GESTO = { Idle: 'Quieto', Walk: 'Andar', Run: 'Correr', Attack: 'Atacar', Hit: 'Recibir golpe', Death: 'Morir', Stomped: 'Pisotón', SpecialSkill: 'Habilidad', JumpBite: 'Salto con mordisco', StunCombo: 'Combo', Whirlwind: 'Torbellino', Jump: 'Saltar', Fall: 'Caer', Land: 'Aterrizar', DoubleJump: 'Doble salto', Dash: 'Esquivar', Crouch: 'Agacharse', Climb: 'Trepar', Attack2: 'Ataque 2', Attack3: 'Ataque 3', Block: 'Cubrirse', Victory: 'Victoria', Interact: 'Interactuar' }, BUCLE = ['Idle', 'Walk', 'Run', 'Fall', 'Crouch', 'Climb', 'Block'];
const RANGO = { Comun: 'Común', Elite: 'Élite', 'Mini-Boss': 'Minijefe', 'Raid Boss': 'Jefe' }, JUEGO = { rol: 'Juego de rol', plataformas: 'Plataformas' }, rango = (e) => JUEGO[e.juego] ?? RANGO[e.rango] ?? e.rango;
const ELEM = { physical: 'Físico', fire: 'Fuego', ice: 'Hielo', lightning: 'Rayo', shadow: 'Sombra' }, elem = (e) => ELEM[e.elemento] ?? e.elemento;
const plano = (t) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

async function start() {
  const catalog = await loadCatalog(), todos = [...catalog.enemies, ...catalog.heroes], renderer = new THREE.WebGLRenderer({ antialias: true }), scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(34, 1, 0.05, 100), controls = new OrbitControls(camera, renderer.domElement);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; stage.prepend(renderer.domElement);
  scene.background = new THREE.Color('#5d6673'); scene.fog = new THREE.Fog('#5d6673', 16, 40); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55;
  const sun = new THREE.DirectionalLight('#fff2e0', 2.8); sun.position.set(4, 7, 6); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); sun.shadow.bias = -0.0008; Object.assign(sun.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5 }); scene.add(sun);
  const rim = new THREE.DirectionalLight('#8ab0ff', 1.4); rim.position.set(-5, 4, -6); scene.add(rim);
  const ground = new THREE.Mesh(new THREE.CircleGeometry(40, 48).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#4a4c54', roughness: 0.95 })); ground.receiveShadow = true; scene.add(ground);
  controls.enableDamping = true; controls.maxPolarAngle = 1.55; controls.minDistance = 1; controls.maxDistance = 16;
  new ResizeObserver(() => { const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return; renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(w, h); camera.aspect = w / h; camera.fov = w < h ? 46 : 34; camera.updateProjectionMatrix(); }).observe(stage);

  let clase = new URLSearchParams(location.search).get('clase') ?? '', actual = null, pide = 0;
  const marca = (n) => $('anims').querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.a === n)));
  const pinta = () => {
    const q = plano($('busca').value), l = todos.filter((e) => es(e, clase) && plano(`${e.nombre} ${elem(e)} ${rango(e)} ${e.animal ?? ''}`).includes(q));
    $('clases').querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.c === clase)));
    $('lista').replaceChildren(...l.map((e) => { const li = document.createElement('li'), b = document.createElement('button'), i = new Image(), s = document.createElement('span'); i.loading = 'lazy'; i.alt = ''; i.src = e.archivos.foto; s.textContent = e.nombre.split(',')[0]; b.append(i, s); b.dataset.id = e.id; b.setAttribute('aria-pressed', String(actual?.info.id === e.id)); b.onclick = () => abre(e.id); li.append(b); return li; }));
    if (!l.length) { const li = document.createElement('li'); li.textContent = 'Ninguno coincide. Prueba con otra palabra.'; $('lista').append(li); }
  };
  const abre = async (id, version = null) => {
    const turno = ++pide, ficha = catalog.get(id), info = version ? { ...ficha, ...ficha[version] } : ficha, h = info.medidasM; say(`Cargando ${info.nombre.split(',')[0]}…`);
    let kind; try { kind = await catalog.load(id, { version, far: 1e3 }); } catch (e) { console.error(e); if (turno === pide) say('No se pudo descargar. Tócalo otra vez para reintentar.'); return; }
    if (turno !== pide) return; say('');
    actual?.e.dispose(); const e = kind.spawn(); e.forced = 0; e.update(0, camera); e.root.traverse((m) => { if (m.isMesh) { m.castShadow = !/fuego/.test(m.name); } }); scene.add(e.root); actual = { e, info };
    const k = Math.max(h.alto, Math.hypot(h.ancho, h.fondo) * 0.8); controls.target.set(0, h.alto * 0.48, 0); camera.position.set(k * 1.3, h.alto * 0.48 + k * 0.4, k * 2);
    $('ficha').hidden = false; $('nombre').textContent = info.nombre; $('datos').textContent = `${info.titulo ? info.titulo + '. ' : ''}${rango(info)} · ${elem(info)} · ${h.alto} m de alto${info.pisable ? ` · se vence con ${info.pisable.golpes} ${info.pisable.golpes > 1 ? 'pisotones' : 'pisotón'}` : ''}`; $('skill').textContent = `${info.habilidad.nombre}: ${info.habilidad.descripcion}`; const casa = catalog.repositories[ficha.repositorio]; $('donde').hidden = !casa; if (casa) { $('donde').href = casa.github; $('donde').textContent = `Está en: ${ficha.repositorio}`; }
    $('disenos').hidden = !ficha.clasico; $('disenos').replaceChildren(...[[null, 'Diseño Blender'], ['clasico', 'Diseño clásico']].map(([v, t]) => { const b = document.createElement('button'); b.textContent = t; b.setAttribute('aria-pressed', String(v === version)); b.onclick = () => abre(id, v); return b; }));
    $('anims').replaceChildren(...info.animaciones.map((a) => { const b = document.createElement('button'); b.textContent = GESTO[a] ?? a; b.dataset.a = a; b.onclick = () => { e.play(a, BUCLE.includes(a) ? {} : { once: true, then: a === 'Death' ? null : 'Idle' }); marca(a); }; return b; })); marca('Idle');
    [['d1', 'medio', 'Medio', 0], ['d2', 'movil', 'Móvil', 1]].forEach(([d, f, t, i]) => { $(d).href = info.archivos[f]; $(d).textContent = `Descargar ${t} (${info.archivos.kb[i]} KB)`; });
    $('lista').querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.id === id)));
  };
  $('clases').append(...CLASES.map(([c, t]) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.c = c; b.textContent = `${t} ${todos.filter((e) => es(e, c)).length}`; b.onclick = () => { clase = c; pinta(); }; return b; }));
  $('busca').oninput = pinta; pinta(); abre(new URLSearchParams(location.search).get('id') ?? (todos.find((e) => es(e, clase)) ?? todos[0]).id);
  let last = performance.now();
  renderer.setAnimationLoop(() => { const now = performance.now(), dt = Math.min((now - last) / 1000, 0.1); last = now; if (actual) { const antes = actual.e.clip; actual.e.update(dt, camera); if (actual.e.clip !== antes) marca(actual.e.clip); } controls.update(); renderer.render(scene, camera); });
}
start().catch((e) => { console.error(e); say('No se pudo iniciar la galería 3D en este navegador. Recarga la página para intentarlo de nuevo.'); });
