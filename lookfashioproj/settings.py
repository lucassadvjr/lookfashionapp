import os
from pathlib import Path
import environ
import django_heroku


# Inicializa o environ
env = environ.Env(DEBUG=(bool, False))

# Carrega variáveis do .env
environ.Env.read_env()

# Diretório base
BASE_DIR = Path(__file__).resolve().parent.parent



# Segurança
SECRET_KEY = env("SECRET_KEY", default="django-insecure-fallback")
DEBUG = env.bool("DEBUG", default=False)

ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[
    "lookfashion.vercel.app",
    "localhost",
    "127.0.0.1",
    "lookfashionapp.onrender.com",
    "*.vercel.app",
    "*",  # Fallback seguro
])

# Aplicações instaladas
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "lookfashionapp"
]

# Middlewares
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",  # WhiteNoise ativado para arquivos estáticos
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "lookfashioproj.urls"

# Templates
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "lookfashionapp.context_processors.carrinho_total",
                "lookfashionapp.context_processors.whatsapp_pedido",
            ],
        },
    },
]

WSGI_APPLICATION = "lookfashioproj.wsgi.application"

# Banco de dados (Heroku usa variável DATABASE_URL)
DATABASES = {
    "default": env.db("DATABASE_URL", default="sqlite:///db.sqlite3")
}

# Validação de senha
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Configuração de internacionalização
LANGUAGE_CODE = "pt-BR"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True

# Configuração de arquivos estáticos
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# Diretórios adicionais para arquivos estáticos (além dos apps)
STATICFILES_DIRS = [
    BASE_DIR / "static",
]


DEBUG = True
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'



# Configuração padrão de chaves primárias
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"



