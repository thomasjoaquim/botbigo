from flask import Flask, render_template, jsonify
import sqlite3
import json
from datetime import datetime, timedelta

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('bigo_data.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def dashboard():
    """Página principal do dashboard"""
    return render_template('dashboard.html')

@app.route('/api/stats')
def api_stats():
    """API para estatísticas gerais"""
    conn = get_db_connection()
    
    # Estatísticas gerais
    stats = {}
    
    # Total de mensagens
    stats['total_mensagens'] = conn.execute('SELECT COUNT(*) FROM mensagens').fetchone()[0]
    
    # Total de leads
    stats['total_leads'] = conn.execute('SELECT COUNT(*) FROM leads').fetchone()[0]
    
    # Total de presentes
    stats['total_presentes'] = conn.execute('SELECT COUNT(*) FROM presentes').fetchone()[0]
    
    # Usuários únicos
    stats['usuarios_unicos'] = conn.execute('SELECT COUNT(DISTINCT usuario) FROM mensagens').fetchone()[0]
    
    # Leads hoje
    hoje = datetime.now().strftime('%Y-%m-%d')
    stats['leads_hoje'] = conn.execute(
        'SELECT COUNT(*) FROM leads WHERE DATE(timestamp) = ?', (hoje,)
    ).fetchone()[0]
    
    # Mensagens por hora (últimas 24h)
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
    """API para lista de leads"""
    conn = get_db_connection()
    
    leads = conn.execute('''
        SELECT * FROM leads 
        ORDER BY timestamp DESC 
        LIMIT 50
    ''').fetchall()
    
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
    """API para mensagens recentes"""
    conn = get_db_connection()
    
    mensagens = conn.execute('''
        SELECT * FROM mensagens 
        ORDER BY timestamp DESC 
        LIMIT 100
    ''').fetchall()
    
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
    """API para usuários mais ativos"""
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

@app.route('/api/presentes')
def api_presentes():
    """API para presentes recentes"""
    conn = get_db_connection()
    
    presentes = conn.execute('''
        SELECT * FROM presentes 
        ORDER BY timestamp DESC 
        LIMIT 20
    ''').fetchall()
    
    presentes_list = []
    for presente in presentes:
        presentes_list.append({
            'id': presente['id'],
            'usuario': presente['usuario'],
            'presente': presente['presente'],
            'timestamp': presente['timestamp'],
            'live_streamer': presente['live_streamer']
        })
    
    conn.close()
    return jsonify(presentes_list)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)