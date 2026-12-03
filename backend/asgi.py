"""Configuração ASGI usada por servidores assíncronos para iniciar o Django."""

import os

from django.core.asgi import get_asgi_application

# Informa ao Django onde encontrar as configurações do projeto.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

# Disponibiliza a aplicação ASGI para o servidor de implantação.
application = get_asgi_application()
