<div align="center">
  <a href="https://www.vlibras.gov.br/">
    <img
      alt="VLibras"
      src="https://www.vlibras.gov.br/assets/imgs/IcaroGrande.png"
    />
  </a>
</div>

# VLibras Player WebJS com API

Sistema completo de tradução de texto para Libras (Língua Brasileira de Sinais) com interface web e API REST/WebSocket.

![Version](https://img.shields.io/badge/version-v1.1.0-blue.svg)
![License](https://img.shields.io/badge/license-LGPLv3-blue.svg)
![VLibras](https://img.shields.io/badge/vlibras%20suite-2019-green.svg)

## 🚀 Características

✨ **Player em tela cheia** - Personagem 3D para exibição  
🌐 **API REST** - Controle via HTTP requests  
📡 **WebSocket** - Comunicação em tempo real  
🎮 **Interface de controle** - Painel web para envio de comandos  
⚡ **Múltiplas formas de integração** - HTTP, WebSocket, interface web  

## 🏗️ Estrutura do Projeto

```
vlibras-player-webjs-dev/
├── src/                    # Código fonte VLibras
├── build/                  # Arquivos compilados
├── personagem.html         # 🎭 Página do personagem (tela cheia)
├── vlibras_api.py         # 🌐 API Flask + Socket.IO
├── demo/index.html        # Demo original
├── package.json           # Dependências Node.js
└── webpack.config.js      # Configuração build
```

## 📦 Instalação

### 1. Dependências Node.js
```bash
npm install
npm run build
```

### 2. Dependências Python
```bash
python -m venv .venv
.venv\Scripts\activate
pip install flask flask-socketio flask-cors
```

## 🚀 Executar

### 1. API (Terminal 1)
```bash
python vlibras_api.py
```

### 2. Servidor de arquivos (Terminal 2)
```bash
python -m http.server 8080
```

### 3. Abrir no navegador
- **Controle**: http://localhost:5000
- **Personagem**: http://localhost:8080/personagem.html

## 🎯 Como Usar

### 🎮 Interface Web
1. Acesse http://localhost:5000
2. Digite texto na caixa
3. Clique "🤟 Enviar para Personagem"
4. O avatar executará os sinais automaticamente

### 🌐 API HTTP
```bash
# Enviar comando
curl -X POST http://localhost:5000/falar \
  -H "Content-Type: application/json" \
  -d '{"texto": "Olá mundo!"}'

# Verificar status
curl http://localhost:5000/status
```

### 📡 WebSocket (Socket.IO)
```javascript
const socket = io('http://localhost:5000');
socket.emit('comando_falar', {texto: 'Sua mensagem'});
```

### 🎭 Integração Iframe
```html
<iframe 
  src="http://localhost:8080/personagem.html" 
  width="800" 
  height="600" 
  frameborder="0">
</iframe>
```

## 🔧 API Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/` | Interface de controle |
| POST | `/falar` | Enviar texto para traduzir |
| GET | `/status` | Status do sistema |
| WebSocket | `/socket.io/` | Conexão em tempo real |

## 📱 Formato das Mensagens

### HTTP Request
```json
{
  "texto": "Sua mensagem em português"
}
```

### WebSocket Message
```javascript
{
  "action": "falar",
  "texto": "Sua mensagem em português"
}
```

## 🎨 Personalização

### Personagem (personagem.html)
- Design em tela cheia
- Indicadores de status visuais
- Gradientes e efeitos modernos

### API (vlibras_api.py)
- Flask + Socket.IO
- CORS habilitado
- Logs detalhados

## 🤖 Uso Programático

### Python
```python
import requests
response = requests.post('http://localhost:5000/falar', 
                        json={'texto': 'Olá mundo!'})
```

### JavaScript
```javascript
fetch('http://localhost:5000/falar', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({texto: 'Olá mundo!'})
});
```

## 📄 Licença

Este projeto está licenciado sob LGPLv3 - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🤝 Contribuidores Originais

* Mateus Pires - <mateuspires@lavid.ufpb.br>
* Suanny Fabyne - <suanny@lavid.ufpb.br>
* Thiago Filipe - <thiago.filipe@lavid.ufpb.br>

---

**VLibras** - Ferramenta de acessibilidade digital para tradução de português para Libras 🤟
