from django.urls import path
from django.contrib import admin
from django.urls import  include
from . import views

app_name = 'lookfashionapp'

urlpatterns = [
    # Páginas principais
    path('', include('lookfashionapp.urls')),
    path('home/', views.HomeView.as_view(), name='home'),
    path('admin/', admin.site.urls),
    path('sobre/', views.SobreView.as_view(), name='sobre'),
    path('contato/', views.ContatoView.as_view(), name='contato'),
    path('todosprodutos/', views.TodosProdutosView.as_view(), name='todosprodutos'),
    path('produtosdetalhes/<slug:slug>/', views.ProdutosDetalhesView.as_view(), name='produtosdetalhes'),
    path('categorias/', views.CategoriasView.as_view(), name='categorias'),
    path('login/', views.LoginView.as_view(), name='login'),

    # Pesquisa
    path('pesquisar_produtos/', views.pesquisar_produtos, name='pesquisar_produtos'),

    # Carrinho
    path('carrinho/', views.CarrinhoView.as_view(), name='carrinho'),
    path('add_to_cart/<slug:slug>/', views.add_to_cart, name='add_to_cart'),
    path('remove_from_cart/<slug:slug>/', views.remove_from_cart, name='remove_from_cart'),
    path('clear-entire-cart/', views.clear_entire_cart, name='clear-entire-cart'),

    # AJAX/APIs
    path('get-cart-count/', views.get_cart_count, name='get-cart-count'),
    path('get-cart-content/', views.GetCartContent.as_view(), name='get-cart-content'),
]