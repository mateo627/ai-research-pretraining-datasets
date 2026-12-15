# Dos ciclos de mejora en la investigación con IA

**Qué muestra la comparación.** En la tarea de Anthropic, una sola instancia de Opus 5.5 logró una mayor aceleración del paso de entrenamiento que cuatro de Opus 5. Un equipo de cuatro con Opus 5.5 logró el mejor resultado de estas cuatro configuraciones. Falta observar el efecto sobre modelos sucesores y comprobar si una nueva forma de coordinarse se transfiere a otros problemas.

[Wang, Favaro y Clark, The Anthropic Institute, 15 de diciembre de 2026](https://www.anthropic.com/institute/scaling-agents#how-agent-teams-scale-in-controlled-settings-of-ai-rd-and-science) · [PDF, pp. 15–16](https://assets.claude.com/0cc541ea7ca88ae952caee54060fba473d45947d.pdf#page=15) · [Resumen de una página](https://assets.claude.com/cf59910693c2c7a052a0ba62959907ca1ec2fcc3.pdf) · [Datos recalculados](results.json)

## Cuánto tarda la operación optimizada

El encargo consiste en modificar código para acelerar **una operación repetida durante el entrenamiento**. La diferencia entre el tiempo que se le concede al equipo y la duración del paso optimizado importa. Si el paso original durase 100 ms, se obtendrían los siguientes tiempos ilustrativos a partir del texto redondeado.

| Modelo | Un agente | Cuatro agentes | Tiempo con uno | Tiempo con cuatro |
|---|---:|---:|---:|---:|
| Opus 5 | ≈1,2× | ≈1,4× | 83 ms | 71 ms |
| Opus 5.5 | ≈1,9× | ≈2,2× | 53 ms | 45 ms |

La figura 12 sigue equipos de cuatro durante tres horas. Los valores finales sin redondear del gráfico son 1,0839× con Opus 4.8, 1,3934× con Opus 5 y 2,1782× con Opus 5.5. El párrafo que acompaña el diagrama aporta los valores de un agente. No publica repeticiones individuales de esas cuatro celdas ni barras de incertidumbre para el contraste. La extrapolación al tiempo de una corrida completa exige saber qué fracción de la corrida consume la operación. Si fuese el 40 %, una aceleración de 2,2× de esa parte daría 1 ÷ (0,6 + 0,4 ÷ 2,2) ≈ 1,28× en total.

## ¿Hay un efecto adicional al combinar las mejoras?

En este ejemplo, agrandar el equipo multiplica la aceleración por 1,167 con Opus 5 y 1,158 con Opus 5.5. Cambiar de modelo la multiplica por 1,583 con un agente y 1,571 con cuatro. El cociente de los efectos relativos del equipo es aproximadamente **0,9925**. En escala aditiva, la diferencia de diferencias de los multiplicadores es +0,1. La escala cambia la lectura. Si cada dato del párrafo se hubiera redondeado a la décima más cercana, el cociente podría estar entre 0,874 y 1,126 solo por ese redondeo. Ese rango mide sensibilidad aritmética. No es un intervalo de confianza.

Estas cuatro celdas comparan modelo y tamaño de equipo. El segundo ciclo del diagrama plantea que los equipos pueden crear **mejor software de coordinación**. Cambiar el número de agentes no aísla esa variable. Un cociente próximo a uno en una tarea tampoco descarta retroalimentación entre versiones futuras.

## Tres comprobaciones adicionales

- **Figura 9, Mythos 5.** Con cinco agentes, 1,5379× a las tres horas. Con veinte, 1,8877×. El equipo de veinte iguala o supera 1,5379× en el registro de 1,3833 h. El de cinco ya lo había logrado a las 2,625 h. Comparar tiempos hasta ese nivel da 1,90×. Comparar velocidades finales da 1,23×. Son preguntas distintas.
- **Figura 10, Fable 5.2.** Los 14 exponentes de la relación tiempo–tamaño van de 0,38 a 0,91, con mediana 0,67. Las dos tareas de demostración matemática dan 0,87 y 0,90. Son precedentes para evaluar el reparto del trabajo, con una muestra demasiado pequeña para fijar el valor de Lean. La ley ajustada es T(n) = W / n^λ. El informe también considera un tiempo fijo de preparación.
- **Figura 11, Fable 5.2.** Pasar de 10 a 100 agentes redujo el tiempo hasta el 50 % de la puntuación de referencia de 12,32 h a 2,90 h, a cambio de 2,55 veces más tokens de salida. Para el 95 %, los valores fueron 142,47 h y 13,61 h con 1,14 veces los tokens. Son razones calculadas sobre los gráficos agregados. No son costos monetarios ni horas de GPU.

## Qué probar en RECUR

1. **Datos y modelo.** Congelar un conjunto de problemas con familias disjuntas. Entrenar un selector inicial y otro con reparaciones verificadas. Mantener el mismo compilador, presupuesto y conjunto de evaluación. Medir enunciados originales resueltos y revisar si se colaron versiones equivalentes.
2. **Software.** Mantener fijo el selector. Comparar solicitudes aisladas con una cola de lemas y módulos identificados por firma, herramienta y huella del contexto. Una prueba con dependencias distintas no satisface automáticamente una solicitud del mismo nombre. Contar intentos, módulos repetidos, espera y tiempo de CPU hasta el mismo umbral.
3. **Efecto conjunto.** Cruzar ambas condiciones y reservar un segundo proyecto para transferencia. Evaluar si las mejoras sobreviven en el proyecto siguiente y si el sistema aprende a introducir cambios en la propia regla. El informe menciona una cola creada durante una prueba matemática. No proporciona una ablación cuantitativa de esa cola. En RECUR podemos medir primero la superposición de dependencias con un único proceso de coordinación.
4. **Separar escalas.** InfiLoop mezcla estados de una inferencia. Sleep refina la memoria de ventanas terminadas. La mejora del selector con datos nuevos opera entre ejecuciones. El diagrama de Anthropic describe un proceso de I+D entre generaciones. Avanzar en uno de estos niveles no establece mejoras en los demás.

## Reproducir

Ejecutar `python audit_scaling.py > actual.json`. El programa lee los datos públicos de cinco gráficos de la página sin ejecutar JavaScript, calcula las razones e informa las huellas de los CSV. También acepta una ruta al HTML guardado. Los elementos de presentación del sitio pueden cambiar sin que cambien las series. El SHA-256 del PDF completo consultado es `30ed5f8a2457f4fdbbf52b45ae0c93336acbd25393e40c0ceb0501dd582afd88`. Los valores calculados se refieren a la publicación consultada. No ejecutamos la infraestructura interna de Anthropic.
