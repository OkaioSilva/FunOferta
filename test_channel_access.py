"""
Script para testar acesso ao canal principal.
Verifica se o ID e permissões estão corretos.
"""
import asyncio
from reader import client
from config import TARGET_CHANNEL
from logger import info, error, warning

async def test_channel_access():
    """Testa se consegue acessar e enviar para o canal"""
    
    if not client.is_connected():
        await client.connect()
    
    try:
        info(f"🔍 Testando acesso ao canal: {TARGET_CHANNEL}")
        
        # Tentar obter informações do canal
        entity = await client.get_entity(TARGET_CHANNEL)
        info(f"✅ Canal encontrado: {entity}")
        info(f"   Nome: {entity.title if hasattr(entity, 'title') else 'N/A'}")
        info(f"   Tipo: {type(entity).__name__}")
        
        # Tentar enviar mensagem de teste
        info(f"📤 Tentando enviar mensagem de teste...")
        test_msg = "🧪 Teste de conexão do FunOferta"
        sent = await client.send_message(TARGET_CHANNEL, test_msg)
        info(f"✅ Mensagem enviada com sucesso!")
        info(f"   ID da mensagem: {sent.id}")
        
        return True
        
    except Exception as e:
        error(f"❌ Erro: {e}")
        error(f"❌ Tipo de erro: {type(e).__name__}")
        
        # Dar dicas baseado no erro
        if "PeerIdInvalid" in str(type(e)):
            error("   → ID do canal parece estar incorreto")
        elif "ChatWriteForbidden" in str(type(e)):
            error("   → Sem permissão para enviar. Bot não é admin?")
        elif "ChannelPrivate" in str(type(e)):
            error("   → Canal é privado e não é membro")
        
        return False

if __name__ == "__main__":
    result = asyncio.run(test_channel_access())
    if result:
        print("\n✅ Canal está acessível! Sistema pronto.")
    else:
        print("\n❌ Há um problema com o canal. Verifique:")
        print("   1. TARGET_CHANNEL em config.py está correto?")
        print("   2. Você é ADMIN no canal?")
        print("   3. O bot está nos membros do canal?")
