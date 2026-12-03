
"""Viewsets que disponibilizam os recursos do aplicativo pela API REST."""

from django.contrib.auth import authenticate, get_user_model

from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.decorators import (
    api_view,
    permission_classes,
    authentication_classes,
    action,
)
from rest_framework.response import Response
from rest_framework import status
from rest_framework import viewsets
from rest_framework.parsers import (
    JSONParser,
    FormParser,
    MultiPartParser,
)
from rest_framework.permissions import AllowAny, IsAdminUser  # Define acesso público à criação e acesso administrativo às consultas.

from .models import (
    Categoria,
    Cliente,
    ItemOrcamento,
    Portfolio,
    Produto,
    ProdutoImagem,
    SolicitacaoOrcamento,
    ConfiguracaoLoja,
)

from .serializers import (
    CategoriaSerializer,
    ClienteSerializer,
    ItemOrcamentoSerializer,
    PortfolioSerializer,
    ProdutoImagemSerializer,
    ProdutoSerializer,
    SolicitacaoOrcamentoSerializer,
    ConfiguracaoLojaSerializer,
    ResumoOrcamentoEntradaSerializer,
    ResumoOrcamentoSerializer,
    calcular_resumo_orcamento,
    LoginEntradaSerializer,  
    LoginRespostaSerializer,  
    VerificarAdminRespostaSerializer, 
)

from rest_framework.views import APIView
from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema  # Exemplos e respostas de erro


# Cada viewset oferece operações de consulta, criação, edição e remoção do recurso.
class PublicReadAdminWriteViewSet(viewsets.ModelViewSet):
    """
    Classe-base para recursos com consulta pública e alterações administrativas.

    Visitantes podem listar e visualizar registros.
    Somente administradores podem criar, editar ou excluir registros.
    """

    def get_permissions(self):
        # list: consulta todos os registros disponíveis.
        # retrieve: consulta um registro específico pelo ID.
        if self.action in ["list", "retrieve"]:
            permission_classes = [AllowAny]
        else:
            # create, update, partial_update e destroy exigem administrador.
            # IsAdminUser verifica se o usuário está autenticado e possui is_staff=True.
            permission_classes = [IsAdminUser]

        # Instancia e retorna as permissões correspondentes à operação solicitada.
        return [permission() for permission in permission_classes]


class CategoriaViewSet(PublicReadAdminWriteViewSet):
    """Disponibiliza operações da API para categorias."""

    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer

    def get_queryset(self):
        # Administradores precisam visualizar todas as categorias,
        # inclusive aquelas que foram desativadas.
        if self.request.user.is_staff:
            return Categoria.objects.all()

        # Visitantes visualizam somente categorias ativas.
        return Categoria.objects.filter(ativo=True)


class ProdutoViewSet(PublicReadAdminWriteViewSet):
    """Disponibiliza operações da API para produtos."""

    queryset = Produto.objects.all()
    serializer_class = ProdutoSerializer

    def get_queryset(self):
        # Carrega a categoria e as imagens relacionadas antecipadamente.
        # Isso reduz consultas desnecessárias ao banco de dados.
        queryset = (
            Produto.objects
            .select_related("categoria")
            .prefetch_related("imagens")
        )

        # O administrador pode consultar todos os produtos,
        # inclusive os inativos e os vinculados a categorias desativadas.
        if self.request.user.is_staff:
            return queryset

        # O site público recebe somente produtos ativos
        # que também pertencem a categorias ativas.
        return queryset.filter(
            ativo=True,
            categoria__ativo=True
        )



class ProdutoImagemViewSet(PublicReadAdminWriteViewSet):
    """Disponibiliza operações da API para imagens de produtos."""

    queryset = ProdutoImagem.objects.all()
    serializer_class = ProdutoImagemSerializer

    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def get_queryset(self):
        queryset = ProdutoImagem.objects.select_related("produto")

        if self.request.user.is_staff:
            return queryset

        return queryset.filter(
            produto__ativo=True,
            produto__categoria__ativo=True
        )

    def perform_create(self, serializer):
        imagem = serializer.save()

        # Se esta imagem for a principal, desmarca as demais
        # imagens do mesmo produto.
        if imagem.imagem_principal:
            ProdutoImagem.objects.filter(
                produto=imagem.produto
            ).exclude(
                id=imagem.id
            ).update(imagem_principal=False)

    def perform_update(self, serializer):
        imagem = serializer.save()

        # Garante que exista somente uma imagem principal
        # para cada produto.
        if imagem.imagem_principal:
            ProdutoImagem.objects.filter(
                produto=imagem.produto
            ).exclude(
                id=imagem.id
            ).update(imagem_principal=False)


class ClienteViewSet(viewsets.ModelViewSet):
    """Disponibiliza operações administrativas para clientes."""

    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer

    # Os dados pessoais dos clientes são restritos à equipe administrativa.
    permission_classes = [IsAdminUser]


