# 🎯 QUICKSTART - Novo Sistema de Controle Mobile

## ✅ O que foi implementado?

Seu bot agora tem **controle total via Telegram** do celular!

```
┌─ Pipeline
│  ├─ Processa ofertas (sempre no background)
│  ├─ Pode pausar/retomar com /stop e /start
│  └─ Mostra status real com /status
│
├─ Bot Commands
│  ├─ /start → Ativa
│  ├─ /stop → Pausa
│  ├─ /status → Vê stats
│  ├─ /logs → Últimos logs
│  └─ /help → Ajuda
│
└─ Pode rodar
   ├─ Local (seu PC)
   └─ Cloud 24/7 (Render/Railway/Replit)
```

---

## 🚀 Começar Agora (Local)

### Passo 1: Instalar dependências novas
```bash
pip install -r requirements.txt
```

### Passo 2: Executar como sempre
```bash
python -3 run_system.py
```

### Passo 3: Controlar do celular
No Telegram, envie para você mesmo:
```
/start
/status
/stop
/logs
```

---

## ☁️ Deploy na Nuvem (Render - Recomendado)

Ver arquivo: **[DEPLOY_CLOUD.md](DEPLOY_CLOUD.md)**

Resumido:
1. Push no GitHub
2. Conectar GitHub →  Render
3. Adicionar variáveis de ambiente
4. Deploy!

---

## 📚 Documentação Completa

- **[COMANDOS_BOT.md](COMANDOS_BOT.md)** - Guia de comandos e exemplos
- **[DEPLOY_CLOUD.md](DEPLOY_CLOUD.md)** - Deploy em nuvem (Render/Railway/Replit)
- **[DEPLOY_CONFIG.md]** - Configuração avançada (em breve)

---

## 🔧 Arquivos Novos Criados

```
pipeline_state.py       # Gerencia pausa/retomada do pipeline
bot_commands.py         # Handlers dos comandos privados
COMANDOS_BOT.md         # Documentação de comandos
DEPLOY_CLOUD.md         # Guia de deployment
.env.example            # Template de variáveis
Procfile                # Para deploy na nuvem
```

---

## 📝 Mudanças em Arquivos Existentes

- **run_system.py** - Adicionado loop contínuo e bot integration
- **requirements.txt** - Atualizado com versões

---

## 🎮 Exemplo de Uso

**Celular (manhã):**
```
Você: /start
Bot: ▶️ Pipeline ativado!
```

**Celular (meio do dia):**
```
Você: /status
Bot: 🟢 Rodando | Ofertas: 42 | Enviadas: 38
```

**Celular (final de expediente):**
```
Você: /stop
Bot: ⏸️ Pipeline pausado
```

---

## ⚠️ Importante

### ✅ Já funciona:
- Comandos privados funcionam
- Pipeline roda em loop
- Pausa/retomada sem perder dados
- Estatísticas são mantidas durante a sessão

### 🔜 Próximas melhorias:
- Persistência de estatísticas em BD
- Notificações automáticas (ofertas aprovadas)
- Webhook para Slack/Discord

---

## 🆘 Troubleshooting Rápido

| Problema | Solução |
|----------|---------|
| "Bot não responde" | Verificar se `bot_commands` é importado em `run_system.py` |
| "/status não funciona" | Aguardar 2-3s e tentar novamente |
| "Pipeline não para" | `/stop` pode levar até 30s (final do ciclo) |

---

## 📊 Próximos Passos (Recomendado)

1. **Testar localmente:**
   ```bash
   python -3 run_system.py
   ```
   Enviar `/status` do celular

2. **Se funcionar:**
   ```
   /start → Pipeline começa
   /stop → Pipeline pausa
   ```

3. **Depois, fazer deploy:**
   Ver [DEPLOY_CLOUD.md](DEPLOY_CLOUD.md)

---

**Seu bot agora é mobile-friendly! 📱🚀**
