from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.text import slugify
import uuid

# Modelo de Categoria
class Categoria(models.Model):
    nome = models.CharField(max_length=200, unique=True)  # Nomes únicos
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"

    def save(self, *args, **kwargs):
        if not self.slug:
            slug_base = slugify(self.nome)
            self.slug = f"{slug_base}-{uuid.uuid4().hex[:6]}"  # Slug único
        super().save(*args, **kwargs)


# Modelo de Tamanho
class Tamanho(models.Model):
    tamanho = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.tamanho

    class Meta:
        verbose_name = "Tamanho"
        verbose_name_plural = "Tamanhos"


# Modelo de Cor
class Cor(models.Model):
    nome = models.CharField(max_length=50, verbose_name="Nome da Cor")
    codigo_hex = models.CharField(max_length=7, verbose_name="Código HEX", help_text="Código HEX da cor (ex: #FFFFFF)")

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = "Cor"
        verbose_name_plural = "Cores"


# Modelo de Produto
class Produto(models.Model):
    titulo = models.CharField(max_length=255, unique=True)  # Títulos únicos
    slug = models.SlugField(unique=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT)
    imagem = models.ImageField(upload_to='produtos/', blank=True, null=True)  # Alterado para ImageField
    preco_mercado = models.FloatField()
    venda = models.FloatField()
    cores = models.ManyToManyField(Cor, related_name='produtos')  # Relacionamento com o modelo Cor
    tamanhos = models.ManyToManyField(Tamanho, related_name='produtos')
    descricao = models.TextField()
    visualizacoes = models.PositiveIntegerField(default=0)

    def upload_image_to_cloudinary(self, image_file):
        from cloudinary.uploader import upload
        upload_result = upload(image_file)
        self.imagem = upload_result['secure_url']  # Salva a URL no campo 'imagem'
        self.save()

    def incrementar_visualizacoes(self):
        self.visualizacoes += 1
        self.save()

    def __str__(self):
        return self.titulo

    class Meta:
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"

    def save(self, *args, **kwargs):
        if not self.slug:
            slug_base = slugify(self.titulo)
            self.slug = f"{slug_base}-{uuid.uuid4().hex[:6]}"  # Slug único
        super().save(*args, **kwargs)

    def clean(self):
        if self.venda > self.preco_mercado:
            raise ValidationError("O preço de venda não pode ser maior que o preço de mercado.")


# Modelo de Estoque
class Estoque(models.Model):
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE)
    quantidade = models.PositiveIntegerField()

    def __str__(self):
        return f"Produto: {self.produto.titulo} - Estoque: {self.quantidade}"

    class Meta:
        verbose_name = "Estoque"
        verbose_name_plural = "Estoques"


# Modelo de Cliente
class Cliente(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nome = models.CharField(max_length=200)
    email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"


# Modelo de Carrinho
class Carro(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.SET_NULL, null=True, blank=True)
    total = models.FloatField(default=0)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Carro: {self.id}"

    class Meta:
        verbose_name = "Carrinho"
        verbose_name_plural = "Carrinhos"


# Modelo de Produtos no Carrinho
class CarroProduto(models.Model):
    carro = models.ForeignKey(Carro, on_delete=models.CASCADE)
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE)
    quantidade = models.PositiveIntegerField(default=1)
    subtotal = models.FloatField(default=0)

    def save(self, *args, **kwargs):
        self.subtotal = self.produto.venda * self.quantidade
        super().save(*args, **kwargs)

    def clean(self):
        if self.quantidade <= 0:
            raise ValidationError("A quantidade deve ser maior que zero.")

    def __str__(self):
        return f"{self.produto.titulo} - {self.quantidade}"

    class Meta:
        verbose_name = "Produto no Carrinho"
        verbose_name_plural = "Produtos no Carrinho"


# Modelo de Pedido
PEDIDO_STATUS = (
    ("Pedido Recebido", "Pedido Recebido"),
    ("Pedido Processando", "Pedido Processando"),
    ("Pedido a caminho", "Pedido a caminho"),
    ("Pedido Finalizado", "Pedido Finalizado"),
    ("Pedido Cancelado", "Pedido Cancelado"),
)

class PedidoOrdem(models.Model):
    carro = models.OneToOneField(Carro, on_delete=models.CASCADE)
    ordenado_por = models.CharField(max_length=200)
    endereco_envio = models.CharField(max_length=200)
    telefone = models.CharField(max_length=11)
    email = models.EmailField(null=True, blank=True)
    subtotal = models.FloatField()
    discount = models.FloatField(default=0.0)
    total = models.FloatField()
    pedido_status = models.CharField(max_length=50, choices=PEDIDO_STATUS)
    criado_em = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.total = self.subtotal - self.discount
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Pedido #{self.id} - {self.pedido_status}"

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"