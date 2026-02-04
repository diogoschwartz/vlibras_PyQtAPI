"""
API para controlar o VLibras Personagem
Permite enviar comandos para o personagem via HTTP e WebSocket
"""

from flask import Flask, request, jsonify, render_template_string, redirect
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import json
import webbrowser
import threading
import time

app = Flask(__name__)
app.config['SECRET_KEY'] = 'vlibras_secret_key'

# Configurar CORS e SocketIO
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Estado do sistema
estado_sistema = {
    'status': 'aguardando',
    'ultima_frase': '',
    'total_comandos': 0
}

# HTML da página de controle
CONTROLE_HTML = """
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VLibras - Controle</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: white;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 30px;
            border-radius: 20px;
            border: 1px solid rgba(255,255,255,0.2);
        }
        
        h1 {
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            font-weight: bold;
        }
        
        textarea, input {
            width: 100%;
            padding: 12px;
            border: none;
            border-radius: 8px;
            background: rgba(255,255,255,0.9);
            color: #333;
            font-size: 16px;
            resize: vertical;
        }
        
        textarea {
            height: 100px;
        }
        
        button {
            background: linear-gradient(45deg, #ff6b6b, #ffa726);
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 25px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            width: 100%;
            margin-bottom: 10px;
            transition: transform 0.2s;
        }
        
        button:hover {
            transform: translateY(-2px);
        }
        
        .quick-buttons {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 10px;
            margin: 20px 0;
        }
        
        .quick-btn {
            background: linear-gradient(45deg, #4facfe, #00f2fe);
            padding: 10px 15px;
            font-size: 14px;
        }
        
        .status {
            background: rgba(0,0,0,0.3);
            padding: 15px;
            border-radius: 10px;
            margin: 20px 0;
        }
        
        .log {
            background: rgba(0,0,0,0.5);
            padding: 15px;
            border-radius: 10px;
            height: 200px;
            overflow-y: auto;
            font-family: monospace;
            font-size: 12px;
            margin-top: 20px;
        }
        
        .connections {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        
        .connection-card {
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 15px;
            border: 1px solid rgba(255,255,255,0.2);
        }
    </style>
    <script src="https://cdn.socket.io/4.0.0/socket.io.min.js"></script>
</head>
<body>
    <div class="container">
        <h1>🤟 VLibras Controle</h1>
        
        <div class="form-group">
            <label for="texto">Digite a frase para o personagem falar:</label>
            <textarea id="texto" placeholder="Digite aqui o texto que o personagem deve falar...">Olá! Como vocês estão hoje?</textarea>
        </div>
        
        <button onclick="enviarComando()">🤟 Enviar para Personagem</button>
        
        <div class="quick-buttons">
            <button class="quick-btn" onclick="enviarRapido('Olá, tudo bem?')">👋 Cumprimentar</button>
            <button class="quick-btn" onclick="enviarRapido('Meu nome é VLibras')">🏷️ Apresentar</button>
            <button class="quick-btn" onclick="enviarRapido('Muito obrigado')">🙏 Agradecer</button>
            <button class="quick-btn" onclick="enviarRapido('Tenha um ótimo dia!')">😊 Despedir</button>
            <button class="quick-btn" onclick="enviarRapido('Bem-vindos!')">🎉 Boas-vindas</button>
            <button class="quick-btn" onclick="enviarRapido('Até logo!')">👋 Tchau</button>
        </div>
        
        <div class="status" id="status">
            Status: Aguardando conexão...
        </div>
        
        <div class="connections">
            <div class="connection-card">
                <h3>📡 API HTTP</h3>
                <p><strong>Endpoint:</strong> POST /falar</p>
                <p><strong>URL:</strong> http://localhost:5000/falar</p>
                <p><strong>Formato:</strong> {"texto": "sua mensagem"}</p>
                <button onclick="testarAPI()">Testar API</button>
            </div>
            
            <div class="connection-card">
                <h3>🌐 WebSocket</h3>
                <p><strong>URL:</strong> ws://localhost:5000/ws</p>
                <p><strong>Status:</strong> <span id="wsStatus">Conectando...</span></p>
                <button onclick="abrirPersonagem()">🎭 Abrir Personagem</button>
            </div>
        </div>
        
        <div class="log" id="log">
            <div>🚀 Sistema iniciado. Aguardando comandos...</div>
        </div>
    </div>

    <script>
        let socket;
        
        function log(message) {
            const logElement = document.getElementById('log');
            const timestamp = new Date().toLocaleTimeString();
            logElement.innerHTML += `<div>[${timestamp}] ${message}</div>`;
            logElement.scrollTop = logElement.scrollHeight;
        }
        
        function updateStatus(status) {
            document.getElementById('status').innerHTML = `Status: ${status}`;
        }
        
        // Conectar ao WebSocket
        function conectarWebSocket() {
            socket = io();
            
            socket.on('connect', function() {
                log('✅ WebSocket conectado ao servidor');
                document.getElementById('wsStatus').textContent = 'Conectado ✅';
                updateStatus('WebSocket conectado - Pronto para enviar comandos');
            });
            
            socket.on('disconnect', function() {
                log('❌ WebSocket desconectado');
                document.getElementById('wsStatus').textContent = 'Desconectado ❌';
                updateStatus('WebSocket desconectado');
            });
            
            socket.on('resposta', function(data) {
                log(`📨 Resposta do servidor: ${JSON.stringify(data)}`);
            });
        }
        
        // Enviar comando para o personagem
        function enviarComando() {
            const texto = document.getElementById('texto').value.trim();
            if (!texto) {
                alert('Digite um texto para enviar!');
                return;
            }
            
            log(`🚀 Enviando comando: "${texto}"`);
            updateStatus(`Enviando: "${texto}"`);
            
            // Enviar via WebSocket
            if (socket && socket.connected) {
                socket.emit('comando_falar', {'texto': texto});
            }
            
            // Também enviar via HTTP como backup
            fetch('/falar', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({texto: texto})
            })
            .then(response => response.json())
            .then(data => {
                log(`✅ API HTTP: ${data.status}`);
            })
            .catch(error => {
                log(`❌ Erro na API: ${error}`);
            });
        }
        
        function enviarRapido(texto) {
            document.getElementById('texto').value = texto;
            enviarComando();
        }
        
        function testarAPI() {
            fetch('/status')
            .then(response => response.json())
            .then(data => {
                log(`📊 Status da API: ${JSON.stringify(data)}`);
                alert('API funcionando! Verifique o log.');
            })
            .catch(error => {
                log(`❌ Erro ao testar API: ${error}`);
                alert('Erro na API!');
            });
        }
        
        function abrirPersonagem() {
            window.open('/personagem', '_blank', 'width=1200,height=800');
            log('🎭 Abrindo página do personagem...');
        }
        
        // Permitir envio com Enter
        document.getElementById('texto').addEventListener('keydown', function(event) {
            if (event.ctrlKey && event.key === 'Enter') {
                enviarComando();
            }
        });
        
        // Inicializar
        conectarWebSocket();
    </script>
</body>
</html>
"""

