# queue.py
"""
Queue para ofertas pendentes.
Agora: manda para grupo privado de trabalho ao invés de n8n.
"""
import asyncio
from formatter import build_work_offer_message
from work_sender import send_work_offer
from work_db import save_offer_pending  # NOVO: salva no banco

async def send_to_approval_queue(offer_data: dict):
    """
    1) Monta mensagem com instruções para o grupo privado
    2) Envia para WORK_GROUP_ID
    3) Salva ID da mensagem no work_db
    """
    # Monta texto específico para grupo de trabalho
    work_message_text = build_work_offer_message(
        product_name=offer_data["product_name"],
        price_text=offer_data["price_text"],
        ml_link=offer_data.get("ml_link") or offer_data["main_link"],  # usa ml_link se existir, senão main_link
        source_channel=offer_data["channel"],
    )
    
    # 1) Envia para grupo privado
    work_msg_id = await send_work_offer(offer_data, work_message_text)
    
    if work_msg_id:
        # 2) Salva no banco (com work_message_id)
        offer_data["work_message_id"] = work_msg_id
        save_offer_pending(offer_data)  # salva/atualiza no JSON
        
        print(f"✅ Oferta {offer_data['offer_id']} enviada para grupo privado (msg #{work_msg_id})")
        return {"status": "sent", "work_msg_id": work_msg_id}
    else:
        print(f"❌ Falha ao enviar oferta {offer_data.get('offer_id', 'sem_id')}")
        return {"status": "error"}
