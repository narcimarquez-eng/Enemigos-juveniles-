# Kit web de enemigos

300 enemigos para juegos con Three.js: 100 realistas, 100 juveniles (30 de ellos pisables, para plataformas) y 100 demonios, con animaciones, dos niveles de detalle y habilidades con partículas. Además, 35 protagonistas para el jugador, con 19 animaciones cada uno.

> Los demonios están en el repositorio [`enemigos-demonios`](https://github.com/narcimarquez-eng/enemigos-demonios); el resto, en esta carpeta. `catalogo.json`, `CATALOGO.md` y la galería incluyen a todos e indican dónde está cada uno.

- **Elegir y usar:** [`AGENTS.md`](AGENTS.md) (sirve igual para personas y para una IA).
- **Ver los 300:** [`CATALOGO.md`](CATALOGO.md) o la [galería 3D](https://narcimarquez-eng.github.io/Enemigos-juveniles-/kit-web/galeria.html).
- **Probar:** `npx vite kit-web` desde la raíz del repositorio, o la [versión en línea](https://narcimarquez-eng.github.io/Enemigos-juveniles-/kit-web/).

Los demonios se han creado a partir de los animales de [animaJS](https://github.com/maxliebscher/animaJS) (licencia MIT, en `LICENCIA-animaJS.txt`). Cómo se generan: [`tools/demonios`](../tools/demonios/LEEME.md).

Los cien realistas están rehechos con Blender. Sesenta y cinco llevan rostro, ropa y armadura nuevos sobre una base de MakeHuman (CC0): dieciocho humanos (vikingo, samurái, gladiador, vampiro...) y cuarenta y siete monstruos (cíclope, orco, oni, rey esqueleto, trol, momia, tiburón, elefante, espantapájaros, gorgona, gólems...). Las otras treinta y cinco son criaturas modeladas desde cero: fieras, reptiles, dragón, hidra, grifo, centauro e insectos gigantes. Los cien juveniles también están rehechos con Blender, modelados desde cero: animales, comida, cacharros y bichos con caras expresivas, ropa y complementos. Los doscientos conservan su diseño clásico: en la galería se cambia con un botón. Cómo se generan: [`tools/blender`](../tools/blender/LEEME.md).

Los protagonistas también están hechos con Blender: 8 humanos con cara de dibujo, 13 animales y 14 inventados, desde un caballero con cabeza de farol hasta una piñata con un cañón de confeti. Cada uno pelea según su arma: la arquera tensa el arco, el surfista lanza los bumeranes y los recoge, la exploradora chasquea el látigo.

`three/` contiene Three.js 0.180.0 (licencia MIT, en `three/LICENSE.txt`).
