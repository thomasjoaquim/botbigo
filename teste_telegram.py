import requests
import time

# Configurações (edite aqui)
TELEGRAM_TOKEN = "8585050923:AAHLMWww6eJmkCWs4y9EQ4N9CxF5I05fV-w"
CHAT_ID = "8081787403"

def testar_telegram():
    """Testa se o bot do Telegram está funcionando"""
    
    if TELEGRAM_TOKEN == "SEU_TOKEN_AQUI" or CHAT_ID == "SEU_CHAT_ID_AQUI":
        print("Configure primeiro o TELEGRAM_TOKEN e CHAT_ID!")
        print("1. Edite este arquivo ou crie config.py")
        print("2. Token: Converse com @BotFather")
        print("3. Chat ID: Converse com @userinfobot")
        return
    
    try:
        texto = f"""🤖 TESTE DO BOT BIGO LIVE

✅ Bot funcionando!
⏰ {time.strftime('%H:%M:%S')}
📱 Teste de número: 11999887766"""

        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        
        response = requests.post(url, data={
            'chat_id': CHAT_ID,
            'text': texto
        })
        
        if response.status_code == 200:
            print("OK Teste enviado com sucesso!")
            print("Verifique seu Telegram")
        else:
            print(f"Erro: {response.text}")
            
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    print("=== TESTE DO TELEGRAM BOT ===")
    testar_telegram()