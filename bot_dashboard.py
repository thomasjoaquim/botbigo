import time
import sys
import re
import requests
from playwright.sync_api import sync_playwright
from database import criar_banco, salvar_mensagem, salvar_lead, salvar_presente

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
        
        texto = f"""🎨 NOVO LEAD DETECTADO!

👤 Cliente: {usuario}
📱 WhatsApp: {numero}
💬 Mensagem original: {mensagem_original}
⏰ {time.strftime('%H:%M:%S')}

📋 MENSAGEM PARA COPIAR E ENVIAR:

{mensagem_personalizada}

🔗 Link direto WhatsApp:
https://wa.me/55{numero_limpo}

📊 Dashboard: http://localhost:5000"""

        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        
        response = requests.post(url, data={
            'chat_id': CHAT_ID,
            'text': texto
        })
        
        if response.status_code == 200:
            print(f"✅ Lead enviado para Telegram: {numero}", flush=True)
        else:
            print(f"❌ Erro ao enviar: {response.text}", flush=True)
            
    except Exception as e:
        print(f"❌ Erro no Telegram: {e}", flush=True)

def run():
    # Cria banco de dados se não existir
    criar_banco()
    
    sys.stdout.reconfigure(line_buffering=True)
    
    print("=== BOT BIGO LIVE + DASHBOARD ===")
    bigolive_id = input("Digite o nome do usuário da Bigo Live: ").strip()
    
    if not bigolive_id:
        print("Nome de usuário não pode estar vazio!")
        return
        
    print(f"📊 Dashboard disponível em: http://localhost:5000")
    print("   (Execute 'python dashboard_server.py' em outro terminal)")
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

        # Fechar pop-ups
        try:
            print("   Aguardando possíveis pop-ups...")
            page.wait_for_timeout(5000)
            
            if page.locator(".login-modal .close-btn").is_visible():
                page.click(".login-modal .close-btn")
                print("   Pop-up de login fechado!")
        except:
            pass

        # Função de processamento com banco de dados
        def process_event(data):
            print(f"\n*** MENSAGEM CAPTURADA ***", flush=True)
            
            if data['type'] == 'chat':
                print(f"[CHAT] {data['user']}: {data['content']}", flush=True)
                
                # Detectar número
                numero = detectar_numero(data['content'])
                
                # Salvar mensagem no banco
                salvar_mensagem(data['user'], data['content'], bigolive_id, numero)
                
                if numero:
                    print(f"🔥 NÚMERO ENCONTRADO: {numero}", flush=True)
                    
                    # Salvar lead no banco
                    salvar_lead(data['user'], numero, data['content'], bigolive_id)
                    
                    # Enviar para Telegram
                    enviar_telegram(numero, data['user'], data['content'])
                    
            elif data['type'] == 'gift':
                print(f"[PRESENTE] {data['user']} enviou: {data['content']}", flush=True)
                
                # Salvar presente no banco
                salvar_presente(data['user'], data['content'], bigolive_id)
                
            print(f"*** FIM DA MENSAGEM ***\n", flush=True)

        page.expose_function("python_listener", process_event)

        # Script de monitoramento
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
            print("   📊 Dados sendo salvos no banco de dados")
            print("   🔄 Dashboard atualiza automaticamente")
            print("   " + "="*50)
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