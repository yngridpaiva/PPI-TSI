def adicionar_respostas_de_erro(result, generator, request, public):
    # Acrescenta no Swagger os erros mais comuns de cada endpoint.
    # Só altera a DOCUMENTAÇÃO; o comportamento da API não muda.
    # Rotas em que excluir pode ser bloqueado por registros vinculados (RESTRICT).
    rotas_com_vinculo = ("/api/categorias/", "/api/produtos/", "/api/clientes/")

    for caminho, operacoes in result.get("paths", {}).items():
        for metodo, operacao in operacoes.items():
            if metodo not in ("get", "post", "put", "patch", "delete"):
                continue

            respostas = operacao.setdefault("responses", {})
            seguranca = operacao.get("security", [])

            # Endpoint exige login quando há segurança e nenhuma opção "sem login" ({}).
            exige_login = bool(seguranca) and {} not in seguranca

            # Envio de dados: pode haver erro de validação.
            if metodo in ("post", "put", "patch"):
                respostas.setdefault("400", {"description": "Dados inválidos ou campos obrigatórios ausentes."})

            # Endpoint protegido: sem token ou sem permissão.
            if exige_login:
                respostas.setdefault("401", {"description": "Não autenticado: token ausente ou inválido."})
                respostas.setdefault("403", {"description": "Sem permissão: exige usuário administrador."})

            # Rotas com ID: o registro pode não existir.
            if "{" in caminho:
                respostas.setdefault("404", {"description": "Registro não encontrado."})

            # Exclusão bloqueada por vínculo.
            if metodo == "delete" and caminho.startswith(rotas_com_vinculo):
                respostas.setdefault("409", {"description": "Não é possível excluir: existem registros vinculados."})

    return result