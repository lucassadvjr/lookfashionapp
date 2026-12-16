from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from .models import Categoria, Produto, Cor, Tamanho
from .cart import cart_summary


class CartTests(TestCase):
    def setUp(self):
        category = Categoria.objects.create(nome="Moda")
        self.product = Produto.objects.create(titulo="Camisa", categoria=category,
            preco_mercado=20, venda=10.10, descricao="Camisa")
        self.product.cores.add(Cor.objects.get_or_create(nome="Preto", codigo_hex="#000000")[0])
        self.product.tamanhos.add(Tamanho.objects.create(tamanho="M"))
        self.url = reverse("lookfashionapp:add_to_cart", args=[self.product.slug])

    def test_valid_add_and_remove(self):
        response = self.client.post(self.url, {"cor": "Preto", "tamanho": "M", "quantidade": 3})
        self.assertRedirects(response, reverse("lookfashionapp:carrinho"))
        items, total, count = cart_summary(self.client.session)
        self.assertEqual(total, Decimal("30.30"))
        self.assertEqual(count, 3)
        key = next(iter(items))
        remove = reverse("lookfashionapp:remove_from_cart", args=[key])
        self.assertEqual(self.client.get(remove).status_code, 405)
        self.client.post(remove)
        self.assertEqual(cart_summary(self.client.session)[2], 0)

    def test_invalid_options_and_quantities(self):
        for size, color, quantity in [("X", "Preto", "1"), ("M", "Azul", "1"),
                                      ("M", "Preto", "-1"), ("M", "Preto", "abc"),
                                      ("M", "Preto", "100")]:
            with self.subTest(size=size, color=color, quantity=quantity):
                self.client.post(self.url, {"tamanho": size, "cor": color, "quantidade": quantity})
                self.assertEqual(cart_summary(self.client.session)[2], 0)

    def test_get_cannot_mutate_cart(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(self.client.get(reverse("lookfashionapp:clear-entire-cart")).status_code, 405)

    def test_public_pages(self):
        for name in ("home", "todosprodutos", "pesquisar_produtos", "carrinho", "sobre", "contato"):
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse("lookfashionapp:" + name)).status_code, 200)
        self.assertEqual(self.client.get(reverse("lookfashionapp:produtosdetalhes",
            args=[self.product.slug])).status_code, 200)

    def test_repeated_add_merges_variant(self):
        data = {"cor": "Preto", "tamanho": "M", "quantidade": 2}
        self.client.post(self.url, data)
        self.client.post(self.url, data)
        items, total, count = cart_summary(self.client.session)
        self.assertEqual(len(items), 1)
        self.assertEqual(count, 4)
        self.assertEqual(total, Decimal("40.40"))

    def test_health(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_custom_not_found(self):
        response = self.client.get("/pagina-inexistente/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Página não encontrada", status_code=404)

    def test_navigation_accessibility(self):
        response = self.client.get(reverse("lookfashionapp:home"))
        self.assertContains(response, 'href="#main-content"')
        self.assertContains(response, 'aria-label="Navegação principal"')
        self.assertContains(response, 'name="description"')


class EditorialPhotographyTests(TestCase):
    def test_original_photographs_are_collected(self):
        from django.contrib.staticfiles import finders
        from django.contrib.staticfiles.storage import staticfiles_storage
        names = ("BlusaEstacao.jpeg", "BlusaEstacao_JQl6m0X.jpeg",
                 "ConjuntoMarron.jpeg", "ConjuntoMarron_2lr8S5Z.jpeg",
                 "ConjuntoMarron_Cc5UUda.jpeg", "VestidoDeserto.jpeg",
                 "VestidoDeserto_z0IUTOj.jpeg", "VestidoOutono.jpeg",
                 "VestidoOutono_aNRnSbl.jpeg", "VestidoPrimavera.jpeg",
                 "VestidoPrimavera_sZB35dl.jpeg", "blusa_estacao.jpg",
                 "blusa_outono.jpg", "conjunto_savana.jpg")
        for name in names:
            with self.subTest(photo=name):
                path = "catalog/" + name
                self.assertIsNotNone(finders.find(path))
                self.assertTrue(staticfiles_storage.exists(path))

    def test_editorial_is_visible_with_empty_catalog(self):
        from django.templatetags.static import static
        self.assertFalse(Produto.objects.exists())
        response = self.client.get(reverse("lookfashionapp:home"))
        for name in ("VestidoDeserto.jpeg", "ConjuntoMarron.jpeg",
                     "BlusaEstacao.jpeg", "VestidoPrimavera.jpeg"):
            self.assertContains(response, static("catalog/" + name))
