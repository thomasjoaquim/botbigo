import sqlite3
import datetime

def criar_banco():
    """Cria o banco de dados e tabelas"""
    conn = sqlite3.connect('bigo_data.db')
    cursor = conn.cursor()
    
    # Tabela de mensagens
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS mensagens (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT NOT NULL,
        mensagem TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        tem_numero BOOLEAN DEFAULT FALSE,
        numero_detectado TEXT,
        live_streamer TEXT
    )
    ''')
    
    # Tabela de leads (números detectados)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT NOT NULL,
        numero TEXT NOT NULL,
        mensagem_original TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        live_streamer TEXT,
        status TEXT DEFAULT 'novo',
        observacoes TEXT
    )
    ''')
    
    # Tabela de presentes
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS presentes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT NOT NULL,
        presente TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        live_streamer TEXT
    )
    ''')
    
    # Tabela de estatísticas por sessão
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sessoes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        live_streamer TEXT NOT NULL,
        inicio DATETIME DEFAULT CURRENT_TIMESTAMP,
        fim DATETIME,
        total_mensagens INTEGER DEFAULT 0,
        total_leads INTEGER DEFAULT 0,
        total_presentes INTEGER DEFAULT 0
    )
    ''')
    
    conn.commit()
    conn.close()
    print("OK Banco de dados criado com sucesso!")

def salvar_mensagem(usuario, mensagem, live_streamer, numero=None):
    """Salva mensagem no banco"""
    conn = sqlite3.connect('bigo_data.db')
    cursor = conn.cursor()
    
    tem_numero = numero is not None
    
    cursor.execute('''
    INSERT INTO mensagens (usuario, mensagem, tem_numero, numero_detectado, live_streamer)
    VALUES (?, ?, ?, ?, ?)
    ''', (usuario, mensagem, tem_numero, numero, live_streamer))
    
    conn.commit()
    conn.close()

def salvar_lead(usuario, numero, mensagem_original, live_streamer):
    """Salva lead no banco"""
    conn = sqlite3.connect('bigo_data.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT INTO leads (usuario, numero, mensagem_original, live_streamer)
    VALUES (?, ?, ?, ?)
    ''', (usuario, numero, mensagem_original, live_streamer))
    
    conn.commit()
    conn.close()

def salvar_presente(usuario, presente, live_streamer):
    """Salva presente no banco"""
    conn = sqlite3.connect('bigo_data.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT INTO presentes (usuario, presente, live_streamer)
    VALUES (?, ?, ?)
    ''', (usuario, presente, live_streamer))
    
    conn.commit()
    conn.close()

def obter_estatisticas():
    """Obtém estatísticas gerais"""
    conn = sqlite3.connect('bigo_data.db')
    cursor = conn.cursor()
    
    # Total de mensagens
    cursor.execute('SELECT COUNT(*) FROM mensagens')
    total_mensagens = cursor.fetchone()[0]
    
    # Total de leads
    cursor.execute('SELECT COUNT(*) FROM leads')
    total_leads = cursor.fetchone()[0]
    
    # Total de presentes
    cursor.execute('SELECT COUNT(*) FROM presentes')
    total_presentes = cursor.fetchone()[0]
    
    # Usuários únicos
    cursor.execute('SELECT COUNT(DISTINCT usuario) FROM mensagens')
    usuarios_unicos = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        'total_mensagens': total_mensagens,
        'total_leads': total_leads,
        'total_presentes': total_presentes,
        'usuarios_unicos': usuarios_unicos
    }

if __name__ == "__main__":
    criar_banco()