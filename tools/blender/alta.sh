#!/bin/bash
# alta.sh ids… : calidad final de fondo; 4 a la vez. Escribe log/alta.txt
cd "$(dirname "$0")"
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c 'timeout 1500 v/bin/python legion.py {} >log/a_{}.txt 2>&1 && echo ok {} >>log/alta.txt || echo FALLO {} >>log/alta.txt'
echo FIN >>log/alta.txt
