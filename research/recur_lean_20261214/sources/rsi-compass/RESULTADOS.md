# Un selector que mejora en la segunda ronda sin ventaja sobre el control

**Resultado.** Las dos políticas de segunda ronda resolvieron exactamente los mismos 13 de 21 casos. La primera política aprendida había caído de 4 a 0. Por eso su recuperación parece cuatro aciertos mayor que la del control. Conservar la memoria de la primera ronda no cambió qué hizo el selector en la evaluación. La estrategia fija `grind` también llegó a 13.

Se usó una matriz local de verificaciones con Lean 4.36.0. No se ejecutaron los modelos del tablero RSI-Compass. Se ensayó una regla de selección muy sencilla, cuyas clases, desempates, particiones y métrica se fijaron antes de probar las opciones. Véanse [el protocolo](PROTOCOLO.md) y la [asignación original en GitHub](https://github.com/mateo627/ai-research-pretraining-datasets/commit/248f633283be4cb67759ae5e8c9c5cb68624437b).

## De dónde salen los casos

De 10.546 firmas candidatas del conjunto de entrenamiento, 96 se aceptaron con la biblioteca estándar y las notaciones locales. En 65 falló el cuerpo original en ese contexto reducido. Repetimos los 65 fallos por separado. La partición agrupó declaraciones por archivo, componente o firma idéntica. D1 y D2 tenían cinco grupos cada una. La evaluación E solo tenía cuatro. El filtro y la diferencia de entorno limitan la generalización.

| Acción fija | D1 de 22 | D2 de 22 | E de 21 |
|---|---:|---:|---:|
| simp_all | 3 | 1 | 4 |
| rfl | 0 | 1 | 0 |
| omega | 4 | 3 | 0 |
| grind | 4 | 4 | 13 |
| decide | 0 | 0 | 0 |
| Supuesto o contradicción | 0 | 0 | 0 |
| Constructor y simplificación | 0 | 1 | 1 |
| Introducción, simplificación y omega | 3 | 1 | 5 |
| Al menos una opción funciona | 6 | 4 | 13 |

La tabla incluye 520 intentos. Las 48 combinaciones exitosas cubren 23 enunciados distintos. Cada éxito se comprobó aislado, se reescribió con su firma y el nuevo cuerpo en un archivo limpio y se pasó por `leanchecker --fresh` sin incidencias. Los únicos axiomas permitidos fueron propext, Classical.choice y Quot.sound. Las nuevas versiones de un mismo enunciado se separaron del corpus de entrenamiento.

## Qué aprendió

| Política de un intento | Acción en E | Aciertos | Exactitud |
|---|---|---:|---:|
| Inicial R0 | simp_all | 4/21 | 19,0 % |
| D1 R1 | omega | 0/21 | 0,0 % |
| Solo D2, control | grind | 13/21 | 61,9 % |
| D1 y D2, tratamiento | grind | 13/21 | 61,9 % |

La ganancia de la rama de control fue 9/21. La otra ganó 13/21. La diferencia de ganancias, +19,05 puntos porcentuales, tiene un intervalo descriptivo de 0 a 44,44 al remuestrear los cuatro grupos completos 10.000 veces, y de 0 a 33,33 al eliminar un grupo por vez. El resultado incumple el criterio de mejora en ambas rondas. La diferencia final entre las ramas es **0 puntos**.

D1 solo contiene aritmética, y `omega` gana el empate por el orden del menú. En E hay ocho casos de lógica y trece de aritmética. Incluso en aritmética las familias pueden exigir razonamientos distintos. Esta prueba ilustra cómo una diferencia de ganancias positiva puede aparecer después de un primer paso adverso. En este caso no hay evidencia de que el método para mejorarse haya mejorado.

## Archivos

La tabla de resultados por caso usa acciones numeradas desde cero. Los identificadores provienen del alineamiento original y no llevan la respuesta en el nombre. Para rehacer el análisis sin Lean, ejecutar `python analyze.py` en este directorio. Para auditar la repetición del kernel, compilar `Independents.lean` en un entorno limpio de Lean 4.36.0 con `lean -j1 -M1100 -DmaxHeartbeats=40000 -o Independents.olean Independents.lean` y ejecutar `LEAN_PATH=. leanchecker -v --fresh Independents`. El código de selección necesita el conjunto histórico especificado en el protocolo. Se utiliza un directorio privado temporal de trabajo y bubblewrap en Linux.

El material matemático deriva del alineamiento de Mathlib, licencia [Apache-2.0](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/LICENSE). Los nombres, módulos y huellas aparecen en partition.json. Los cuerpos alternativos se generaron durante esta prueba. La verificación individual de axiomas y los códigos de salida están en verification.json. Las reparaciones posteriores quedan fuera de la puntuación.
