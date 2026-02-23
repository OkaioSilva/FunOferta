# get_channel_ids.py (VERSÃO CORRIGIDA)
import asyncio
import json
import re
from pathlib import Path

from telethon import TelegramClient

from config import API_ID, API_HASH, CANAIS_PERMITIDOS  # ← IMPORT CORRETO

async def main():
    """
    Descobre IDs reais dos canais da lista CANAIS_PERMITIDOS.
    Salva em channel_ids.json.
    """
    # Sessão temporária só para isso
    client = TelegramClient('id_fetcher_session', API_ID, API_HASH)
    
    await client.start()
    print('🔍 Procurando canais nas suas conversas...')

    found_channels = []
    
    async for dialog in client.iter_dialogs():
        entity = dialog.entity
        # Alguns diálogos podem não expor `entity` — ignoramos estes
        if entity is None:
            continue

        title = getattr(entity, 'title', '') or ''
        username = getattr(entity, 'username', '') or ''
        channel_name = (title or username).lower()
        ent_id = getattr(entity, 'id', None)

        # Busca case insensitive (aceita strings e inteiros em CANAIS_PERMITIDOS)
        for canal_nome in CANAIS_PERMITIDOS:
            # Se for numérico (int ou string numérica) comparamos com o `entity.id`.
            is_numeric = isinstance(canal_nome, int) or re.fullmatch(r"-?\d+", str(canal_nome))
            found = False

            if is_numeric:
                raw = int(canal_nome)
                abs_id = abs(raw)
                alt_id = None
                s = str(abs_id)
                # Alguns ids de supergrupos aparecem como '100XXXXXXXXX' — tentar versão sem o prefixo
                if s.startswith('100') and len(s) > 3:
                    try:
                        alt_id = int(s[3:])
                    except ValueError:
                        alt_id = None

                if ent_id is not None and (ent_id == abs_id or (alt_id is not None and ent_id == alt_id)):
                    found = True

            else:
                canal_nome_str = str(canal_nome).lower().lstrip('@')
                if canal_nome_str in channel_name or canal_nome_str in username.lower():
                    found = True

            if found:
                channel_info = {
                    "title": getattr(entity, 'title', ''),
                    "username": getattr(entity, 'username', ''),
                    "id": ent_id,
                    "access_hash": getattr(entity, 'access_hash', None),
                }
                found_channels.append(channel_info)
                print(f"✅ ENCONTRADO -> {ent_id} | {getattr(entity, 'title', '')} (@{getattr(entity, 'username', 'sem_username')})")
                break
    
    await client.disconnect()
    
    # Salva em JSON para usar depois
    output_file = Path("channel_ids.json")
    # Escrever explicitamente em UTF-8 para evitar erros de codificação em Windows
    output_file.write_text(json.dumps(found_channels, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"\n💾 Canais salvos em: {output_file}")
    
    if not found_channels:
        print("❌ Nenhum canal encontrado. Verifique:")
        print("1. Sua conta tem acesso aos canais?")
        print("2. Nomes estão corretos em config.py?")

if __name__ == '__main__':
    asyncio.run(main())
