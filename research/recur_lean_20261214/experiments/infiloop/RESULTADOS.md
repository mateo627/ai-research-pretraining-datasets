# InfiLoop en 96 sudokus con un solo recorrido

**Entre 36 y 72 ciclos, seis tableros pasaron a estar resueltos y ninguno se perdió.** Los 80 que ya estaban bien al ciclo 36 siguieron correctos en cada uno de los 36 ciclos siguientes. Quedaron diez sin resolver. Este resultado pertenece a una muestra determinada por hash, con un único modelo y una profundidad definida antes de leer los aciertos. El ensayo usó el punto de control 71.610, con 6.833.154 parámetros, en CPU, PyTorch 2.8.0 y BF16.

| Ciclo externo | Aplicaciones de capa | Resueltos | Acierto | IC de Wilson al 95 % |
|---:|---:|---:|---:|---:|
| 18 | 468 | 79/96 | 82,29 % | 73,46–88,64 % |
| 36 | 936 | 80/96 | 83,33 % | 74,63–89,47 % |
| 72 | 1.872 | 86/96 | 89,58 % | 81,88–94,24 % |

El cambio de 36 a 72 ciclos fue de **+6,25 puntos porcentuales**, con un intervalo de +2,08 a +11,46 al remuestrear 20.000 veces los 96 pares. Esta incertidumbre describe la variación entre tableros. Para la retención observada de 80/80, el intervalo descriptivo de Wilson es 95,42–100 %. También se conservaron las soluciones durante los 36 ciclos posteriores al primer acierto en los 80 casos con seguimiento suficiente. Con un tamaño tan chico, la ausencia de pérdidas admite una tasa de fallo positiva en otros tableros.

## Qué se pierde al mirar solo si el tablero terminó resuelto

Al ciclo 36 había 4.893 celdas inicialmente vacías que se habían completado correctamente. De ellas, 161 volvieron a estar mal al menos una vez antes de terminar el ciclo 72, un 3,29 %. Los errores afectaron a 14 tableros. Al final seguían mal 38 de esas celdas. Las celdas de un mismo tablero comparten restricciones, por eso la unidad para inferencia es el tablero.

La memoria que se pasa de un ciclo al siguiente ocupó 397.700 bytes por tablero en el entorno medido. Quedan fuera del cómputo los pesos, los estados transitorios y las reservas del asignador. Los 12 lotes de ocho usaron en total 1.014,18 segundos de CPU para el recorrido hasta 72. El reparto de la máquina cambia el tiempo de pared.

## Qué comparación corresponde

El [artículo](https://arxiv.org/abs/2610.11570v2) comunica 97,9 % para un procedimiento que puede reiniciar con distintos calendarios y detenerse cuando el verificador acepta un tablero. El barrido fijo de 24.960 aplicaciones de capa corresponde a 960 ciclos externos con 12 repeticiones internas y dos capas. El 92,74 % de ese barrido y el 13,6 % pass@2 en ARC-AGI-2 son resultados de los autores. El cálculo de arriba usa solo 72 ciclos fijos y no incluye ARC. La comparación pertinente es la diferencia emparejada dentro de la muestra.

## Repetir el ensayo

El [plan](PLAN.md) identifica la versión de los pesos, el CSV y la copia de código consultada. Se verificaron los hashes y la compatibilidad estricta de todos los tensores. El original que indicaba el anuncio devolvía 404 en el momento de la consulta. Se usó la copia de mbrukman en la revisión fijada. El ensayo no determina que las dos copias fueran idénticas.

1. En un directorio aislado con PyTorch CPU 2.8.0, ubicar el archivo de pesos como model.pt, test.csv y el directorio sudoku de la revisión citada como src/sudoku. Revisar el código externo antes de usarlo.
2. Ejecutar `python probe.py full --out out` y luego `python analysis.py out`. El segundo comando solo usa la biblioteca estándar de Python. analysis.py escribe observed.json.
3. Comparar el orden de cases.json y las cuentas por ciclo. Los hashes de los lotes incluyen el tiempo de CPU, que puede cambiar incluso si todos los aciertos coinciden. El archivo publicado boards.csv permite revisar el conteo principal sin descargar pesos. Contiene índices, huellas y resultados binarios de los 72 ciclos, sin publicar enunciados ni respuestas.

Los contrastes con última propuesta, decaimiento, precisión, reinicios y más profundidad se mantienen separados. Intervenir un modelo ya entrenado es una prueba de sensibilidad. Para aislar el efecto de usar esta memoria durante el aprendizaje hay que entrenar los controles desde cero.
