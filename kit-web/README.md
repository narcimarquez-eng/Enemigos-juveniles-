# Kit web de enemigos

Cargador para Three.js (`enemigos.js`), 12 enemigos de ejemplo en dos niveles de detalle y una prueba de rendimiento con hasta 100 a la vez.

## Ver la prueba

Necesita un servidor web, aunque sea local: `npx vite kit-web` desde la raíz del repositorio.

## Usarlo en un juego

```js
import { loadEnemy } from './enemigos.js';

const lobo = await loadEnemy('glb/hrodulf'); // hrodulf_LOD1.glb y hrodulf_LOD2.glb
const e = lobo.spawn();
scene.add(e.root);
e.play('SpecialSkill', { once: true, then: 'Idle' });
// en cada fotograma
e.update(dt, camera);
```

Animaciones: `Idle`, `Walk`, `Attack`, `Hit`, `Death`, `SpecialSkill` (los realistas añaden `JumpBite`).
Los efectos de partículas de las habilidades no van en el GLB.

Para añadir enemigos, descarga Medio (`_LOD1`) y Móvil (`_LOD2`) desde "Versión para juegos (.GLB)" en las apps y copia los archivos en `glb/`.

`three/` contiene Three.js 0.180.0 (licencia MIT, en `three/LICENSE.txt`).
