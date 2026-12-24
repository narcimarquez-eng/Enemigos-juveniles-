# Instrucciones para una IA: elegir enemigos y ponerlos en un juego web

Esta carpeta tiene **166 enemigos 3D listos para Three.js** (70 realistas, 70 juveniles y 26 demonios salidos de animales), con esqueleto, animaciones y una habilidad especial con partículas. No hace falta generar ni modelar nada: elige, copia y usa.

## 1. Qué hay

| Archivo | Para qué |
|---|---|
| `fotos/hoja_realistas.jpg`, `fotos/hoja_juveniles.jpg`, `fotos/hoja_demonios.jpg` | Los 166 de un vistazo, con su `id` (en la hoja de demonios va sin el prefijo: `lobo` es `demonio_lobo`). **Empieza por aquí** si puedes ver imágenes |
| `fotos/habilidades_realistas.jpg`, `fotos/habilidades_juveniles.jpg`, `fotos/habilidades_demonios.jpg` | La habilidad especial de cada uno en pleno efecto |
| `fotos/<id>.jpg` | Foto de cada enemigo, hecha con el modelo Medio que usarás |
| `CATALOGO.md` | Tabla legible de los 166 |
| `catalogo.json` | Ficha completa de cada uno: medidas, stats, animaciones, archivos y habilidad |
| `glb/<id>_LOD1.glb` | Modelo Medio, unos 10.000 triángulos (hasta 18.000 en algún demonio). Realistas y demonios llevan texturas de color y relieve |
| `glb/<id>_LOD2.glb` | Modelo Móvil, de 2.300 a 5.000 triángulos |
| `enemigos.js` | Cargador: copias, animaciones, cambio de detalle y partículas |
| `efectos.js` | Dibuja las partículas de las habilidades |
| `galeria.html`, `galeria.js` | Galería 3D para ver, animar y descargar cualquiera |
| `index.html`, `horda.js` | Ejemplo completo que funciona |

## 2. Cómo elegir

Mira primero las hojas de fotos y luego confirma los datos en `catalogo.json`. Criterios:

1. **Un solo estilo por juego.** No mezcles `realista` y `juvenil` salvo que lo pida la persona: el acabado y las proporciones no casan. Los `demonio` sí combinan con los `realista`: son animales corrompidos y comparten escala de stats. En su ficha, `animal` dice de cuál salen, por si el juego tiene ese mismo animal en versión normal.
2. **Encaje con el mundo**: `elemento`, bioma y tono de la partida.
3. **Papeles distintos**, no diez variantes del mismo. Una base que funciona: 3 o 4 comunes, 1 a distancia, 1 rápido, 1 tanque, 1 o 2 minijefes y 1 jefe. Los rangos de menor a mayor: `Comun`, `Elite`, `Mini-Boss` y `Raid Boss` (en juveniles `Común`, `Élite`, `Minijefe` y `Jefe`). Usa `rango`, `comportamiento`, `stats` y `medidasM`.
4. **Siluetas distintas**: que se reconozcan de lejos. Combina bípedos, cuadrúpedos, voladores y tamaños.
5. **Habilidades distintas**: compara `habilidad.capas` y `alcanceVisualM` para no repetir el mismo efecto.
6. **Peso**: cada enemigo descarga sus dos GLB (`archivos.kb`). Para la primera pantalla, mejor entre 6 y 10 enemigos.

En la versión Móvil los realistas con pelo denso pierden mechones: decide por la foto, no por el nombre. Explica a la persona qué has elegido y por qué.

## 3. Cómo usarlos

Copia al juego `enemigos.js`, `efectos.js`, `catalogo.json` y, de `glb/`, solo los archivos de los elegidos. Mantén esa estructura: el cargador busca `catalogo.json` y `glb/` junto a él.

Necesita Three.js (probado con 0.180) y que `three` y `three/addons/` se puedan importar. Con Vite o similar basta `npm i three`; pon los archivos en `public/` o sirve la carpeta tal cual. Sin herramientas, usa el `importmap` de `index.html`. Siempre a través de un servidor web, nunca abriendo el HTML con doble clic.

```js
import { loadCatalog } from './enemigos.js';

const catalog = await loadCatalog();            // o loadCatalog('/ruta/catalogo.json')
const kind = await catalog.load('hrodulf');     // se descarga una sola vez

const e = kind.spawn();                         // tantas copias como quieras
e.root.position.set(3, 0, -2);
scene.add(e.root);
e.play('Walk');

// En cada fotograma, SIEMPRE, para cada enemigo:
e.update(dt, camera);                           // dt en segundos

// Al eliminarlo:
e.dispose();
```

Los modelos miran hacia **+Z**, con los pies en `y = 0` y medidas en metros. Mueve y gira `e.root`; no toques lo que hay dentro. Para que mire al jugador: `e.root.rotation.y = Math.atan2(dx, dz)`.

Las escenas necesitan luz: al menos una `DirectionalLight` y un entorno (`RoomEnvironment` sirve). Sin entorno, las armaduras metálicas se ven negras.

### Animaciones

