# from telethon import TelegramClient
# from telethon.errors import ChatAdminRequiredError

# from config import API_ID, API_HASH, SESSION_NAME, WORK_GROUP_ID

# client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

# async def send_work_offer(offer_data: dict, work_message_text: str):
#     """
#     Envia oferta PARCIAL para o grupo privado de trabalho.
#     """
#     await client.connect()

#     try:
#         if offer_data.get("media_path"):
#             # Envia com foto
#             sent_msg = await client.send_file(
#                 WORK_GROUP_ID,
#                 file=offer_data["media_path"],
#                 caption=work_message_text,
#                 parse_mode="markdown"
#             )
#         else:
#             # Só texto
#             sent_msg = await client.send_message(
#                 WORK_GROUP_ID,
#                 work_message_text,
#                 parse_mode="markdown"
#             )
        
#         # IMPORTANTE: salva o ID da mensagem para rastrear resposta depois
#         offer_data["work_message_id"] = sent_msg.id
#         print(f"📤 Oferta enviada para grupo privado: {offer_data['offer_id']}")
        
#         return sent_msg.id
        
#     except ChatAdminRequiredError:
#         print(f"❌ Erro: precisa ser admin no grupo {WORK_GROUP_ID}")
#     except Exception as e:
#         print(f"❌ Erro enviando para grupo privado: {e}")
#         return None


# work_sender.py
from telethon.errors import ChatAdminRequiredError

from config import WORK_GROUP_ID, DRY_RUN
from reader import client  # reuse single TelegramClient instance from reader.py
from logger import info, warning, error, debug

async def send_work_offer(offer_data: dict, work_message_text: str):
    """
    Envia oferta PARCIAL para o grupo privado de trabalho.
    Se DRY_RUN=True: simula o envio sem conectar ao Telegram.
    """
    offer_id = offer_data.get("offer_id", "N/A")
    
    if DRY_RUN:
        debug(f"[DRY-RUN] Simulando envio para grupo privado: {offer_id}")
        debug(f"[DRY-RUN] Texto: {work_message_text[:100]}...")
        if offer_data.get("media_path"):
            debug(f"[DRY-RUN] Mídia: {offer_data['media_path']}")
        # Simular atribuição de ID (para workflow de aprovação)
        offer_data["work_message_id"] = 999999
        info(f"[DRY-RUN] Oferta enviada para grupo privado: {offer_id}")
        return 999999
    
    if not client.is_connected():
        await client.connect()

    try:
        if offer_data.get("media_path"):
            # Envia com foto
            sent_msg = await client.send_file(
                WORK_GROUP_ID,
                file=offer_data["media_path"],
                caption=work_message_text,
                parse_mode="markdown"
            )
            debug(f"Mensagem com mídia enviada: ID={sent_msg.id}")
        else:
            # Só texto
            sent_msg = await client.send_message(
                WORK_GROUP_ID,
                work_message_text,
                parse_mode="markdown"
            )
            debug(f"Mensagem de texto enviada: ID={sent_msg.id}")
        
        # IMPORTANTE: salva o ID da mensagem para rastrear resposta depois
        offer_data["work_message_id"] = sent_msg.id
        info(f"📤 Oferta enviada para grupo privado: {offer_id}")
        
        return sent_msg.id
        
    except ChatAdminRequiredError:
        error(f"❌ Erro: precisa ser admin no grupo {WORK_GROUP_ID}")
    except Exception as e:
        error(f"❌ Erro enviando para grupo privado: {e}")
        return None
