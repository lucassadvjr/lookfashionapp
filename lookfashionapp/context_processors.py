from urllib.parse import urlencode
from django.conf import settings
from .cart import cart_summary


def carrinho_total(request):
    items, total, count = cart_summary(request.session)
    return {"cart_items": items, "carrinho_total": total, "cart_count": count}


def whatsapp_pedido(request):
    items, total, _ = cart_summary(request.session)
    number = getattr(settings, "WHATSAPP_NUMBER", "")
    if not items or not number.isascii() or not number.isdigit():
        return {"whatsapp_url": None}
    lines = ["Olá, gostaria de fazer o seguinte pedido:"]
    for item in items.values():
        lines.append(f"- {item['produto']['titulo']} | {item['cor']} | {item['tamanho']} | x{item['quantidade']}")
    lines.append(f"Total: R$ {total:.2f}")
    return {"whatsapp_url": f"https://wa.me/{number}?{urlencode({'text': chr(10).join(lines)})}"}
