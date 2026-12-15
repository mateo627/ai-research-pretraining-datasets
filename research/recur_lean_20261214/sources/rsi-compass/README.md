# HyperAgents y RSI-Compass, del resultado publicado a un ensayo en Lean

**La mejora más útil para RECUR es aprender cómo elegir el próximo intento.** En el informe de RSI-Compass, cambiar el procedimiento de trabajo con GLM 5.3 Flash elevó Decision20K en 8,27 puntos. Al trasladarlo a Mixed40K perdió 2,82. Hay que conservar opciones y medir el costo de fijar una sola estrategia. Los resultados disponibles miden una ronda de mejora del investigador.

Se consultaron las fuentes el 15 de diciembre de 2026. [RSI-Compass v1](https://arxiv.org/abs/2612.18769v1) se registró el 11 de diciembre y el PDF muestra el 14. El marco de referencia es v0.1. Las versiones de cada tarea tienen numeración propia.

## Qué se pudo verificar

El archivo del [tablero público](https://hypervolve-ai.github.io/rsi-compass/) coincidió byte a byte con [data.js de la revisión 00e8ae5](https://github.com/hypervolve-ai/rsi-compass/blob/00e8ae5f1a7087c909fd7343215ca272b1e0c40f/leaderboard/site/data.js). También coincidió su contenido JSON con el de data.json y 155 campos de las tres [entradas de evolución](https://github.com/hypervolve-ai/rsi-compass/tree/00e8ae5f1a7087c909fd7343215ca272b1e0c40f/leaderboard/entries/evolution). Los archivos son distintas representaciones de los mismos resultados. El recálculo usa los agregados publicados. No se repitieron los entrenamientos ni se auditaron las trayectorias individuales.

* [60 resultados estáticos](recalculated/tier0.csv) cubren seis sistemas y diez tareas. Gemini 4 Neon lideró seis tareas. Hubo un empate entre Opus 5.5 y DeepSeek V4.1 Flash 1017 en BioHarness-Omics. Por eso hay once primeros puestos al contar empates.
* [25 diferencias calculables](recalculated/tier1.csv) coinciden al redondear a dos decimales con la tabla 5 del informe. Los cinco resultados de Skills Evolve en la tarea original faltan. Se conservan vacíos.
* [Estado del segundo nivel de mejora](recalculated/check.json). El tablero marca pendientes a HyperAgents y Skills Evolve. Hill Climb carece de entrada de ese nivel. No se publican los cuatro valores de ninguna comparación recursiva.

| Familia | Cambio de HyperAgents en Base | Cambio de HyperAgents en la tarea vecina | Skills Evolve en la vecina | Hill Climb en la vecina |
| --- | ---: | ---: | ---: | ---: |
| Posentrenamiento | +5,61 | +10,00 | +6,40 | +7,60 |
| JEV | +8,27 | −2,82 | +3,60 | −5,59 |
| Modelado de proteínas | +3,41 | +11,89 | +6,11 | +11,79 |
| DualBrain | +13,15 | +5,09 | +0,27 | +6,09 |
| BioAnalysis | +13,33 | +1,58 | +0,78 | +1,84 |

Se calcula cada cambio contra GLM sin actualizar en **la misma tarea** y versión, desde el estado inicial del objetivo. Por ejemplo, en Mixed40K la resta es 52,96 − 55,78. Las quince celdas de transferencia corresponden a cinco familias por tres métodos. Trece son positivas. Los métodos comparten problemas y controles. Esta fracción no estima una probabilidad de éxito sobre problemas nuevos. Las métricas son propias de cada tarea y se evita promediarlas entre familias.

En Decision20K, GLM pasó de 43,94 ± 4,21 a 52,21 ± 0,21, frente a 51,35 ± 0,52 de Gemini y 48,34 ± 2,83 de GPT-6.2 Sol. La ventaja de la media sobre Gemini fue de 0,86. Con ocho repeticiones por condición, la desviación estándar publicada se redujo unas veinte veces. No se dispone aquí de los pares por semilla para estimar una ventaja pareada. En BioHarness-Omics, el 93,33 corresponde a **Hill Climb**. HyperAgents obtuvo 91,11 y los mejores sistemas estáticos 88,89.

## Cómo funciona la optimización

En [Hyperagents, versión 2](https://arxiv.org/abs/2603.19461v2), Zhang y colaboradores describen DGM-H. El agente de tarea intenta resolver el problema. El metaagente propone cambios a partir de ejecuciones anteriores. El archivo de variantes permite explorar distintas líneas de desarrollo. El metaagente también es editable. En los experimentos principales la selección de progenitores sigue una regla diseñada por los autores y el evaluador queda fuera del mecanismo de edición. El [bucle de ejecución de Meta](https://github.com/facebookresearch/HyperAgents/blob/59a68f672dfb92c74aeb7e61535d776fb36e172d/generate_loop.py) incluye controles que desactivan componentes.

La ablación más informativa transfirió agentes de revisión de artículos y diseño de recompensas a la **evaluación** de soluciones olímpicas. A 50 iteraciones, los autores informan una mejora imp@50 de 0,620 al transferir solo el metaagente, 0,630 al transferir ambos, 0,100 con el agente de tarea y 0,000 sin transferencia. En ese experimento se mantiene fijo el metaagente transferido. Esto respalda medir cuánto aporta el procedimiento que propone mejoras. La calificación de soluciones y la demostración de teoremas son tareas distintas.

RSI-Compass evalúa otra configuración. Congela los pesos del modelo investigador y cambia habilidades o procedimientos. El modelo **objetivo** de una tarea de entrenamiento sí puede cambiar. La sección 3 y el [diseño de Skills Evolve](https://github.com/hypervolve-ai/rsi-compass/blob/00e8ae5f1a7087c909fd7343215ca272b1e0c40f/docs/design/skills-evolve.md) detallan el contenedor aislado y el presupuesto de 60 minutos, 45 en ProteinGym, del método de referencia. La entrada pública de HyperAgents no especifica ese presupuesto. Los números publicados por sí solos tampoco demuestran ausencia total de filtraciones.

## Prueba para RECUR

El [protocolo local de Lean](PROTOCOLO.md) confronta una sugerencia fija con una memoria de aciertos por tipo de enunciado. El verificador, los enunciados, las particiones y el límite de intentos quedan fuera del alcance del selector. Para medir una segunda actualización se comparan dos ramas sobre el mismo conjunto D2 y se evalúan cuatro versiones en un conjunto E reservado.

```text
ganancia de control     = E(R2 que parte de R0) − E(R0)
ganancia de tratamiento = E(R2 que parte de R1) − E(R1)
diferencia              = ganancia de tratamiento − ganancia de control
```

También importa la progresión estricta del tratamiento. Una diferencia positiva puede reflejar la memoria disponible o distintas dificultades de las tareas. Para atribuirla al algoritmo que cambia la política hay que separar esos efectos con controles. Este ensayo no ejecuta DGM-H ni certifica un resultado oficial del nivel 2.

## Versiones, acceso y reproducción

Cinco identificadores de versión de los resultados difieren del catálogo, con compatibilidad declarada en el tablero. Entre ellos se encuentran los dos JEV, medidos en 0.1.1 frente a la 0.2.0 del catálogo. El código de [RSI-Compass](https://github.com/hypervolve-ai/rsi-compass/blob/00e8ae5f1a7087c909fd7343215ca272b1e0c40f/LICENSE) se distribuye bajo Apache-2.0. Los [activos de Hugging Face](https://huggingface.co/datasets/hypervolve-ai/rsi-compass-assets) tienen acceso condicionado y términos propios. [Meta distribuye su implementación](https://github.com/facebookresearch/HyperAgents/blob/59a68f672dfb92c74aeb7e61535d776fb36e172d/LICENSE.md) bajo CC BY-NC-SA 4.0, con restricción de uso comercial. No se incorporó ese código al conjunto de entrenamiento.

Con Python 3.10 o posterior, en este directorio, ejecutar `python audit_compass.py --fetch verificacion` y comparar `verificacion` con `recalculated`. También se puede pasar una copia local de data.js en lugar de `--fetch`. El script verifica el SHA-256 antes de leer los datos como JSON. No ejecuta JavaScript. Las revisiones, fuentes y huellas están en [fuentes.json](fuentes.json).

## Comprobación experimental

En [el ensayo local de reparación de pruebas](RESULTADOS.md), las dos políticas finales acertaron los mismos 13 de 21 casos. La comparación distingue una recuperación tras caer en la primera ronda de una ventaja persistente por acumular experiencia.
