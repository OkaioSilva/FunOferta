# 🚀 Guia de Deployment Cloud - FunOferta Bot

Seu bot agora está pronto para rodar **24/7 na nuvem** com controle via Telegram!

## 📋 Opções de Deploy (Gratuitas/Econômicas)

### **Opção 1: Render (RECOMENDADO - Fácil e Rápido)**

#### Passo 1: Preparar repositório GitHub
```bash
# 1. Criar repositório no GitHub
# 2. Fazer push de todo o código funOferta

git init
git add .
git commit -m "Deploy FunOferta Bot"
git remote add origin https://github.com/seu_usuario/funOferta.git
git branch -M main
git push -u origin main
```

#### Passo 2: Criar arquivo `.env` (para variáveis de ambiente)
```bash
# Criar na raiz do projeto
touch .env
```

Conteúdo do `.env`:
```env
# Telegram API
API_ID=31665842
API_HASH=943326eb6d298e15f14c2da673e4e230

# Session (será criada automaticamente na nuvem)
SESSION_NAME=oferta_bot_session_cloud

# Configuração
DRY_RUN=False
```

#### Passo 3: Criar `Procfile`
```bash
# Arquivo que o Render usa para saber como rodar seu app
echo "worker: python -3 run_system.py" > Procfile
```

#### Passo 4: Deploy no Render
1. Ir para https://render.com
2. Fazer login (criar conta com GitHub)
3. Clicar em "New +" → "Web Service"
4. Conectar repositório GitHub
5. Configurar:
   - **Name**: funoferta
   - **Region**: São Paulo (sa-south-1)
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python -3 run_system.py`
6. Adicionar Variáveis de Ambiente (Environment):
   - `API_ID` = seu ID
   - `API_HASH` = seu hash
   - `SESSION_NAME` = oferta_bot_session_cloud
   - `DRY_RUN` = False

7. Fazer deploy
8. **Na primeira execução**, você receberá uma mensagem privada no Telegram para fazer login QR/código

---

### **Opção 2: Railway (Alternativa - Também Recomendado)**

1. Ir para https://railway.app
2. Fazer login com GitHub
3. Clicar em "Create New Project"
4. Escolher "Deploy from GitHub repo"
5. Selecionar seu repositório funOferta
6. Railway detectará automaticamente que é Python
7. Adicionar Variáveis de Ambiente (no painel):
   - `API_ID`
   - `API_HASH`
   - `SESSION_NAME`
   - `DRY_RUN`
8. Fazer deploy

---

### **Opção 3: Replit (Mais simples se não tiver GitHub)**

1. Ir para https://replit.com
2. Fazer login
3. Clicar em "Create" → "New Repl"
4. Selecionar "Python"
5. Upload todos os arquivos do funOferta
6. Criar `.env` com suas variáveis
7. No Shell, rodar:
   ```bash
   pip install -r requirements.txt
   python -3 run_system.py
   ```

---

## 🔑 Variáveis de Ambiente Necessárias

As variáveis devem ser configuradas no **painel de controle da plataforma**:

```env
API_ID=31665842                    # Do seu config.py
API_HASH=943326eb6d298e15f14...   # Do seu config.py
SESSION_NAME=oferta_bot_session    # Pode ser qualquer nome
DRY_RUN=False                      # Produção (não simulado)
```

---

## 🔐 Security - Proteger suas credenciais

**NUNCA** escreva suas credenciais diretamente no código!

### ✅ Forma correta:
1. Adicionar `.env` no `.gitignore`
2. Usar variáveis de ambiente:

```python
# No seu config.py, modificar para:
import os
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv('API_ID', '31665842'))
API_HASH = os.getenv('API_HASH', 'seu_hash_aqui')
```

---

## 📱 Controlando via Celular

Após o deploy estar rodando, você pode enviar mensagens privadas para o bot:

```
/start  → Ativa o pipeline
/stop   → Pausa o pipeline
/status → Vê o status
/logs   → Últimos logs
/help   → Mostra comandos
```

Abra o Telegram no celular e envie essas mensagens para o seu usuário (é o próprio bot!).

---

## 🔄 Atualizar o código

Quando fizer mudanças:

### Se usar GitHub + Render/Railway:
```bash
git add .
git commit -m "Atualização: descrição"
git push origin main
# O deploy automático atualizará em segundos!
```

### Se usar Replit:
1. Upload dos novos arquivos
2. Restart automático

---

## ⚠️ Primeiros Passos após Deploy

1. **Aguarde a inicialização** - pode levar 1-2 minutos
2. **Você receberá uma mensagem privada** no Telegram para fazer login (primeira vez)
3. **Escanear QR code** ou inserir número + código
4. **Pronto!** Bot está rodando

---

## 🆘 Troubleshooting

### "Session not found"
→ Verificar se o arquivo `.session` foi criado corretamente
→ Tentar fazer login novamente

### "API_HASH inválido"
→ Verificar as variáveis de ambiente no painel
→ Certificar-se de que estão exatamente como em config.py

### "Bot não responde"
→ Verificar logs na plataforma
→ Confirmar que está rodando (status verde)

---

## 💾 Persistência de Dados

Os arquivos são **perdidos** a cada restart na nuvem!

Para guardar dados:
- **Render/Railway**: Usar banco de dados (PostgreSQL gratuito)
- **Replit**: Usar Replit DB

Para seu caso atual:
- Seus JSONs (`channel_ids.json`, `work_offers_db.json`) estão OK pois são sincronizados localmente
- Logs são criados a cada execução

---

## 📊 Monitoramento

- **Render**: Abrir app → "Logs"
- **Railway**: Dashboard → "Deployments" → "Logs"
- **Replit**: "Output" pane mostra logs em tempo real

---

## 🎯 Próximos Passos

1. **Escolher plataforma** (Render recomendado)
2. **Fazer push do GitHub**
3. **Configurar variáveis de ambiente**
4. **Fazer deploy**
5. **Fazer login no Telegram**
6. **Usar /start, /stop, /status no celular!**

---

**Pronto para nuvem! 🚀**
