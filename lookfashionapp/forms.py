from django import forms
from .models import Produto

class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = ['titulo', 'slug', 'categoria', 'imagem', 'preco_mercado', 'venda', 'cores', 'tamanhos', 'descricao']
