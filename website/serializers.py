
"""Serializadores e exemplos usados pela API e pela documentação OpenAPI."""

from decimal import Decimal

from django.db import transaction  # NOVO: permite criar a solicitação e seus itens em uma única transação.
from drf_spectacular.utils import OpenApiExample, extend_schema, extend_schema_serializer  # Importa recursos para documentar exemplos de entrada e saída.
from rest_framework import serializers  # Importa os serializadores do Django REST Framework.
from .models import (
    Categoria,
    Cliente,
    ConfiguracaoLoja,
    ItemOrcamento,
    Portfolio,
    Produto,
    ProdutoImagem,
    SolicitacaoOrcamento,
)  # Importa os modelos expostos pelos endpoints.
import re



def _resource_examples(resource_name, request_data, response_data):  # Agrupa exemplos de requisição e saída para um recurso.
    return [  # Devolve exemplos separados para entrada e saída na documentação.
        OpenApiExample(  # Cria um exemplo que aparece no corpo de requisição.
            name=f"Requisição - {resource_name}",  # Nomeia o exemplo de entrada.
            summary=f"Exemplo de criação de {resource_name}.",  # Resume a finalidade do exemplo.
            value=request_data,  # Define os campos enviados pelo cliente.
            request_only=True,  # Exibe este exemplo apenas nas requisições.
        ),  # Finaliza o exemplo de requisição.
        OpenApiExample(  # Cria um exemplo que aparece no corpo de resposta.
            name=f"Resposta - {resource_name}",  # Nomeia o exemplo de saída.
            summary=f"Exemplo de resposta de {resource_name}.",  # Resume a finalidade do exemplo.
            value=response_data,  # Define os campos devolvidos pela API.
            response_only=True,  # Exibe este exemplo apenas nas respostas.
        ),  # Finaliza o exemplo de resposta.
    ]  # Finaliza a lista de exemplos.


@extend_schema_serializer(examples=_resource_examples(  # Associa exemplos de entrada e saída ao esquema de Categoria.
    "Categoria",  # Identifica o recurso documentado.
    {"nome": "Camisetas", "descricao": "Peças personalizadas.", "ativo": True},  # Exemplifica os campos de entrada da categoria.
    {"id": 1, "nome": "Camisetas", "descricao": "Peças personalizadas.", "ativo": True, "criado_em": "2026-01-01T10:00:00Z", "atualizado_em": "2026-01-01T10:00:00Z"},  # Exemplifica a resposta completa.
))  # Finaliza os exemplos do serializador.


class CategoriaSerializer(serializers.ModelSerializer):  # Converte categorias entre modelos Django e JSON.
    """Serializa os campos do modelo Categoria."""  # Explica a função deste serializador.

    class Meta:  # Declara as opções do serializador.
        model = Categoria  # Associa o serializador ao modelo Categoria.
        fields = "__all__"  # Expõe todos os campos do modelo.

@extend_schema_serializer(examples=_resource_examples(
    "ProdutoImagem",
    {
        "produto": 1,
        "url_imagem": "https://exemplo.com/camiseta.jpg",
        "texto_alternativo": "Camiseta azul",
        "imagem_principal": True
    },
    {
        "id": 1,
        "produto": 1,
        "url_imagem": "https://exemplo.com/camiseta.jpg",
        "arquivo": None,
        "texto_alternativo": "Camiseta azul",
        "imagem_principal": True,
        "criado_em": "2026-01-01T10:00:00Z"
    }
))  # Finaliza os exemplos do serializador.


class ProdutoImagemSerializer(serializers.ModelSerializer):  # Converte imagens de produto entre modelos Django e JSON.
    """Serializa imagens de produtos, aceitando arquivos enviados ou URLs externas."""

    class Meta:
        model = ProdutoImagem
        fields = "__all__"
        read_only_fields = ("id", "criado_em")

    def validate(self, attrs):
        # Recupera os valores enviados na requisição.
        arquivo = attrs.get("arquivo")
        url_imagem = attrs.get("url_imagem")

        # Em atualizações, preserva os valores existentes quando
        # o campo não foi enviado na requisição.
        if self.instance:
            if "arquivo" not in attrs:
                arquivo = self.instance.arquivo

            if "url_imagem" not in attrs:
                url_imagem = self.instance.url_imagem

        # Exige pelo menos uma fonte de imagem.
        if not arquivo and not url_imagem:
            raise serializers.ValidationError(
                "Informe um arquivo de imagem ou uma URL externa."
            )

        return attrs



