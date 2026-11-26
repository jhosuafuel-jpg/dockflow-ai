# Publicar DockFlow con GitHub Render y Supabase

## Estado de esta entrega

Código preparado y probado para publicación. Aún no se conectó a la cuenta del usuario de Supabase ni se publicó en Render: esas acciones requieren acceso autorizado a las cuentas. Se aprobaron 35 pruebas y se comprobó Gunicorn con página, estilos, JavaScript, estado y modelos. La conexión PostgreSQL se verificó a nivel de configuración, no contra una base de Supabase real.

## 1 Subir a GitHub

Extraer el ZIP. Entrar a la carpeta que contiene manage.py. En el repositorio dockflow-ai elegir «sube uno existente» y arrastrar LOS ARCHIVOS Y SUBCARPETAS que están dentro, no el ZIP ni su carpeta exterior. Comprobar que manage.py, requirements.txt, render.yaml, build.sh y start.sh queden directamente en la raíz. Escribir «Preparar DockFlow para Render y Supabase» en el mensaje de confirmación y confirmar los cambios.

El ZIP fue preparado sin base SQLite, entorno virtual ni claves. No añadir config_voz.local.json, .env, claves, contraseñas o db.sqlite3 al repositorio público. .gitignore protege subidas con Git, pero no debe usarse como sustituto de revisar los archivos al subirlos por el navegador.

## 2 Crear la conexión de Supabase

Crear un proyecto propio, o utilizar uno donde se haya otorgado permiso. Evitar conectar una base ajena solo porque se dispone de un enlace de inicio de sesión.

En el proyecto abrir Connect. Elegir el formato URI de PostgreSQL y la conexión **Session pooler**, normalmente en puerto 5432, si se necesita compatibilidad IPv4. Copiar la conexión y sustituir el marcador de contraseña por la contraseña DE LA BASE, no por la contraseña de GitHub ni por la clave API de Supabase. Si la contraseña tiene caracteres reservados de una URL, codificarlos correctamente. No enviar la URI con contraseña por chat ni subirla al repositorio.

Django utilizará el esquema **dockflow**, separado del esquema public y de otras aplicaciones. El arranque crea ese esquema si no existe y aplica sus migraciones. Se requiere un usuario PostgreSQL con permiso para crearlo. No se modifican esquemas de otras aplicaciones. No se necesita anon key ni service_role key: la conexión usa DATABASE_URL desde el servidor.

## 3 Crear el servicio en Render

Iniciar sesión en Render, conectar GitHub y seleccionar el repositorio dockflow-ai.

Ruta sencilla: New > Blueprint, seleccionar el repositorio y utilizar render.yaml. El archivo declara un servicio web y NO crea una base de datos en Render. Introducir DATABASE_URL cuando se solicite. Revisar el plan y la disponibilidad antes de confirmar. Los valores de DJANGO_SECRET_KEY y DOCKFLOW_SERVICE_TOKEN se generan en el servicio mediante el Blueprint.

Alternativa manual: New > Web Service, conectar el repositorio y usar estos valores:

| Campo | Valor |
|---|---|
| Nombre | dockflow-ai |
| Lenguaje | Python 3 |
| Rama | main |
| Root Directory | Vacío si manage.py está en la raíz |
| Build Command | bash build.sh |
| Start Command | bash start.sh |
| Health Check Path | /health/ |

Variables requeridas para la ruta manual:

| Variable | Valor |
|---|---|
| PYTHON_VERSION | 3.13.9 |
| DOCKFLOW_PRODUCTION | 1 |
| DATABASE_URL | URI real de PostgreSQL de Supabase |
| DJANGO_SECRET_KEY | Cadena aleatoria privada |
| DOCKFLOW_SERVICE_TOKEN | Código privado para habilitar ElevenLabs en la web pública |

Se puede generar cada cadena privada en el computador con `python -c "import secrets; print(secrets.token_urlsafe(48))"`. No publicar el resultado en GitHub.

## 4 Configurar ElevenLabs en Render

Añadir ELEVENLABS_API_KEY y ELEVENLABS_VOICE_ID en Environment. Opcional: ELEVENLABS_MODEL_ID=eleven_multilingual_v2. Utilizar los datos que ya se configuraron en el computador, pero introducirlos únicamente en el panel privado de Render.

En la web pública, seleccionar ElevenLabs y escribir el valor de DOCKFLOW_SERVICE_TOKEN en el campo «Código de voz para la versión pública». No compartir ese código en la documentación pública. La voz del navegador no requiere el código. Este control protege el uso de la clave de ElevenLabs; no constituye un inicio de sesión para los modelos de demostración.

No configurar un modelo de IA externo con costo en una web abierta sin añadir su control de acceso correspondiente. El asistente local funciona sin clave de IA y es el modo predeterminado de esta entrega.

## 5 Publicar y verificar

Esperar el estado Live y abrir la URL devuelta por Render. No es la dirección localhost y tampoco la dirección del repositorio GitHub.

1. Abrir la interfaz y verificar que carguen estilos y controles.
2. Crear un modelo, guardarlo, recargar y recuperarlo.
3. Ejecutar una simulación y comparar los tres escenarios.
4. Abrir /health/ en la misma URL: debe responder status ok.
5. Probar voz con la cuenta configurada y el código de voz.
6. Confirmar en Supabase que el esquema dockflow contenga las tablas del proyecto.

Si hay un error de base, revisar contraseña, usuario, host, puerto y tipo de pooler. Enviar solo el texto del error sin URI completa, claves o contraseñas. La salida de depuración está desactivada en producción.

## 6 Datos de demostración y datos anteriores

Al iniciar por primera vez se crean los tres modelos de ejemplo. Supabase empieza con esa demostración: no importa automáticamente la base SQLite del computador. Para llevar un modelo propio, exportarlo como JSON desde la versión local e importarlo en la publicada. El historial anterior no se migra por ese método.

La web pública es una demostración compartida: todos los visitantes ven y editan los mismos modelos. Utilizar solo datos académicos demostrativos.

## 7 Uso local con SQLite

La ausencia de DATABASE_URL mantiene SQLite. Extraer el ZIP y ejecutar INICIAR_WINDOWS.bat: las migraciones crean db.sqlite3 y seed_demo carga los ejemplos. Si se quiere conservar el trabajo anterior, cerrar ambas aplicaciones y copiar la base local anterior a esta carpeta antes de iniciar. Conservar una copia original. No subir esa base personal al repositorio público.

MCP sigue disponible mediante mcp_server.py y un cliente stdio local. Publicar Django no convierte automáticamente el servidor MCP stdio en un servicio MCP remoto.

## Documentación oficial

https://render.com/docs/deploy-django
https://supabase.com/docs/guides/database/connecting-to-postgres