class SolicitacaoOrcamentoViewSet(viewsets.ModelViewSet):
    """
    Disponibiliza operações para solicitações de orçamento.

    Visitantes podem criar solicitações sem fazer login.
    Consultas, alterações e exclusões são restritas aos administradores.
    """

    # Carrega o cliente e os itens relacionados antecipadamente.
    # Isso evita consultas repetidas ao banco durante a apresentação dos dados.
    queryset = (
        SolicitacaoOrcamento.objects
        .select_related("cliente")
        .prefetch_related("itens", "itens__produto")
    )

    serializer_class = SolicitacaoOrcamentoSerializer

    def get_permissions(self):
        # A criação é pública porque o visitante precisa conseguir
        # solicitar um orçamento ou consultar uma prévia pelo site.
        if self.action in ["create", "resumo"]:
            permission_classes = [AllowAny]
        else:
            # Todas as outras operações exigem um administrador.
            permission_classes = [IsAdminUser]

        return [permission() for permission in permission_classes]

    @extend_schema(
        request=ResumoOrcamentoEntradaSerializer,
        responses=ResumoOrcamentoSerializer,
    )
    @action(detail=False, methods=["post"], url_path="resumo")
    def resumo(self, request):
        """Calcula a prévia do orçamento sem criar registros no banco."""
        serializer = ResumoOrcamentoEntradaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        resumo_calculado = calcular_resumo_orcamento(
            serializer.validated_data["itens"]
        )
        return Response(resumo_calculado)


class ItemOrcamentoViewSet(viewsets.ModelViewSet):
    """Disponibiliza operações administrativas para itens de orçamento."""

    # Carrega os dados da solicitação e do produto relacionados
    # para facilitar a consulta e evitar consultas adicionais.
    queryset = (
        ItemOrcamento.objects
        .select_related("solicitacao", "produto")
    )

    serializer_class = ItemOrcamentoSerializer

    # Impede que visitantes consultem ou alterem os itens dos orçamentos.
    permission_classes = [IsAdminUser]

    # NOVO: bloqueia o POST avulso (antes dava erro 500 porque a solicitação
    # não era informada). Os itens continuam sendo criados junto com a solicitação.
    # "options" precisa ficar na lista para o CORS do navegador continuar funcionando.
    http_method_names = ["get", "put", "patch", "delete", "head", "options"]


class PortfolioViewSet(PublicReadAdminWriteViewSet):
    """Disponibiliza operações da API para trabalhos do portfólio."""

    queryset = Portfolio.objects.all()
    serializer_class = PortfolioSerializer

    def get_queryset(self):
        # Carrega o produto relacionado quando existir.
        queryset = Portfolio.objects.select_related("produto")

        # Administradores podem visualizar todos os trabalhos cadastrados,
        # inclusive aqueles que não estão publicados.
        if self.request.user.is_staff:
            return queryset

        # Visitantes visualizam somente trabalhos publicados/ativos.
        return queryset.filter(ativo=True)

@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def login_admin(request):
    """
    Autentica um administrador usando nome de usuário ou email.

    Retorna um token que será utilizado nas próximas requisições.
    """

    identificador = (
        request.data.get("username")
        or request.data.get("email")
        or request.data.get("identificador")
    )
    senha = request.data.get("password")

    if not identificador or not senha:
        return Response(
            {"detail": "Informe seu usuário ou email e sua senha."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    User = get_user_model()

    # Primeiro tenta autenticar pelo nome de usuário.
    usuario = authenticate(
        request,
        username=identificador,
        password=senha,
    )

    # Se não encontrar, tenta localizar uma conta pelo email.
    if usuario is None and "@" in identificador:
        usuarios = User.objects.filter(email__iexact=identificador)

        # Só aceita o email se ele pertencer a uma única conta.
        if usuarios.count() == 1:
            usuario_encontrado = usuarios.first()

            usuario = authenticate(
                request,
                username=usuario_encontrado.get_username(),
                password=senha,
            )

    # Não permite acesso a contas inexistentes, inativas ou sem
    # permissão administrativa.
    if (
        usuario is None
        or not usuario.is_active
        or not usuario.is_staff
    ):
        return Response(
            {"detail": "Credenciais inválidas ou usuário sem permissão administrativa."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    # Cria um token ou reutiliza o token existente do administrador.
    token, criado = Token.objects.get_or_create(user=usuario)

    return Response({
        "token": token.key,
        "usuario": {
            "id": usuario.id,
            "username": usuario.get_username(),
            "email": usuario.email,
            "is_staff": usuario.is_staff,
        },
    })


@api_view(["GET"])
@permission_classes([IsAdminUser])
def verificar_admin(request):
    """
    Verifica se o token pertence a um administrador autenticado.
    """
    usuario = request.user

    return Response({
        "id": usuario.id,
        "username": usuario.get_username(),
        "first_name": usuario.first_name,
        "last_name": usuario.last_name,
        "nome": usuario.get_full_name().strip() or usuario.get_username(),
        "email": usuario.email,
        "is_staff": usuario.is_staff,
        "is_superuser": usuario.is_superuser,
        "cargo": "Superadmin" if usuario.is_superuser else "Administrador",
    })

class ConfiguracaoLojaView(APIView):
    """
    Dados da loja.

    Qualquer visitante pode consultar (o site público precisa deles).
    Somente administradores podem alterar.
    """

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAdminUser()]

    def get(self, request):
        configuracao = ConfiguracaoLoja.obter()
        return Response(ConfiguracaoLojaSerializer(configuracao).data)

    def patch(self, request):
        configuracao = ConfiguracaoLoja.obter()
        serializer = ConfiguracaoLojaSerializer(
            configuracao, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)