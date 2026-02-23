"""
Controla o estado do pipeline (ativo/pausado/em execução)
Permite pausar e retomar via comandos do bot
"""
import asyncio
from pathlib import Path
from logger import info, warning


class PipelineState:
    """Gerencia o estado do pipeline com sincronização thread-safe"""
    
    def __init__(self):
        self.is_running = False  # Está rodando agora?
        self.should_pause = False  # Deve pausar?
        self.stats = {
            "total_offers": 0,
            "offers_approved": 0,
            "offers_rejected": 0,
            "offers_sent": 0,
        }
        self.last_error = None
        self._lock = asyncio.Lock()
    
    async def set_paused(self, paused: bool):
        """Define se o pipeline deve estar pausado"""
        async with self._lock:
            self.should_pause = paused
            if paused:
                info("⏸️ Pipeline marcado para pausa")
            else:
                info("▶️ Pipeline marcado para retomar")
    
    async def set_running(self, running: bool):
        """Marca se o pipeline está atualmente em execução"""
        async with self._lock:
            self.is_running = running
    
    async def should_continue(self) -> bool:
        """Verifica se o pipeline deve continuar (não está pausado)"""
        async with self._lock:
            return not self.should_pause
    
    async def get_status(self) -> dict:
        """Retorna status atual do pipeline"""
        async with self._lock:
            return {
                "is_running": self.is_running,
                "is_paused": self.should_pause,
                "stats": self.stats.copy(),
                "last_error": self.last_error,
            }
    
    async def increment_stat(self, stat_name: str, value: int = 1):
        """Incrementa uma estatística"""
        async with self._lock:
            if stat_name in self.stats:
                self.stats[stat_name] += value
    
    async def set_error(self, error_msg: str):
        """Registra um erro"""
        async with self._lock:
            self.last_error = error_msg


# Instância global do estado
pipeline_state = PipelineState()


async def wait_if_paused():
    """Aguarda se o pipeline está pausado (uso no pipeline loop)"""
    while await pipeline_state.should_pause:
        warning("⏸️ Pipeline pausado, aguardando...")
        await asyncio.sleep(2)


async def get_pipeline_status_text() -> str:
    """Retorna texto formatado com o status do pipeline"""
    status = await pipeline_state.get_status()
    
    running_status = "🔴 Parado" if status["is_paused"] else "🟢 Rodando"
    
    text = f"""
*Status do FunOferta*

{running_status}
Executando: {"Sim ✅" if status["is_running"] else "Não ⏹️"}

*Estatísticas:*
📨 Ofertas processadas: {status['stats']['total_offers']}
✅ Aprovadas: {status['stats']['offers_approved']}
❌ Rejeitadas: {status['stats']['offers_rejected']}
📤 Enviadas: {status['stats']['offers_sent']}
"""
    
    if status["last_error"]:
        text += f"\n*Último erro:* `{status['last_error']}`"
    
    return text.strip()
