from pathlib import Path
import os
from urllib.parse import urlparse, unquote
from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')
SECRET_KEY = os.getenv('SECRET_KEY', 'tobucks-local-development-key')
DEBUG = os.getenv('DJANGO_DEBUG', '1') == '1'
ALLOWED_HOSTS = os.getenv('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1,[::1]').split(',')
INSTALLED_APPS = ['django.contrib.auth', 'django.contrib.contenttypes', 'django.contrib.sessions', 'django.contrib.messages', 'django.contrib.staticfiles', 'app']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware', 'django.contrib.sessions.middleware.SessionMiddleware', 'django.middleware.common.CommonMiddleware', 'django.middleware.csrf.CsrfViewMiddleware', 'django.contrib.auth.middleware.AuthenticationMiddleware', 'django.contrib.messages.middleware.MessageMiddleware', 'django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF = 'tobucks.urls'
TEMPLATES = [{'BACKEND': 'django.template.backends.django.DjangoTemplates', 'DIRS': [BASE_DIR / 'app/templates'], 'APP_DIRS': True, 'OPTIONS': {'context_processors': ['django.template.context_processors.request', 'django.contrib.auth.context_processors.auth', 'django.contrib.messages.context_processors.messages']}}]
WSGI_APPLICATION = 'tobucks.wsgi.application'
db_url = os.getenv('DJANGO_DATABASE_URL') or os.getenv('DATABASE_URL', '')
db_url = db_url.replace('postgresql+psycopg2:', 'postgresql:', 1)
if not db_url:
	raise ImproperlyConfigured('Configura DJANGO_DATABASE_URL para conectar con PostgreSQL.')
db = urlparse(db_url)
if db.scheme not in ('postgres', 'postgresql') or not db.path.strip('/'):
	raise ImproperlyConfigured('DJANGO_DATABASE_URL debe apuntar a una base PostgreSQL válida.')
DATABASES = {'default': {'ENGINE': 'django.db.backends.postgresql', 'NAME': unquote(db.path.lstrip('/')), 'USER': unquote(db.username or ''), 'PASSWORD': unquote(db.password or ''), 'HOST': db.hostname or 'localhost', 'PORT': db.port or 5432}}
AUTH_USER_MODEL = 'app.User'
AUTHENTICATION_BACKENDS = ['app.backends.LegacyPasswordBackend']
LOGIN_URL = 'users.login'
LANGUAGE_CODE = 'es'
TIME_ZONE = 'America/Lima'
USE_TZ = True
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'
OMDB_API_KEY = os.getenv('OMDB_API_KEY', '')
