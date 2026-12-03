from django.db import models
from django.core.validators import MinValueValidator
from django.utils.text import slugify


class Categoria(models.Model):
    """Agrupa produtos e registra se a categoria está disponível."""

    nome = models.CharField(max_length=100, unique=True)
    descricao = models.TextField(blank=True, null=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nome

class Produto(models.Model):
    """Representa um produto oferecido para personalização."""

    # Tipo de produto, que pode ser "brinde" ou "camisa".
    TIPO_CHOICES = [
        ("brinde", "Brinde"),
        ("camisa", "Camisa"),
    ]

    categoria = models.ForeignKey(
        "Categoria",
        on_delete=models.RESTRICT,
        related_name="produtos"
    )

    nome = models.CharField(max_length=150)
    slug = models.SlugField(max_length=180, unique=True, null=True, blank=True)

    # Classificação e apresentação
    tipo = models.CharField(
        max_length=20,
        choices=TIPO_CHOICES,
        default="brinde",
    )

    subtitulo = models.CharField(max_length=200, blank=True)
    descricao = models.TextField(blank=True, null=True)

    # Características e personalização
    tecnica = models.TextField(blank=True)
    area_impressao = models.CharField(max_length=255, blank=True)
    cores = models.JSONField(default=list, blank=True)
    tamanhos = models.JSONField(default=list, blank=True)
    materiais = models.JSONField(default=list, blank=True)
    modelos = models.JSONField(default=list, blank=True)

    # Quantidade inicial no carrinho
    quantidade_inicial = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    # Informações comerciais
    quantidade_minima = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    preco_varejo = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    preco_atacado = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    quantidade_atacado = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)]
    )

    acrescimo_especial = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    ativo = models.BooleanField(default=True)

    # Produtos marcados aparecem na seção "Destaques" da Home.
    destaque = models.BooleanField(default=False)
    
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Gera o slug automaticamente caso ele não tenha sido informado.
        if not self.slug and self.nome:
            base_slug = slugify(self.nome) or "produto"
            slug = base_slug
            contador = 1

            # Evita que dois produtos tenham o mesmo endereço.
            while Produto.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                contador += 1
                slug = f"{base_slug}-{contador}"

            self.slug = slug

        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome


class ProdutoImagem(models.Model):
    """Armazena imagens de produtos por URL ou arquivo enviado."""

    produto = models.ForeignKey(
        Produto,
        on_delete=models.CASCADE,
        related_name="imagens"
    )

    # Opção 1: imagem hospedada externamente
    url_imagem = models.URLField(max_length=500, blank=True)

    # Opção 2: arquivo enviado pelo painel
    arquivo = models.ImageField(
        upload_to="produtos/",
        blank=True,
        null=True
    )

    texto_alternativo = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )

    imagem_principal = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Imagem de {self.produto.nome}"

class Cliente(models.Model):
    """Armazena os dados de contato de um cliente."""

    nome = models.CharField(max_length=150)
    telefone = models.CharField(max_length=20)
    email = models.EmailField(max_length=150, blank=True, null=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nome

class SolicitacaoOrcamento(models.Model):
    """Registra o pedido de orçamento e seu andamento."""

    # Define os estados possíveis para acompanhar cada solicitação.
    STATUS_CHOICES = [
        ('pendente', 'Pendente'),
        ('em_atendimento', 'Em Atendimento'),
        ('finalizada', 'Finalizada'),
        ('cancelada', 'Cancelada'),
    ]
    cliente = models.ForeignKey(Cliente, on_delete=models.RESTRICT, related_name='solicitacoes')
    data_solicitacao = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pendente')
    observacoes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Orçamento #{self.id} - {self.cliente.nome}"

class ItemOrcamento(models.Model):
    """Descreve um produto, quantidade e personalização de um orçamento."""

    solicitacao = models.ForeignKey(SolicitacaoOrcamento, on_delete=models.CASCADE, related_name='itens')
    produto = models.ForeignKey(Produto, on_delete=models.RESTRICT)
    quantidade = models.IntegerField(validators=[MinValueValidator(1)])
    tamanho = models.CharField(max_length=50, blank=True, null=True)
    cor = models.CharField(max_length=50, blank=True, null=True)
    observacoes_personalizacao = models.TextField(blank=True, null=True)
    referencia_arte = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.quantidade}x {self.produto.nome} (Soli. #{self.solicitacao.id})"

class Portfolio(models.Model):
    """Registra um trabalho publicado no portfólio da empresa."""

    produto = models.ForeignKey(Produto, on_delete=models.SET_NULL, blank=True, null=True, related_name='portfolio_itens')
    titulo = models.CharField(max_length=150)
    descricao = models.TextField(blank=True, null=True)
    url_imagem = models.URLField(max_length=500)
    data_publicacao = models.DateTimeField(auto_now_add=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.titulo

class ConfiguracaoLoja(models.Model):
    """Dados da loja editáveis pelo painel. Existe sempre um único registro."""

    whatsapp = models.CharField(max_length=20, default="5561993401162")
    email = models.EmailField(max_length=150, blank=True, default="estampacentral@gmail.com")
    horario = models.CharField(
        max_length=150, blank=True,
        default="Segunda a Sexta das 09:30 - 17:30",
    )
    endereco = models.TextField(
        blank=True,
        default="Mercado do Núcleo Bandeirante Piso inferior\nBox 70/72, Brasília - DF, 7071500",
    )
    saudacao = models.TextField(
        blank=True,
        default="Olá, Central da Estampa! Gostaria de finalizar o seguinte pedido montado pelo site:",
    )
    atualizado_em = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Força sempre o mesmo registro: nunca existe mais de um.
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def obter(cls):
        # Devolve o registro único (cria com os valores padrão se ainda não existir).
        objeto, _ = cls.objects.get_or_create(pk=1)
        return objeto

    def __str__(self):
        return "Configurações da loja"