from pathlib import Path
import environ
BASE_DIR=Path(__file__).resolve().parent.parent
env=environ.Env(DEBUG=(bool,False))
if (BASE_DIR/'.env').exists(): environ.Env.read_env(BASE_DIR/'.env')
SECRET_KEY=env('DJANGO_SECRET_KEY', default='unsafe-development-key-change-before-deployment')
DEBUG=env('DEBUG', default=True)
ALLOWED_HOSTS = ['mlimi-hub-mw.onrender.com', 'localhost', '127.0.0.1']
INSTALLED_APPS=[
'django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles',
'rest_framework','accounts','agriculture','scanner','marketplace','community','subscriptions','knowledge','core']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','whitenoise.middleware.WhiteNoiseMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.locale.LocaleMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='config.urls'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages','django.template.context_processors.i18n','core.context_processors.site_context']}}]
WSGI_APPLICATION='config.wsgi.application'
DATABASES={'default':env.db('DATABASE_URL', default=f'sqlite:///{BASE_DIR / "db.sqlite3"}')}
AUTH_USER_MODEL='accounts.User'
AUTHENTICATION_BACKENDS=['accounts.backends.PhoneOrEmailBackend']
AUTH_PASSWORD_VALIDATORS=[{'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator','OPTIONS':{'min_length':8}},{'NAME':'django.contrib.auth.password_validation.CommonPasswordValidator'}]
LANGUAGE_CODE='en'; LANGUAGES=[('en','English'),('ny','Chichewa')]; LANGUAGES=[('en','English'),('ny','Chichewa')]; LOCALE_PATHS=[BASE_DIR/'locale']; TIME_ZONE=env('TIME_ZONE',default='Africa/Blantyre'); USE_I18N=True; USE_TZ=True
STATIC_URL='static/'; STATIC_ROOT=BASE_DIR/'staticfiles'; STATICFILES_DIRS=[BASE_DIR/'static'] if (BASE_DIR/'static').exists() else []
MEDIA_URL='media/'; MEDIA_ROOT=BASE_DIR/'media'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
LOGIN_URL='accounts:login'; LOGIN_REDIRECT_URL='core:dashboard'; LOGOUT_REDIRECT_URL='core:home'
SESSION_COOKIE_HTTPONLY=True; CSRF_COOKIE_HTTPONLY=False; SECURE_CONTENT_TYPE_NOSNIFF=True; X_FRAME_OPTIONS='DENY'
if not DEBUG:
    SECURE_SSL_REDIRECT=True
    SESSION_COOKIE_SECURE=True
    CSRF_COOKIE_SECURE=True
    SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO', 'https')
LANGUAGE_COOKIE_SECURE=not DEBUG
LANGUAGE_COOKIE_HTTPONLY=True
LANGUAGE_COOKIE_SAMESITE='Lax'
LANGUAGE_COOKIE_PATH='/'
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = env('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD', default='')
EMAIL_TIMEOUT = 20
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', default='noreply@mlimihub.mw')
OTP_PROVIDER = env('OTP_PROVIDER', default='email')
REST_FRAMEWORK={'DEFAULT_PERMISSION_CLASSES':['rest_framework.permissions.IsAuthenticatedOrReadOnly'],'DEFAULT_THROTTLE_CLASSES':['rest_framework.throttling.AnonRateThrottle','rest_framework.throttling.UserRateThrottle'],'DEFAULT_THROTTLE_RATES':{'anon':'100/hour','user':'1000/hour'}}
GEMINI_API_KEY = env('GEMINI_API_KEY', default='')
