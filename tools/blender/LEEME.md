# Realistas, juveniles y protagonistas hechos con Blender

Genera los 100 realistas del kit: 18 humanos, 47 monstruos y 35 criaturas que no andan como una persona (`"blender": true` en `kit-web/catalogo.json`): cuerpo, rostro, ropa cosida y simulada como tela, armaduras, pelo y armas. No hace falta para usar los modelos: solo para cambiarlos o añadir más.

| Archivo | Qué hace |
|---|---|
| `fichas.py` | Una función por personaje: cuerpo, cara, prendas, armas y colores. **Empieza por aquí** |
| `monstruos.py` | Lo mismo para los monstruos, con cuernos, colmillos, calavera, pezuñas y la cabeza esculpida (`esculpe`) |
| `bestias.py` | Los monstruos con cabeza de animal o de otro mundo |
| `seres.py` | Gólems, plantas, insectos y seres alados: relieve de roca, corteza y quitina, alas de insecto, cola de naga, brazos extra |
| `criaturas.py` | Los que antes iban casi sin ropa: colas, pezuñas, manto de pelo, grietas encendidas |
| `fiera.py` | Motor de las criaturas: cuerpo de músculos fundidos, cada uno atado a su hueso; cabeza, ojos con párpados, pelaje, púas, escamas y cabezas extra |
| `cuatro.py`, `reptiles.py`, `fabulas.py`, `artropodos.py` | Las 35 criaturas, una función por cada una. Con `SECO=1` solo modela, en unos segundos |
| `cabezas.py` | Esas cabezas, modeladas con volúmenes que se funden. `v/bin/python cabezas.py cabeza.png anhur` las dibuja en unos segundos |
| `orej.py` | `v/bin/python orej.py cabeza.png drogath`: vista de la cabeza esculpida en un segundo, sin ropa |
| `prendas.py` | Catálogo de piezas: túnicas, faldones, corazas, yelmos, capas, escudos, espadas, barbas... y los cuerpos `BESTIA`, `ATLETA`, `FUERTE`, `GORDO`, `ENANO` y `FLACO` |
| `ragnvald.py`, `brunhild.py`, `morgath.py` | Los tres primeros, cada uno en su propio archivo |
| `humano.py`, `cuerpos.py`, `pack.py` | Cuerpo humano, rasgos de la cara, proporciones de monstruo y pose |
| `sastre.py`, `vestidor.py`, `pelos.py` | Simulación de tela, materiales, horneado de texturas y pelo |
| `glb.py`, `salida.py`, `boca.py` | Escriben el GLB con el esqueleto y las animaciones del modelo original |
| `juvenil.py`, `chicos.py`, `fauna.py` a `fauna8.py` | Los 100 juveniles: motor de juguete y una función por personaje (`v/bin/python fauna8.py regalin`) |
| `heroes1.py`, `heroes2.py`, `heroes3.py`, `heroes4.py`, `heroes5.py` | Los 35 protagonistas, una función por personaje. `heroe.py` es su motor (cuerpo con codos y rodillas, cara dibujada, ropa con ribete) y `esqueleto.py` crea el esqueleto y las 19 animaciones. `golpes.py` tiene los ataques de cada arma (`ESTILO` dice cuál usa cada uno) y mueve los huesos sueltos `arma_L`, `arma_R`, `cuerda` y `tiro` |
| `averno.py`, `legion.py`, `demonios.py` | Los 100 demonios, que viven en el repositorio `enemigos-demonios`: `averno.py` es el motor (el animal real con pelaje, plumas, calaveras, cuernos, llamas y grietas de luz) y `legion.py` dice qué lleva cada uno. Parten del volcado de `tools/demonios/vuelca.mjs` y se pasan al kit con `integra_d.py` |
| `golpe.py`, `datos_h.py`, `integra_h.py` | Para los protagonistas: ajusta el golpe de la habilidad a las partículas, escribe sus fichas y los pasa al kit |
| `cola.py`, `huesos.py` | Para los juveniles, después de generar: levanta la cola en la muerte y corrige la altura de los pies (`python3 huesos.py --arregla n_regalin.glb n_regalin_2.glb`) |
| `muerte.py` | Sube la animación de muerte de las criaturas lo que su cuerpo se hundiría en el suelo |
| `integra.cjs`, `integra.py` | Miden el resultado con el cargador del kit, sacan las fotos y actualizan el catálogo |

```bash
cd tools/blender
python3.11 -m venv v && v/bin/pip install bpy==4.5.18 numpy pillow scikit-image
mkdir -p dl/ara3d-data && (cd dl/ara3d-data && npm pack ara3d-data@1.4.0 && tar xzf ara3d-data-*.tgz)
# Los modelos originales, de los que salen esqueleto y animaciones
mkdir -p origen kit && for id in varro leonid; do git show 0d26c84:kit-web/glb/${id}_LOD1.glb > origen/${id}_LOD1.glb; done
v/bin/python fichas.py varro                       # unos 3 minutos; con RAPIDO=1, borrador. Los monstruos: monstruos.py, bestias.py, criaturas.py o seres.py. Las criaturas de `cuatro.py` y compañía tardan un minuto
v/bin/python boca.py n_varro.glb n_varro_2.glb     # una sola vez por archivo generado
v/bin/python muerte.py kharzul                    # solo para las criaturas
node integra.cjs varro && v/bin/python integra.py varro   # necesita playwright
```

Los protagonistas no necesitan los modelos originales (sí el paquete `ara3d-data` de arriba) y crean solos su esqueleto:

```bash
v/bin/python datos_h.py                            # fichas, si has añadido o cambiado alguno
v/bin/python heroes2.py candil                     # con RAPIDO=1, borrador
v/bin/python huesos.py n_candil.glb n_candil_2.glb && v/bin/python golpe.py n_candil.glb n_candil_2.glb
node integra.cjs candil && v/bin/python integra_h.py   # integra_h.py necesita los 35 medidos en kit/
```

Los protagonistas del kit se generaron con Blender 5.3.1 (`bpy==5.3.1`, Python 3.13); con la 4.5.18 también funcionan.

La base humana sale de [MakeHuman](http://www.makehumancommunity.org) a través del paquete `ara3d-data`, con licencia CC0 1.0: uso libre, también comercial y sin citar.
