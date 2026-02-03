import time
import sys
import json
from playwright.sync_api import sync_playwright

def run():
    # Configura saída imediata
    sys.stdout.reconfigure(line_buffering=True)
    
    # Solicita o usuário no terminal
    print("=== BOT BIGO LIVE (Network Interceptor) ===")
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

        # Intercepta requisições de rede
        def handle_response(response):
            try:
                url = response.url
                # Procura por requisições que podem conter dados de chat
                if any(keyword in url.lower() for keyword in ['chat', 'message', 'comment', 'live', 'ws', 'socket']):
                    print(f"[NETWORK] Interceptada: {url}", flush=True)
                    
                    # Tenta ler o conteúdo da resposta
                    if response.status == 200:
                        try:
                            content = response.text()
                            if content and len(content) < 10000:  # Evita arquivos muito grandes
                                print(f"[CONTENT] {content[:200]}...", flush=True)
                                
                                # Tenta parsear como JSON
                                try:
                                    data = json.loads(content)
                                    if isinstance(data, dict):
                                        # Procura por campos que podem conter mensagens
                                        for key, value in data.items():
                                            if any(word in key.lower() for word in ['message', 'text', 'content', 'chat']):
                                                print(f"[CHAT FOUND] {key}: {value}", flush=True)
                                except:
                                    pass
                        except:
                            pass
            except Exception as e:
                pass

        # Registra o interceptador
        page.on("response", handle_response)

        print(f"2. Acessando a live: {bigolive_id}")
        page.goto(f"https://www.bigo.tv/{bigolive_id}")

        # Aguarda pop-ups
        try:
            print("   Aguardando possíveis pop-ups...")
            page.wait_for_timeout(5000)
            
            if page.locator(".login-modal .close-btn").is_visible():
                page.click(".login-modal .close-btn")
                print("   Pop-up de login fechado!")
        except:
            pass

        print("3. Monitoramento de rede iniciado!")
        print("   Interceptando todas as requisições...")
        print("   " + "="*50)

        # Mantém rodando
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