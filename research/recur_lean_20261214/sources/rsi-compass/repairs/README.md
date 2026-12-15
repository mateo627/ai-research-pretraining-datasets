# 42 demostraciones alternativas en Lean 4.36.0

El conjunto de evaluación inicial tenía 65 enunciados cuyo paso de prueba aislado había fallado con los imports mínimos. El ensayo de ocho tácticas resolvió 23. Estas 42 soluciones corresponden a los casos restantes. Se construyeron después de observar los fallos, con acceso a Mathlib. **No son una segunda puntuación del selector** y no miden el rendimiento en problemas inéditos.

## Qué se comprobó

* En RecurRepair.lean, 42 pruebas nuevas y 20 lemas de apoyo pasaron el compilador. En RecurStability.lean se verificaron ocho resultados independientes sobre la mezcla recurrente. CheckRepairs.lean registra los axiomas de las 70 declaraciones. Todas usan como máximo propext, Classical.choice y Quot.sound.
* ReviewEquivalence.lean comparó cada tipo de la serie de 42 con su referencia usando igualdad definicional de Lean. Las 42 comparaciones dieron verdadero. Para 41 se usó la declaración de Mathlib con su nombre original. Para zsmul_int_one se usó la versión adaptada de la fuente histórica en RecurHistory/C052.lean. RecurRepair.lean se compiló sin importar ese archivo.
* La inspección recorrió los nombres de constantes de cada tipo y cuerpo disponibles en el entorno. No encontró ninguna ruta desde las 42 soluciones hasta el nombre de su referencia. Una versión descartada de repair68534 sí llegaba a Int.sq_of_gcd_eq_one pasando por Int.sq_of_isCoprime. La versión conservada extrae una raíz cuadrada sobre los naturales y recupera el signo del entero. La auditoría detecta dependencia de una referencia concreta, no equivalencia matemática con otros lemas.
* En estas 42 filas el enunciado se conserva y cambia la demostración. Las nuevas formulaciones sobre estabilidad son un experimento aparte. Bajo aritmética real, pesos positivos, decaimiento no negativo y vectores de escritura con norma acotada, la media de cualquier lista finita de escrituras conserva la cota. Un contraejemplo muestra que el signo de una salida puede cambiar incluso bajo esa cota. Esto no garantiza exactitud, estabilidad en precisión finita ni que un sudoku continúe resuelto.

## Cómo reproducir

Usar Lean v4.36.0 y [Mathlib fc4f59e](https://github.com/leanprover-community/mathlib4/tree/fc4f59e577feb1a4956671bc04ac18aaaf8cd842) con sus dependencias. En una copia de Mathlib preparada, situar los archivos en un directorio aparte y agregarlo a LEAN_PATH junto a las dependencias. El archivo audit.sh recibe la ruta al proyecto Mathlib ya compilado y genera una copia temporal de trabajo. No descarga dependencias. Al final puede pedirse un segundo recorrido con el kernel mediante REPLAY=1.

    sh audit.sh /ruta/a/mathlib4

La comparación aplica a los fuentes cuyos SHA-256 figuran en verification.json. El campo de segunda comprobación se actualiza únicamente cuando hay recibo de leanchecker --fresh. Los teoremas de RecurStability no son parte de las 42 comparaciones contra Mathlib.

## Datos

La copia de GitHub incluye el generador y la huella de la exportación. Para reconstruir los datos, ejecutar `python export.py alternatives.jsonl`. Cada línea en alternatives.jsonl contiene el enunciado, la prueba Lean, el identificador, el dominio, el subdominio y las evidencias. Para reconstruir el entorno mínimo del archivo, leer el prefijo de RecurRepair.lean anterior a theorem repair51794, agregar el enunciado y la prueba, y cerrar el espacio de nombres. Se preservan los nombres auxiliares. Un modelo entrenado en todas las pruebas de Mathlib podría memorizar el nombre de la respuesta. Mantener estas familias fuera de su evaluación ciega y separar por enunciado, también entre Lean 3 y 4.

Los enunciados y la referencia adaptada provienen de Mathlib, con autores y licencia Apache 2.0 de las fuentes originales. Las pruebas alternativas y los controles son trabajo local. Se conserva la licencia y se identifica cada módulo de origen en mapping.json.
