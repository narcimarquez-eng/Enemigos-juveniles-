# Instrucciones para una IA: elegir enemigos y protagonista y ponerlos en un juego web

> **Los 100 demonios están en otro repositorio:** [`enemigos-demonios`](https://github.com/narcimarquez-eng/enemigos-demonios) ([sus instrucciones](https://github.com/narcimarquez-eng/enemigos-demonios/blob/main/AGENTS.md)). Ve allí si el juego necesita bestias infernales, animales corrompidos, aves o reptiles demoníacos. `catalogo.json`, `CATALOGO.md` y la galería siguen listando a **todos** (300 enemigos y 35 protagonistas): el campo `repositorio` (columna «Dónde») dice en cuál vive cada uno.

Esta carpeta tiene **300 enemigos 3D listos para Three.js** (100 realistas, 100 juveniles y 100 demonios salidos de animales), con esqueleto, animaciones y una habilidad especial con partículas. También trae **35 protagonistas** para que los maneje el jugador (sección 6). No hace falta generar ni modelar nada: elige, copia y usa.

## 1. Qué hay

| Archivo | Para qué |
|---|---|
| `fotos/hoja_realistas.jpg`, `fotos/hoja_juveniles.jpg`, `fotos/hoja_demonios.jpg` | Los 300 de un vistazo, con su `id` (en la hoja de demonios va sin el prefijo: `lobo` es `demonio_lobo`). **Empieza por aquí** si puedes ver imágenes |
| `fotos/habilidades_realistas.jpg`, `fotos/habilidades_juveniles.jpg`, `fotos/habilidades_demonios.jpg` | La habilidad especial de cada uno en pleno efecto |
| `fotos/hoja_protagonistas.jpg`, `fotos/habilidades_protagonistas.jpg` | Los 35 protagonistas y sus habilidades |
| `fotos/<id>.jpg` | Foto de cada enemigo, hecha con el modelo Medio que usarás |
| `CATALOGO.md` | Tabla legible de los 300 |
| `catalogo.json` | Ficha completa de cada uno: medidas, stats, animaciones, archivos y habilidad |
| `glb/<id>_LOD1.glb` | Modelo Medio, unos 10.000 triángulos (hasta 18.000 en algún demonio y 24.000 en los personajes hechos con Blender). Realistas y demonios llevan texturas de color y relieve |
| `glb/<id>_LOD2.glb` | Modelo Móvil, de 2.300 a 5.500 triángulos (hasta 10.400 en `nocturna`, `cerbax`, `magmor`, `esthenya`, `azgaroth`, `umbra`, `ferrum`, `nerthul`, `oldrun`) |
| `glb/<id>_clasico_LOD1.glb` y `_LOD2.glb`, `fotos/<id>_clasico.jpg` | Diseño anterior de los que llevan `clasico` en su ficha, con sus medidas y pesos |
| `enemigos.js` | Cargador: copias, animaciones, cambio de detalle y partículas |
| `efectos.js` | Dibuja las partículas de las habilidades |
| `galeria.html`, `galeria.js` | Galería 3D para ver, animar y descargar cualquiera |
| `index.html`, `horda.js` | Ejemplo completo que funciona |

## 2. Cómo elegir

Mira primero las hojas de fotos y luego confirma los datos en `catalogo.json`. Criterios:

1. **Un solo estilo por juego.** No mezcles `realista` y `juvenil` salvo que lo pida la persona: el acabado y las proporciones no casan. Los `demonio` sí combinan con los `realista`: son animales corrompidos y comparten escala de stats. En su ficha, `animal` dice de cuál salen, por si el juego tiene ese mismo animal en versión normal.
   **¿Es un juego de plataformas?** Elige entre los 30 juveniles con `pisable` en su ficha: están hechos para saltarles encima (sección 5).
2. **Encaje con el mundo**: `elemento`, bioma y tono de la partida.
3. **Papeles distintos**, no diez variantes del mismo. Una base que funciona: 3 o 4 comunes, 1 a distancia, 1 rápido, 1 tanque, 1 o 2 minijefes y 1 jefe. Los rangos de menor a mayor: `Comun`, `Elite`, `Mini-Boss` y `Raid Boss` (en juveniles `Común`, `Élite`, `Minijefe` y `Jefe`). Usa `rango`, `comportamiento`, `stats` y `medidasM`.
4. **Siluetas distintas**: que se reconozcan de lejos. Combina bípedos, cuadrúpedos, voladores y tamaños. Las 14 aves y el murciélago con `vuela: true` van siempre por el aire.
5. **Habilidades distintas**: compara `habilidad.capas` y `alcanceVisualM` para no repetir el mismo efecto.
6. **Acabado**: los 100 realistas están rehechos con Blender (`blender: true` en su ficha) y son los de mejor aspecto de cerca: 18 humanos, 35 criaturas (los que no andan como una persona: `kharzul` león, `sabrak` tigre, `umbra` pantera, `bjornheim` oso, `zhirra` hiena, `cerbax` sabueso infernal, `tharrox` rinoceronte, `mammorak` mamut, `tatankar` bisonte, `hapur` hipopótamo, `nocturna` corcel, `grumm` erizo, `grondar` tortuga, `ankor` anquilosaurio, `kragor` ceratópsido, `skarn` lagarto, `drakmor` basilisco, `zekko` camaleón, `tengri` pangolín, `skirr` raptor, `tyrakh` tiranosaurio, `gastor` ave del terror, `aelyon` grifo, `vulkaryx` dragón, `manthrax` mantícora, `chimaeron` quimera, `hydrax` hidra, `kronvar` centauro, `velkara` araña, `ankrath` escorpión, `karkinos` cangrejo, `formik` hormiga, `vespara` avispa, `sthenos` ciempiés, `arakhne` mujer araña) y 47 monstruos (`oldrun` ent, `ishara` naga, `esthenya` gorgona, `celaeno` arpía, `xylith` mantis, `kheprion` escarabajo, `selenyx` polilla, `strigor` murciélago, `rakshan` simio de cuatro brazos, `megath` perezoso, `sporul` micónido, `dionae` planta carnívora, `cryon` gólem de hielo, `ferrum` gólem de forja, `magmor` coloso de lava, `brontes` cíclope, `drogath` orco, `shuten` oni, `osric` rey esqueleto, `ulfgrim` hombre morsa, `bragg` trol, `silvan` sátiro, `ocelotl` guerrero jaguar, `anhur` chacal, `horakh` halcón, `karasu` tengu, `nekhemet` momia, `xul_thaar` azotamentes, `airavan` elefante, `varn` tiburón, `thalor` tritón, `hrogar` jabalí, `harrow` espantapájaros, `nivareth` espectro, `zahrakan` cobra, `gorvak` ogro, `asteron` minotauro, `hrodulf` licántropo, `mordek` gárgola, `sorrel` necrófago, `sobekar` cocodrilo, `nerthul` horror abisal, `umgorr` yeti, `glopp` sapo, `skrit` rata, `hollow` wendigo y `azgaroth` demonio). Los 100 juveniles también están rehechos con Blender, con caras, ropa y complementos mucho más trabajados que antes: usa en un mismo juego o todos los de Blender o todos los clásicos, sin mezclarlos. Reserva los realistas para jefes, minijefes y combates con la cámara próxima: pesan más que el resto. Su diseño anterior, más ligero, sigue disponible (campo `clasico`): `catalog.load('leonid', { version: 'clasico' })`.
7. **Peso**: cada enemigo descarga sus dos GLB (`archivos.kb`). Para la primera pantalla, mejor entre 6 y 10 enemigos.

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

### Personajes de los dos repositorios en el mismo juego

Con el `catalogo.json` de cualquiera de los dos, `catalog.load(id)` ya descarga cada personaje de donde esté, por internet. Para que el juego lleve sus propios archivos (recomendado al publicarlo), copia los GLB elegidos de ambos repositorios a una sola carpeta `glb/` y carga el catálogo así:

```js
const catalog = await loadCatalog(undefined, { local: true });   // busca todos en glb/, junto a catalogo.json
```

### Animaciones

| Nombre | Uso | Cómo |
|---|---|---|
| `Idle`, `Walk` | Reposo y avance | en bucle: `e.play('Walk')` |
| `Run` | Carrera, **solo demonios** (`velocidadMs` en la ficha) | en bucle |
| `Attack` | Ataque básico | `e.play('Attack', { once: true, then: 'Idle' })` |
| `Hit` | Recibe daño | `once`, `then: 'Idle'` |
| `Death` | Muere | `{ once: true }`, sin `then`: se queda en el suelo |
| `SpecialSkill` | Habilidad con partículas | `once`, `then: 'Idle'` |
| `Stomped` | Lo pisan, **solo juveniles pisables** | con `e.stomp()`, no a mano |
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

`shape`: `rock`, `ice`, `root`, `bone`, `leaf`, `bubble`, `gem`, `feather`, `arrow`.

```js
// Cambiar la habilidad de un enemigo antes de cargarlo
catalog.get('hrodulf').habilidad.capas = [
  { k: 'disc', t: [0.06, 1], c: '#ff8a2a', r: 2.6, art: 'rune' },
  { k: 'ring', t: [0.41, 0.8], c: '#ffb03a', c2: '#ff3a0a', r: 4, n: 3, w: 0.6 },
  { k: 'burst', t: [0.42, 0.92], c: '#ffd24a', c2: '#ff4a1c', r: 3, h: 1.6, n: 160 },
];
```

Pon el golpe fuerte a partir de `t = 0.42`, no pases de 5 capas y mantén `n` por debajo de 400 en partículas y de 30 en objetos. Para usar un efecto suelto (trampas, hechizos del jugador), mira la cabecera de `efectos.js`.

## 5. Juegos de plataformas: enemigos pisables

30 juveniles llevan `pisable` en su ficha. Son bajos, anchos y sin pinchos por arriba:

| Campo | Qué es |
|---|---|
| `golpes` | Pisotones que aguanta (de 1 a 3) |
| `reboteMs` | Velocidad vertical con la que sale el jugador, en m/s, pensada para una gravedad de unos 20 m/s² |
| `efecto` | `aplasta`, `caparazon` (se esconde), `trampolin` (rebote alto), `rompe` o `estalla` |
| `alturaM`, `radioM` | Dónde se le pisa: altura de la coronilla y radio útil |

```js
const pisables = catalog.enemies.filter((x) => x.pisable);

// En cada fotograma, después de mover al jugador. `feet` son sus pies en el mundo.
if (e.stompedBy(feet, player.velocityY)) {        // cae sobre él, no lo toca de lado
  const { rebound, defeated } = e.stomp();        // anima el pisotón y cuenta los golpes
  player.velocityY = rebound;                     // ¡no olvides el rebote!
  if (defeated) setTimeout(() => e.dispose(), 900); // se queda aplastado hasta que lo quitas
}
```

Comprueba el pisotón **antes** que el daño por contacto: si se cumple, en ese fotograma el jugador no recibe daño. Mientras `e.squashed` sea verdadero, el enemigo ya está vencido: no lo muevas ni dejes que haga daño. Para jugadores que se mueven muy rápido, sube el tercer parámetro de `stompedBy` (el radio del jugador, 0.25 m de serie).

Reparte los efectos por el nivel: `trampolin` para llegar a sitios altos, `aplasta` para los comunes, y `rompe` o `caparazon` con varios golpes para los que cierran el paso. Los otros 70 juveniles no tienen `pisable`: atácalos de otra forma.

## 6. Protagonistas

35 personajes para el jugador, hechos con Blender: 8 humanos, 13 animales y 14 inventados (farol, robot, reloj, tetera, radiocasete, piñata, gólem…). Casan con los `juvenil`. **No están en `catalog.enemies`**, sino en `catalog.heroes` (lista `protagonistas` de `catalogo.json`), para que no salgan por error en una horda.

En su ficha, `juego` dice para qué se pensó cada uno (`rol` o `plataformas`), aunque todos traen las mismas animaciones y sirven para ambos. `arma` dice lo que lleva y **sus golpes van con ella**: `nara` tensa el arco y suelta la flecha, `kai` lanza los bumeranes y los recoge, `vera` chasquea el látigo, `riff` toca la guitarra en su especial... Con proyectil: `nara` (arco), `ulula` (ballesta), `pincho` (lanzapúas), `nuez` (tirachinas), `confi` (cañón), `luna`, `boleta` y `tila` (orbes mágicos), `brocho` (pintura) y `mapi` (un huevo frito en `Attack3`).

```js
const hero = (await catalog.load('candil', { far: 1e3 })).spawn();  // far alto: siempre con el modelo Medio
scene.add(hero.root);
hero.play('Run');
```

| Animación | Cómo |
|---|---|
| `Idle`, `Walk`, `Run`, `Fall`, `Crouch`, `Climb`, `Block` | en bucle, mientras dure el estado |
| `Jump` | `{ once: true, then: 'Fall' }`; al tocar suelo, `Land` |
| `DoubleJump`, `Dash` | `once`; la voltereta y la postura van en la animación, el desplazamiento lo pones tú |
| `Attack`, `Attack2`, `Attack3` | `once`; encadénalas si se pulsa otra vez antes de acabar |
| `SpecialSkill` | `once`, `then: 'Idle'`: con partículas e impacto al 42 %, igual que los enemigos |
| `Interact`, `Hit`, `Land`, `Victory` | `once`, `then: 'Idle'` |
| `Death` | `{ once: true }`, sin `then` |

Las animaciones no mueven el personaje por el mundo: sube y avanza `hero.root` con tu física. Llama a `play` solo al cambiar de estado, no en cada fotograma con `once`.

Son más detallados que los enemigos: el Medio tiene de 9.000 a 40.000 triángulos, el Móvil menos de 10.000, y cada uno descarga entre 2,8 y 5,2 MB. Carga solo el que se juega.

`stats` es orientativo: vida, ataque y defensa en la escala de los juveniles; `velocidadMs` y `saltoM` (altura de un salto) están en unidades del mundo. Para saltar `saltoM` metros con gravedad `g`, la velocidad inicial es `Math.sqrt(2 * g * saltoM)`.

### Armas que se lanzan o disparan

Flechas, púas, bumeranes, látigo, yoyó, anzuelo, orbes... **ya van dentro de la animación**: salen, vuelan y vuelven solos, sin que dibujes nada. Lo que pone tu juego es el daño. La ficha trae en `proyectiles` cuándo y hasta dónde:

```json
"proyectiles": { "Attack": { "sale": [0.48], "alcanceM": 5.3, "vuelve": false } }
```

- `sale`: momento en que sale, de 0 a 1 de la animación (varios números si es una ráfaga). En el látigo y la caña puede incluir el impulso hacia atrás.
- `llega`: solo en las armas que vuelven; momento en que alcanza su punto más lejano por delante. **Es cuando debe hacer daño.**
- `alcanceM`: hasta dónde llega el arma dibujada, en metros. Ahí desaparece o da la vuelta. En las especiales que disparan al cielo es poco: usa `habilidad.alcanceVisualM`.
- `vuelve`: `true` si regresa a la mano (bumeranes, yoyó, látigo, anzuelo, escudo, abanicos).

Los golpes cuerpo a cuerpo no aparecen en `proyectiles`: su impacto cae hacia el 45 % de la animación.

```js
const id = 'nara', golpe = 'Attack', hero = (await catalog.load(id, { far: 1e3 })).spawn();
const p = catalog.heroes.find(h => h.id === id).proyectiles?.[golpe];
hero.play(golpe, { once: true, then: 'Idle' });
const momentos = !p ? [0.45] : p.vuelve ? [p.llega] : p.sale;
for (const u of momentos) setTimeout(() => golpea(hero.root, p?.alcanceM ?? 1.3), u * hero.duration * 1000);  // golpea(): tu comprobación de daño
```

Si quieres que la flecha llegue más lejos que `alcanceM`, crea tu propio proyectil desde ese punto. No cortes la animación con otra mientras el arma está en el aire, o volverá de golpe a la mano.

## 7. Cuidado con esto

- **Las stats no son comparables entre clases.** Los realistas y los demonios usan números de RPG (miles de puntos de vida) y los juveniles, escala de acción (vida en cientos, daño en corazones). Ajústalas al juego: no se han equilibrado jugando.
- `cuerpo` y `movimiento` son orientativos (la naga `ishara` figura como bípeda): manda la foto.
- Las partículas brillan sumando luz: sobre fondos muy claros casi no se ven. Mejor escenarios medios u oscuros.
- No clones `kind.files` ni `e.root` a mano: usa `spawn()`, que duplica bien el esqueleto.
- No cargues todos a la vez: son unos 890 MB contando los clásicos y los protagonistas. Sumando sus dos versiones, un realista pesa entre 1,5 y 4,1 MB, un juvenil entre 1 y 2,3 MB y un demonio entre 0,6 y 1,8 MB; los clásicos son más ligeros.
- Los demonios parten de los animales de animaJS (MIT): si los usas, incluye `LICENCIA-animaJS.txt` en los créditos del juego.
- Los 65 realistas de dos piernas con `blender: true` parten de una base de MakeHuman con licencia CC0: no hace falta citarla. Las 35 criaturas están modeladas desde cero.
- El modelo Alto (20.000 triángulos) no está aquí, y en las apps los humanos conservan su aspecto anterior. Se descarga desde las apps: [realistas](https://narcimarquez-eng.github.io/Enemigo-rpg/) y [juveniles](https://narcimarquez-eng.github.io/Enemigos-juveniles-/), en "Versión para juegos (.GLB)".

## 8. Antes de dar el trabajo por hecho

1. Abre el juego en un navegador y mira que no haya errores en la consola.
2. Comprueba cada enemigo elegido caminando, atacando, usando `SpecialSkill` (con partículas) y muriendo.
3. Mide los FPS con el máximo de enemigos que pueda haber en pantalla.
