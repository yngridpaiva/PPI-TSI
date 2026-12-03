"""Rotas administrativas e endpoints da API do projeto."""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from rest_framework.routers import DefaultRouter

from website.views import (
    CategoriaViewSet,
    ClienteViewSet,
    ItemOrcamentoViewSet,
    PortfolioViewSet,
    ProdutoImagemViewSet,
    ProdutoViewSet,
    SolicitacaoOrcamentoViewSet,
    login_admin,
    verificar_admin,
    ConfiguracaoLojaView,
)


# Centraliza os endpoints REST para que o roteador gere as rotas de cada recurso.
router = DefaultRouter()
router.register(r'categorias', CategoriaViewSet)
router.register(r'produtos', ProdutoViewSet)
router.register(r'produto-imagens', ProdutoImagemViewSet)
router.register(r'clientes', ClienteViewSet)
router.register(r'solicitacoes-orcamento', SolicitacaoOrcamentoViewSet)
router.register(r'itens-orcamento', ItemOrcamentoViewSet)
router.register(r'portfolio', PortfolioViewSet)

# Expõe o painel administrativo e os recursos da API sob o prefixo /api/.
urlpatterns = [
    # Painel administrativo nativo do Django.
    path('admin/', admin.site.urls),

    # Autenticação da API.
    # Login administrativo por usuário ou email.
    path(
        'api/auth/token/',
        login_admin,
        name='api-token-auth'
    ),

    # Verifica se o token pertence a um administrador.
    path(
        'api/auth/verificar/',
        verificar_admin,
        name='api-verificar-admin'
    ),

    # Disponibiliza o esquema OpenAPI com a descrição dos endpoints,
    # parâmetros, campos e respostas da API.
    path(
        'api/schema/',
        SpectacularAPIView.as_view(),
        name='schema'
    ),

    # Interface Swagger para visualizar e testar as requisições da API.
    path(
        'api/docs/',
        SpectacularSwaggerView.as_view(url_name='schema'),
        name='swagger-ui'
    ),

    # Interface alternativa de documentação da API.
    path(
        'api/redoc/',
        SpectacularRedocView.as_view(url_name='schema'),
        name='redoc'
    ),

        # Dados da loja (contato e mensagem do pedido).
    path(
        'api/configuracao/',
        ConfiguracaoLojaView.as_view(),
        name='configuracao-loja'
    ),

    # Inclui todas as rotas criadas pelo DefaultRouter sob o prefixo /api/.
    path('api/', include(router.urls)),
]

# Personaliza os textos exibidos no painel administrativo do Django.
admin.site.site_header = "Central da Estampa - Administração"
admin.site.site_title = "Painel Central da Estampa"
admin.site.index_title = "Gerenciamento do Banco de Dados da API"

# Disponibiliza imagens enviadas pelo painel durante o desenvolvimento.
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )