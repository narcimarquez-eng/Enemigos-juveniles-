# Kit web de enemigos

300 enemigos para juegos con Three.js: 100 realistas, 100 juveniles (30 de ellos pisables, para plataformas) y 100 demonios, con animaciones, dos niveles de detalle y habilidades con partículas. Además, 27 protagonistas para el jugador, con 19 animaciones cada uno.

- **Elegir y usar:** [`AGENTS.md`](AGENTS.md) (sirve igual para personas y para una IA).
- **Ver los 300:** [`CATALOGO.md`](CATALOGO.md) o la [galería 3D](https://narcimarquez-eng.github.io/Enemigos-juveniles-/kit-web/galeria.html).
- **Probar:** `npx vite kit-web` desde la raíz del repositorio, o la [versión en línea](https://narcimarquez-eng.github.io/Enemigos-juveniles-/kit-web/).

Los demonios se han creado a partir de los animales de [animaJS](https://github.com/maxliebscher/animaJS) (licencia MIT, en `LICENCIA-animaJS.txt`). Cómo se generan: [`tools/demonios`](../tools/demonios/LEEME.md).

Los cien realistas están rehechos con Blender. Sesenta y cinco llevan rostro, ropa y armadura nuevos sobre una base de MakeHuman (CC0): dieciocho humanos (vikingo, samurái, gladiador, vampiro...) y cuarenta y siete monstruos (cíclope, orco, oni, rey esqueleto, trol, momia, tiburón, elefante, espantapájaros, gorgona, gólems...). Las otras treinta y cinco son criaturas modeladas desde cero: fieras, reptiles, dragón, hidra, grifo, centauro e insectos gigantes. Los cien juveniles también están rehechos con Blender, modelados desde cero: animales, comida, cacharros y bichos con caras expresivas, ropa y complementos. Los doscientos conservan su diseño clásico: en la galería se cambia con un botón. Cómo se generan: [`tools/blender`](../tools/blender/LEEME.md).

Los protagonistas también están hechos con Blender: cinco de aspecto humano o felino con cara de dibujo y doce inventados, desde un caballero con cabeza de farol hasta un pez que pilota un traje espacial.

`three/` contiene Three.js 0.180.0 (licencia MIT, en `three/LICENSE.txt`).
