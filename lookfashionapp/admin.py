from django.contrib import admin
from .models import *
from django import forms
from .models import Cor

# Registro direto de modelos simples
admin.site.register([Cliente, Categoria, Carro, CarroProduto, PedidoOrdem, Estoque,])

# Configuração personalizada para o modelo Produto
@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'preco_mercado', 'venda', 'imagem']
    list_filter = ['categoria']
    search_fields = ['titulo']
    filter_horizontal = ['tamanhos', 'cores']  # Correção: 'cores' também é ManyToManyField
    readonly_fields = ('slug',)

# Configuração personalizada para o modelo Tamanho
@admin.register(Tamanho)
class TamanhoAdmin(admin.ModelAdmin):
    list_display = ['tamanho']  # Correção: Campo correto é 'tamanho'


class CorForm(forms.ModelForm):
    class Meta:
        model = Cor
        fields = '__all__'

    def clean_codigo_hex(self):
        codigo_hex = self.cleaned_data.get('codigo_hex')
        if not codigo_hex.startswith('#') or len(codigo_hex) != 7:
            raise forms.ValidationError("O código HEX deve começar com '#' e ter 7 caracteres (ex: #FFFFFF).")
        return codigo_hex

@admin.register(Cor)
class CorAdmin(admin.ModelAdmin):
    form = CorForm
    list_display = ('nome', 'codigo_hex')
    search_fields = ('nome', 'codigo_hex')
    list_filter = ('nome',)