@app.route('/')
def controle():
    """Página de controle do VLibras"""
    return render_template_string(CONTROLE_HTML)

@app.route('/personagem')
def personagem():
    """Redireciona para a página do personagem"""
    return redirect('/personagem.html')

@app.route('/falar', methods=['POST'])
def falar():
    """API para enviar comando de fala para o personagem"""
    try:
        data = request.get_json()
        texto = data.get('texto', '').strip()
        
        if not texto:
            return jsonify({
                'status': 'erro',
                'mensagem': 'Texto não fornecido'
            }), 400
        
        # Atualizar estado
        estado_sistema['ultima_frase'] = texto
        estado_sistema['total_comandos'] += 1
        estado_sistema['status'] = 'falando'
        
        # Enviar via WebSocket para a página do personagem
        socketio.emit('comando_falar', {
            'action': 'falar',
            'texto': texto
        })
        
        print(f"📢 Comando enviado: {texto}")
        
        return jsonify({
            'status': 'sucesso',
            'mensagem': f'Comando enviado: {texto}',
            'texto': texto
        })
        
    except Exception as e:
        print(f"❌ Erro na API: {str(e)}")
        return jsonify({
            'status': 'erro',
            'mensagem': str(e)
        }), 500

@app.route('/status')
def status():
    """Retorna o status atual do sistema"""
    return jsonify(estado_sistema)

@socketio.on('connect')
def handle_connect():
    """Cliente WebSocket conectado"""
    print('📡 Cliente WebSocket conectado')
    emit('resposta', {'status': 'conectado', 'mensagem': 'WebSocket ativo'})

@socketio.on('disconnect')
def handle_disconnect():
    """Cliente WebSocket desconectado"""
    print('📡 Cliente WebSocket desconectado')

@socketio.on('comando_falar')
def handle_comando_falar(data):
    """Receber comando via WebSocket e repassar para o personagem"""
    texto = data.get('texto', '').strip()
    if texto:
        print(f"🔄 WebSocket comando: {texto}")
        # Repassar para todos os clientes (incluindo a página do personagem)
        emit('comando_falar', {
            'action': 'falar',
            'texto': texto
        }, broadcast=True)

def abrir_navegador():
    """Abrir o navegador automaticamente"""
    time.sleep(2)
    webbrowser.open('http://localhost:5000')

if __name__ == '__main__':
    print("\n🤟 VLibras API Server")
    print("=" * 50)
    print("🌐 Controle: http://localhost:5000")
    print("🎭 Personagem: http://localhost:5000/personagem.html")
    print("📡 API: POST http://localhost:5000/falar")
    print("🔌 WebSocket: ws://localhost:5000/ws")
    print("=" * 50)
    
    # Abrir navegador automaticamente
    threading.Thread(target=abrir_navegador, daemon=True).start()
    
    # Iniciar servidor
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)