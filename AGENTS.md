# Para una IA que trabaje con este repositorio

**¿Buscas enemigos para un juego?** Todo está en [`kit-web/`](kit-web/): los 100 modelos (50 juveniles y 50 realistas), el catálogo con fotos, el cargador y las partículas de las habilidades. Sigue [`kit-web/AGENTS.md`](kit-web/AGENTS.md). No hace falta tocar `src/`.

**¿Vas a cambiar la app?** `src/` es el editor de los enemigos juveniles (React, Vite y Three.js).

- `src/data/juvenileCrew.ts`, `juvenileHorde.ts` y `juvenileSkills.ts`: fichas y habilidades.
- `src/engine/juvenileHordeA.ts`, `juvenileHordeB.ts` y `juvenileSculpts.ts`: modelos.
- `src/engine/gamePack.ts`: reducción para juegos. Es una copia idéntica de la de `Enemigo-rpg`.
- `src/engine/skillFx.ts`: efectos. `kit-web/efectos.js` sale de aquí: si cambias uno, cambia el otro.
- Comprueba con `bun run lint` y `bun run build`. Cada cambio en `main` se publica en GitHub Pages.
