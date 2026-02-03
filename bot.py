import time
import sys
import re
import requests
from playwright.sync_api import sync_playwright

# Tenta importar configurações do arquivo config.py
try:
    from config import TELEGRAM_TOKEN, CHAT_ID
except ImportError:
    # Se não existir config.py, usa valores padrão
    TELEGRAM_TOKEN = "SEU_TOKEN_AQUI"  # Substitua pelo token do seu bot
    CHAT_ID = "SEU_CHAT_ID_AQUI"      # Substitua pelo seu chat ID

# Tenta importar mensagens personalizadas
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
        # Formata o número para WhatsApp (remove espaços e caracteres)
        numero_limpo = numero.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        
        # Mensagem personalizada usando o template
        mensagem_personalizada = MENSAGEM_ESCOLHIDA.format(usuario=usuario)
        
        texto = f"""🎨 NOVO LEAD DETECTADO!

👤 Cliente: {usuario}
📱 WhatsApp: {numero}
💬 Mensagem original: {mensagem_original}
⏰ {time.strftime('%H:%M:%S')}

📋 MENSAGEM PARA COPIAR E ENVIAR:

{mensagem_personalizada}

🔗 Link direto WhatsApp:
https://wa.me/55{numero_limpo}"""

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
    # Configura saída imediata
    sys.stdout.reconfigure(line_buffering=True)
    
    # Solicita o usuário no terminal
    print("=== BOT BIGO LIVE ===")
    bigolive_id = input("Digite o nome do usuário da Bigo Live: ").strip()
    
    if not bigolive_id:
        print("Nome de usuário não pode estar vazio!")
        return
    with sync_playwright() as p:
        print("1. Iniciando navegador...")
        # headless=False para você ver o navegador abrindo. 
        # Depois que funcionar, pode mudar para True para rodar escondido.
        browser = p.chromium.launch(headless=False)
        
        # Cria um contexto com User Agent de usuário comum para evitar bloqueios
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        print(f"2. Acessando a live: {bigolive_id}")
        page.goto(f"https://www.bigo.tv/{bigolive_id}")

        # --- LÓGICA PARA FECHAR POP-UP DE LOGIN ---
        # A Bigo joga um modal na cara depois de uns segundos. Vamos tentar fechar.
        try:
            print("   Aguardando possíveis pop-ups...")
            # Espera um pouco para ver se o modal aparece
            page.wait_for_timeout(5000) 
            
            # Seletor genérico para o botão de fechar do modal de login
            # (Pode precisar de ajuste se eles mudarem, mas geralmente é .close-btn ou svg)
            if page.locator(".login-modal .close-btn").is_visible():
                page.click(".login-modal .close-btn")
                print("   Pop-up de login fechado!")
        except:
            pass

        # --- PREPARAÇÃO DA PONTE JAVASCRIPT -> PYTHON ---
        # Função que será chamada pelo Javascript da página quando houver mensagem
        def process_event(data):
            print(f"\n*** MENSAGEM CAPTURADA ***", flush=True)
            if data['type'] == 'chat':
                print(f"[CHAT] {data['user']}: {data['content']}", flush=True)
                
                # NOVA PARTE: Detectar número
                numero = detectar_numero(data['content'])
                if numero:
                    print(f"🔥 NÚMERO ENCONTRADO: {numero}", flush=True)
                    enviar_telegram(numero, data['user'], data['content'])
                    
            elif data['type'] == 'gift':
                print(f"[PRESENTE] {data['user']} enviou: {data['content']}", flush=True)
            print(f"*** FIM DA MENSAGEM ***\n", flush=True)

        # Expõe essa função para o navegador
        page.expose_function("python_listener", process_event)

        # --- INJEÇÃO DO SCRIPT DE MONITORAMENTO ---
        print("3. Injetando o ouvinte no chat...")
        
        # Este script JS roda DENTRO do navegador e observa mudanças no HTML
        js_script = """
        () => {
            console.log("Iniciando monitoramento global da página...");
            
            // Monitora TODA a página
            const observer = new MutationObserver((mutations) => {
                mutations.forEach((mutation) => {
                    mutation.addedNodes.forEach((node) => {
                        if (node.nodeType === 1 && node.textContent) {
                            const text = node.textContent.trim();
                            
                            // Se tem texto e parece ser uma mensagem
                            if (text.length > 3 && text.length < 500) {
                                console.log("Elemento detectado:", {
                                    tag: node.tagName,
                                    class: node.className,
                                    text: text.substring(0, 100)
                                });
                                
                                // Se contém .user-name e .user-text-content
                                const userName = node.querySelector('.user-name');
                                const userText = node.querySelector('.user-text-content');
                                
                                if (userName && userText) {
                                    const name = userName.textContent.trim();
                                    const content = userText.textContent.trim();
                                    
                                    console.log(`MENSAGEM ENCONTRADA: ${name}: ${content}`);
                                    
                                    window.python_listener({
                                        type: 'chat',
                                        user: name,
                                        content: content
                                    });
                                }
                                // Fallback: qualquer texto que pareça mensagem
                                else if (text.includes(':') && !text.includes('http')) {
                                    const parts = text.split(':');
                                    if (parts.length >= 2) {
                                        const possibleUser = parts[0].trim();
                                        const possibleMessage = parts.slice(1).join(':').trim();
                                        
                                        if (possibleUser.length < 30 && possibleMessage.length > 0) {
                                            console.log(`MENSAGEM FALLBACK: ${possibleUser}: ${possibleMessage}`);
                                            
                                            window.python_listener({
                                                type: 'chat',
                                                user: possibleUser,
                                                content: possibleMessage
                                            });
                                        }
                                    }
                                }
                            }
                        }
                    });
                });
            });

            // Monitora o body inteiro
            observer.observe(document.body, { childList: true, subtree: true });
            console.log("Monitoramento global ativado!");
            
            // Teste: processa elementos existentes
            const existing = document.querySelectorAll('.user-name');
            console.log(`Elementos .user-name existentes: ${existing.length}`);
        }
        """
        
        # Espera a página carregar antes de injetar
        try:
            page.wait_for_timeout(10000)  # Espera mais tempo
            page.evaluate(js_script)
            print("4. Monitoramento iniciado! (Pressione Ctrl+C para parar)")
            print("   As mensagens aparecerão abaixo quando alguém escrever no chat:")
            print("   " + "="*50)
        except Exception as e:
            print(f"Erro ao injetar script: {e}")

        # Mantém o script rodando indefinidamente
        try:
            import time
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