| Nombre | Uso | Cómo |
|---|---|---|
| `Idle`, `Walk` | Reposo y avance | en bucle: `e.play('Walk')` |
| `Run` | Carrera, **solo demonios** (`velocidadMs` en la ficha) | en bucle |
| `Attack` | Ataque básico | `e.play('Attack', { once: true, then: 'Idle' })` |
| `Hit` | Recibe daño | `once`, `then: 'Idle'` |
| `Death` | Muere | `{ once: true }`, sin `then`: se queda en el suelo |
| `SpecialSkill` | Habilidad con partículas | `once`, `then: 'Idle'` |
| `JumpBite`, `StunCombo`, `Whirlwind` | Ataques extra, **solo realistas** | `once`, `then: 'Idle'` |

`e.duration` da los segundos de la animación actual. Pedir una que no existe lanza un error: consulta `animaciones` en la ficha.

## 4. Partículas de las habilidades

**Las partículas no están dentro del GLB**, porque el formato no las admite. Las dibuja `efectos.js` con los datos de `habilidad.capas`, y el cargador las lanza solo:

```js
e.onHit = (enemy) => { /* momento del impacto: aplica aquí el daño */ };
e.play('SpecialSkill', { once: true, then: 'Idle' });   // movimiento + partículas sincronizados
```

No escribas otro sistema de partículas para esto ni uses `SpecialSkill` sin efectos: el gesto solo no se entiende. El impacto ocurre al 42 % de la habilidad. `alcanceVisualM` es hasta dónde llega el efecto: úsalo como radio de daño. En los juveniles, `ataques` trae además daño, arco y recarga pensados para cada golpe.

Si falta rendimiento:

```js
import { settings } from './enemigos.js';
settings.maxEffects = 6;    // efectos a la vez en toda la escena (12 de serie)
settings.effects = false;   // sin partículas
```

### Crear o cambiar un efecto

Un efecto es una lista de capas. Cada capa: `k` tipo, `t` [inicio, fin] entre 0 y 1, `c` y `c2` colores, `r` alcance en metros, `h` altura, `w` anchura o grosor, `n` cantidad.

| `k` | Qué dibuja | Extras |
|---|---|---|
| `ring` | Ondas que se abren por el suelo | |
| `disc` | Dibujo en el suelo | `art`: `rune`, `pool` o `crack`; `h` lo adelanta delante del enemigo |
| `jet` | Chorro de partículas desde la boca | |
| `burst` | Explosión de partículas | |
| `rain` | Objetos que caen del cielo | `shape`; `lay: 'fan'` los lleva delante |
| `spikes` | Púas que brotan del suelo | `shape`; `lay`: `line`, `circle` o `fan` |
| `orbit` | Objetos que giran y salen disparados | `shape`; `lay: 'line'` los lanza en abanico |
| `vortex` | Remolino | `r` lo desplaza hacia delante |
| `beam` | Rayo continuo hacia delante | |
| `bolt` | Relámpagos | `lay`: `line` o `circle` caen del cielo; sin él, arcos desde el cuerpo |
| `dome` | Cúpula | |
| `wave` | Ondas de sonido o aire hacia delante | |

`shape`: `rock`, `ice`, `root`, `bone`, `leaf`, `bubble`, `gem`, `feather`.

```js
// Cambiar la habilidad de un enemigo antes de cargarlo
catalog.get('hrodulf').habilidad.capas = [
  { k: 'disc', t: [0.06, 1], c: '#ff8a2a', r: 2.6, art: 'rune' },
  { k: 'ring', t: [0.41, 0.8], c: '#ffb03a', c2: '#ff3a0a', r: 4, n: 3, w: 0.6 },
  { k: 'burst', t: [0.42, 0.92], c: '#ffd24a', c2: '#ff4a1c', r: 3, h: 1.6, n: 160 },
];
```

Pon el golpe fuerte a partir de `t = 0.42`, no pases de 5 capas y mantén `n` por debajo de 400 en partículas y de 30 en objetos. Para usar un efecto suelto (trampas, hechizos del jugador), mira la cabecera de `efectos.js`.

## 5. Cuidado con esto

- **Las stats no son comparables entre clases.** Los realistas y los demonios usan números de RPG (miles de puntos de vida) y los juveniles, escala de acción (vida en cientos, daño en corazones). Ajústalas al juego: no se han equilibrado jugando.
- `cuerpo` y `movimiento` son orientativos (la naga `ishara` figura como bípeda): manda la foto.
- Las partículas brillan sumando luz: sobre fondos muy claros casi no se ven. Mejor escenarios medios u oscuros.
- No clones `kind.files` ni `e.root` a mano: usa `spawn()`, que duplica bien el esqueleto.
- No cargues todos a la vez: son unos 160 MB. Un realista o un demonio pesa entre 1 y 1,9 MB sumando sus dos versiones; un juvenil, medio.
- Los demonios parten de los animales de animaJS (MIT): si los usas, incluye `LICENCIA-animaJS.txt` en los créditos del juego.
- El modelo Alto (20.000 triángulos) no está aquí. Se descarga desde las apps: [realistas](https://narcimarquez-eng.github.io/Enemigo-rpg/) y [juveniles](https://narcimarquez-eng.github.io/Enemigos-juveniles-/), en "Versión para juegos (.GLB)".

## 6. Antes de dar el trabajo por hecho

1. Abre el juego en un navegador y mira que no haya errores en la consola.
2. Comprueba cada enemigo elegido caminando, atacando, usando `SpecialSkill` (con partículas) y muriendo.
3. Mide los FPS con el máximo de enemigos que pueda haber en pantalla.
