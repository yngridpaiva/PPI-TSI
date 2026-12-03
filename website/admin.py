from django.contrib import admin
from django.utils.html import format_html

from .models import (
    Categoria,
    Cliente,
    ItemOrcamento,
    Portfolio,
    Produto,
    ProdutoImagem,
    SolicitacaoOrcamento,
)


# Categorias: permite consultar, pesquisar e filtrar os registros.
@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "ativo", "criado_em")
    list_filter = ("ativo",)
    search_fields = ("nome",)


# Produtos: facilita a administração do catálogo.
@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "nome",
        "categoria",
        "tipo",
        "quantidade_minima",
        "ativo",
    )
    list_filter = ("categoria", "ativo", "tipo")
    search_fields = ("nome", "descricao")


# Imagens dos produtos: exibe miniatura visual para facilitar o gerenciamento.
@admin.register(ProdutoImagem)
class ProdutoImagemAdmin(admin.ModelAdmin):
    list_display = ("id", "produto", "miniatura", "imagem_principal", "criado_em")
    list_filter = ("produto", "imagem_principal")
    search_fields = ("produto__nome", "texto_alternativo")

    @admin.display(description="Prévia")
    def miniatura(self, obj):
        url = None
        try:
            if obj.arquivo:
                url = obj.arquivo.url
        except Exception:
            pass

        if not url and obj.url_imagem:
            url = obj.url_imagem

        if url:
            return format_html(
                '<img src="{}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 6px;" />',
                url,
            )
        return "Sem imagem"


# Clientes: facilita a consulta dos dados cadastrados.
@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "telefone", "email", "criado_em")
    search_fields = ("nome", "email", "telefone")


# Registra os demais modelos no painel administrativo.
admin.site.register(SolicitacaoOrcamento)
admin.site.register(ItemOrcamento)
admin.site.register(Portfolio)
