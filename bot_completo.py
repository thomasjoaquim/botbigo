import time
import sys
import threading
from playwright.sync_api import sync_playwright
from database import criar_banco, salvar_mensagem, salvar_lead, salvar_presente
import re
import requests
from flask import Flask, render_template, jsonify
import sqlite3
from datetime import datetime, timedelta
import webbrowser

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

# Flask App
app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('bigo_data.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/stats')
def api_stats():
    conn = get_db_connection()
    
    stats = {}
    stats['total_mensagens'] = conn.execute('SELECT COUNT(*) FROM mensagens').fetchone()[0]
    stats['total_leads'] = conn.execute('SELECT COUNT(*) FROM leads').fetchone()[0]
    stats['total_presentes'] = conn.execute('SELECT COUNT(*) FROM presentes').fetchone()[0]
    stats['usuarios_unicos'] = conn.execute('SELECT COUNT(DISTINCT usuario) FROM mensagens').fetchone()[0]
    
    hoje = datetime.now().strftime('%Y-%m-%d')
    stats['leads_hoje'] = conn.execute(
        'SELECT COUNT(*) FROM leads WHERE DATE(timestamp) = ?', (hoje,)
    ).fetchone()[0]
    
    mensagens_por_hora = []
    for i in range(24):
        hora_inicio = (datetime.now() - timedelta(hours=i+1)).strftime('%Y-%m-%d %H:00:00')
        hora_fim = (datetime.now() - timedelta(hours=i)).strftime('%Y-%m-%d %H:00:00')
        
        count = conn.execute(
            'SELECT COUNT(*) FROM mensagens WHERE timestamp BETWEEN ? AND ?',
            (hora_inicio, hora_fim)
        ).fetchone()[0]
        
        mensagens_por_hora.append({
            'hora': (datetime.now() - timedelta(hours=i)).strftime('%H:00'),
            'count': count
        })
    
    stats['mensagens_por_hora'] = list(reversed(mensagens_por_hora))
    conn.close()
    return jsonify(stats)

@app.route('/api/leads')
def api_leads():
    conn = get_db_connection()
    leads = conn.execute('SELECT * FROM leads ORDER BY timestamp DESC LIMIT 50').fetchall()
    
    leads_list = []
    for lead in leads:
        leads_list.append({
            'id': lead['id'],
            'usuario': lead['usuario'],
            'numero': lead['numero'],
            'mensagem_original': lead['mensagem_original'],
            'timestamp': lead['timestamp'],
            'live_streamer': lead['live_streamer'],
            'status': lead['status']
        })
    
    conn.close()
    return jsonify(leads_list)

@app.route('/api/mensagens')
def api_mensagens():
    conn = get_db_connection()
    mensagens = conn.execute('SELECT * FROM mensagens ORDER BY timestamp DESC LIMIT 100').fetchall()
    
    mensagens_list = []
    for msg in mensagens:
        mensagens_list.append({
            'id': msg['id'],
            'usuario': msg['usuario'],
            'mensagem': msg['mensagem'],
            'timestamp': msg['timestamp'],
            'tem_numero': msg['tem_numero'],
            'numero_detectado': msg['numero_detectado'],
            'live_streamer': msg['live_streamer']
        })
    
    conn.close()
    return jsonify(mensagens_list)

@app.route('/api/top_usuarios')
def api_top_usuarios():
    conn = get_db_connection()
    usuarios = conn.execute('''
        SELECT usuario, COUNT(*) as total_mensagens,
               SUM(CASE WHEN tem_numero = 1 THEN 1 ELSE 0 END) as leads
        FROM mensagens 
        GROUP BY usuario 
        ORDER BY total_mensagens DESC 
        LIMIT 10
    ''').fetchall()
    
    usuarios_list = []
    for user in usuarios:
        usuarios_list.append({
            'usuario': user['usuario'],
            'total_mensagens': user['total_mensagens'],
            'leads': user['leads']
        })
    
    conn.close()
    return jsonify(usuarios_list)

def detectar_numero(mensagem):
    padroes = [
        r'\+55\s?\d{2}\s?\d{4,5}-?\d{4}',
        r'\d{2}\s?\d{4,5}-?\d{4}',
        r'\(\d{2}\)\s?\d{4,5}-?\d{4}',
        r'\d{10,11}'
    ]
    
    for padrao in padroes:
        match = re.search(padrao, mensagem)
        if match:
            return match.group()
    return None

def enviar_telegram(numero, usuario, mensagem_original):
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

def iniciar_dashboard():
    """Inicia o servidor Flask em thread separada"""
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False)

def run_bot():
    criar_banco()
    sys.stdout.reconfigure(line_buffering=True)
    
    print("=== BOT BIGO LIVE + DASHBOARD INTEGRADO ===")
    bigolive_id = input("Digite o nome do usuário da Bigo Live: ").strip()
    
    if not bigolive_id:
        print("Nome de usuário não pode estar vazio!")
        return
    
    # Inicia dashboard em thread separada
    print("Iniciando dashboard...")
    dashboard_thread = threading.Thread(target=iniciar_dashboard, daemon=True)
    dashboard_thread.start()
    
    # Aguarda dashboard inicializar
    time.sleep(3)
    
    # Abre dashboard no navegador
    try:
        webbrowser.open('http://localhost:5000')
        print("Dashboard aberto no navegador: http://localhost:5000")
    except:
        print("Dashboard disponível em: http://localhost:5000")
    
    with sync_playwright() as p:
        print("1. Iniciando navegador...")
        browser = p.chromium.launch(headless=False)
        
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        print(f"2. Acessando a live: {bigolive_id}")
        page.goto(f"https://www.bigo.tv/{bigolive_id}")

        page.wait_for_timeout(10000)

        print("3. Iniciando monitoramento...")
        print("   Dashboard atualizando em tempo real!")
        print("   " + "="*50)

        seen_messages = set()

        try:
            while True:
                messages = page.evaluate("""
                () => {
                    const messages = [];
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

                for msg in messages:
                    if msg['id'] not in seen_messages:
                        seen_messages.add(msg['id'])
                        
                        print(f"\n*** MENSAGEM CAPTURADA ***", flush=True)
                        print(f"[CHAT] {msg['user']}: {msg['text']}", flush=True)
                        
                        numero = detectar_numero(msg['text'])
                        salvar_mensagem(msg['user'], msg['text'], bigolive_id, numero)
                        
                        if numero:
                            print(f"NUMERO ENCONTRADO: {numero}", flush=True)
                            salvar_lead(msg['user'], numero, msg['text'], bigolive_id)
                            enviar_telegram(numero, msg['user'], msg['text'])
                        
                        print(f"*** FIM DA MENSAGEM ***\n", flush=True)

                time.sleep(2)
                
        except KeyboardInterrupt:
            print("Parando bot...")
        finally:
            try:
                browser.close()
            except:
                pass

if __name__ == "__main__":
    run_bot()