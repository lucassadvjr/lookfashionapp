function enviarWhatsApp() {
    const tamanho = document.getElementById('tamanho').value;
    const cor = document.getElementById('cor').value;
    const nome = document.getElementById('nome').value;
    const endereco = document.getElementById('endereco').value;

    let mensagem = `Olá, gostaria de fazer um pedido:\n\n`;
    mensagem += `- Nome: ${nome}\n`;
    mensagem += `- Endereço: ${endereco}\n`;
    mensagem += `- Tamanho: ${tamanho}\n`;
    mensagem += `- Cor: ${cor}\n\n`;
    mensagem += `Por favor, confirme o pedido.`;

    const numeroWhatsApp = "SEU_NUMERO_DE_WHATSAPP"; // Substitua pelo número de WhatsApp
    const url = `https://wa.me/${numeroWhatsApp}?text=${encodeURIComponent(mensagem)}`;
    
    window.open(url, '_blank');
}