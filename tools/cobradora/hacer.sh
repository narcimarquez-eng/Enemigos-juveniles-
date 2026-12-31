#!/bin/sh
# Rehace a la cobradora de la marea (demonio_nutria). Uso: sh hacer.sh [ruta/de/rpg-cruce-de-caminos]
# Parte de los GLB anteriores al cambio, guardados en git. Necesita node con @gltf-transform/{core,extensions,functions} y meshoptimizer, y python3 con numpy y scipy.
set -e
cd "$(dirname "$0")"; kit=../../kit-web/glb
git show 0d26c84:kit-web/glb/demonio_nutria_LOD1.glb > medio.glb; git show 0d26c84:kit-web/glb/demonio_nutria_LOD2.glb > movil.glb
node leer.mjs medio.glb medio.json; node leer.mjs movil.glb movil.json
[ -z "$1" ] || { git -C "$1" show eef8941:assets/modelos/entidades/cobradora.glb > juego.glb; node leer.mjs juego.glb juego.json; }
python3 animar.py
node montar.mjs medio.glb medio $kit/demonio_nutria_LOD1.glb; node montar.mjs movil.glb movil $kit/demonio_nutria_LOD2.glb
[ -z "$1" ] || node montar.mjs juego.glb juego "$1/assets/modelos/entidades/cobradora.glb"
node leer.mjs $kit/demonio_nutria_LOD1.glb listo.json; python3 medir.py listo.json
rm -f medio.* movil.* juego.* nuevo.json listo.json
