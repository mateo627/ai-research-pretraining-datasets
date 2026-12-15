# Qué ahorra actualizar menos tokens mientras el modelo repasa el contexto

Esta ampliación se define después de ver algunas puntuaciones de los modelos originales y antes de evaluar las variantes de caché. Es exploratoria. Solo interviene en la memoria que usará la segunda ventana y mantiene fijos los parámetros entrenados. Usa los mismos ejemplos finales del estudio, que ya sirven para otros contrastes.

## Diseño

Aplicar los controles a los modelos sleep, sleep4 y sleep_moe con sus cuatro semillas. En pares evaluar ocho asociaciones y doce como prueba de longitud. En texto usar los mismos bloques finales. Respetar las duraciones de entrenamiento. Para cada secuencia comparar los logits y las puntuaciones con el modelo completo en coma flotante. No se seleccionan presupuestos después de ver las respuestas.

La primera pasada de sueño procesa toda la ventana. Desde la segunda, los tratamientos con selección calculan una puntuación por token. Se divide la norma del cambio de estado anterior por la norma del estado de partida, estabilizada con un mínimo de 0,000001. Se conserva como máximo la mitad de la ventana, con índices en orden de posición. Los tokens inactivos mantienen su caché, sus propuestas acumuladas y sus representaciones. Las consultas activas atienden al conjunto completo de claves en el tratamiento de selección simple. En el tratamiento adicional de atención parcial se selecciona la mitad de las columnas por cabeza, ordenadas por la probabilidad total del paso previo. Se conserva la respuesta previa de las columnas omitidas y se redistribuye entre las columnas actualizadas solo su masa anterior. Es un prototipo para ventanas que ya se leyeron. Nunca selecciona tokens usando una ventana futura.

## Siete condiciones

| Nombre | Lectura para la ventana de consulta | Cálculo durante el repaso |
|---|---|---|
| oracle | Última caché FP32 | Implementación sin intervenir |
| dense | Última caché FP32 | Referencia alternativa con las mismas operaciones |
| final4 | Solo última caché en 4 bits | Completo |
| residual4 | Base y residuos en 4 bits | Completo |
| sparse | Última caché FP32 | Media ventana activa |
| columns | Última caché FP32 | Media ventana activa y media atención |
| combined | Base y residuos activos en 4 bits | Media ventana activa y media atención |

Cuantización simétrica por token, tensor y cabeza, valores de −7 a 7, dos por byte. Una escala FP16 por bloque y sesgo entero fijo de 8 para el almacenamiento. En los modos con residuos se cuantiza la diferencia frente a la reconstrucción anterior y se usa esa reconstrucción al mezclar la caché. Se contabiliza un índice int16 por posición activa y ejemplo cuando hay selección. La codificación se descodifica de nuevo antes de utilizarse y se comprueba que el resultado coincide.

## Qué medir

* Pérdida en nats por objetivo, exactitud, proporción de consultas cuya predicción cambia y diferencia máxima de logits. En pares, informar por separado los primeros ocho o doce objetivos y la proporción de bloques enteros resueltos. En texto informar la segunda ventana. Las semillas son las réplicas del entrenamiento.
* Medir bytes físicos de los tensores que se conservarían para reconstruir la caché. Separar valores, escalas e índices y registrar aparte los tensores de trabajo exclusivos de la atención aproximada. No confundir esos tamaños con pico de memoria, pesos ni espacio del asignador. En este modelo basta guardar la última caché. Guardar una cadena de diferencias puede costar más que comprimir directamente el último estado.
* Medir tiempo de CPU de extremo a extremo con un hilo, incluidos selección, cuantización y reconstrucción. La diferencia frente a la referencia incluye sobrecostos del prototipo en Python. No se dispone de la ruta CUDA de FlashLoop. Antes de puntuar se verifican identidad de la rama densa, causalidad y el empaquetado real de 4 bits sobre entradas sintéticas.

El [artículo FlashLoop](https://arxiv.org/abs/2609.29812) motiva la comparación. Aquí se adapta la idea a una ventana cerrada y una caché proyectada compartida. La arquitectura y las optimizaciones de hardware son diferentes.
