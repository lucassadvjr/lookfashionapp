import urllib.parse


def carrinho_total(request):
    carrinho = request.session.get('carrinho', {})
    total = 0
    for item in carrinho.values():
        try:
            quantidade = float(item.get('quantidade', 1))
            preco = float(item['produto']['preco'])
            subtotal = quantidade * preco
            total += round(subtotal,2)
            
        except (ValueError, KeyError, AttributeError):
            continue
    return {'carrinho_total': total }



def whatsapp_pedido(request):
    if 'carrinho' not in request.session:
        return {'whatsapp_url': None}

    carrinho = request.session.get('carrinho', {})
    total = 0
    for item in carrinho.values():
        try:
            quantidade = float(item.get('quantidade', 1))
            preco = float(item['produto']['preco'])
            subtotal = quantidade * preco
            total += round(subtotal, 2)
        except (ValueError, KeyError, AttributeError):
            continue

    mensagem = "Olá, gostaria de fazer o seguinte pedido:\n\n"
    for slug, item in carrinho.items():
        mensagem += f"- {item['produto']['titulo']} (Cor: {item['cor']}, Tamanho: {item['tamanho']}, Quantidade: {item['quantidade']})\n"
    mensagem += f"\nTotal: R$ {total}\n\nPor favor, confirme o pedido."

    numero_whatsapp = "+5564993323728"  # Substitua pelo número correto
    url = f"https://wa.me/{numero_whatsapp}?text={urllib.parse.quote(mensagem)}"

    return {'whatsapp_url': url}


