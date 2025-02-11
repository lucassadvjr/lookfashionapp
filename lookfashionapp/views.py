from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import TemplateView, View
from django.contrib import messages
from django.db.models import Sum
from django.http import JsonResponse
from .models import Produto, Categoria, Tamanho, Carro, CarroProduto

from cloudinary.uploader import upload
# Home View
class HomeView(TemplateView):
    template_name = "home.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['produto_list'] = Produto.objects.all()
        carrinho = self.request.session.get('carrinho', {})
        context['cart_count'] = sum(item['quantidade'] for item in carrinho.values())
        return context

# Sobre View
class SobreView(TemplateView):
    template_name = "sobre.html"

# Contato View
class ContatoView(TemplateView):
    template_name = "contato.html"

# Pesquisar Produtos View
def pesquisar_produtos(request):
    query = request.GET.get('q')
    produtos = Produto.objects.filter(titulo__icontains=query) | Produto.objects.filter(descricao__icontains=query) if query else Produto.objects.all()
    return render(request, 'pesquisar_produtos.html', {'produtos': produtos, 'query': query})

# Todos Produtos View
class TodosProdutosView(TemplateView):
    template_name = "todosprodutos.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['todascategorias'] = Categoria.objects.all().order_by("-id")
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

# Obter contagem do carrinho
def get_cart_count(request):
    carrinho = request.session.get('carrinho', {})
    total_itens = sum(item['quantidade'] for item in carrinho.values())
    return JsonResponse({'cart_count': total_itens})

# Visualizar carrinho
class CarrinhoView(TemplateView):
    template_name = "carrinho.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        carrinho = self.request.session.get('carrinho', {})  # Obtém o carrinho da sessão

        total = 0
        for item in carrinho.values():
            try:
                quantidade = int(item.get('quantidade', 1))  # Quantidade padrão é 1
                preco = float(item['produto']['preco'])  # Converte o preço para float
                subtotal = quantidade * preco
                total += subtotal
            except (ValueError, KeyError, AttributeError) as e:
                # Caso haja erro ao converter quantidade ou preço, ignora o item
                print(f"Erro ao processar item: {e}")
                continue

        context.update({
            'carrinho': carrinho,
            'total': round(total, 2),  # Arredonda para 2 casas decimais
        })
        return context

# Adicionar ao carrinho
def add_to_cart(request, slug):
    produto = get_object_or_404(Produto, slug=slug)
    
    tamanho = request.POST.get('tamanho')
    cor = request.POST.get('cor')
    quantidade = int(request.POST.get('quantidade', 1))

    if not tamanho or not cor:
        messages.error(request, "Por favor, selecione o tamanho e a cor.")
        return redirect('lookfashionapp:produtosdetalhes', slug=slug)

    # Cria uma chave única para o item no carrinho
    chave_item = f"{slug}-{tamanho}-{cor}"

    carrinho = request.session.get('carrinho', {})

    if chave_item in carrinho:
        # Se o item já existe no carrinho, aumenta a quantidade
        carrinho[chave_item]['quantidade'] += quantidade
    else:
        # Adiciona um novo item ao carrinho
        carrinho[chave_item] = {
            'produto': {
                'titulo': produto.titulo,
                'preco': str(produto.venda),
                'slug': produto.slug,
            },
            'quantidade': quantidade,
            'tamanho': tamanho,
            'cor': cor,
        }

    request.session['carrinho'] = carrinho
    messages.success(request, f"{produto.titulo} foi adicionado ao carrinho.")
    return redirect('lookfashionapp:home')  # Redireciona para a página inicial

# Remover item específico do carrinho
def remove_from_cart(request, slug):
    carrinho = request.session.get('carrinho', {})
    if slug in carrinho:
        del carrinho[slug]
        request.session['carrinho'] = carrinho
        request.session.modified = True
        messages.success(request, "Produto removido do carrinho.")
    else:
        messages.warning(request, "Produto não encontrado no carrinho.")
    return redirect('lookfashionapp:home')

# Esvaziar carrinho
def clear_entire_cart(request):
    if 'carrinho' in request.session:
        request.session['carrinho'] = {}
        request.session.modified = True
        messages.success(request, "Carrinho limpo com sucesso.")
    return redirect('lookfashionapp:home')

# Obter conteúdo do carrinho (AJAX)
class GetCartContent(View):
    def get(self, request, *args, **kwargs):
        carrinho = request.session.get('carrinho', {})
        if not carrinho:
            return JsonResponse({"html": "<p>Seu carrinho está vazio.</p>"})

        html = ""
        for slug, item in carrinho.items():
            html += f"""
                <div class="d-flex justify-content-between border-bottom py-2">
                    <span>{item['produto']['titulo']} (x{item['quantidade']})</span>
                    <strong>R$ {item['quantidade'] * item['produto']['preco']:.2f}</strong>
                    <button class="btn btn-danger btn-sm" onclick="removeFromCart('{slug}')">Remover</button>
                </div>
            """
        return JsonResponse({"html": html})
    


def upload_image(request):
    if request.method == 'POST' and request.FILES.get('image'):
        # Upload the image to Cloudinary
        upload_result = upload(request.FILES['image'])
        image_url = upload_result['secure_url']
        return render(request, 'success.html', {'image_url': image_url})
    return render(request, 'upload.html')    