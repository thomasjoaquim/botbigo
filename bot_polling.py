import time
import sys
from playwright.sync_api import sync_playwright
from database import criar_banco, salvar_mensagem, salvar_lead, salvar_presente
import re
import requests

# Configurações do Telegram
try:
    from config import TELEGRAM_TOKEN, CHAT_ID
except ImportError:
    TELEGRAM_TOKEN = "SEU_TOKEN_AQUI"
    CHAT_ID = "SEU_CHAT_ID_AQUI"

# Mensagens personalizadas
try:
    from mensagens import MENSAGEM_ESCOLHIDA
except ImportError:
    MENSAGEM_ESCOLHIDA = "Oi {usuario}! Vi seu interesse. Vamos conversar? 😊"

def detectar_numero(mensagem):
    """Detecta números de telefone na mensagem"""
    padroes = [
        r'\+55\s?\d{2}\s?\d{4,5}-?\d{4}',  # +55 11 99999-9999
        r'\d{2}\s?\d{4,5}-?\d{4}',         # 11 99999-9999
        r'\(\d{2}\)\s?\d{4,5}-?\d{4}',     # (11) 99999-9999
        r'\d{10,11}'                       # 11999999999
    ]
    
    for padrao in padroes:
        match = re.search(padrao, mensagem)
        if match:
            return match.group()
    return None

def enviar_telegram(numero, usuario, mensagem_original):
    """Envia mensagem para o Telegram"""
    try:
        numero_limpo = numero.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        mensagem_personalizada = MENSAGEM_ESCOLHIDA.format(usuario=usuario)
        
        texto = f"""NOVO LEAD DETECTADO!

Cliente: {usuario}
WhatsApp: {numero}
Mensagem original: {mensagem_original}
Horario: {time.strftime('%H:%M:%S')}

MENSAGEM PARA COPIAR E ENVIAR:

{mensagem_personalizada}

Link direto WhatsApp:
https://wa.me/55{numero_limpo}

Dashboard: http://localhost:5000"""

        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        
        response = requests.post(url, data={
            'chat_id': CHAT_ID,
            'text': texto
        })
        
        if response.status_code == 200:
            print(f"OK Lead enviado para Telegram: {numero}", flush=True)
        else:
            print(f"Erro ao enviar: {response.text}", flush=True)
            
    except Exception as e:
        print(f"Erro no Telegram: {e}", flush=True)

def run():
    # Cria banco de dados se não existir
    criar_banco()
    
    # Configura saída imediata
    sys.stdout.reconfigure(line_buffering=True)
    
    # Solicita o usuário no terminal
    print("=== BOT BIGO LIVE (Polling + Dashboard) ===")
    bigolive_id = input("Digite o nome do usuário da Bigo Live: ").strip()
    
    if not bigolive_id:
        print("Nome de usuário não pode estar vazio!")
        return
        
    print(f"Dashboard disponível em: http://localhost:5000")
    print("(Execute 'python dashboard_server.py' em outro terminal)")
    print()
        
    with sync_playwright() as p:
        print("1. Iniciando navegador...")
        browser = p.chromium.launch(headless=False)
        
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        print(f"2. Acessando a live: {bigolive_id}")
        page.goto(f"https://www.bigo.tv/{bigolive_id}")

        # Aguarda carregar
        page.wait_for_timeout(10000)

        print("3. Iniciando monitoramento por polling...")
        print("   Verificando mensagens a cada 2 segundos...")
        print("   Dados sendo salvos no banco de dados")
        print("   " + "="*50)

        seen_messages = set()

        try:
            while True:
                # Busca por todas as mensagens na página
                messages = page.evaluate("""
                () => {
                    const messages = [];
                    
                    // Busca por elementos com .user-name e .user-text-content
                    const chatItems = document.querySelectorAll('.chat-item-inner');
                    
                    chatItems.forEach(item => {
                        const userEl = item.querySelector('.user-name');
                        const textEl = item.querySelector('.user-text-content');
                        
                        if (userEl && textEl) {
                            const user = userEl.textContent.trim();
                            const text = textEl.textContent.trim();
                            
                            if (user && text) {
                                messages.push({
                                    user: user,
                                    text: text,
                                    id: user + ':' + text
                                });
                            }
                        }
                    });
                    
                    return messages;
                }
                """)

                # Processa mensagens novas
                for msg in messages:
                    if msg['id'] not in seen_messages:
                        seen_messages.add(msg['id'])
                        
                        print(f"\n*** MENSAGEM CAPTURADA ***", flush=True)
                        print(f"[CHAT] {msg['user']}: {msg['text']}", flush=True)
                        
                        # Detectar número
                        numero = detectar_numero(msg['text'])
                        
                        # Salvar mensagem no banco
                        salvar_mensagem(msg['user'], msg['text'], bigolive_id, numero)
                        
                        if numero:
                            print(f"NUMERO ENCONTRADO: {numero}", flush=True)
                            
                            # Salvar lead no banco
                            salvar_lead(msg['user'], numero, msg['text'], bigolive_id)
                            
                            # Enviar para Telegram
                            enviar_telegram(numero, msg['user'], msg['text'])
                        
                        print(f"*** FIM DA MENSAGEM ***\n", flush=True)

                time.sleep(2)  # Verifica a cada 2 segundos
                
        except KeyboardInterrupt:
            print("Parando bot...")
        finally:
            try:
                browser.close()
            except:
                pass

if __name__ == "__main__":
    run()