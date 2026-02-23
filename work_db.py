import json
from pathlib import Path
from typing import Optional, Dict, List

DB_PATH = Path("work_offers_db.json")


def _load_db() -> Dict:
    """Carrega o JSON do disco. Se não existir, retorna estrutura vazia."""
    if not DB_PATH.exists():
        return {"pending": {}, "approved": {}}
    
    try:
        data = json.loads(DB_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        # Se der erro no JSON, começamos do zero
        data = {"pending": {}, "approved": {}}
    
    # Garante chaves
    data.setdefault("pending", {})
    data.setdefault("approved", {})
    return data


def _save_db(data: Dict):
    """Salva o JSON no disco."""
    DB_PATH.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


def save_offer_pending(offer: Dict):
    """
    Salva/atualiza uma oferta como PENDENTE.
    Espera um dict com pelo menos:
      - offer_id
      - work_message_id (opcional, pode ser preenchido depois)
      - product_name, price_text, main_link, channel, media_path etc.
    """
    data = _load_db()
    offer_id = offer["offer_id"]

    # Converte objetos não serializáveis (ex.: raw do Telethon)
    safe_offer = {k: v for k, v in offer.items() if k != "raw"}

    data["pending"][offer_id] = safe_offer
    _save_db(data)
    print(f"💾 Oferta pendente salva: {offer_id}")


def link_reply_to_offer(work_message_id: int) -> Optional[Dict]:
    """
    Dado o ID da mensagem no grupo privado (work_message_id),
    retorna a oferta pendente correspondente (sem removê-la ainda).
    """
    data = _load_db()

    for offer_id, offer in data["pending"].items():
        if offer.get("work_message_id") == work_message_id:
            return offer

    return None


def approve_offer_with_affiliate_link(work_message_id: int, affiliate_link: str) -> Optional[Dict]:
    """
    Marca a oferta como APROVADA, movendo de pending -> approved
    e adicionando o affiliate_link.
    Retorna a oferta aprovada (para enviar ao canal).
    """
    data = _load_db()

    to_move_id = None
    to_move_offer = None

    for offer_id, offer in data["pending"].items():
        if offer.get("work_message_id") == work_message_id:
            to_move_id = offer_id
            to_move_offer = offer
            break

    if not to_move_offer:
        print(f"⚠️ Nenhuma oferta pendente encontrada para work_message_id={work_message_id}")
        return None

    # Atualiza com link afiliado
    to_move_offer["affiliate_link"] = affiliate_link

    # Move de pending para approved
    data["approved"][to_move_id] = to_move_offer
    del data["pending"][to_move_id]

    _save_db(data)
    print(f"✅ Oferta aprovada e movida: {to_move_id}")
    return to_move_offer


def list_pending_offers() -> List[Dict]:
    """Retorna lista de ofertas pendentes (para debug/consulta)."""
    data = _load_db()
    return list(data["pending"].values())


def list_approved_offers() -> List[Dict]:
    """Retorna lista de ofertas aprovadas (para debug/consulta)."""
    data = _load_db()
    return list(data["approved"].values())


def offer_exists_for_message(channel: str, message_id: int) -> bool:
    """
    Verifica se já existe uma oferta (pendente ou aprovada)
    para um par (channel, message_id).
    """
    data = _load_db()

    for offer in list(data.get("pending", {}).values()) + list(data.get("approved", {}).values()):
        if offer.get("channel") == channel and offer.get("id") == message_id:
            return True
    return False
