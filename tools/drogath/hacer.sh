#!/bin/sh
# Rehace las animaciones de Drogath. Uso: sh hacer.sh [ruta/de/rpg-cruce-de-caminos]
# Parte de los GLB anteriores al cambio (commit dc73240 del kit; 59bddb1 en el juego). Necesita node con @gltf-transform/{core,extensions,functions} y meshoptimizer, y python3 con numpy y scipy.
set -e
cd "$(dirname "$0")"; kit=../../kit-web/glb
git show dc73240:kit-web/glb/drogath_LOD1.glb > medio.glb; git show dc73240:kit-web/glb/drogath_LOD2.glb > movil.glb
node leer.mjs medio.glb medio.json; node leer.mjs movil.glb movil.json
[ -z "$1" ] || { git -C "$1" show 59bddb1:assets/modelos/entidades/orco.glb > juego.glb; node leer.mjs juego.glb juego.json; }
python3 animar.py
node montar.mjs medio.glb medio $kit/drogath_LOD1.glb; node montar.mjs movil.glb movil $kit/drogath_LOD2.glb
[ -z "$1" ] || node montar.mjs juego.glb juego "$1/assets/modelos/entidades/orco.glb" Idle Walk Run Attack Hit Death SpecialSkill
node leer.mjs $kit/drogath_LOD1.glb listo.json; python3 medir.py listo.json
rm -f medio.* movil.* juego.* nuevo.json listo.json
