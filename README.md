# DockFlow AI para Render y Supabase

La aplicación admite PostgreSQL mediante DATABASE_URL y SQLite cuando se ejecuta localmente sin esa variable. Incluye Gunicorn, WhiteNoise, scripts de construcción y arranque y render.yaml. Instrucciones de publicación: **PASOS_RENDER_SUPABASE.md**.

Para GitHub: subir el contenido de esta carpeta, con manage.py en la raíz. El paquete público no contiene db.sqlite3 ni claves. La base SQLite local se crea al ejecutar el lanzador; la base de Supabase se crea mediante migraciones en el esquema dockflow. Para conservar modelos previos, consultar la guía de publicación.

Estado: código preparado, 35 pruebas aprobadas y arranque Gunicorn comprobado. La conexión real a Supabase y el despliegue Render requieren acceso a las cuentas. No hay todavía una URL Render verificada.

En producción, la voz ElevenLabs requiere DOCKFLOW_SERVICE_TOKEN además de la clave y la voz del proveedor, para proteger el consumo de créditos. El código se introduce en la interfaz y no se almacena en el navegador. Los modelos de esta demostración son compartidos entre visitantes.

---

# Actualización: voz natural con ElevenLabs

Esta carpeta contiene el simulador completo y la integración ElevenLabs. Para activarla ejecuta **CONFIGURAR_VOZ_ELEVENLABS_WINDOWS.bat** y sigue **docs/VOZ_ELEVENLABS.md**. Requiere tu clave API, una voz de tu cuenta y créditos. La clave se introduce en tu equipo; no se incluye en esta entrega.

En la aplicación: selecciona **ElevenLabs · voz natural**, pulsa **Probar voz**, activa **Responder en voz alta** y utiliza **Hablar y ejecutar**. El micrófono interpreta tus órdenes; ElevenLabs lee las respuestas. Puedes seguir usando la voz del navegador sin configurar ElevenLabs.

Para conservar tu trabajo, copia tu `db.sqlite3` anterior a esta carpeta con ambas aplicaciones cerradas. Conserva primero una copia de seguridad. Más detalles en la guía de voz.

Validación actual: **30 pruebas aprobadas**. Integración ElevenLabs probada con respuestas controladas; la generación real queda disponible tras configurar tu cuenta.

---

# DockFlow AI — entrega académica completa

Simulador de muelles y atención de camiones con Django 5.2 LTS, SQLite, eventos discretos en Python, constructor visual de 3 a 6 elementos, asistente de texto/voz y servidor MCP Python SDK 1.x.

## Inicio en Windows

1. Extraer todo el ZIP en una carpeta. No ejecutar dentro del archivo comprimido.
2. Tener Python instalado: 3.13 recomendado por la guía; también compatible con 3.12. Marcar la opción de añadir Python a PATH durante su instalación.
3. Hacer doble clic en **INICIAR_WINDOWS.bat**. La primera vez instala las dependencias y necesita conexión. Mantener abierta la consola.
4. El navegador abrirá **http://127.0.0.1:8000/**. Si no abre, copiar esa dirección en Chrome o Edge.
5. Para detener el servidor: Ctrl+C en la consola.

Esta es la versión Django completa para ejecutar en el computador. El enlace web entregado anteriormente corresponde a la demostración inicial estática y no fue sustituido por este proyecto.

