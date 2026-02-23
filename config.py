import os
from dotenv import load_dotenv
# API_ID = API_ID
# API_HASH = "943326eb6d298e15f14c2da673e4e230"
# SESSION_NAME = "oferta_bot_session_v3"  # Resetado novamente para novo arquivo de sessão limpo

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
SESSION_NAME = os.getenv("SESSION_NAME")  # Resetado novamente para novo arquivo de sessão limpo


CANAIS_PERMITIDOS = [
    -1676291214,
    -1184851880,
    -1455644663,
    -1686905299,
    -1002272971671
]


TARGET_CHANNEL = -1003775804434  # Canal principal: "@Prime Promos | OFERTAS Diárias| Cupons💸❤️❗"

WORK_GROUP_ID = -5270345555  # ID do grupo de trabalho para aprovação


# ======== DRY-RUN MODE ========
# Quando True: simula envios sem postar no Telegram
# Útil para testar sem enviar mensagens reais
DRY_RUN = False


#config de rate limit
MIN_SECONDS_BETWEEN_MESSAGES = 10
MAX_MESSAGES_PER_HOUR = 30

#URL do webhook n8n
WEBHOOK_N8N = ""