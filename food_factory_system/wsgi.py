import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE','food_factory_system.settings')
application=get_wsgi_application()
