
import asyncio
import uuid
from datetime import datetime
from pathlib import Path

from reader import client, get_recent_messages
from filters import filter_offer_messages
from work_queue import send_to_approval_queue  # MUDANÇA: usar queue em vez de work_sender direto
from work_db import save_offer_pending, offer_exists_for_message
from mercado_livre import enrich_offer_with_ml_data
from config import DRY_RUN, API_ID, API_HASH, SESSION_NAME
from logger import info, warning, error, debug, critical


async def startup_validation():
    """
    Valida pré-condições antes de iniciar o pipeline:
    - Conectividade Telegram
    - Arquivo de banco de dados
    - Diretórios necessários
    """
    info("🔍 Iniciando validação de startup...")
    
    # 1. Verificar diretórios
    required_dirs = ["temp/", "logs/"]
    for dir_path in required_dirs:
        Path(dir_path).mkdir(exist_ok=True)
    info("✅ Diretórios verificados")
    
    # 2. Verificar configuração
    if not API_ID or not API_HASH:
        critical("❌ API_ID ou API_HASH não configurados em config.py")
        raise RuntimeError("Configuração Telegram incompleta")
    info("✅ Configuração Telegram verificada")
    
    # 3. Informar modo de operação
    if DRY_RUN:
        warning("⚠️ MODO DRY-RUN HABILITADO - Nenhuma mensagem será enviada ao Telegram")
    else:
        info("✅ Modo produção habilitado")
    
    # 4. Conectar ao Telegram - com login interativo se necessário
    try:
        if not client.is_connected():
            info("🔐 Conectando ao Telegram...")
            await client.connect()
            
            # Verificar se está autorizado, se não, pedir login
            if not await client.is_user_authorized():
                info("🔑 Primeira execução detectada - Iniciando login interativo...")
                info("📱 Escaneie o código QR ou faça login normalmente no Telegram")
                await client.start()
            
            info("✅ Conectado e autorizado no Telegram")
        else:
            debug("✓ Cliente Telegram já estava conectado")
            
    except Exception as e:
        critical(f"❌ Erro conectando ao Telegram: {e}")
        raise
    
    info("🟢 Todas as validações passaram! Iniciando pipeline...")


async def pipeline():
    info(f"[{datetime.now()}] Iniciando leitura dos canais...")
    messages = await get_recent_messages(limit_per_channel=10)
    info(f"📨 Encontradas {len(messages)} mensagens")

    offers = filter_offer_messages(messages)
    info(f"🎁 Encontradas {len(offers)} ofertas com links")

    for offer in offers:
        # Pula ofertas já processadas (por channel+message id)
        if offer_exists_for_message(offer["channel"], offer["id"]):
            info(f"⏭️ Pulando oferta já processada: channel={offer['channel']} id={offer['id']}")
            continue

        # Gera um ID único para rastrear essa oferta
        offer_id = str(uuid.uuid4())

        # Prepara dados da oferta (sem link afiliado ainda)
        offer_data = {
            "offer_id": offer_id,
            "channel": offer["channel"],
            "id": offer["id"],
            "product_name": offer["product_name"],
            "price_text": offer["price_text"],
            "links": offer["links"],
            "main_link": offer["main_link"],
            "text": offer["text"],
            "raw": offer["raw"],
            "media_path": offer.get("media_path"),
        }

        # Enriquecer com dados do ML
        # offer_data = enrich_offer_with_ml_data(offer_data)
        offer_data["ml_link"] = offer_data["main_link"]

        # Define link bruto para o grupo privado
        ml_link = offer_data.get("ml_permalink") or offer_data["main_link"]
        offer_data["ml_link"] = ml_link

        # Salva no banco ANTES de mandar (caso dê erro)
        # save_offer_pending(offer_data)

        # Manda para grupo privado via queue (cuida de tudo: texto, envio, atualizar banco)
        result = await send_to_approval_queue(offer_data)

        if result["status"] == "sent":
            info(f"✅ Oferta {offer_id} processada com sucesso")
        else:
            error(f"❌ Erro processando oferta {offer_id}: {result}")

async def main():
    """Função principal que roda ambas validação e pipeline no mesmo loop."""
    try:
        await startup_validation()
        await pipeline()
    except Exception as e:
        critical(f"❌ Erro crítico: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