## Inicio manual

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py seed_demo
.venv\Scripts\python.exe ejecutar.py
```

En Linux/macOS: `sh iniciar_linux_mac.sh` o usar `.venv/bin/python` en lugar de `.venv\Scripts\python.exe`.

La base `db.sqlite3` está incluida y contiene los tres escenarios y un caso de validación. `seed_demo` no sobrescribe modelos existentes. La instalación no requiere Node.js, una cuenta de IA, una clave ni equipos físicos. El entorno virtual y Python no se incluyen: las dependencias se instalan con pip.

## Cómo usar

- Elegir un escenario guardado o crear uno nuevo.
- Agregar hasta cuatro muelles: acceso + muelles + salida = 3 a 6 elementos.
- Seleccionar una tarjeta para editar su nombre y posición. También se puede arrastrar. Cambiar la cantidad de muelles o el servicio modifica los resultados; mover las tarjetas solo cambia el diagrama.
- Pulsar **Guardar cambios** para persistir en SQLite. Simular y ejecutar órdenes también guardan primero.
- Pulsar **Simular operación** y **Reproducir** para explorar la jornada; la barra permite avanzar directamente.
- Pulsar **Comparar escenarios** para calcular situación inicial, cambio de capacidad y servicio 20% más rápido.
- Exportar CSV para resultados y comparación; JSON para un modelo editable. El historial permanece después de reiniciar.

## Texto y voz: acciones reales

Escribir una orden y pulsar **Ejecutar orden**. Para voz, pulsar **Hablar y ejecutar**, permitir el micrófono y pronunciar la orden. Se ejecuta automáticamente al terminar el reconocimiento.

1. **«Configura dos muelles».** Cambia el recurso, reconstruye el diagrama y guarda en SQLite.
2. **«Simula ocho horas».** Cambia la jornada a 480 minutos, ejecuta el motor y muestra indicadores.
3. **«Consulta resultados».** Recupera la última simulación de los parámetros actuales.
4. **«Compara alternativas».** Calcula los tres escenarios y muestra la recomendación.
5. **«Crea tres muelles, agrega cuarenta camiones y simula ocho horas».** Orden combinada.
6. **«Llegadas cada diez minutos y descarga de veinticinco minutos».** Modifica tiempos.

El motor de IA local usa un clasificador bayesiano entrenado con ejemplos de intenciones y extracción de entidades. Funciona sin API. Su confianza expresa la probabilidad relativa del clasificador, no la certeza de la simulación. Para comandos críticos se usan patrones explícitos y validación de rangos. La IA no genera resultados numéricos.

La voz requiere navegador compatible y permiso del usuario. Algunos proveedores de reconocimiento requieren Internet. No se verificó físicamente un micrófono en el equipo del usuario; texto y transcripción de voz usan el mismo endpoint probado. La lectura de respuesta utiliza síntesis de voz del navegador y es opcional.

## Modelo de IA mediante API (opcional, implementado)

Si el docente exige expresamente un modelo de IA mediante API, usar `CONFIGURAR_IA_API_WINDOWS.bat` e indicar la URL completa compatible con `chat/completions`, el identificador del modelo disponible y su clave si corresponde. También se admiten servidores locales compatibles: por ejemplo, una instancia de Ollama con un modelo previamente instalado.

Variables del servidor: `DOCKFLOW_AI_URL`, `DOCKFLOW_AI_MODEL`, `DOCKFLOW_AI_KEY`. En ausencia de configuración o si falla la API se utiliza IA local y se indica en pantalla. La API solo devuelve acciones y parámetros; el motor calcula todo. El adaptador fue probado con una respuesta controlada; no se hizo una llamada a una cuenta real porque no se suministraron credenciales. No se incluyen claves ni se guardan en SQLite. Al configurar una API externa, el texto de la orden se envía a ese proveedor.

## MCP real

El servidor `mcp_server.py` ofrece cuatro herramientas mediante **stdio**:

| Herramienta | Acción |
|---|---|
| `listar_modelos` | Devuelve IDs y modelos reales en SQLite. |
| `configurar_modelo` | Guarda recursos, llegadas, servicio y jornada. |
| `ejecutar_simulacion` | Ejecuta el motor y guarda resultados. |
| `comparar_escenarios` | Calcula situación inicial y dos alternativas. |

Conectar el archivo desde un cliente MCP compatible. Generar rutas correctas para este computador:

```powershell
.venv\Scripts\python.exe generar_config_mcp.py
```

- `mcp_config.json`: bloque `mcpServers` para clientes que utilizan JSON.
- `mcp_codex.toml`: bloque para añadir a la configuración MCP de Codex. No sobrescribir la configuración completa del cliente: incorporar solo ese bloque.
- El `command` debe apuntar al Python del entorno virtual y el argumento a `mcp_server.py` con ruta absoluta.
- El servidor MCP usa la misma base SQLite y puede funcionar aunque Django web esté apagado. Tras cambios por MCP, recargar el modelo en la interfaz.
- No iniciar `mcp_server.py` a mano esperando una página: espera mensajes JSON-RPC por entrada estándar.
- Prueba autónoma con un cliente MCP real: `.venv\Scripts\python.exe verify_mcp.py`. Usa una base temporal y no modifica tus modelos.

La conexión y ejecución real de las cuatro herramientas se verificaron; evidencia en `evidence/mcp_test.json`.

## Pruebas y documentación

```powershell
.venv\Scripts\python.exe manage.py test -v 2
.venv\Scripts\python.exe verify_mcp.py
```

- `docs/INFORME_Y_DEMOSTRACION.md`: modelo, fórmulas, escenarios, validación y guion de exposición.
- `docs/LEER_PRIMERO.html`: guía visual imprimible y resumen de cumplimiento.
- `evidence/tests.txt`: resultado de 21 pruebas automatizadas.
- `evidence/mcp_test.json`: integración MCP real.
- `evidence/three_scenarios.json`: resultados reproducibles.
- `evidence/browser_qa.md`: revisión de interfaz realizada.

Entorno de validación: Python 3.12.14, Django 5.2.19, MCP SDK 1.29.0, SQLite de Python y navegador Chromium. Python 3.13 es la versión de referencia de la asignatura; no se afirma haber ejecutado las pruebas en 3.13. Windows requiere verificar localmente la instalación y el permiso de voz.

## Estructura

`dockflow/`: configuración y rutas. `terminal/engine.py`: simulación. `terminal/assistant.py`: IA e interpretación. `terminal/services.py`: operaciones compartidas por web y MCP. `terminal/models.py`: persistencia. `static/` y `templates/`: interfaz. `terminal/migrations/`: creación reproducible de tablas. `requirements.txt`: dependencias directas fijadas. `db.sqlite3`: base lista para usar.

Aplicación académica local de un usuario; no incluye autenticación multiusuario ni despliegue público. Para alojarla en Internet se requiere un servicio que ejecute Python/Django y conserve SQLite; el hosting estático del enlace anterior no ejecuta este backend.
