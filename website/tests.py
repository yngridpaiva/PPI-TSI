"""Testes de CRUD, validação, autenticação e documentação da API."""

from django.contrib.auth import get_user_model  # Obtém o modelo de usuário configurado pelo Django.
from decimal import Decimal
from django.urls import reverse  # Resolve nomes de rota sem codificar caminhos nos testes.
from rest_framework import status  # Fornece constantes legíveis para códigos HTTP.
from rest_framework.authtoken.models import Token  # Cria tokens reais para testar autenticação.
from rest_framework.test import APITestCase  # Oferece cliente de teste com suporte à API REST.

from .models import Categoria, Cliente, Produto  # Importa modelos usados nos testes de orçamento.


class ApiTests(APITestCase):  # Agrupa testes integrados dos endpoints da aplicação.
    def setUp(self):  # Prepara usuário e token válidos para cada teste.
        self.user = get_user_model().objects.create_user(username="aluna", password="Senha-forte-123")  # Cria um usuário de teste.
        self.token = Token.objects.create(user=self.user)  # Cria um token associado ao usuário.

    def test_item_crud_com_token_e_consulta_publica(self):  # Verifica os métodos CRUD e o acesso público de leitura.
        lista_url = reverse("item-list")  # Obtém a rota da coleção de itens.
        self.assertEqual(self.client.get(lista_url).status_code, status.HTTP_200_OK)  # Confirma que GET da coleção é público.
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")  # Envia o token nos próximos pedidos.
        criado = self.client.post(lista_url, {"nome": "Camiseta", "descricao": "Peça personalizada."}, format="json")  # Cria um item autenticado.
        self.assertEqual(criado.status_code, status.HTTP_201_CREATED)  # Confirma o código HTTP de criação.
        detalhe_url = reverse("item-detail", args=[criado.data["id"]])  # Obtém a rota do item criado.
        self.assertEqual(self.client.get(detalhe_url).status_code, status.HTTP_200_OK)  # Confirma a consulta individual.
        parcial = self.client.patch(detalhe_url, {"nome": "Camiseta atualizada"}, format="json")  # Atualiza parcialmente o item.
        self.assertEqual(parcial.status_code, status.HTTP_200_OK)  # Confirma o código HTTP da atualização parcial.
        completo = self.client.put(detalhe_url, {"nome": "Camiseta final", "descricao": "Descrição substituída."}, format="json")  # Substitui os campos editáveis do item.
        self.assertEqual(completo.status_code, status.HTTP_200_OK)  # Confirma o código HTTP da atualização completa.
        excluido = self.client.delete(detalhe_url)  # Exclui o item autenticado.
        self.assertEqual(excluido.status_code, status.HTTP_204_NO_CONTENT)  # Confirma o código HTTP da exclusão.
        ausente = self.client.get(detalhe_url)  # Consulta novamente o item excluído.
        self.assertEqual(ausente.status_code, status.HTTP_404_NOT_FOUND)  # Confirma o tratamento do registro inexistente.

    def test_escrita_sem_token_e_rejeitada(self):  # Confirma que operações de escrita exigem autenticação.
        resposta = self.client.post(reverse("item-list"), {"nome": "Sem token", "descricao": "Não deve ser salvo."}, format="json")  # Tenta criar um item sem credenciais.
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)  # Confirma a rejeição da requisição não autenticada.

    def test_validacoes_de_campos_obrigatorios_e_limites(self):  # Confirma validações de dados obrigatórios e valores mínimos.
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")  # Autentica as requisições de escrita.
        item_invalido = self.client.post(reverse("item-list"), {"nome": "Sem descrição"}, format="json")  # Envia um campo obrigatório ausente.
        self.assertEqual(item_invalido.status_code, status.HTTP_400_BAD_REQUEST)  # Confirma a resposta de validação inválida.
        categoria = self.client.post(reverse("categoria-list"), {"nome": "Teste"}, format="json")  # Cria a categoria necessária para o produto.
        produto_invalido = self.client.post(reverse("produto-list"), {"categoria": categoria.data["id"], "nome": "Produto inválido", "quantidade_minima": 0}, format="json")  # Envia quantidade abaixo do mínimo permitido.
        self.assertEqual(produto_invalido.status_code, status.HTTP_400_BAD_REQUEST)  # Confirma que o valor fora do limite é recusado.

    def test_valores_de_opcoes_predefinidas_sao_validados(self):  # Confirma que o status aceita somente as opções definidas no modelo.
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")  # Autentica a requisição protegida.
        cliente = Cliente.objects.create(nome="Cliente de teste", telefone="61999990000")  # Cria o cliente associado à solicitação.
        resposta = self.client.post(reverse("solicitacaoorcamento-list"), {"cliente": cliente.id, "status": "invalido"}, format="json")  # Envia um status não permitido.
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)  # Confirma que a opção inválida é recusada.

    def test_previa_e_resposta_do_pedido_calculam_valores_no_backend(self):  # Confirma cálculos autoritativos e a resposta da criação.
        categoria = Categoria.objects.create(nome="Camisetas")
        produto = Produto.objects.create(
            categoria=categoria,
            nome="Camiseta",
            tamanhos=["M", "G1"],
            preco_varejo=Decimal("35.00"),
            preco_atacado=Decimal("28.00"),
            quantidade_atacado=3,
            acrescimo_especial=Decimal("5.00"),
        )
        itens = [
            {
                "produto": produto.id,
                "quantidade": 2,
                "tamanho": "G1",
                "cor": "Preto",
                "subtotal": "0.00",
                "desconto": "999.00",
            },
            {
                "produto": produto.id,
                "quantidade": 1,
                "tamanho": "M",
                "cor": "Preto",
            },
        ]

        previa = self.client.post(
            reverse("solicitacaoorcamento-resumo"),
            {"itens": itens},
            format="json",
        )

        self.assertEqual(previa.status_code, status.HTTP_200_OK)
        self.assertEqual(previa.data["subtotal"], Decimal("115.00"))
        self.assertEqual(previa.data["desconto"], Decimal("21.00"))
        self.assertEqual(previa.data["frete"], Decimal("0.00"))
        self.assertEqual(previa.data["total"], Decimal("94.00"))
        self.assertTrue(previa.data["itens"][0]["atacado_aplicado"])
        self.assertEqual(Cliente.objects.count(), 0)

        resposta = self.client.post(
            reverse("solicitacaoorcamento-list"),
            {
                "cliente": {
                    "nome": "Ana Silva",
                    "telefone": "61999990000",
                },
                "itens": itens,
            },
            format="json",
        )

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data["subtotal"], Decimal("115.00"))
        self.assertEqual(resposta.data["desconto"], Decimal("21.00"))
        self.assertEqual(resposta.data["total"], Decimal("94.00"))
        self.assertEqual(
            resposta.data["itens"][0]["preco_unitario"],
            Decimal("40.00"),
        )

    def test_endpoint_de_token_rejeita_senha_incorreta_e_emite_token_valido(self):  # Verifica as credenciais inválidas e válidas.
        token_url = reverse("api-token-auth")  # Obtém a rota de emissão de tokens.
        invalido = self.client.post(token_url, {"username": "aluna", "password": "incorreta"}, format="json")  # Tenta autenticar com senha incorreta.
        self.assertEqual(invalido.status_code, status.HTTP_400_BAD_REQUEST)  # Confirma a rejeição das credenciais inválidas.
        valido = self.client.post(token_url, {"username": "aluna", "password": "Senha-forte-123"}, format="json")  # Solicita token com credenciais válidas.
        self.assertEqual(valido.status_code, status.HTTP_200_OK)  # Confirma a resposta de sucesso da autenticação.
        self.assertEqual(valido.data["token"], self.token.key)  # Confirma que a resposta contém o token do usuário.

    def test_documentacao_openapi_e_swagger_estao_disponiveis(self):  # Confirma a publicação do esquema e da interface Swagger.
        esquema = self.client.get(reverse("schema"))  # Solicita o esquema OpenAPI publicado.
        self.assertEqual(esquema.status_code, status.HTTP_200_OK)  # Confirma que o esquema está acessível.
        self.assertIn("/api/itens/", esquema.data["paths"])  # Confirma que o esquema lista os endpoints CRUD.
        self.assertIn("/api/auth/token/", esquema.data["paths"])  # Confirma que o esquema lista a autenticação.
        swagger = self.client.get(reverse("swagger-ui"))  # Solicita a interface interativa Swagger.
        self.assertEqual(swagger.status_code, status.HTTP_200_OK)  # Confirma que a documentação interativa está acessível.
