# 🚀 Como Usar o FunOferta

## Setup Inicial (Uma Única Vez)

### 1. Primeiro Login
Execute uma vez para fazer login:
```bash
py -3 oferta.py
```

Você vai receber um link do Telegram. Abra no navegador e confirme a autenticação.

---

## Execução Normal (Sistema Completo)

### Opção A: Sistema Integrado (RECOMENDADO)
Executa tudo em um único terminal:
```bash
py -3 run_system.py
```

**O que acontece:**
1. ✅ Valida configuração
2. ✅ Conecta ao Telegram (compartilhado)
3. ✅ Inicia listener em background (ouve grupo privado)
4. ✅ Executa pipeline principal (lê canais, envia ofertas)
5. ✅ Aguarda respostas no grupo privado

**Fluxo Automático:**
```
[Oferta Detectada]
        ↓
[Enviada para Grupo Privado]
        ↓
[Listener Aguarda Resposta]
        ↓
[Você Cola Link de Afiliado] 👈 AQUI!
        ↓
[Automatically Enviado para Canal Principal] ✅
```

---

### Opção B: Dois Terminais (Advanced)

**Terminal 1 - Pipeline:**
```bash
py -3 oferta.py
```

**Terminal 2 - Listener:**
```bash
py -3 -m work_listener
```

---

## Modo Dry-Run (Testes)

Para testar sem enviar mensagens de verdade:

### 1. Em `config.py`:
```python
DRY_RUN = True  # Ativa modo simulação
```

### 2. Execute:
```bash
py -3 run_system.py
```

**Na saída, você verá:**
```
[DRY-RUN] Simulando envio para grupo privado: ...
[DRY-RUN] Simulando envio para canal principal: ...
```

### 3. Verificar logs:
```bash
cat logs/funOferta_*.log
```

---

## Workflow Manual (Se Algo Falhar)

### Se o Listener Não Detecta Resposta:

1. **Verifique o log:**
   ```bash
   # Ver últimas 20 linhas do log
   Get-Content (Get-ChildItem logs -Latest 1).FullName -Tail 20
   ```

2. **Verifique se está no grupo correto:**
   - Configure `WORK_GROUP_ID` em `config.py`
   - Certifique-se de estar respondendo EXATAMENTE esse grupo

3. **Formato correto da resposta:**
   - 🔴 Errado: "Aprovo essa oferta"
   - ✅ Correto: "https://seu-link-afiliado.com/produto"

4. Se nada funcionar:
   - Mate todos os Python: `taskkill /F /IM python.exe`
   - Remova sessões: `Remove-Item *.session*`
   - Faça login novamente: `py -3 oferta.py`

---

## Estrutura do Workflow

```
┌─────────────────────────────────────────────────────┐
│          FUNOFERTA - ARQUITETURA COMPLETA           │
├─────────────────────────────────────────────────────┤
│                                                       │
│  1. PIPELINE (oferta.py)                            │
│     ├─ Lê 4 canais de ofertas                       │
│     ├─ Filtra links de produtos                     │
│     ├─ Envia para grupo privado para aprovação      │
│     └─ Aguarda resposta com link de afiliado        │
│                                                       │
│  2. LISTENER (work_listener.py) - Roda em Background│
│     ├─ Monitora grupo privado                       │
│     ├─ Detém resposta com link                      │
│     ├─ Aprova oferta no banco                       │
│     └─ Envia para canal principal                   │
│                                                       │
│  3. LOGGER (logger.py)                              │
│     ├─ Registra tudo em arquivo                     │
│     └─ Mostra no console também                     │
│                                                       │
│  4. DATABASE (work_offers_db.json)                  │
│     ├─ Ofertas pendentes                            │
│     ├─ Ofertas aprovadas                            │
│     └─ Histórico de links                           │
│                                                       │
└─────────────────────────────────────────────────────┘
```

---

## Troubleshooting

### "database is locked"
```bash
# Matar todos os processos Python
taskkill /F /IM python.exe

# Remover sessões travadas
cd c:\Users\Kaio\Downloads\funOferta
Remove-Item *.session* -Force -ErrorAction SilentlyContinue
```

### "Usuário não autorizado"
```bash
py -3 oferta.py
# Fazer login novamente
```

### Listener não responde a mensagens
```bash
# Verifique que WORK_GROUP_ID está correto em config.py
# Use IDs numéricos (ex: -1234567890)
```

### Mensagens não chegam ao canal principal
```bash
# Verifique TARGET_CHANNEL em config.py
# E que você é admin no canal
```

---

## Logs

### Acessar logs mais recentes:
```bash
# Listar 5 logs mais recentes
Get-ChildItem logs/ | Sort-Object LastWriteTime -Descending | Select-Object -First 5

# Ver conteúdo do último log
Get-ChildItem logs -Latest 1 | ForEach-Object { Get-Content $_.FullName }
```

### Interpretar logs:
```
[HH:MM:SS] INFO     | ✅ Evento sucessoso
[HH:MM:SS] WARNING  | ⚠️ Algo estranho mas não é erro crítico
[HH:MM:SS] ERROR    | ❌ Erro não-fatal, continua rodando
[HH:MM:SS] CRITICAL | 🚨 ERRO CRÍTICO, programa fecha
[HH:MM:SS] DEBUG    | 🔍 Detalhes técnicos (dev only)
```

---

## Checklist Inicial

- [ ] `config.py` tem API_ID e API_HASH corretos
- [ ] `config.py` tem CANAIS_PERMITIDOS com 4 canais
- [ ] `config.py` tem WORK_GROUP_ID correto (seu grupo privado)
- [ ] `config.py` tem TARGET_CHANNEL correto (canal principal)
- [ ] Você é **ADMIN** no grupo privado e canal principal
- [ ] Primeiro login feito (`py -3 oferta.py`)
- [ ] Diretórios `temp/` e `logs/` existem

---

## Performance

- 📊 **Tempo por ciclo:** ~5-10 minutos (depende de quantos canais)
- 📝 **Ofertas por ciclo:** Varia (depende dos canais)
- ⏱️ **Rate limit:** 1 mensagem a cada 10 segundos, máx 30/hora
- 💾 **Disco:** Logs crescem ~10KB por ciclo

---

**Pronto! Seu sistema FunOferta está completo.** 🎉