@extend_schema_serializer(examples=_resource_examples(
    "Produto",
    {
        "categoria": 1,
        "tipo": "camisa",
        "nome": "Camiseta básica",
        "subtitulo": "Camiseta personalizada",
        "descricao": "Camiseta para personalização.",
        "tecnica": "Silk screen",
        "area_impressao": "Frente e costas",
        "cores": [
            {"nome": "Preto", "hex": "#000000"},
            {"nome": "Branco", "hex": "#FFFFFF"}
        ],
        "tamanhos": ["P", "M", "G", "GG"],
        "materiais": [
            {"nome": "Algodão", "descricao": "Tecido confortável."}
        ],
        "modelos": ["Regular", "Babylook"],
        "quantidade_minima": 10,
        "preco_varejo": "35.00",
        "preco_atacado": "28.00",
        "quantidade_atacado": 20,
        "ativo": True
    },
    {
        "id": 1,
        "categoria": 1,
        "categoria_nome": "Camisetas",
        "tipo": "camisa",
        "nome": "Camiseta básica",
        "slug": "camiseta-basica",
        "subtitulo": "Camiseta personalizada",
        "descricao": "Camiseta para personalização.",
        "tecnica": "Silk screen",
        "area_impressao": "Frente e costas",
        "cores": [
            {"nome": "Preto", "hex": "#000000"},
            {"nome": "Branco", "hex": "#FFFFFF"}
        ],
        "tamanhos": ["P", "M", "G", "GG"],
        "materiais": [
            {"nome": "Algodão", "descricao": "Tecido confortável."}
        ],
        "modelos": ["Regular", "Babylook"],
        "quantidade_minima": 10,
        "preco_varejo": "35.00",
        "preco_atacado": "28.00",
        "quantidade_atacado": 20,
        "acrescimo_especial": None,
        "ativo": True,
        "imagens": [],
        "criado_em": "2026-01-01T10:00:00Z",
        "atualizado_em": "2026-01-01T10:00:00Z"
    }
))


class ProdutoSerializer(serializers.ModelSerializer):
    """Serializa os dados do produto, incluindo categoria e imagens relacionadas."""

    # Retorna o nome da categoria para facilitar a exibição no frontend.
    categoria_nome = serializers.CharField(
        source="categoria.nome",
        read_only=True
    )

    # Retorna todas as imagens cadastradas para o produto.
    imagens = ProdutoImagemSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Produto
        fields = "__all__"
        read_only_fields = (
            "id",
            "slug",
            "criado_em",
            "atualizado_em"
        )


@extend_schema_serializer(examples=_resource_examples(  # Associa exemplos de entrada e saída ao esquema de Cliente.
    "Cliente",  # Identifica o recurso documentado.
    {"nome": "Ana Silva", "telefone": "61999990000", "email": "ana@example.com"},  # Exemplifica os campos de entrada do cliente.
    {"id": 1, "nome": "Ana Silva", "telefone": "61999990000", "email": "ana@example.com", "criado_em": "2026-01-01T10:00:00Z"},  # Exemplifica a resposta completa.
))  # Finaliza os exemplos do serializador.


class ClienteSerializer(serializers.ModelSerializer):  # Converte clientes entre modelos Django e JSON.
    """Serializa os campos do modelo Cliente."""  # Explica a função deste serializador.

    class Meta:  # Declara as opções do serializador.
        model = Cliente  # Associa o serializador ao modelo Cliente.
        fields = "__all__"  # Expõe todos os campos do modelo.
        # NOVO: impede que o cliente ou a aplicação alterem o identificador e a data de criação.
        read_only_fields = ("id", "criado_em")


@extend_schema_serializer(examples=_resource_examples(  # Associa exemplos de entrada e saída ao esquema de ItemOrcamento.
    "ItemOrcamento",  # Identifica o recurso documentado.
    {
        "produto": 1,
        "quantidade": 2,
        "tamanho": "M",
        "cor": "Azul",
        "observacoes_personalizacao": "Estampa na frente.",
        "referencia_arte": "https://exemplo.com/arte.png",
    },  # Exemplifica os dados enviados dentro da solicitação, sem exigir o ID da solicitação.
    {
        "id": 1,
        "solicitacao": 1,
        "produto": 1,
        "quantidade": 2,
        "tamanho": "M",
        "cor": "Azul",
        "observacoes_personalizacao": "Estampa na frente.",
        "referencia_arte": "https://exemplo.com/arte.png",
    },  # Exemplifica a resposta completa.
))  # Finaliza os exemplos do serializador.


