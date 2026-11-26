from pathlib import Path
import os
import dj_database_url
from django.core.exceptions import ImproperlyConfigured
BASE_DIR=Path(__file__).resolve().parent.parent
HOSTED=os.environ.get('RENDER','').lower()=='true' or os.environ.get('DOCKFLOW_PRODUCTION')=='1'
SECRET_KEY=os.environ.get('DJANGO_SECRET_KEY','')
if not SECRET_KEY:
    if HOSTED:raise ImproperlyConfigured('Configura DJANGO_SECRET_KEY en Render.')
    SECRET_KEY='dockflow-local-academic-demonstration-only'
DEBUG=False if HOSTED else os.environ.get('DJANGO_DEBUG','1')=='1'
ALLOWED_HOSTS=['127.0.0.1','localhost','testserver']+[s.strip()for s in os.environ.get('DJANGO_ALLOWED_HOSTS','').split(',')if s.strip()]
render_host=os.environ.get('RENDER_EXTERNAL_HOSTNAME','')
if render_host:ALLOWED_HOSTS.append(render_host)
CSRF_TRUSTED_ORIGINS=[s.strip()for s in os.environ.get('DJANGO_CSRF_TRUSTED_ORIGINS','').split(',')if s.strip()]
if render_host:CSRF_TRUSTED_ORIGINS.append('https://'+render_host)
INSTALLED_APPS=['django.contrib.contenttypes','django.contrib.staticfiles','terminal']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','whitenoise.middleware.WhiteNoiseMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='dockflow.urls'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True}]
WSGI_APPLICATION='dockflow.wsgi.application'
url=os.environ.get('DATABASE_URL','')
if url:
    if not url.startswith(('postgres://','postgresql://')):raise ImproperlyConfigured('DATABASE_URL debe ser una conexión PostgreSQL.')
    DATABASES={'default':dj_database_url.parse(url,conn_max_age=60,ssl_require=True)}
    DATABASES['default']['DISABLE_SERVER_SIDE_CURSORS']=True
    DATABASES['default']['CONN_HEALTH_CHECKS']=True
    DATABASES['default']['OPTIONS'].update({'options':'-c search_path=dockflow','connect_timeout':15})
elif HOSTED:raise ImproperlyConfigured('Configura DATABASE_URL con la conexión PostgreSQL de Supabase.')
else:DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':os.environ.get('DOCKFLOW_DB',str(BASE_DIR/'db.sqlite3')),'OPTIONS':{'timeout':20}}}
STATIC_URL='/static/'
STATICFILES_DIRS=[BASE_DIR/'static']
STATIC_ROOT=BASE_DIR/'staticfiles'
STORAGES={'default':{'BACKEND':'django.core.files.storage.FileSystemStorage'},'staticfiles':{'BACKEND':'whitenoise.storage.CompressedManifestStaticFilesStorage'}}
if HOSTED:
    SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')
    SECURE_SSL_REDIRECT=True
    SESSION_COOKIE_SECURE=True
    CSRF_COOKIE_SECURE=True
    SECURE_HSTS_SECONDS=3600
    SECURE_CONTENT_TYPE_NOSNIFF=True
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
LANGUAGE_CODE='es-ec'
TIME_ZONE='America/Guayaquil'
USE_TZ=True
DATA_UPLOAD_MAX_MEMORY_SIZE=1000000
