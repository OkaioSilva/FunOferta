# bot_commands.py
"""
Handlers para comandos privados (mensagens diretas com o bot)
Comandos disponíveis:
- /start - inicia o pipeline
- /stop - pausa o pipeline
- /status - mostra status
- /logs - últimos 20 linhas do log
"""

from telethon import events
from telethon.tl.types import PeerUser

from config import API_ID, API_HASH, SESSION_NAME
from reader import client
from pipeline_state import pipeline_state, get_pipeline_status_text
from logger import info, error, warning


# Será preenchido com seu UID quando o sistema iniciar
BOT_OWNER_UID = None


async def initialize_owner_id():
    """Obtém o ID do usuário logado (owner do bot)"""
    global BOT_OWNER_UID
    try:
        me = await client.get_me()
        BOT_OWNER_UID = me.id
        info(f"👤 Bot owner ID definido: {BOT_OWNER_UID}")
    except Exception as e:
        error(f"❌ Erro ao obter owner ID: {e}")


async def is_owner(event) -> bool:
    """Verifica se a mensagem é do owner (você mesmo)"""
    return event.sender_id == BOT_OWNER_UID


@client.on(events.NewMessage(func=lambda e: e.is_private))
async def handle_private_commands(event):
    """Intercepta mensagens privadas com comandos"""
    
    # Garantir que só o owner use
    if not await is_owner(event):
        await event.reply("❌ Você não tem permissão para usar esses comandos")
        return
    
    text = event.text.strip().lower()
    
    # /start - ativar pipeline
    if text.startswith('/start'):
        await pipeline_state.set_paused(False)
        await event.reply("▶️ Pipeline ativado! Começando a processar ofertas...")
        info(f"[BOT CMD] /start executado por {event.sender_id}")
    
    # /stop - pausar pipeline
    elif text.startswith('/stop'):
        await pipeline_state.set_paused(True)
        await event.reply("⏸️ Pipeline pausado. Use /start para retomar")
        info(f"[BOT CMD] /stop executado por {event.sender_id}")
    
    # /status - mostrar status
    elif text.startswith('/status'):
        status_text = await get_pipeline_status_text()
        await event.reply(status_text, parse_mode='markdown')
        info(f"[BOT CMD] /status executado por {event.sender_id}")
    
    # /logs - mostrar últimos logs
    elif text.startswith('/logs'):
        try:
            from pathlib import Path
            import glob
            
            # Encontra o arquivo de log mais recente
            log_files = glob.glob("logs/funOferta_*.log")
            if not log_files:
                await event.reply("❌ Nenhum arquivo de log encontrado")
                return
            
            latest_log = max(log_files, key=lambda f: f)
            
            # Lê as últimas 20 linhas
            with open(latest_log, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                last_lines = lines[-20:] if len(lines) > 20 else lines
            
            log_text = "```\n" + "".join(last_lines) + "\n```"
            
            # Se for muito grande, resumir
            if len(log_text) > 4000:
                log_text = "```\n" + "".join(last_lines[-10:]) + "\n```"
            
            await event.reply(f"*Últimos logs:*\n{log_text}", parse_mode='markdown')
            info(f"[BOT CMD] /logs executado por {event.sender_id}")
        except Exception as e:
            error(f"Erro ao ler logs: {e}")
            await event.reply(f"❌ Erro ao ler logs: {e}")
    
    # /help - mostrar ajuda
    elif text.startswith('/help') or text == '?':
        help_text = """*Comandos disponíveis:*

/start - Ativa o pipeline
/stop - Pausa o pipeline
/status - Mostra status atual
/logs - Últimos 20 linhas do log
/help - Mostra esta mensagem
"""
        await event.reply(help_text, parse_mode='markdown')
        info(f"[BOT CMD] /help executado por {event.sender_id}")
    
    # Se o comando não é reconhecido
    else:
        help_text = """Desculpe, não entendi. Comandos válidos:

/start - Ativa pipeline
/stop - Pausa pipeline  
/status - Mostra status
/logs - Ver logs
/help - Ajuda
"""
        await event.reply(help_text)


async def send_notification(user_id: int, message: str):
    """Envia notificação privada para o owner (pode ser chamado de qualquer lugar)"""
    try:
        await client.send_message(user_id, message)
    except Exception as e:
        error(f"❌ Erro ao enviar notificação: {e}")
