
# from telethon import TelegramClient
# from config import API_ID, API_HASH, SESSION_NAME, TARGET_CHANNEL
# from rate_limit import throttle_send

# client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

# async def send_offer_message(message_text: str):
#     await client.connect()
#     await throttle_send()  # respeita limites
#     await client.msg.raw.download_media()  # força download para evitar problemas de link expirado
#     await client.send_message(TARGET_CHANNEL, message_text)

# from telethon import TelegramClient
# from telethon.errors import ChatAdminRequiredError

# from config import API_ID, API_HASH, SESSION_NAME, TARGET_CHANNEL
# from rate_limit import throttle_send

# client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

# async def send_final_offer_to_channel(offer: dict):
#     """
#     Envia oferta FINAL (com seu link de afiliado) para o canal principal.
#     """
#     await client.connect()
#     await throttle_send()

#     caption = offer["final_message_text"]  # já vem formatado do formatter

#     try:
#         if offer.get("media_path"):
#             # Se tem imagem, envia com foto
#             await client.send_file(
#                 TARGET_CHANNEL,
#                 file=offer["media_path"],
#                 caption=caption,
#                 parse_mode="markdown"  # para negrito funcionar
#             )
#         else:
#             # Só texto
#             await client.send_message(
#                 TARGET_CHANNEL,
#                 caption,
#                 parse_mode="markdown"
#             )
        
#         print(f"✅ Oferta enviada para canal principal: {offer['offer_id']}")
        
#     except ChatAdminRequiredError:
#         print(f"❌ Erro: precisa ser admin no canal {TARGET_CHANNEL}")
#     except Exception as e:
#         print(f"❌ Erro enviando oferta {offer['offer_id']}: {e}")


from telethon.errors import ChatAdminRequiredError
import re

from config import TARGET_CHANNEL, DRY_RUN
from rate_limit import throttle_send
from reader import client  # reuse single TelegramClient instance from reader.py
from logger import info, warning, error, debug
from formatter import build_final_offer_message

async def send_final_offer_to_channel(offer: dict):
    """
    Envia oferta FINAL (com seu link de afiliado) para o canal principal.
    Se DRY_RUN=True: simula o envio sem conectar ao Telegram.
    """
    offer_id = offer.get("offer_id", "N/A")
    media_path = offer.get("media_path")

    # Regenera a mensagem final a partir de campos estruturados para garantir
    # que somente o link afiliado seja enviado (evita reaproveitar textos antigos).
    product_name = offer.get("product_name") or ""
    price_text = offer.get("price_text") or ""
    affiliate_link = offer.get("affiliate_link") or offer.get("affiliate") or ""

    # tenta extrair cupom simples do texto armazenado
    coupon = None
    text_full = offer.get("text", "")
    m = re.search(r'(?i)cupom[:\s]*([A-Z0-9_-]+)', text_full)
    if m:
        coupon = m.group(1)

    # excerpt curto
    excerpt = None
    lines = [l.strip() for l in text_full.splitlines() if l.strip()]
    if lines:
        if lines[0] == product_name and len(lines) > 1:
            excerpt = lines[1]
        elif len(lines) > 1:
            excerpt = lines[1]

    caption = build_final_offer_message(
        product_name=product_name or "Oferta",
        price_text=price_text,
        affiliate_link=affiliate_link,
        coupon=coupon,
        excerpt=excerpt,
    )

    if DRY_RUN:
        debug(f"[DRY-RUN] Simulando envio para canal principal: {offer_id}")
        debug(f"[DRY-RUN] Texto: {caption[:100]}...")
        if media_path:
            debug(f"[DRY-RUN] Mídia: {media_path}")
        else:
            debug(f"[DRY-RUN] Sem mídia")
        info(f"[DRY-RUN] ✅ Oferta enviada para canal principal: {offer_id}")
        return
    
    if not client.is_connected():
        await client.connect()
    
    throttle_send()  # não é async

    try:
        if media_path:
            # Se tem imagem, envia com foto
            debug(f"📸 Enviando com imagem: {media_path}")
            await client.send_file(
                TARGET_CHANNEL,
                file=media_path,
                caption=caption,
                parse_mode="markdown"  # para negrito funcionar
            )
            info(f"📸 Enviando com imagem: {media_path}")
        else:
            # Só texto
            debug(f"📝 Enviando sem imagem (não disponível)")
            await client.send_message(
                TARGET_CHANNEL,
                caption,
                parse_mode="markdown"
            )
            info(f"📝 Enviando sem imagem (não disponível)")
        
        info(f"✅ Oferta enviada para canal principal: {offer_id}")
        
    except ChatAdminRequiredError:
        error(f"❌ Erro: precisa ser admin no canal {TARGET_CHANNEL}")
    except Exception as e:
        error(f"❌ Erro enviando oferta {offer_id}: {e}")
