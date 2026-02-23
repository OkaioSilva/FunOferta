# 📱 Guia de Uso - Comandos Bot

## O que é novo?

Seu bot agora pode ser **controlado via mensagens privadas no Telegram** do seu celular!

Não precisa acessar o computador para pausar ou iniciar - basta enviar um comando.

---

## 🎮 Comandos Disponíveis

### `/start`
**Ativa o pipeline**
```
Você: /start
Bot: ▶️ Pipeline ativado! Começando a processar ofertas...
```

### `/stop`
**Pausa o pipeline**
```
Você: /stop
Bot: ⏸️ Pipeline pausado. Use /start para retomar
```

### `/status`
**Mostra status atual**
```
Você: /status
Bot:
*Status do FunOferta*

🟢 Rodando
Executando: Sim ✅

*Estatísticas:*
📨 Ofertas processadas: 42
✅ Aprovadas: 38
❌ Rejeitadas: 2
📤 Enviadas: 38
```

### `/logs`
**Mostra últimos 20 linhas do log**
```
Você: /logs
Bot: *Últimos logs:*
```
(Mostra o último arquivo de log)

### `/help`
**Mostra todos os comandos**
```
Você: /help
Bot: *Comandos disponíveis:*
/start - Ativa o pipeline
/stop - Pausa o pipeline
/status - Mostra status atual
...
```

---

## 💡 Casos de Uso

### Cenário 1: Ativar o bot pela manhã
```
Manhã: /start
→ Bot começa a processar ofertas
```

### Cenário 2: Pausar durante o expediente
```
Trabalho: /stop
→ Bot para de processar (mas continua conectado)
```

### Cenário 3: Verificar se está rodando
```
/status
→ Vê quantas ofertas foram processadas
```

### Cenário 4: Ver logs de erro
```
/logs
→ Monitora se há erros
```

---

## 🔄 Como o Pipeline Funciona?

### Sem pausa:
```
┌─ Ler canais
├─ Filtrar ofertas
├─ Enviar para aprovação
├─ Aguardar 30s
└─ Repetir...
```

### Com pausa via `/stop`:
```
Pipeline aguarda... ⏸️ 
Não faz nada até você enviar /start
```

---

## ⚡ Exemplo de Rotina

**Manhã:**
```
08:00 - /start (ativa)
```

**Intervalo:**
```
12:00 - /status (verifica se está OK)
```

**Tarde:**
```
17:00 - /stop (pausa)
```

---

## 🚀 Local + Nuvem

### Rodando Localmente (seu PC):
```bash
python -3 run_system.py
```
→ Envia: `/start`, `/stop`, `/status` do seu celular

### Rodando na Nuvem (Render/Railway 24/7):
```
Mesmos comandos funcionam!
→ Bot roda o tempo todo
→ Você controla de qualquer lugar
```

---

## ✅ Security Notes

- Apenas VOCÊ pode usar esses comandos (verificação automática)
- Nenhuma outra pessoa consegue parar seu bot
- Conversas são privadas (Telegram criptografa)

---

## 🆘 Dúvidas?

### Bot não responde os comandos?
1. Verificar se `bot_commands.py` foi importado em `run_system.py` ✓
2. Verificar se o bot está rodando (não foi pausado)
3. Esperar 2-3 segundos após enviar comando

### Estatísticas zeradas?
- Isso é normal! Reinicia a cada execução
- Para rastrear histórico, veja `/logs`

---

**Pronto para controlar seu bot do celular!** 📱🚀
