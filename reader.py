# from telethon import TelegramClient
# from config import API_ID, API_HASH, SESSION_NAME, CANAIS_PERMITIDOS

# client = TelegramClient(
#     SESSION_NAME,
#     API_ID,
#     API_HASH
# )

# async def get_recent_messages(limit_per_channel=20):
#     await client.connect()
#     if not await client.is_user_authorized():
#         raise RuntimeError("Usuário não autorizado. Por favor, rode oferta.py para finalizar o login.")
    

#     collected = []    

#     for channel in CANAIS_PERMITIDOS:
#         async for msg in client.inter_messages(channel, limit = limit_per_channel):
#             collected.append({
#                 "channel": channel,
#                 "id": msg.id,
#                 "text": msg.message or "",
#                 "entities": msg.entities,
#                 "raw": msg,
#             })
#     return collected

import re

from telethon import TelegramClient
from telethon.errors import ChannelPrivateError, ChannelInvalidError

from config import API_ID, API_HASH, SESSION_NAME, CANAIS_PERMITIDOS
from logger import info, warning, error, debug

client = TelegramClient(
    SESSION_NAME,
    API_ID,
    API_HASH
)


async def _resolve_channel_identifier(channel_identifier):
    """Tenta normalizar o identificador do canal.

    Aceita:
    - username (ex: 'tuk_ofertas' ou '@tuk_ofertas')
    - link (ex: 'https://t.me/username')
    - numeric id (ex: '123456789' ou '-123456789' ou int)

    Para IDs numéricos procura o canal nos diálogos da sessão — se não
    estiver presente retornamos None.
    """
    # já é um objeto/username — devolve como está
    if not isinstance(channel_identifier, (str, int)):
        return channel_identifier

    # numeric string or int -> procurar nos diálogos
    if isinstance(channel_identifier, int) or re.fullmatch(r"-?\d+", str(channel_identifier)):
        raw_id = int(channel_identifier)
        abs_id = abs(raw_id)
        # Alguns IDs de supergrupos/canais vêm com o prefixo '100' (ex: -1001234567890).
        # O Telethon expõe `entity.id` sem esse '100' em muitos casos, então tentamos
        # corresponder tanto ao ID absoluto quanto à versão sem o prefixo '100'.
        alt_id = None
        s = str(abs_id)
        if s.startswith("100") and len(s) > 3:
            try:
                alt_id = int(s[3:])
            except ValueError:
                alt_id = None

        async for dialog in client.iter_dialogs():
            ent = dialog.entity
            ent_id = getattr(ent, "id", None)
            if ent_id is None:
                continue
            if ent_id == abs_id or (alt_id is not None and ent_id == alt_id):
                return ent
        return None

    # string username or link — passa direto para o Telethon resolver
    return channel_identifier


async def get_recent_messages(limit_per_channel=20):
    """
    Lê mensagens recentes de cada canal em CANAIS_PERMITIDOS.
    Inclui download de mídia se existir.
    """
    # Conecta apenas se ainda não estiver conectado
    if not client.is_connected():
        await client.connect()
        info("✅ Conectado ao Telegram com sucesso")
    else:
        debug("✓ Cliente Telegram já estava conectado")

    if not await client.is_user_authorized():
        raise RuntimeError(
            "Usuário não autorizado. Por favor, rode oferta.py para finalizar o login."
        )

    collected = []
    info(f"📖 Iniciando leitura de {len(CANAIS_PERMITIDOS)} canal(ais)")

    for channel in CANAIS_PERMITIDOS:
        try:
            debug(f"Resolvendo canal: {channel}")

            resolved = await _resolve_channel_identifier(channel)
            if resolved is None:
                warning(
                    f"❌ Não encontrei o canal {channel} nos diálogos da sessão. "
                    "Para usar IDs numéricos o canal precisa estar nos seus diálogos — "
                    "adicione-o à sua conta ou use o username (ex: '@canal')."
                )
                continue

            info(f"📖 Lendo canal: {channel}")

            async for msg in client.iter_messages(resolved, limit=limit_per_channel):
                # Tenta baixar mídia se existir (foto, gif, etc.)
                media_path = None
                if msg.media:
                    try:
                        media_path = await msg.download_media(file="temp/")
                        debug(f"📥 Downloadada mídia para {channel}: {media_path}")
                    except Exception as e:
                        warning(f"⚠️ Erro baixando mídia de msg {msg.id}: {e}")

                collected.append({
                    "channel": channel,
                    "id": msg.id,
                    "text": msg.message or "",
                    "entities": msg.entities,
                    "raw": msg,
                    "media_path": media_path,  # caminho local da imagem baixada
                })

        except (ChannelPrivateError, ChannelInvalidError) as e:
            error(f"❌ Erro lendo canal {channel}: {e}")
            # Pula canal privado/inválido e continua
            continue

    info(f"📖 Leitura concluída: {len(collected)} mensagem(ens) coletada(s)")
    return collected