from django.db.models import ProtectedError, RestrictedError
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    # NOVO: quando a exclusão é bloqueada por vínculo (RESTRICT), devolve 409
    # com uma mensagem clara, em vez de erro 500.
    if isinstance(exc, (ProtectedError, RestrictedError)):
        return Response(
            {"detail": "Não é possível excluir: existem registros vinculados."},
            status=409,
        )

    # Qualquer outro erro continua sendo tratado exatamente como antes.
    return exception_handler(exc, context)