class ItemOrcamentoSerializer(serializers.ModelSerializer):  # Converte itens de orçamento entre modelos Django e JSON.
    """Serializa os campos do modelo ItemOrcamento."""  # Explica a função deste serializador.

    # O cliente informa o ID de um produto existente e ativo.
    # O vínculo com a solicitação será preenchido automaticamente na criação.
    produto = serializers.PrimaryKeyRelatedField(
        queryset=Produto.objects.filter(
            ativo=True,
            categoria__ativo=True
        )
)

    class Meta:  # Declara as opções do serializador.
        model = ItemOrcamento  # Associa o serializador ao modelo ItemOrcamento.
        fields = "__all__"  # Expõe todos os campos do modelo.
        # O ID do item e a solicitação relacionada são definidos pelo backend.
        read_only_fields = ("id", "solicitacao")


class ResumoOrcamentoEntradaSerializer(serializers.Serializer):
    """Valida os itens enviados para calcular uma prévia do orçamento."""

    itens = ItemOrcamentoSerializer(many=True, allow_empty=False)


class ResumoOrcamentoSerializer(serializers.Serializer):
    """Define os campos monetários calculados e devolvidos pela API."""

    itens = serializers.ListField(child=serializers.DictField())
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2)
    desconto = serializers.DecimalField(max_digits=12, decimal_places=2)
    frete = serializers.DecimalField(max_digits=12, decimal_places=2)
    frete_observacao = serializers.CharField()
    total = serializers.DecimalField(max_digits=12, decimal_places=2)


def calcular_resumo_orcamento(itens):
    """Calcula valores do orçamento usando preços e regras cadastrados no backend."""
    zero = Decimal("0.00")
    centavo = Decimal("0.01")
    quantidades_por_produto = {}

    # Agrupa as quantidades de todas as variações para aplicar o preço de atacado.
    for item in itens:
        produto = item["produto"]
        quantidades_por_produto[produto.pk] = (
            quantidades_por_produto.get(produto.pk, 0) + item["quantidade"]
        )

    linhas = []
    subtotal = zero
    desconto = zero

    # Calcula cada linha apenas com os dados do produto persistidos no banco.
    for item in itens:
        produto = item["produto"]
        quantidade = item["quantidade"]
        tamanho = (item.get("tamanho") or "").upper()
        preco_varejo = produto.preco_varejo or zero
        preco_atacado = produto.preco_atacado
        atacado_aplicado = (
            preco_atacado is not None
            and preco_atacado > zero
            and produto.quantidade_atacado is not None
            and produto.quantidade_atacado > 0
            and quantidades_por_produto[produto.pk] >= produto.quantidade_atacado
        )
        acrescimo = (
            produto.acrescimo_especial or zero
            if tamanho in {"G1", "G2", "G3", "G4"}
            else zero
        )
        preco_unitario = (preco_varejo + acrescimo).quantize(centavo)
        subtotal_linha = (preco_unitario * quantidade).quantize(centavo)
        desconto_unitario = (
            max(preco_varejo - preco_atacado, zero)
            if atacado_aplicado
            else zero
        )
        desconto_linha = (desconto_unitario * quantidade).quantize(centavo)
        total_linha = (subtotal_linha - desconto_linha).quantize(centavo)

        linhas.append({
            "produto": produto.pk,
            "produto_nome": produto.nome,
            "quantidade": quantidade,
            "tamanho": item.get("tamanho"),
            "cor": item.get("cor"),
            "preco_unitario": preco_unitario,
            "subtotal": subtotal_linha,
            "desconto": desconto_linha,
            "total": total_linha,
            "atacado_aplicado": atacado_aplicado,
        })
        subtotal += subtotal_linha
        desconto += desconto_linha

    # O frete permanece pendente de confirmação com a loja pelo WhatsApp.
    frete = zero
    return {
        "itens": linhas,
        "subtotal": subtotal.quantize(centavo),
        "desconto": desconto.quantize(centavo),
        "frete": frete,
        "frete_observacao": "Frete a combinar com a loja pelo WhatsApp.",
        "total": (subtotal - desconto + frete).quantize(centavo),
    }


