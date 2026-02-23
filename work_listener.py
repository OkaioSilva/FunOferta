# work_listener.py
"""
Ouve o grupo privado de trabalho.
Quando você responder uma oferta com seu link de afiliado, ele:
- liga a resposta à oferta original
- salva o link como affiliate_link
- envia mensagem final para o canal principal
"""

import re

from telethon import events

from config import WORK_GROUP_ID
from work_db import approve_offer_with_affiliate_link
from formatter import build_final_offer_message
from sender import send_final_offer_to_channel
from logger import info, warning, error, debug

# Usar cliente compartilhado (já conectado)
from reader import client

# Regex simples para pegar URLs
URL_REGEX = re.compile(r'https?://\S+')

info(f"📋 Registrando listener para grupo: {WORK_GROUP_ID}")

@client.on(events.NewMessage(chats=WORK_GROUP_ID))
async def handle_work_group_message(event):
    """
    Dispara toda vez que chega mensagem no grupo de trabalho.
    Só age se:
    - for uma RESPOSTA a uma mensagem (is_reply)
    - tiver pelo menos 1 link na mensagem (seu link afiliado)
    """
    try:
        if not event.is_reply:
            return  # ignoramos mensagens soltas

        text = event.raw_text or ""
        links = URL_REGEX.findall(text)
        if not links:
            return  # ignoramos mensagens sem link

        affiliate_link = links[0]
        reply_to_id = event.reply_to_msg_id

        info(f"📥 Resposta recebida no grupo de trabalho. reply_to_msg_id={reply_to_id}")
        debug(f"🔗 Link afiliado detectado: {affiliate_link}")

        # 1) Marca oferta como aprovada no banco e adiciona affiliate_link
        approved_offer = approve_offer_with_affiliate_link(reply_to_id, affiliate_link)
        if not approved_offer:
            warning("⚠️ Não achei oferta pendente para esse reply_to_msg_id. Ignorando.")
            return

        # 2) Extrai campos estruturados e monta mensagem final (apenas link afiliado)
        text_full = approved_offer.get("text", "")
        product_name = approved_offer.get("product_name") or (text_full.splitlines()[0] if text_full else "Oferta")
        price_text = approved_offer.get("price_text") or ""

        # tenta extrair cupom simples (ex.: 'Cupom: CODE' ou 'cupom: CODE')
        coupon = None
        m = re.search(r'(?i)cupom[:\s]*([A-Z0-9_-]+)', text_full)
        if m:
            coupon = m.group(1)

        # trecho curto/descritivo (linha abaixo do título, se existir)
        excerpt = None
        lines = [l.strip() for l in text_full.splitlines() if l.strip()]
        if lines:
            if lines[0] == product_name and len(lines) > 1:
                excerpt = lines[1]
            elif len(lines) > 1:
                excerpt = lines[1]

        final_message_text = build_final_offer_message(
            product_name=product_name,
            price_text=price_text,
            affiliate_link=approved_offer["affiliate_link"],
            coupon=coupon,
            excerpt=excerpt,
        )
        approved_offer["final_message_text"] = final_message_text
        info(f"✅ Oferta aprovada: {approved_offer.get('offer_id', 'N/A')}")

        # 3) Enviar para canal principal
        await send_final_offer_to_channel(approved_offer)
        
    except Exception as e:
        error(f"❌ Erro no handler de mensagem: {e}")


def start_listener():
    """
    NÃO PRECISA FAZER NADA - O HANDLER JÁ ESTÁ REGISTRADO ACIMA!
    Esta função existe apenas por compatibilidade com run_system.py
    """
    info("👂 Listener já está ativo (handlers registrados automaticamente)")


if __name__ == "__main__":
    # Se rodar direto, avisa que não funciona sozinho
    info("❌ work_listener.py deve ser importado, não executado direto")
    info("   Rode: py -3 run_system.py")


