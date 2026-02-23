"""
Script para testar envio de mensagem para o canal principal.
Simula uma oferta aprovada e envia para visualizar a formatação.
"""
import asyncio
from reader import client
from formatter import build_final_offer_message
from sender import send_final_offer_to_channel

async def test_send_to_channel():
    """Testa envio de uma oferta formatada para o canal principal."""
    await client.connect()

    # Oferta fake para teste
    test_offer = {
        "offer_id": "test-123",
        "product_name": "Laptop ASUS ROG Gaming 🖥️",
        "price_text": "R$ 3.499,00",
        "text": "Peguei essa oferta incrível: Laptop ASUS ROG com tela 144Hz, RTX 4090, 32GB RAM - Linux Mint 22 Pré-instalado - https://mercadolivre.com/sec/2Fmsmr9 - Sai por R$ 3.499",
        "affiliate_link": "https://www.mercadolivre.com.br/samsung-smart-monitor-tv-43-hd-plataforma-tizen/p/MLB51842527",
        "channel": "Tuk Ofertas",
        "media_path": "temp/photo_2026-02-16_15-21-57.jpg",  # Simular uma imagem disponível
    }

    # Monta mensagem final usando campos estruturados
    final_message_text = build_final_offer_message(
        product_name=test_offer["product_name"],
        price_text=test_offer["price_text"],
        affiliate_link=test_offer["affiliate_link"],
        excerpt="Laptop ASUS ROG com tela 144Hz, RTX 4090, 32GB RAM",
    )

    test_offer["final_message_text"] = final_message_text

    print("=" * 60)
    print("📤 TESTE: Enviando oferta para canal principal...")
    print("=" * 60)
    print(f"Mensagem a enviar:\n{final_message_text}")
    print("=" * 60)

    # Envia para o canal
    await send_final_offer_to_channel(test_offer)

    print("✅ Teste complete")

if __name__ == "__main__":
    asyncio.run(test_send_to_channel())
