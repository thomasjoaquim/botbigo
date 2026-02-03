# 🎨 Bot Bigo Live - Capturador de Leads

Bot automatizado para capturar números de telefone em lives da Bigo Live e enviar notificações via Telegram, com dashboard web em tempo real.

## 🚀 Funcionalidades

- ✅ **Monitoramento automático** de chats da Bigo Live
- ✅ **Detecção inteligente** de números de telefone
- ✅ **Notificações no Telegram** com mensagens personalizadas
- ✅ **Dashboard web** com estatísticas em tempo real
- ✅ **Banco de dados SQLite** para histórico completo
- ✅ **Interface responsiva** para desktop e mobile

## 📊 Dashboard Features

- 📈 Gráficos de atividade por hora
- 👑 Ranking de usuários mais ativos
- 🔥 Lista de leads capturados
- 💬 Mensagens em tempo real
- 📱 Links diretos para WhatsApp

## 🛠️ Instalação

### 1. Clone o repositório
```bash
git clone https://github.com/thomasjoaquim/botbigo.git
cd botbigo
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
playwright install
```

### 3. Configure o Telegram Bot

1. Converse com [@BotFather](https://t.me/BotFather) no Telegram
2. Crie um novo bot: `/newbot`
3. Copie o token fornecido

4. Obtenha seu Chat ID:
   - Converse com [@userinfobot](https://t.me/userinfobot)
   - Digite `/start`
   - Copie seu ID

5. Edite o arquivo `config.py`:
```python
TELEGRAM_TOKEN = "seu_token_aqui"
CHAT_ID = "seu_chat_id_aqui"
```

### 4. Personalize as mensagens (opcional)

Edite `mensagens.py` para personalizar as mensagens automáticas:
```python
MENSAGEM_ESCOLHIDA = MENSAGEM_ARTE  # Para negócios de arte
# MENSAGEM_ESCOLHIDA = MENSAGEM_PRODUTOS  # Para produtos
# MENSAGEM_ESCOLHIDA = MENSAGEM_SERVICOS  # Para serviços
```

## 🎯 Como Usar

### Opção 1: Bot Completo (Recomendado)
```bash
python bot_completo.py
```
- Inicia bot + dashboard automaticamente
- Abre dashboard no navegador
- Tudo integrado em um comando

### Opção 2: Componentes Separados

**Terminal 1 - Dashboard:**
```bash
python dashboard_server.py
```

**Terminal 2 - Bot:**
```bash
python bot_polling.py
```

**Acesse:** http://localhost:5000

## 📱 Exemplo de Uso

1. **Usuário escreve no chat:** "Meu zap é 11999887766"
2. **Bot detecta** o número automaticamente
3. **Você recebe no Telegram:**
   ```
   🎨 NOVO LEAD DETECTADO!
   
   👤 Cliente: Maria123
   📱 WhatsApp: 11999887766
   💬 Mensagem original: Meu zap é 11999887766
   ⏰ 14:32:15
   
   📋 MENSAGEM PARA COPIAR E ENVIAR:
   
   Oi Maria123! 👋
   Vi que você se interessou pelos meus trabalhos de arte! 🎨
   [...]
   
   🔗 Link direto WhatsApp:
   https://wa.me/5511999887766
   ```

## 🗂️ Estrutura do Projeto

```
botbigo/
├── bot_completo.py          # Bot principal com dashboard integrado
├── bot_polling.py           # Bot com método polling
├── bot_dashboard.py         # Bot com integração ao banco
├── dashboard_server.py      # Servidor web do dashboard
├── database.py              # Gerenciamento do banco SQLite
├── config.py                # Configurações do Telegram
├── mensagens.py             # Templates de mensagens
├── requirements.txt         # Dependências Python
├── templates/
│   └── dashboard.html       # Interface web do dashboard
└── README.md               # Este arquivo
```

## 🔧 Arquivos de Configuração

### `config.py`
```python
TELEGRAM_TOKEN = "123456789:ABCdefGHIjklMNOpqrsTUVwxyz"
CHAT_ID = "987654321"
```

### `mensagens.py`
```python
MENSAGEM_ARTE = """Oi {usuario}! 👋
Vi que você se interessou pelos meus trabalhos de arte! 🎨
[...]"""
```

## 📊 Banco de Dados

O bot usa SQLite com 4 tabelas:
- **mensagens**: Todas as mensagens capturadas
- **leads**: Números de telefone detectados
- **presentes**: Gifts enviados na live
- **sessoes**: Estatísticas por sessão

## 🛡️ Detecção de Números

O bot detecta os seguintes formatos:
- `+55 11 99999-9999`
- `11 99999-9999`
- `(11) 99999-9999`
- `11999999999`

## 🎨 Personalização

### Mensagens por Tipo de Negócio:
- **Arte**: Portfólio, desenhos, pinturas
- **Produtos**: E-commerce, vendas
- **Serviços**: Consultoria, atendimento

### Temas do Dashboard:
- Interface moderna com gradientes
- Gráficos interativos (Chart.js)
- Responsivo para mobile

## 🔄 Atualizações Automáticas

- Dashboard atualiza a cada 10 segundos
- Dados salvos em tempo real
- Notificações instantâneas no Telegram

## 📞 Suporte

Para dúvidas ou sugestões:
- Abra uma [Issue](https://github.com/thomasjoaquim/botbigo/issues)
- Entre em contato via Telegram

## 📄 Licença

Este projeto é open source. Use com responsabilidade e respeite os termos de uso da Bigo Live.

---

**⚠️ Aviso Legal:** Este bot é para fins educacionais. Use apenas em suas próprias lives ou com permissão. Respeite a privacidade dos usuários e as políticas da plataforma.