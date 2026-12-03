#!/usr/bin/env python
"""Ponto de entrada para executar comandos administrativos do Django."""
import os
import sys


def main():
    """Encaminha os argumentos recebidos para o sistema de comandos do Django."""
    # Informa ao Django qual módulo contém as configurações deste projeto.
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Não foi possível importar o Django. Verifique se ele está instalado "
            "no ambiente Python ativo e se o ambiente virtual foi ativado."
        ) from exc

    # Executa o comando solicitado, como migrate, test ou runserver.
    execute_from_command_line(sys.argv)


# Executa a função principal somente quando este arquivo é chamado diretamente.
if __name__ == '__main__':
    main()
