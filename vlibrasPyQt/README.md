# 🤟 VLibras Desktop (PyQt)

Aplicação desktop do VLibras usando PyQt com WebView integrado.

## 🎯 Características

✨ **Interface Desktop Nativa** - Aplicação PyQt5 completa  
🎭 **Personagem Integrado** - WebView com o avatar no canto inferior esquerdo  
🎮 **Controles Intuitivos** - Caixa de texto e botões no topo direito  
⚡ **Comunicação em Tempo Real** - Integração via API HTTP  
📱 **Frases Rápidas** - Botões para comandos comuns  

## 📦 Instalação

### 1. Dependências
```bash
cd vlibrasPyQt
pip install -r requirements.txt
```

### 2. Dependências do Sistema (Windows)
```bash
# Se PyQt5 não instalar corretamente
pip install PyQt5==5.15.9 PyQtWebEngine==5.15.6
```

## 🚀 Execução

### Método 1: Script Automático
```bash
python iniciar.py
```
*Inicia automaticamente todos os serviços necessários*

### Método 2: Manual

**Terminal 1 - API:**
```bash
cd ..
python vlibras_api.py
```

**Terminal 2 - Servidor HTTP:**
```bash
cd ..
python -m http.server 8080
```

**Terminal 3 - Aplicação:**
```bash
python vlibras_desktop.py
```

## 🎮 Como Usar

### Interface Desktop
1. **Personagem**: Aparece no canto inferior esquerdo
2. **Caixa de Texto**: No topo direito para digitar comandos
3. **Botão Enviar**: Envia comando para o personagem
4. **Frases Rápidas**: Botões com frases comuns
5. **Status**: Indicador de conexão com API

### Atalhos de Teclado
- **Ctrl + Enter**: Enviar comando rapidamente
- **Ctrl + Q**: Fechar aplicação

### Frases Rápidas Disponíveis
- 👋 "Olá, tudo bem?"
- 🏷️ "Meu nome é VLibras"  
- 🙏 "Muito obrigado"
- 😊 "Tenha um ótimo dia!"

## 🏗️ Arquitetura

```
vlibrasPyQt/
├── vlibras_desktop.py    # 🎯 Aplicação principal
├── iniciar.py           # 🚀 Script de inicialização
├── requirements.txt     # 📦 Dependências Python
└── README.md           # 📖 Esta documentação
```

### Componentes Principais

#### 1. **VLibrasMainWindow**
- Janela principal da aplicação
- Layout com personagem à esquerda e controles à direita
- Gerenciamento de timers e status

#### 2. **PersonagemWebView**  
- WebView customizado carregando `personagem.html`
- Tamanho fixo 400x300px no canto inferior esquerdo
- Desabilitado menu de contexto

#### 3. **ControlesWidget**
- Caixa de texto para comandos
- Botão de envio estilizado
- Botões de frases rápidas
- Suporte a Ctrl+Enter

#### 4. **VLibrasAPI**
- Comunicação HTTP com Flask API
- Verificação de status automática
- Tratamento de erros

## 🎨 Personalização

### Estilos CSS-like
A aplicação usa `setStyleSheet()` para estilização avançada:

```python
# Exemplo de botão estilizado
QPushButton {
    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
        stop: 0 #3498db, stop: 1 #2980b9);
    color: white;
    border-radius: 8px;
}
```

### Layout Responsivo
- **Lado Esquerdo**: Fixo (420px) para o personagem
- **Lado Direito**: Flexível para controles
- **Tamanho Mínimo**: 800x600px

## 🔧 Configuração

### URLs dos Serviços
```python
# Em VLibrasAPI.__init__()
self.base_url = "http://localhost:5000"  # API Flask

# Em PersonagemWebView.__init__()  
self.load(QUrl("http://localhost:8080/personagem.html"))
```

### Timer de Verificação
```python
# Verificar API a cada 5 segundos
self.status_timer.start(5000)
```

## 🐛 Solução de Problemas

### "ModuleNotFoundError: No module named 'PyQt5'"
```bash
pip install PyQt5==5.15.9 PyQtWebEngine==5.15.6
```

### "API Desconectada"
1. Verifique se `vlibras_api.py` está rodando na porta 5000
2. Execute: `python ../vlibras_api.py`

### "Personagem não carrega"
1. Verifique se servidor HTTP está na porta 8080  
2. Execute: `python -m http.server 8080` (na pasta pai)

### Erro de WebEngine
```bash
# No Windows, pode precisar de:
pip install PyQt5-tools
```

## 🚀 Funcionalidades Avançadas

### Threading
- Comandos enviados em threads separadas
- UI não bloqueia durante comunicação
- Status atualizado via QTimer

### Comunicação Assíncrona  
- Verificação automática de status da API
- Indicadores visuais de conectividade
- Retry automático em falhas

### Interface Rica
- Gradientes e efeitos visuais
- Feedback visual para ações
- Frases rápidas personalizáveis

## 📱 Integração

A aplicação desktop se comunica com:
- **API Flask** (porta 5000) - Comandos HTTP
- **Servidor HTTP** (porta 8080) - Arquivos estáticos
- **WebView** - Carrega `personagem.html` integrado

## 💡 Dicas

- Use **Ctrl+Enter** para envio rápido
- Monitor de status indica conectividade
- Frases rápidas para comandos comuns  
- Feche com confirmação para evitar perda acidental

---

**VLibras Desktop** - Interface nativa para tradução português → Libras 🤟