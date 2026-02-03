import time
import sys
import re
import requests
from playwright.sync_api import sync_playwright
from twilio.rest import Client

# Configurações do Telegram
try:
    from config import TELEGRAM_TOKEN, CHAT_ID
except ImportError:
    TELEGRAM_TOKEN = "SEU_TOKEN_AQUI"
    CHAT_ID = "SEU_CHAT_ID_AQUI"

# Configurações do Twilio
try:
    from twilio_config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_NUMBER
    twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
except ImportError:
    print("Configure o twilio_config.py primeiro!")
    twilio_client = None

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

def enviar_whatsapp_twilio(numero, usuario, mensagem_original):
    """Envia mensagem diretamente para o WhatsApp via Twilio"""
    if not twilio_client:
        print("❌ Twilio não configurado!", flush=True)
        return
    
    try:
        # Formata número para padrão internacional
        numero_limpo = numero.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        if not numero_limpo.startswith('55'):
            numero_limpo = '55' + numero_limpo
        numero_whatsapp = f"whatsapp:+{numero_limpo}"
        
        # Mensagem personalizada
        mensagem_personalizada = MENSAGEM_ESCOLHIDA.format(usuario=usuario)
        
        # Envia via Twilio
        message = twilio_client.messages.create(
            body=mensagem_personalizada,
            from_=TWILIO_WHATSAPP_NUMBER,
            to=numero_whatsapp
        )
        
        print(f"✅ WhatsApp enviado para {numero}: {message.sid}", flush=True)
        
        # Também notifica no Telegram
        enviar_notificacao_telegram(numero, usuario, mensagem_original, "ENVIADO")
        
    except Exception as e:
        print(f"❌ Erro Twilio: {e}", flush=True)
        # Se falhar, pelo menos notifica no Telegram
        enviar_notificacao_telegram(numero, usuario, mensagem_original, "ERRO")

def enviar_notificacao_telegram(numero, usuario, mensagem_original, status):
    """Envia notificação para o Telegram"""
    try:
        if status == "ENVIADO":
            emoji = "✅"
            texto_status = "MENSAGEM ENVIADA AUTOMATICAMENTE!"
        else:
            emoji = "❌"
            texto_status = "ERRO - Mensagem não enviada"
        
        texto = f"""{emoji} {texto_status}

👤 Cliente: {usuario}
📱 WhatsApp: {numero}
💬 Mensagem original: {mensagem_original}
⏰ {time.strftime('%H:%M:%S')}

📋 Mensagem enviada:
{MENSAGEM_ESCOLHIDA.format(usuario=usuario)}"""

        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        requests.post(url, data={'chat_id': CHAT_ID, 'text': texto})
        
    except Exception as e:
        print(f"❌ Erro Telegram: {e}", flush=True)

def run():
    sys.stdout.reconfigure(line_buffering=True)
    
    print("=== BOT BIGO LIVE + TWILIO WHATSAPP ===")
    bigolive_id = input("Digite o nome do usuário da Bigo Live: ").strip()
    
    if not bigolive_id:
        print("Nome de usuário não pode estar vazio!")
        return
        
    with sync_playwright() as p:
        print("1. Iniciando navegador...")
        browser = p.chromium.launch(headless=False)
        
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        print(f"2. Acessando a live: {bigolive_id}")
        page.goto(f"https://www.bigo.tv/{bigolive_id}")

        # Fechar pop-ups
        try:
            print("   Aguardando possíveis pop-ups...")
            page.wait_for_timeout(5000)
            
            if page.locator(".login-modal .close-btn").is_visible():
                page.click(".login-modal .close-btn")
                print("   Pop-up de login fechado!")
        except:
            pass

        # Função de processamento
        def process_event(data):
            print(f"\n*** MENSAGEM CAPTURADA ***", flush=True)
            if data['type'] == 'chat':
                print(f"[CHAT] {data['user']}: {data['content']}", flush=True)
                
                # Detectar número e enviar automaticamente
                numero = detectar_numero(data['content'])
                if numero:
                    print(f"🔥 NÚMERO ENCONTRADO: {numero}", flush=True)
                    print(f"📤 ENVIANDO WHATSAPP AUTOMATICAMENTE...", flush=True)
                    enviar_whatsapp_twilio(numero, data['user'], data['content'])
                    
            elif data['type'] == 'gift':
                print(f"[PRESENTE] {data['user']} enviou: {data['content']}", flush=True)
            print(f"*** FIM DA MENSAGEM ***\n", flush=True)

        page.expose_function("python_listener", process_event)

        # Script de monitoramento (mesmo do bot original)
        js_script = """
        () => {
            const observer = new MutationObserver((mutations) => {
                mutations.forEach((mutation) => {
                    mutation.addedNodes.forEach((node) => {
                        if (node.nodeType === 1 && node.textContent) {
                            const userName = node.querySelector('.user-name');
                            const userText = node.querySelector('.user-text-content');
                            
                            if (userName && userText) {
                                window.python_listener({
                                    type: 'chat',
                                    user: userName.textContent.trim(),
                                    content: userText.textContent.trim()
                                });
                            }
                        }
                    });
                });
            });
            
            observer.observe(document.body, { childList: true, subtree: true });
            console.log("Monitoramento ativado!");
        }
        """
        
        try:
            page.wait_for_timeout(10000)
            page.evaluate(js_script)
            print("3. Monitoramento iniciado!")
            print("   🚀 MODO AUTOMÁTICO: Mensagens serão enviadas automaticamente!")
            print("   " + "="*60)
        except Exception as e:
            print(f"Erro: {e}")

        # Loop principal
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("Parando bot...")
        finally:
            try:
                browser.close()
            except:
                pass

if __name__ == "__main__":
    run()