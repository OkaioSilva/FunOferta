"""
Inicia o sistema FunOferta completo:
- Pipeline principal (leitura de ofertas)
- Listener do grupo privado (detecção de aprovações)
- Bot de comandos privados para controle

Execute: py -3 run_system.py
"""
import asyncio
import time
from datetime import datetime

from config import WORK_GROUP_ID
from reader import client
from logger import info, error, warning

# Imports do sistema
from oferta import startup_validation, pipeline
from pipeline_state import pipeline_state, wait_if_paused

# IMPORTANTE: Importar work_listener para registrar os handlers
# Isso registra automaticamente o @client.on(events.NewMessage(...))
import work_listener  # noqa: F401
import work_channel_listener  # noqa: F401
import bot_commands  # noqa: F401


async def main():
    """Função principal que orquestra todo o sistema"""
    max_retries = 3
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            # Executar validação de startup
            await startup_validation()
            
            # Dar um feedback que o sistema está prready
            me = await client.get_me()
            info(f"👤 Autenticado como: {me.username or me.first_name}")
            info(f"📁 Grupo de trabalho: {WORK_GROUP_ID}")
            info(f"👂 Listener ativo - aguardando respostas no grupo privado")
            
            # Inicializar ID do owner para bot commands
            await bot_commands.initialize_owner_id()

            # Inicializar listener de canais em tempo real
            try:
                await work_channel_listener.start_channel_listener()
            except Exception as e:
                warning(f"⚠️ Não foi possível iniciar channel listener: {e}")
            
            info("🚀 Sistema pronto! Pipeline em modo loop com controle via comandos privados")
            info("💡 Use /start /stop /status /logs para controlar")
            
            # Loop principal: executa pipeline continuamente com verificação de pausa
            while client.is_connected():
                try:
                    # Aguardar se estiver pausado
                    await wait_if_paused()
                    
                    # Marcar como rodando
                    await pipeline_state.set_running(True)
                    info("[LOOP] Executando pipeline...")
                    
                    # Executar pipeline
                    await pipeline()
                    
                    # Incrementar contador de ofertas (aproximado)
                    await pipeline_state.increment_stat("total_offers")
                    
                    # Intervalos entre execuções do pipeline (em segundos)
                    wait_time = 30
                    info(f"⏰ Próxima execução em {wait_time}s...")
                    
                    # Sleep com verificação frequente (para responder rapidamente a /stop)
                    for _ in range(wait_time):
                        await asyncio.sleep(1)
                        # Verificar se deve pausar (retorna rapidamente se não)
                        if await pipeline_state.should_pause is False:
                            continue
                
                except KeyboardInterrupt:
                    raise
                except Exception as e:
                    error(f"❌ Erro no pipeline loop: {e}")
                    await pipeline_state.set_error(str(e))
                    await asyncio.sleep(5)  # Aguardar antes de tentar novamente
                finally:
                    await pipeline_state.set_running(False)
            
            break
            
        except KeyboardInterrupt:
            info("🛑 Sistema interrompido pelo usuário")
            break
        except Exception as e:
            retry_count += 1
            error(f"❌ Erro no sistema (tentativa {retry_count}/{max_retries}): {e}")
            
            if retry_count < max_retries:
                warning(f"⏳ Reconectando em 5 segundos...")
                await asyncio.sleep(5)
                try:
                    # Fechar conexão anterior se houver
                    if client.is_connected():
                        await client.disconnect()
                except:
                    pass
            else:
                raise


if __name__ == "__main__":
    try:
        info("=" * 60)
        info("🎯 FUNOFERTA - SISTEMA COMPLETO")
        info("=" * 60)
        info(f"Iniciado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        info("")
        info("Componentes:")
        info("  1. 📖 Pipeline: Lê canais e envia ofertas para aprovação")
        info("  2. 👂 Listener: Aguarda respostas com links de afiliado")
        info("")
        
        asyncio.run(main())
        
    except KeyboardInterrupt:
        info("🛑 Sistema finalizado pelo usuário")
    except Exception as e:
        error(f"❌ Erro crítico: {e}")
        raise

