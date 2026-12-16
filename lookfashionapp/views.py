from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import TemplateView, View
from django.contrib import messages
from django.conf import settings
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.template.loader import render_to_string
from .cart import add_item, cart_summary
from django.http import JsonResponse
from .models import Produto, Categoria, Tamanho, Carro, CarroProduto

from cloudinary.uploader import upload
# Home View
class HomeView(TemplateView):
    template_name = "home.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['produto_list'] = Produto.objects.prefetch_related("cores", "tamanhos")
        return context

# Sobre View
class SobreView(TemplateView):
    template_name = "sobre.html"

# Contato View
class ContatoView(TemplateView):
    template_name = "contato.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        number = settings.WHATSAPP_NUMBER
        context["contact_url"] = f"https://wa.me/{number}" if number.isascii() and number.isdigit() else None
        return context

# Pesquisar Produtos View
def pesquisar_produtos(request):
    query = request.GET.get('q')
    produtos = Produto.objects.prefetch_related("cores", "tamanhos")
    if query:
        produtos = produtos.filter(Q(titulo__icontains=query) | Q(descricao__icontains=query))
    return render(request, 'pesquisar_produtos.html', {'produtos': produtos, 'query': query})

# Todos Produtos View
class TodosProdutosView(TemplateView):
    template_name = "todosprodutos.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['todascategorias'] = Categoria.objects.prefetch_related("produto_set__cores", "produto_set__tamanhos").order_by("-id")
        return context

# Produtos Detalhes View
class ProdutosDetalhesView(TemplateView):
    template_name = "produtosdetalhes.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        produto = get_object_or_404(Produto, slug=self.kwargs['slug'])
        context.update({
            'produto': produto,
            'tamanhos_disponiveis': produto.tamanhos.all(),
            'todos_tamanhos': Tamanho.objects.all()
        })
        return context

# Listar Categorias View
class CategoriasView(TemplateView):
    template_name = 'categorias.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categorias'] = Categoria.objects.all().order_by('-id')
        return context

# Login View
class LoginView(TemplateView):
    template_name = 'login.html'

# Carrinho baseado em sessão
def get_cart_count(request):
    _, _, count = cart_summary(request.session)
    return JsonResponse({"cart_count": count})


class CarrinhoView(TemplateView):
    template_name = "carrinho.html"


@require_POST
def add_to_cart(request, slug):
    produto = get_object_or_404(Produto, slug=slug)
    try:
        add_item(request.session, produto, request.POST.get("tamanho"),
                 request.POST.get("cor"), request.POST.get("quantidade", "1"))
    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect("lookfashionapp:produtosdetalhes", slug=slug)
    messages.success(request, "Produto adicionado ao carrinho.")
    return redirect("lookfashionapp:carrinho")


@require_POST
def remove_from_cart(request, slug):
    cart = dict(request.session.get("carrinho", {}))
    cart.pop(slug, None)
    request.session["carrinho"] = cart
    return redirect("lookfashionapp:carrinho")


@require_POST
def clear_entire_cart(request):
    request.session["carrinho"] = {}
    return redirect("lookfashionapp:carrinho")


class GetCartContent(View):
    def get(self, request, *args, **kwargs):
        return JsonResponse({"html": render_to_string("cart_content.html", request=request)})


def upload_image(request):
    if request.method == 'POST' and request.FILES.get('image'):
        # Upload the image to Cloudinary
        upload_result = upload(request.FILES['image'])
        image_url = upload_result['secure_url']
        return render(request, 'success.html', {'image_url': image_url})
    return render(request, 'upload.html')    