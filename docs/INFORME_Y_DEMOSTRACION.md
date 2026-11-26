# DockFlow AI: simulador inteligente de muelles y atención de camiones

## Objetivo

Se desarrolló un simulador que permitió evaluar la cantidad de muelles de una terminal y los tiempos de atención de camiones mediante modelos editables por interfaz, texto o voz. Los indicadores se obtuvieron mediante simulación de eventos discretos, con persistencia en SQLite y acceso a operaciones mediante MCP.

## Problema y decisión logística

Una terminal recibió camiones que debieron esperar cuando sus muelles estuvieron ocupados. Se comparó mantener la capacidad inicial, habilitar otro muelle o reducir el tiempo de servicio. La pregunta fue: ¿qué alternativa permitió completar más camiones durante la jornada con menor costo estimado?

Los datos utilizados fueron demostrativos y editables; no representaron registros medidos de una empresa. La recomendación se basó en las condiciones ingresadas y no sustituyó una validación de campo.

## Modelo y componentes

Se representaron un acceso, de uno a cuatro muelles y una salida. En total, el modelo incluyó entre tres y seis elementos. El constructor permitió seleccionarlos, renombrarlos y modificar su posición. La posición fue una propiedad de visualización; no intervino en distancias, desplazamientos ni costos. El número de muelles sí modificó la capacidad del sistema.

Se empleó una fila común y disciplina FIFO. Cada camión se asignó al primer muelle disponible. En caso de empate, se eligió el de menor índice. Los muelles fueron idénticos; no se modelaron fallas, abandono de fila ni capacidad limitada del patio. La primera llegada ocurrió en el minuto cero. Se admitieron únicamente llegadas anteriores al cierre de jornada. El registro calculó la finalización de todos los camiones admitidos, incluso después del cierre.

En modo constante se utilizaron los tiempos ingresados. En modo variable, los intervalos entre llegadas siguieron una distribución exponencial con media igual al intervalo configurado; el servicio siguió una distribución uniforme entre 0,7 y 1,3 veces el servicio promedio. Se usó una semilla para repetir cada experimento. Las alternativas utilizaron las mismas llegadas y los mismos factores de servicio.

## Cálculos

Para el camión i se definieron llegada A_i, servicio S_i, inicio B_i y finalización C_i. Para cada muelle j se mantuvo su próxima disponibilidad F_j.

- Muelle asignado: el de menor F_j.
- Inicio: B_i = máximo(A_i, F_j).
- Finalización: C_i = B_i + S_i.
- Espera: W_i = B_i − A_i.
- Espera media: suma de W_i dividida entre los camiones admitidos.
- Completados al cierre: cantidad de camiones con C_i menor o igual a la duración H.
- Ocupación: 100 × suma del tiempo ocupado dentro de [0,H], dividida entre número de muelles × H.
- Fila máxima: mayor cantidad simultánea de camiones que llegaron y todavía no iniciaron servicio dentro de la jornada.
- Costo: muelles × costo por muelle/hora × H/60 + suma de minutos de espera dentro de la jornada × costo de espera por camión/hora / 60.

La espera media consideró todos los camiones admitidos hasta el inicio efectivo de su servicio, aunque sucediera después del cierre. Por ello, una jornada congestionada pudo presentar una espera media mayor que el tiempo observado hasta el cierre. La ocupación, el costo y la fila máxima se limitaron a la jornada. El tiempo posterior de atención quedó visible en el registro y no se facturó dentro del costo de jornada.

## Tres escenarios demostrativos

Se utilizaron 30 camiones, llegadas cada 10 minutos, jornada de 480 minutos, costo por muelle de USD 12/h y costo de espera de USD 20 por camión/h. Se ejecutó el modo constante.

La siguiente tabla presentó los resultados calculados por el motor.

