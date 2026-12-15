# Cómo medir si mejora el selector de reparaciones

Plan del 15 de diciembre de 2026, fijado antes de calcular los resultados de las tácticas. Es un estudio local con Lean y un selector programado. El estudio toma de RSI-Compass el diseño de dos ramas y de HyperAgents la separación entre resolver una tarea y elegir cómo cambiar el procedimiento que la resuelve. No ejecuta los modelos ni las tareas oficiales.

## Pregunta y unidad de medida

Ante una prueba de Mathlib que falla al aislarla de su archivo, ¿sirve aprender qué táctica sugerir si solo queda un intento por enunciado? ¿Se obtiene una ganancia adicional al actualizar por segunda vez el selector en otro conjunto de problemas? Cada fila vale un punto si la única táctica elegida por la política produce una prueba que Lean acepta. Se informa el porcentaje por partición, el número de grupos y los aciertos brutos. La habilidad medida depende de la biblioteca estándar, que puede contener lemas útiles.

## Selección antes de puntuar

* Se parte exclusivamente de la partición de entrenamiento del alineamiento de Mathlib 3 y 4. El hash SHA-256 del archivo comprimido de entrada es `d10fff31970f983b8fc65a7cfb6110ce100f7b78776aba746c8d6c464ab92dd2`. Se excluyen las filas que fallan los controles de forma y seguridad del primer intento de migración. La unidad es la declaración Lean 4 con nombre local nuevo.
* Se preseleccionan firmas breves de menos de 310 caracteres con vocabulario elemental. El filtro en `prepare.py` seleccionó 10.546 candidatas antes de mirar las respuestas de los selectores. Se exige que su proposición sea válida en Lean 4.36.0 con Std, sin variables implícitas automáticas y con las notaciones locales habituales para naturales y enteros. Se exige también un error al reutilizar la prueba original en ese entorno. Un error puede provenir de dependencias ausentes. No significa que el teorema original sea falso.
* Se quitan duplicados textuales de firma sin espacios, conservando el menor ID. Se agrupan por componente del alineamiento, archivo de Lean 4 y firma idéntica mediante unión transitiva antes de deduplicar. Grupos ordenados por tamaño descendente y luego por el hash de sus IDs ordenados. Se asigna cada grupo a la partición con menos filas, desempatando en orden D1, D2, E. Se publica el hash de esta asignación antes del cálculo de las tácticas. Si quedan menos de tres grupos, solo se informa la cobertura descriptiva.
* D1 y D2 son las dos rondas de aprendizaje. E queda fuera de la selección. Las salidas ya conocidas del proyecto general y la posibilidad de equivalencias matemáticas no detectadas impiden tratarlo como una prueba ciega externa.

## Presupuesto y política

El menú fijo en orden de desempate es `simp_all`, `rfl`, `omega`, `grind`, `decide`, `first | assumption | contradiction`, `constructor <;> simp_all` y `intros <;> simp_all <;> omega`. Se coloca cada opción después de `by`, sin leer el nombre, el cuerpo original, ni los mensajes de error para elegir. Se almacena una matriz booleana por tarea y opción. Un error o un exceso de presupuesto en una táctica da cero. Una interrupción de infraestructura se registra por separado y se reintenta antes de calcular estadísticas. El tope es de 40.000 heartbeats por declaración. Ambas ramas reutilizan exactamente las mismas respuestas de D2. Es paridad de consultas y límites, con tiempos de CPU y memoria variables.

El control inicial R0 usa siempre la primera opción. Cada actualización guarda los recuentos de éxitos por acción y por clase. Las clases se determinan en orden por sintaxis de la firma y se fijan antes de puntuar.

1. Secuencias si hay List, Array o String.
2. Aritmética si hay Nat, Int, Fin, ℕ o ℤ.
3. Lógica si hay Prop, True, False, ∨, ∧, ¬ o ↔.
4. Resto.

Tras observar un conjunto de entrenamiento, la política elige en cada clase la acción que maximiza `(éxitos locales + 4 × media global de la acción) / (filas locales + 4)`. Las medias globales usan todas las filas de aprendizaje disponibles para esa rama. Con una clase vacía se usa la mejor acción global. En D2 los recuentos se agregan a la memoria de partida. Esto comprueba si la memoria cambia lo que se gana en la actualización. La regla de actualización permanece fija. Una prueba de mejora del propio algoritmo de actualización exigiría además una ablación que separe la memoria acumulada del cambio de regla.

Se comparan R0, R1 entrenado en D1, R2-control entrenado solo en D2 y R2-tratamiento entrenado en D1 y D2. Todos eligen una opción por caso de E. También se informan cada táctica fija, la mejor acción global elegida solo con D1 y una cota retrospectiva si se pudieran probar las ocho opciones. La cota cuesta hasta ocho intentos y queda fuera de la comparación a un intento.

## Interpretación y controles

La ganancia de control es E(R2-control) menos E(R0). La de tratamiento es E(R2-tratamiento) menos E(R1). La diferencia de esas ganancias es la medida principal. Se comprueba si R2-tratamiento supera a R1 y si R1 supera a R0. Se informa una sensibilidad al eliminar un grupo de E por vez y un intervalo descriptivo al remuestrear grupos completos de E 10.000 veces con semilla 261218769, manteniendo las políticas fijas. Con pocos grupos la incertidumbre puede ser grande. Se conserva la señal aunque sea negativa.

Las pruebas ganadoras se reconstruyen en archivos limpios, sin pruebas de referencia ni intentos fallidos, con comprobación de axiomas y repetición de kernel desde cero. Se permiten únicamente propext, Classical.choice y Quot.sound. Se comprueba que la firma original permanezca intacta al cambiar el cuerpo. Las salidas se guardan separadas de los ejemplos de preentrenamiento para evitar duplicados y filtraciones. Si el control limpio discrepa de la matriz se invalida el acierto y se recalcula el análisis dejando registro del cambio.
