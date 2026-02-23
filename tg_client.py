"""
Cliente Telethon centralizado.
Todas as funções usam a mesma instância para evitar conflitos de sessão.
"""
from telethon import TelegramClient
from config import API_ID, API_HASH, SESSION_NAME

# Única instância de cliente para todo o projeto
client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
