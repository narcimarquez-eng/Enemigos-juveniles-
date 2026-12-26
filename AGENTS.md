# Para una IA que trabaje con este repositorio

**¿Buscas enemigos para un juego?** Todo está en [`kit-web/`](kit-web/): los 300 modelos (100 juveniles, 100 realistas y 100 demonios), el catálogo con fotos, el cargador y las partículas de las habilidades. Sigue [`kit-web/AGENTS.md`](kit-web/AGENTS.md). No hace falta tocar `src/`.

**¿Vas a cambiar la app?** `src/` es el editor de los enemigos juveniles (React, Vite y Three.js).

- `src/data/juvenileCrew.ts`, `juvenileHorde.ts` y `juvenileSkills.ts`: fichas y habilidades.
- `src/engine/juvenileHordeA.ts` a `juvenileHordeF.ts` y `juvenileSculpts.ts`: modelos.
- `src/engine/gamePack.ts`: reducción para juegos. Es una copia idéntica de la de `Enemigo-rpg`.
- `src/data/pisables.ts` y `src/engine/juvenileStomp.ts`: los 30 que se pueden pisar y su pose.
- `tools/demonios/`: generador de los demonios a partir de los animales de animaJS.
- `tools/blender/`: generador de los 100 realistas, todos rehechos en Blender: 18 humanos, 47 monstruos y 35 criaturas. También el de los juveniles que se van rehaciendo: `chicos.py` y los `fauna*.py`, sobre `juvenil.py`; `cola.py` y `huesos.py --arregla` se pasan después de generar y antes de integrar.
- `src/engine/skillFx.ts`: efectos. `kit-web/efectos.js` sale de aquí: si cambias uno, cambia el otro.
- Comprueba con `bun run lint` y `bun run build`. Cada cambio en `main` se publica en GitHub Pages.
