# FormalGen y las 59.653 cadenas

Una cadena describe cómo componer varias transformaciones bajo ciertas hipótesis. El número del artículo cuenta las cadenas que terminan en una condición no trivial según el filtro de los autores y que tienen un estado inicial admisible registrado. Un mismo estado sirve para muchas cadenas. La comprobación de una implicación matemática, la existencia de un ejemplo y la validez física de un modelo son preguntas distintas.

Revisamos el [artículo](https://arxiv.org/abs/2611.41809), la [descripción de la verificación](https://github.com/lamm-mit/FormalGen/blob/270a09927bb91dbad93856980f4d0db177644c81/docs/verification.md) y los [datos y textos Lean](https://github.com/lamm-mit/FormalGen/tree/270a09927bb91dbad93856980f4d0db177644c81/benchmark/results/proof_reuse). La revisión fija el commit `270a09927bb91dbad93856980f4d0db177644c81`. El proyecto original usa Lean 4.12.0.

## Qué contabilizamos

| Mecanismos por cadena | Cadenas del índice | Condición final filtrada | Con estado inicial | Estado verificado en Lean por los autores | Estado comprobado por cálculo externo |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 5.920 | 5.652 | 4.766 | 4.333 | 433 |
| 3 | 26.930 | 25.632 | 14.872 | 12.525 | 2.347 |
| 4 | 98.127 | 92.459 | 40.015 | 29.322 | 10.693 |
| **Total** | **130.977** | **123.743** | **59.653** | **46.180** | **13.473** |

El último par de columnas reparte las 59.653. En el 77,4 % de los casos hay una prueba del estado en los archivos Lean de los autores. La parte numérica restante corresponde a 657 grupos de estados. Puede haber un teorema condicional correcto aun cuando falte una prueba formal de que el estado concreto satisface sus hipótesis. Una experiencia de laboratorio requeriría evidencia adicional.

La publicación informa 32 mecanismos y 234 pruebas de partes, de las que se reutilizaron 176. Encontramos 234 definiciones de condiciones en 27 módulos base y 220 posiciones de transferencia en 109 parejas ordenadas. La tabla excluye las composiciones internas y los seis archivos de pares que repiten el mismo módulo y quedan fuera del índice de cruces.

## Qué comprobamos por nuestra cuenta

1. Leímos en flujo cuatro archivos tar.xz, con registro de sus SHA-256. El programa comprueba los nombres de los miembros y coteja las líneas de teoremas con las entradas del índice.
2. El filtro final compara la definición del predicado con la constante literal `True`. Es una prueba sintáctica. Un predicado escrito de otra forma podría ser siempre verdadero.
3. Para las cadenas de tres y cuatro mecanismos reconstruimos desde dónde se puede usar cada estado inicial. Excluimos 2.535 y 7.779 casos respectivamente en los que un estado posterior no cubre el comienzo de la cadena. Para dos mecanismos usamos la marca de testigo de los datos de origen.
4. Comparamos los totales por grupo y profundidad con los índices de estados. Hay 2.788 grupos con comprobación Lean y 31.219 objetivos de estado indexados. Localizamos una declaración adicional, `k140_4` en `deep_kernel_extra`, fuera del índice. No la sumamos. El archivo `audit.json` permite inspeccionar los resultados.

Esta auditoría comprueba las cuentas y las referencias en el código fuente. No ejecuta el kernel ni repite las mediciones físicas. Los resultados de compilación y repetición local se llevan aparte.

## Cómo repetir el recuento

Con Python 3.11 o posterior, desde una carpeta que contenga `audit.py` y una copia del repositorio fijado en `FormalGen`, ejecutar `python audit.py FormalGen`. Dejar activadas las aserciones. El programa escribe `audit.json` en el directorio actual. Basta tener los datos de `benchmark/results/proof_reuse`. No hace falta ejecutar los programas del repositorio. Los archivos comprimidos se leen sin extraerlos al disco.

## Uso para entrenamiento y evaluación

* Para preentrenar con código se puede conservar el texto del módulo, su licencia Apache 2.0, el origen y las adaptaciones de versión. Para enseñar a demostrar se usarían las hipótesis y el objetivo como entrada, la prueba como respuesta y el contexto de importación por separado.
* Solo marcar una prueba como repetida localmente cuando se pueda vincular a su fuente, a sus dependencias y al control de axiomas. Registrar por separado el tipo de evidencia del estado inicial.
* Si se quiere medir composición, separar por familia de mecanismos o por transferencias antes de crear ejemplos. Evitar que plantillas o prefijos de una misma cadena se repartan al azar entre entrenamiento y evaluación. Medir también cuántos mecanismos y condiciones distintos se han utilizado.
* Como prueba difícil, reservar una transferencia completa y ocultar todos sus caminos derivados. Pedir al modelo que produzca la implicación condicional y que verifique un estado válido en dos ejercicios separados. Publicar por separado el éxito en cada ejercicio y en ambos a la vez.
