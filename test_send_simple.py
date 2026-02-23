"""
Teste simples para enviar mensagem ao canal principal
"""
import asyncio
from reader import client
from config import TARGET_CHANNEL
from rate_limit import throttle_send
from logger import info, error, warning, debug

async def test_send():
    if not client.is_connected():
        await client.connect()
    
    try:
        info(f"🧪 Testando envio para canal: {TARGET_CHANNEL}")
        
        # Tentar obter a entidade do canal
        try:
            entity = await client.get_entity(TARGET_CHANNEL)
            info(f"✅ Canal encontrado: {entity.title if hasattr(entity, 'title') else entity}")
        except Exception as e:
            error(f"❌ Erro ao obter canal: {e}")
            return
        
        # Tentar enviar mensagem
        throttle_send()
        test_message = "🧪 Teste FunOferta - Mensagem de Teste"
        
        try:
            sent = await client.send_message(TARGET_CHANNEL, test_message)
            info(f"✅ SUCESSO! Mensagem enviada para o canal!")
            info(f"   ID da mensagem: {sent.id}")
        except Exception as e:
            error(f"❌ Erro ao enviar: {e}")
            error(f"   Tipo: {type(e).__name__}")
            
            # Dicas
            if "PeerIdInvalid" in str(type(e)) or "PeerInvalid" in str(e):
                error("   → ID do canal parece estar INCORRETO")
                error("   → Copie o ID correto do Telegram")
            elif "ChatWriteForbidden" in str(type(e)) or "forbidden" in str(e).lower():
                error("   → SEM PERMISSÃO para enviar")
                error("   → O bot PRECISA ser ADMIN no canal")
            else:
                error(f"   → Erro: {e}")
        
    except Exception as e:
        error(f"❌ Erro geral: {e}")

if __name__ == "__main__":
    asyncio.run(test_send())
