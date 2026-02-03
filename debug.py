import time
from playwright.sync_api import sync_playwright

BIGOLIVE_ID = "lailapenaque"

def debug_page_structure():
    with sync_playwright() as p:
        print("DEBUG - Analisando estrutura da pagina...")
        browser = p.chromium.launch(headless=False)
        
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        print(f"Acessando: https://www.bigo.tv/{BIGOLIVE_ID}")
        page.goto(f"https://www.bigo.tv/{BIGOLIVE_ID}")
        
        # Espera carregar
        page.wait_for_timeout(10000)
        
        # Script para analisar toda a estrutura
        debug_script = """
        () => {
            console.log("=== ANÁLISE COMPLETA DA PÁGINA ===");
            
            // 1. Procura por todos os elementos que podem ser chat
            console.log("\\n1. ELEMENTOS COM 'CHAT' NO NOME:");
            const chatElements = document.querySelectorAll('*');
            let chatFound = [];
            
            chatElements.forEach(el => {
                if (el.className && el.className.toLowerCase().includes('chat')) {
                    chatFound.push({
                        tag: el.tagName,
                        class: el.className,
                        id: el.id,
                        text: el.textContent?.substring(0, 100)
                    });
                }
                if (el.id && el.id.toLowerCase().includes('chat')) {
                    chatFound.push({
                        tag: el.tagName,
                        class: el.className,
                        id: el.id,
                        text: el.textContent?.substring(0, 100)
                    });
                }
            });
            
            console.log("Elementos com 'chat' encontrados:", chatFound);
            
            // 2. Procura por listas (UL, OL) que podem conter mensagens
            console.log("\\n2. LISTAS (UL/OL) NA PÁGINA:");
            const lists = document.querySelectorAll('ul, ol');
            lists.forEach((list, index) => {
                console.log(`Lista ${index}:`, {
                    tag: list.tagName,
                    class: list.className,
                    id: list.id,
                    children: list.children.length,
                    sample: list.textContent?.substring(0, 100)
                });
            });
            
            // 3. Procura por divs que podem ser containers de mensagem
            console.log("\\n3. DIVS COM MUITOS FILHOS (possíveis containers):");
            const divs = document.querySelectorAll('div');
            divs.forEach((div, index) => {
                if (div.children.length > 5) {
                    console.log(`Div ${index}:`, {
                        class: div.className,
                        id: div.id,
                        children: div.children.length,
                        sample: div.textContent?.substring(0, 100)
                    });
                }
            });
            
            // 4. Procura por elementos que parecem mensagens
            console.log("\\n4. ELEMENTOS QUE PARECEM MENSAGENS:");
            const allElements = document.querySelectorAll('*');
            allElements.forEach(el => {
                const text = el.textContent?.trim();
                if (text && text.length > 10 && text.length < 200 && 
                    (text.includes(':') || text.includes('enviou') || text.includes('sent'))) {
                    console.log("Possível mensagem:", {
                        tag: el.tagName,
                        class: el.className,
                        text: text.substring(0, 100)
                    });
                }
            });
            
            // 5. Estrutura geral da página
            console.log("\\n5. ESTRUTURA GERAL:");
            console.log("Body classes:", document.body.className);
            console.log("Total de elementos:", document.querySelectorAll('*').length);
            
            return "Debug completo - verifique o console!";
        }
        """
        
        result = page.evaluate(debug_script)
        print("OK " + result)
        print("\nINSTRUCOES:")
        print("1. Abra o console do navegador (F12 -> Console)")
        print("2. Procure pelos logs de debug acima")
        print("3. Identifique qual elemento contem as mensagens do chat")
        print("4. Anote a classe/ID do container de mensagens")
        print("5. Pressione Ctrl+C quando terminar a analise")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("Encerrando debug...")
            browser.close()

if __name__ == "__main__":
    debug_page_structure()