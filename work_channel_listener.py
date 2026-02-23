from uuid import uuid4
import re

from telethon import events

from config import CANAIS_PERMITIDOS
from reader import client, _resolve_channel_identifier
from filters import extract_links, filter_offer_messages
from work_queue import send_to_approval_queue
from work_db import offer_exists_for_message
from logger import info, warning, error, debug

URL_REGEX = re.compile(r'https?://\S+')


# Conjunto de IDs (inteiros positivos) que efetivamente vamos aceitar no handler.
ALLOWED_IDS = set()
_HANDLER_REGISTERED = False


async def _build_allowed_ids():
    """Resolve `CANAIS_PERMITIDOS` para IDs que estão presentes nos diálogos da sessão.

    Retorna um set de inteiros (valores positivos de entity.id).
    """
    ids = set()

    # Gera mapa id->entity para diálogos existentes
    dialog_ids = {}
    async for dialog in client.iter_dialogs():
        ent = dialog.entity
        ent_id = getattr(ent, 'id', None)
        if ent_id is not None:
            dialog_ids[int(ent_id)] = ent
    info(f"🔎 Diálogos carregados: {len(dialog_ids)} entidades encontradas")
    # mostrar exemplos (até 20) para debugging
    try:
        sample = list(dialog_ids.items())[:20]
        for ent_id, ent in sample:
            title = getattr(ent, 'title', '') or ''
            username = getattr(ent, 'username', '') or ''
            debug(f"  - dialog entity: id={ent_id} title={title!r} username={username!r}")
    except Exception:
        pass

    for canal in CANAIS_PERMITIDOS:
        # se for numérico, tenta normalizar
        if isinstance(canal, int) or re.fullmatch(r"-?\d+", str(canal)):
            raw = int(canal)
            abs_id = abs(raw)
            s = str(abs_id)
            alt = None
            if s.startswith('100') and len(s) > 3:
                try:
                    alt = int(s[3:])
                except ValueError:
                    alt = None

            # preferir ids que existem nos diálogos
            selected = None
            if abs_id in dialog_ids:
                selected = abs_id
            elif alt is not None and alt in dialog_ids:
                selected = alt
            else:
                # Se não encontrado, ainda podemos adicionar abs_id — pode funcionar dependendo do Telethon
                selected = abs_id

                ids.add(selected)
                # Logar em INFO para garantir visibilidade nos logs do usuário
                info(f"🔁 Resolvido canal {canal} -> id registrado: {selected}")
        else:
            # string username/title — procurar nos diálogos por username ou title contendo o nome
            name = str(canal).lower().lstrip('@')
            matched = False
            for ent_id, ent in dialog_ids.items():
                title = getattr(ent, 'title', '') or ''
                username = getattr(ent, 'username', '') or ''
                if name in title.lower() or name in username.lower():
                    ids.add(ent_id)
                    matched = True
                    break
            if not matched:
                warning(f"⚠️ Não encontrei `{canal}` entre seus diálogos; ignorando (não será monitorado a menos que adicione o canal aos seus diálogos).")

    return ids


async def start_channel_listener():
    """Inicializa o listener: resolve canais e registra o handler globalmente."""
    global ALLOWED_IDS, _HANDLER_REGISTERED

    if not client.is_connected():
        await client.connect()

    ALLOWED_IDS = await _build_allowed_ids()
    info(f"✅ Channel listener: monitorando {len(ALLOWED_IDS)} canal(ais)")
    info(f"🔢 IDs registrados: {sorted(list(ALLOWED_IDS))}")

    if not _HANDLER_REGISTERED:
        client.add_event_handler(handle_channel_message, events.NewMessage)
        _HANDLER_REGISTERED = True
        info("👂 Handler de canais registrado")


async def handle_channel_message(event):
    """Handler em tempo real para mensagens nos canais monitorados.

    Verifica `ALLOWED_IDS` e processa mensagens com links.
    """
    try:
        # Identificador do chat (canal) — usar chat_id quando disponível
        chat_id = getattr(event, 'chat_id', None) or getattr(event.chat, 'id', None) or getattr(event.message, 'chat_id', None)
        if chat_id is None:
            return

        # Normalizar para positivo
        chat_id = abs(int(chat_id))

        if ALLOWED_IDS and chat_id not in ALLOWED_IDS:
            info(f"🔕 Recebida mensagem em {chat_id} #{getattr(event, 'id', None)} — não está entre os canais monitorados")
            return

        msg_id = getattr(event.message, 'id', None) or getattr(event, 'id', None)
        text = event.raw_text or ""

        links = extract_links(text)
        if not links:
            info(f"⏭️ Mensagem sem link em {chat_id} #{msg_id} — ignorando")
            return

        if offer_exists_for_message(chat_id, msg_id):
            debug(f"⏭️ Oferta já existente: channel={chat_id} id={msg_id}")
            return

        # Baixar mídia se existir
        media_path = None
        if getattr(event.message, 'media', None):
            try:
                media_path = await event.download_media(file='temp/')
                debug(f"📥 Mídia baixada: {media_path}")
            except Exception as e:
                warning(f"⚠️ Erro baixando mídia: {e}")

        msg = {
            'channel': chat_id,
            'id': msg_id,
            'text': text,
            'entities': getattr(event.message, 'entities', None),
            'raw': event.message,
            'media_path': media_path,
        }

        offers = filter_offer_messages([msg])
        if not offers:
            debug(f"⏭️ Nenhuma oferta extraída de {chat_id} #{msg_id}")
            return

        offer = offers[0]
        offer_id = str(uuid4())
        offer_data = {
            'offer_id': offer_id,
            'channel': offer['channel'],
            'id': offer['id'],
            'product_name': offer['product_name'],
            'price_text': offer['price_text'],
            'links': offer['links'],
            'main_link': offer.get('main_link'),
            'text': offer['text'],
            'raw': offer.get('raw'),
            'media_path': offer.get('media_path'),
            'ml_link': offer.get('main_link'),
        }

        result = await send_to_approval_queue(offer_data)
        if result.get('status') == 'sent':
            info(f"✅ Oferta em tempo real enviada para aprovação: {offer_id} (channel={chat_id} id={msg_id})")
        else:
            error(f"❌ Falha ao enviar oferta em tempo real: {offer_id} -> {result}")

    except Exception as e:
        error(f"❌ Erro no channel listener: {e}")