| Escenario | Muelles | Servicio (min) | Espera media (min) | Completados | Ocupación | Fila máxima | Costo jornada (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Situación inicial | 1 | 25 | 217,50 | 19/30 | 100,00 % | 18 | 1 829,33 |
| Alternativa 1: capacidad | 2 | 25 | 35,00 | 30/30 | 78,13 % | 6 | 542,00 |
| Alternativa 2: servicio ágil | 1 | 20 | 145,00 | 24/30 | 100,00 % | 15 | 1 446,00 |

Se recomendó habilitar dos muelles bajo estos supuestos, porque se completaron los 30 camiones durante la jornada. La espera media pasó de 217,50 a 35 minutos, lo que representó una reducción de aproximadamente 83,9 %. El costo de jornada estimado pasó de USD 1 829,33 a USD 542,00. La elección automática priorizó completar más camiones y, entre alternativas con el mismo cumplimiento, el menor costo y luego la menor espera.

La estimación fue condicional: con dos muelles y los tiempos ingresados, se estimó completar 30 camiones en ocho horas. No se trató de una predicción estadística validada con datos históricos. El escenario de servicio ágil supuso una reducción del 20 % del tiempo de servicio; no se añadió la inversión necesaria para conseguirla. Esa inversión y la disponibilidad de espacio y operarios debieron evaluarse antes de una decisión real.

## Validación manual

Se utilizaron tres camiones, un muelle, llegadas cada diez minutos, servicio de 25 minutos y jornada de 100 minutos.

La tabla permitió comprobar cada evento.

| Camión | Llegada | Inicio | Finalización | Espera |
|---|---:|---:|---:|---:|
| 1 | 0 | 0 | 25 | 0 |
| 2 | 10 | 25 | 50 | 15 |
| 3 | 20 | 50 | 75 | 30 |

La espera media fue (0 + 15 + 30)/3 = 15 minutos. El muelle permaneció ocupado 75 de los 100 minutos: 75 %. Se completaron tres camiones. En el minuto 20 existieron dos camiones esperando, de modo que la fila máxima fue dos. Con los costos demostrativos, el costo del muelle fue USD 20 y el de espera USD 15: total USD 35.

El motor, el endpoint web, el cliente MCP y la vista del navegador reprodujeron el caso controlado. Las pruebas verificaron también el cierre de jornada, la disciplina FIFO, la ausencia de solapamiento por muelle, la reproducibilidad, el rechazo de parámetros inválidos, la protección CSRF, la persistencia y las órdenes combinadas. Se aprobaron 21 pruebas automatizadas y una prueba de integración MCP mediante stdio.

## IA, voz y MCP

Se incorporó un clasificador bayesiano local de intenciones, entrenado con ejemplos en español. La extracción de entidades reconoció cantidades, tiempos y recursos. Se implementaron cuatro acciones: configurar, simular, consultar y comparar. Las órdenes explícitas utilizaron patrones para mejorar su interpretación. Todos los valores se validaron antes de guardarse.

La voz transcribió la instrucción mediante el navegador y ejecutó el mismo servicio que el texto. La síntesis de respuesta fue opcional. La compatibilidad del micrófono y del proveedor de reconocimiento dependió del equipo. La prueba con micrófono físico quedó pendiente para el computador del usuario; se verificó el recorrido de ejecución a partir del texto transcrito.

También se implementó un adaptador para un modelo de IA por API compatible con chat/completions. Su prueba utilizó una respuesta controlada. No se utilizó una cuenta real ni se requirió una clave para el modo local. La IA solo interpretó instrucciones; no produjo indicadores ni cifras de recomendación por generación de texto.

El servidor MCP expuso cuatro herramientas funcionales: listar modelos, configurar el modelo, ejecutar simulación y comparar escenarios. La integración se probó mediante un cliente MCP real y una base temporal; la aplicación web y MCP compartieron el mismo motor y la misma capa de servicios.

## Correspondencia con los requisitos

| Requisito | Implementación y evidencia |
|---|---|
| Aplicación Django + SQLite | `dockflow/`, modelos ORM, migraciones y `db.sqlite3`. Crear, editar y guardar desde la interfaz. |
| Constructor visual | Diagrama de 3 a 6 elementos, selección, edición, arrastre, agregar y quitar muelles. |
| Motor e indicadores | `terminal/engine.py`: eventos discretos, espera, ocupación, atendidos, fila máxima y costo. |
| IA con texto y voz | Clasificador local, adaptador API y cuatro acciones; reconocimiento y síntesis del navegador. |
| MCP | `mcp_server.py`; cuatro herramientas, dos de ellas configuran y simulan. Prueba stdio real. |
| Escenarios y resultados | Situación inicial y dos alternativas calculadas con recomendación y estimación condicional. |
| Validación | Caso manual, 21 pruebas, integración MCP y revisión de interfaz. |
| Entrega | Código, SQLite, dependencias, lanzadores, documentación y evidencia. |

## Guion de demostración: 6 a 8 minutos

1. Presentar la decisión: reducir esperas de camiones y evaluar capacidad.
2. Abrir la aplicación. Seleccionar «Situación inicial». Mostrar un acceso, un muelle y una salida.
3. Crear un nuevo modelo, agregar un muelle, editar el nombre de una tarjeta y guardarlo. Recargar el modelo para evidenciar SQLite.
4. Volver a «Situación inicial». Simular y reproducir. Explicar espera, ocupación y completados.
5. Escribir o decir «configura dos muelles». Mostrar que el diagrama cambia. Decir «simula ocho horas» y «consulta resultados».
6. Volver a la situación inicial sin cambiar sus parámetros (si se modificó, restablecer un muelle y servicio 25). Pulsar «Comparar escenarios». Presentar las tres alternativas, la recomendación y la exportación CSV.
7. Abrir «Guía y validación» y cargar el caso manual. Explicar las esperas 0, 15 y 30, media 15 y ocupación 75 %.
8. Mostrar las herramientas en un cliente MCP o ejecutar `verify_mcp.py`. Señalar configuración, simulación y resultados reales.

Antes de exponer, verificar el permiso del micrófono en Chrome o Edge. Si no está disponible, la alternativa por texto permite ejecutar las mismas órdenes. Para evidenciar el requisito hablado, comprobar el dictado en el computador utilizado para la exposición.

## Referencias técnicas consultadas

- Django Software Foundation. Documentación Django 5.2, tutorial y bases de datos. https://docs.djangoproject.com/en/5.2/intro/tutorial02/
- Model Context Protocol. Python SDK v1. https://py.sdk.modelcontextprotocol.io/v1/

Las versiones fijadas se especificaron en `requirements.txt`. La validación se realizó con Python 3.12.14; Python 3.13 fue la versión recomendada en la guía de la asignatura.