@extend_schema_serializer(examples=_resource_examples(  # Associa exemplos de entrada e saída ao esquema de SolicitacaoOrcamento.
    "SolicitacaoOrcamento",  # Identifica o recurso documentado.
    {
        "cliente": {
            "nome": "Ana Silva",
            "telefone": "61999990000",
            "email": "ana@example.com",
        },
        "observacoes": "Solicito orçamento para camisetas.",
        "itens": [
            {
                "produto": 1,
                "quantidade": 10,
                "tamanho": "M",
                "cor": "Preto",
                "observacoes_personalizacao": "Estampa na frente e nas costas.",
                "referencia_arte": "https://exemplo.com/arte.png",
            }
        ],
    },  # ALTERAÇÃO: agora o exemplo representa a criação de cliente, solicitação e itens em uma única requisição.
    {
        "id": 1,
        "cliente": {
            "id": 1,
            "nome": "Ana Silva",
            "telefone": "61999990000",
            "email": "ana@example.com",
            "criado_em": "2026-01-01T10:00:00Z",
        },
        "data_solicitacao": "2026-01-01T10:00:00Z",
        "status": "pendente",
        "observacoes": "Solicito orçamento para camisetas.",
        "itens": [
            {
                "id": 1,
                "solicitacao": 1,
                "produto": 1,
                "produto_nome": "Camiseta básica",
                "quantidade": 10,
                "tamanho": "M",
                "cor": "Preto",
                "preco_unitario": "35.00",
                "subtotal": "350.00",
                "desconto": "0.00",
                "total": "350.00",
                "atacado_aplicado": False,
                "observacoes_personalizacao": "Estampa na frente e nas costas.",
                "referencia_arte": "https://exemplo.com/arte.png",
            }
        ],
        "subtotal": "350.00",
        "desconto": "0.00",
        "frete": "0.00",
        "frete_observacao": "Frete a combinar com a loja pelo WhatsApp.",
        "total": "350.00",
    },  # ALTERAÇÃO: exemplifica a resposta com os dados relacionados.
))  # Finaliza os exemplos do serializador.

class SolicitacaoOrcamentoSerializer(serializers.ModelSerializer):  # Converte solicitações de orçamento entre modelos Django e JSON.
    """Permite criar uma solicitação com os dados do cliente e seus itens associados."""

    # ALTERAÇÃO: os dados do cliente passam a ser recebidos junto com a solicitação.
    cliente = ClienteSerializer()

    # ALTERAÇÃO: os itens passam a ser recebidos junto com a solicitação.
    # allow_empty=False exige pelo menos um produto no orçamento.
    itens = ItemOrcamentoSerializer(many=True, allow_empty=False)

    class Meta:  # Declara as opções do serializador.
        model = SolicitacaoOrcamento  # Associa o serializador ao modelo SolicitacaoOrcamento.
        fields = "__all__"  # Mantém todos os campos do modelo e os relacionamentos aninhados.
        # NOVO: identificador e data são gerados pelo próprio banco/backend.
        read_only_fields = ("id", "data_solicitacao")

    def to_representation(self, instance):
        """Acrescenta à resposta os valores calculados pelo backend."""
        resposta = super().to_representation(instance)
        itens = [
            {
                "produto": item.produto,
                "quantidade": item.quantidade,
                "tamanho": item.tamanho,
                "cor": item.cor,
            }
            for item in instance.itens.select_related("produto").all()
        ]
        resumo = calcular_resumo_orcamento(itens)

        # Mantém os campos existentes dos itens e inclui os valores calculados.
        for item_resposta, item_calculado in zip(resposta["itens"], resumo["itens"]):
            item_resposta.update(item_calculado)

        resposta.update({
            campo: valor
            for campo, valor in resumo.items()
            if campo != "itens"
        })
        return resposta

    # NOVO: valida os dados gerais antes de iniciar a criação da solicitação.
    def validate(self, attrs):
        # Uma nova solicitação pública sempre deve começar como pendente.
        # O status não pode ser definido pelo cliente no formulário.
        if self.instance is None:
            status = attrs.get("status", "pendente")

            if status != "pendente":
                raise serializers.ValidationError({
                    "status": "Uma nova solicitação deve iniciar como pendente."
                })

        return attrs

    # NOVO: cria cliente, solicitação e itens de forma atômica.
    # Se qualquer etapa falhar, o banco desfaz todas as operações.
    @transaction.atomic
    def create(self, validated_data):
        # Separa os dados aninhados para criar cada registro na ordem correta.
        cliente_data = validated_data.pop("cliente")
        itens_data = validated_data.pop("itens")

        # O status inicial é definido pelo backend, nunca pelo formulário público.
        validated_data.pop("status", None)

        # Primeiro, registra os dados de contato do cliente.
        cliente = Cliente.objects.create(**cliente_data)

        # Em seguida, cria a solicitação vinculada ao cliente.
        solicitacao = SolicitacaoOrcamento.objects.create(
            cliente=cliente,
            status="pendente",
            **validated_data,
        )

        # Por fim, registra todos os produtos relacionados à solicitação.
        for item_data in itens_data:
            ItemOrcamento.objects.create(
                solicitacao=solicitacao,
                **item_data,
            )

        return solicitacao

    # NOVO: permite que a equipe administrativa atualize os dados da solicitação.
    # Se os itens forem enviados novamente, os itens anteriores serão substituídos.
    @transaction.atomic
    def update(self, instance, validated_data):
        cliente_data = validated_data.pop("cliente", None)
        itens_data = validated_data.pop("itens", None)

        # Atualiza os dados do cliente somente quando forem enviados.
        if cliente_data is not None:
            for campo, valor in cliente_data.items():
                setattr(instance.cliente, campo, valor)

            instance.cliente.save()

        # Atualiza os campos diretos da solicitação, como status e observações.
        for campo, valor in validated_data.items():
            setattr(instance, campo, valor)

        instance.save()

        # Substitui os itens somente se a requisição administrativa os enviar.
        if itens_data is not None:
            instance.itens.all().delete()

            for item_data in itens_data:
                ItemOrcamento.objects.create(
                    solicitacao=instance,
                    **item_data,
                )

        return instance


