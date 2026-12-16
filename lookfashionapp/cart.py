from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from uuid import uuid4

CENT = Decimal("0.01")
MAX_QUANTITY = 99


def money(value):
    amount = Decimal(str(value))
    if not amount.is_finite() or amount < 0:
        raise ValueError("Preço inválido.")
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def cart_summary(session):
    items = {}
    total = Decimal("0.00")
    count = 0
    for key, item in session.get("carrinho", {}).items():
        try:
            quantity = int(item["quantidade"])
            if quantity < 1:
                continue
            price = money(item["produto"]["preco"])
            subtotal = price * quantity
            items[key] = {**item, "quantidade": quantity, "subtotal": subtotal}
            total += subtotal
            count += quantity
        except (KeyError, TypeError, ValueError, InvalidOperation):
            continue
    return items, total, count


def add_item(session, product, size, color, quantity):
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        raise ValueError("Quantidade inválida.")
    if not 1 <= quantity <= MAX_QUANTITY:
        raise ValueError("Escolha uma quantidade entre 1 e 99.")
    if not product.tamanhos.filter(tamanho=size).exists():
        raise ValueError("Tamanho indisponível.")
    if not product.cores.filter(nome=color).exists():
        raise ValueError("Cor indisponível.")
    cart = dict(session.get("carrinho", {}))
    key = next((k for k, item in cart.items()
                if item.get("produto", {}).get("slug") == product.slug
                and item.get("tamanho") == size and item.get("cor") == color), None)
    if key is not None:
        quantity += int(cart[key]["quantidade"])
    if quantity > MAX_QUANTITY:
        raise ValueError("Limite de 99 unidades por opção.")
    key = key or uuid4().hex
    cart[key] = {
        "produto": {"titulo": product.titulo, "preco": str(money(product.venda)), "slug": product.slug},
        "quantidade": quantity, "tamanho": size, "cor": color,
    }
    session["carrinho"] = cart
