# Demonios a partir de animales

Genera los 100 demonios de `kit-web/glb/demonio_*.glb`. Parten de los animales de [animaJS](https://github.com/maxliebscher/animaJS) (licencia MIT, © 2026 maxliebscher), los mismos que usa Mundos 2.0. No hace falta para usar los modelos: solo para cambiarlos o añadir más.

| Archivo | Qué hace |
|---|---|
| `datos.ts` | Bestiario: animal de origen, colores, cuernos, alas, stats y habilidad de cada uno |
| `bestiario2.ts` | Las otras 74 fichas: más mamíferos, aves, reptiles, anfibios y moluscos |
| `taller.mjs` | Movimientos: los de animaJS más ataque, daño, muerte y habilidades |
| `exoticos.mjs` | Movimientos de los que no son mamíferos: vuelo, corral, serpientes y ranas |
| `hornear.mjs` | Deforma la malla, añade las piezas, crea texturas y escribe los GLB (LOD1 y LOD2) |
| `catalogar.ts` | Página que saca las fotos y completa la ficha con medidas reales |

```bash
mkdir obra && cd obra && npm init -y
npm i three@0.187 @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 meshoptimizer sharp esbuild github:maxliebscher/animaJS#5ae1bd4
npx esbuild ../datos.ts --bundle --format=esm --outfile=datos.mjs && cp ../*.mjs .
node hornear.mjs salida            # todos
node hornear.mjs salida lobo,oso   # solo algunos
```

Para uno nuevo, añade una entrada a `DEMONIOS` y a `PASOS` en `datos.ts`, o a `DEMONIOS2` y `PASOS2` en `bestiario2.ts`.
