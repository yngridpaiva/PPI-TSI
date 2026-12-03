"""Configuração WSGI usada por servidores síncronos para iniciar o Django."""

import os

from django.core.wsgi import get_wsgi_application

# Informa ao Django onde encontrar as configurações do projeto.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

# Disponibiliza a aplicação WSGI para o servidor de implantação.
application = get_wsgi_application()