@extend_schema_serializer(examples=_resource_examples(  # Associa exemplos de entrada e saída ao esquema de Portfolio.
    "Portfolio",  # Identifica o recurso documentado.
    {"produto": 1, "titulo": "Camiseta para evento", "descricao": "Estampa personalizada para evento.", "url_imagem": "https://exemplo.com/portfolio.jpg", "ativo": True},  # Exemplifica os campos de entrada do portfólio.
    {"id": 1, "produto": 1, "titulo": "Camiseta para evento", "descricao": "Estampa personalizada para evento.", "url_imagem": "https://exemplo.com/portfolio.jpg", "data_publicacao": "2026-01-01T10:00:00Z", "ativo": True},  # Exemplifica a resposta completa.
))  # Finaliza os exemplos do serializador.
class PortfolioSerializer(serializers.ModelSerializer):  # Converte trabalhos do portfólio entre modelos Django e JSON.
    """Serializa os campos do modelo Portfolio."""  # Explica a função deste serializador.

    class Meta:  # Declara as opções do serializador.
        model = Portfolio  # Associa o serializador ao modelo Portfolio.
        fields = "__all__"  # Expõe todos os campos do modelo.

class ConfiguracaoLojaSerializer(serializers.ModelSerializer):
    """Serializa os dados da loja (contato e mensagem do pedido)."""

    class Meta:
        model = ConfiguracaoLoja
        fields = ("whatsapp", "email", "horario", "endereco", "saudacao")

    def validate_whatsapp(self, valor):
        # Guarda só números. Se vier com DDD e sem o 55, adiciona o código do país.
        numeros = re.sub(r"\D", "", valor)

        if len(numeros) in (10, 11):
            numeros = "55" + numeros

        if len(numeros) < 12 or len(numeros) > 13:
            raise serializers.ValidationError(
                "Informe o WhatsApp com DDD, por exemplo (61) 99999-0000."
            )

        return numeros

        # Serializadores usados SOMENTE para documentar o login e a verificação
# no Swagger. Eles não são usados para validar nada nas views.
class LoginEntradaSerializer(serializers.Serializer):
    username = serializers.CharField(help_text="Nome de usuário ou email do administrador.")
    password = serializers.CharField(help_text="Senha do administrador.")


class UsuarioLoginSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    email = serializers.CharField()  # CharField porque o email pode estar vazio
    is_staff = serializers.BooleanField()


class LoginRespostaSerializer(serializers.Serializer):
    token = serializers.CharField(help_text="Envie no header: Authorization: Token <token>")
    usuario = UsuarioLoginSerializer()


class VerificarAdminRespostaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    nome = serializers.CharField()
    email = serializers.CharField()
    is_staff = serializers.BooleanField()
    is_superuser = serializers.BooleanField()
    cargo = serializers.CharField(help_text="Superadmin ou Administrador.")
