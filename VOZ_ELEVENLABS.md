# Hablar con DockFlow y escuchar respuestas con ElevenLabs

## Qué hace cada parte

- **Tu voz:** el botón «Hablar y ejecutar» usa el micrófono y el reconocimiento del navegador para transformar una orden en texto.
- **Acción:** Django interpreta la orden y configura, simula, consulta o compara; los indicadores siempre se calculan en el motor.
- **Respuesta:** ElevenLabs convierte la respuesta calculada en audio MP3 con la voz seleccionada. No calcula ni modifica resultados.

El enlace https://elevenlabs.io/app/speech-synthesis/text-to-speech es el editor de texto a voz de ElevenLabs. Para escuchar las respuestas automáticamente dentro de DockFlow se usa su API, no se necesita copiar cada resultado al editor.

## Activación en Windows

1. Extraer el ZIP nuevo en una carpeta diferente. Conservar la carpeta anterior y su base de datos.
2. Entrar a la cuenta de ElevenLabs. En **Developers > API Keys**, crear una clave con permiso para **Text to Speech** y lectura de voces. Copiar la clave completa al crearla. No enviarla por chat ni ponerla en capturas.
3. Cerrar la consola del DockFlow anterior con Ctrl+C para liberar el puerto 8000.
4. Ejecutar **CONFIGURAR_VOZ_ELEVENLABS_WINDOWS.bat**. Introducir la clave cuando la solicite: no se mostrará al escribir o pegar.
5. El configurador muestra hasta 100 voces disponibles en la cuenta. Elegir el número de una voz que guste al usuario, preferiblemente probada en español en ElevenLabs. Si la voz no aparece o falta el permiso de lectura, introducir su **Voice ID**, obtenido desde la selección de voces de ElevenLabs.
6. El configurador guarda `config_voz.local.json` únicamente en el computador y abre el lanzador normal. No compartir este archivo, porque contiene la clave. La copia entregada no contiene claves.
7. Dentro del simulador, en «Díselo al modelo», seleccionar **ElevenLabs · voz natural**.
8. Pulsar **Probar voz**. Se generará una breve presentación con la cuenta del usuario.
9. Marcar **Responder en voz alta**.
10. Pulsar **Hablar y ejecutar**, conceder permiso de micrófono y decir: **«Configura tres muelles y simula ocho horas»**.

El simulador debe modificar el modelo, calcular y responder con audio. El reproductor permite volver a escuchar el último audio sin generar otro. «Leer última respuesta» vuelve a usar el audio si el texto no cambió. «Detener voz» detiene la reproducción y descarta la respuesta de una petición anterior aún pendiente; detener no revierte una generación ya enviada al proveedor.

Para inicios posteriores basta ejecutar **INICIAR_WINDOWS.bat**. La configuración local permanece. Si cambias la clave o la voz, vuelve a ejecutar el configurador. También se admiten `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID` y `ELEVENLABS_MODEL_ID` como variables del servidor; tienen prioridad sobre el archivo local.

## Ejemplos de órdenes

1. «Configura tres muelles, sesenta camiones, llegadas cada seis minutos y servicio de veinticinco minutos».
2. «Simula ocho horas».
3. «Consulta resultados».
4. «Compara alternativas».

También puedes escribirlas. Si «Responder en voz alta» está activado, se escuchan tanto las respuestas de órdenes escritas como las habladas. Los botones generales de simulación conservan su comportamiento; para escuchar sus resultados se puede decir «consulta resultados».

## Modelos existentes

Para conservar TODOS tus modelos y el historial, detén ambas aplicaciones y copia tu archivo `db.sqlite3` anterior a la carpeta nueva, sustituyendo solo la base de demostración incluida. La estructura de las tablas no cambió. Mantén una copia de tu base original. Otra opción es exportar un modelo a JSON desde la aplicación anterior e importarlo en la nueva; esta opción no migra el historial.

## Compatibilidad y uso

- La cuenta y la clave de ElevenLabs deben tener acceso a la voz seleccionada y créditos disponibles. Se utiliza el modelo `eleven_multilingual_v2` y audio MP3.
- Seleccionar ElevenLabs y probar o leer una respuesta envía ese texto al proveedor y consume los créditos que correspondan a tu cuenta. El audio no se genera al abrir la aplicación.
- La clave solo se utiliza desde Django. No se envía al navegador ni se incluye en SQLite.
- No se clonan voces. Se utiliza una voz a la que la cuenta tenga acceso.
- Sin clave, Internet o cuota, se muestra el motivo y se puede elegir **Voz del navegador**. No se cambia de proveedor automáticamente.
- La voz de entrada depende de Chrome/Edge y del permiso del micrófono; ElevenLabs en esta versión se utiliza para las respuestas de salida, no para transcribir el micrófono.
- Si el navegador bloquea reproducción automática, usar el botón del reproductor de audio que aparece bajo los controles.

## Verificación realizada

Se aprobaron **30 pruebas**: las 21 del simulador y 9 de la integración de voz. Se comprobaron la petición MP3 con respuesta controlada, el envío correcto del texto, la separación de la clave, los errores de autenticación y conexión, los métodos HTTP y CSRF. En el navegador se verificaron los controles y el aviso de configuración faltante; una consulta de resultados siguió funcionando.

No se hizo una generación real con ElevenLabs porque no se suministró una clave, ni se verificó un micrófono físico del usuario. «Probar voz» permite comprobar la cuenta al configurarla en el computador. No se afirma que una voz específica haya sido escuchada o validada.

Referencias oficiales:
- API de texto a voz: https://elevenlabs.io/docs/api-reference/text-to-speech/convert
- Voces disponibles: https://elevenlabs.io/docs/api-reference/voices/search
- Clave de API: https://elevenlabs.io/docs/help-center/technical/how-do-i-authorize-myself-using-an-api-key
