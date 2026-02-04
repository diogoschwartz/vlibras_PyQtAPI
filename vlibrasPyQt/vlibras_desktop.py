"""
VLibras PyQt Desktop Application
Aplicação desktop que integra o personagem VLibras em uma interface PyQt
"""

import sys
import os
import json
import threading
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QHBoxLayout, QTextEdit, QPushButton, QLabel, 
                            QFrame, QSplitter, QSizePolicy, QMessageBox)
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal, QUrl
from PyQt5.QtGui import QFont, QPalette, QColor, QIcon
from PyQt5.QtWebEngineWidgets import QWebEngineView
import requests


class VLibrasAPI:
    """Classe para comunicação com a API do VLibras"""
    
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        
    def enviar_comando(self, texto):
        """Envia comando para o personagem falar"""
        try:
            response = requests.post(
                f"{self.base_url}/falar",
                json={"texto": texto},
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Erro ao enviar comando: {e}")
            return False
    
    def verificar_status(self):
        """Verifica se a API está funcionando"""
        try:
            response = requests.get(f"{self.base_url}/status", timeout=3)
            return response.status_code == 200
        except:
            return False


class PersonagemWebView(QWebEngineView):
    """WebView personalizado para exibir o personagem VLibras"""
    
    def __init__(self):
        super().__init__()
        self.setFixedSize(300, 500)  # Formato vertical como telefone
        self.load(QUrl("http://localhost:8080/personagem.html"))
        
        # Configurar propriedades
        self.setWindowTitle("VLibras Personagem")
        
    def contextMenuEvent(self, event):
        """Desabilitar menu de contexto"""
        pass


class StatusWidget(QFrame):
    """Widget de status da aplicação"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QHBoxLayout()
        
        self.status_label = QLabel("🔄 Inicializando...")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #4a90e2;
                font-weight: bold;
                font-size: 12px;
                padding: 5px 10px;
                background-color: rgba(74, 144, 226, 0.1);
                border-radius: 10px;
                border: 1px solid rgba(74, 144, 226, 0.3);
            }
        """)
        
        layout.addWidget(self.status_label)
        layout.addStretch()
        
        self.setLayout(layout)
        
    def atualizar_status(self, texto, cor="#4a90e2"):
        """Atualiza o status visual"""
        self.status_label.setText(texto)
        self.status_label.setStyleSheet(f"""
            QLabel {{
                color: {cor};
                font-weight: bold;
                font-size: 12px;
                padding: 5px 10px;
                background-color: rgba(74, 144, 226, 0.1);
                border-radius: 10px;
                border: 1px solid rgba(74, 144, 226, 0.3);
            }}
        """)


class ControlesWidget(QFrame):
    """Widget dos controles (texto + botão)"""
    
    comando_enviado = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        # Layout principal vertical
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Título
        titulo = QLabel("🤟 Controle VLibras")
        titulo.setFont(QFont("Arial", 14, QFont.Bold))
        titulo.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        titulo.setAlignment(Qt.AlignCenter)
        
        # Caixa de texto
        self.texto_input = QTextEdit()
        self.texto_input.setPlaceholderText("Digite aqui o texto que o personagem deve falar...")
        self.texto_input.setFixedHeight(100)
        self.texto_input.setFont(QFont("Arial", 11))
        self.texto_input.setStyleSheet("""
            QTextEdit {
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                padding: 10px;
                background-color: white;
                selection-background-color: #3498db;
            }
            QTextEdit:focus {
                border-color: #3498db;
                background-color: #f8f9fa;
            }
        """)
        
        # Botão de enviar
        self.btn_enviar = QPushButton("🤟 Enviar para Personagem")
        self.btn_enviar.setFont(QFont("Arial", 12, QFont.Bold))
        self.btn_enviar.setFixedHeight(45)
        self.btn_enviar.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #3498db, stop: 1 #2980b9);
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #5dade2, stop: 1 #3498db);
            }
            QPushButton:pressed {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #2980b9, stop: 1 #1f618d);
            }
            QPushButton:disabled {
                background: #bdc3c7;
                color: #7f8c8d;
            }
        """)
        
        # Botões rápidos
        botoes_rapidos_layout = self.criar_botoes_rapidos()
        
        # Conectar eventos
        self.btn_enviar.clicked.connect(self.enviar_comando)
        self.texto_input.textChanged.connect(self.on_texto_changed)
        
        # Permitir envio com Ctrl+Enter
        self.texto_input.keyPressEvent = self.handle_key_press
        
        # Adicionar ao layout
        layout.addWidget(titulo)
        layout.addWidget(self.texto_input)
        layout.addWidget(self.btn_enviar)
        layout.addLayout(botoes_rapidos_layout)
        layout.addStretch()
        
        self.setLayout(layout)
        
        # Definir texto padrão
        self.texto_input.setText("Olá! Bem-vindos ao VLibras Desktop.")
        
    def criar_botoes_rapidos(self):
        """Cria os botões de frases rápidas"""
        layout = QVBoxLayout()
        
        label = QLabel("Frases Rápidas:")
        label.setFont(QFont("Arial", 10, QFont.Bold))
        label.setStyleSheet("color: #7f8c8d; margin-top: 10px;")
        layout.addWidget(label)
        
        frases = [
            ("👋", "Olá, tudo bem?"),
            ("🏷️", "Meu nome é VLibras"),
            ("🙏", "Muito obrigado"),
            ("😊", "Tenha um ótimo dia!")
        ]
        
        for emoji, frase in frases:
            btn = QPushButton(f"{emoji} {frase}")
            btn.setFixedHeight(30)
            btn.setFont(QFont("Arial", 9))
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #ecf0f1;
                    color: #2c3e50;
                    border: 1px solid #bdc3c7;
                    border-radius: 5px;
                    text-align: left;
                    padding-left: 10px;
                }
                QPushButton:hover {
                    background-color: #d5dbdb;
                    border-color: #95a5a6;
                }
                QPushButton:pressed {
                    background-color: #bdc3c7;
                }
            """)
            btn.clicked.connect(lambda checked, f=frase: self.enviar_frase_rapida(f))
            layout.addWidget(btn)
            
        return layout
        
    def enviar_frase_rapida(self, frase):
        """Envia uma frase rápida"""
        self.texto_input.setText(frase)
        self.enviar_comando()
        
    def handle_key_press(self, event):
        """Handler para teclas especiais"""
        if event.key() == Qt.Key_Return and event.modifiers() == Qt.ControlModifier:
            self.enviar_comando()
        else:
            QTextEdit.keyPressEvent(self.texto_input, event)
            
    def on_texto_changed(self):
        """Habilita/desabilita botão baseado no texto"""
        texto = self.texto_input.toPlainText().strip()
        self.btn_enviar.setEnabled(len(texto) > 0)
        
    def enviar_comando(self):
        """Emite sinal com o comando para enviar"""
        texto = self.texto_input.toPlainText().strip()
        if texto:
            self.comando_enviado.emit(texto)


class VLibrasMainWindow(QMainWindow):
    """Janela principal da aplicação VLibras"""
    
    def __init__(self):
        super().__init__()
        self.api = VLibrasAPI()
        self.init_ui()
        self.init_timers()
        
    def init_ui(self):
        """Inicializa a interface"""
        self.setWindowTitle("🤟 VLibras Desktop")
        self.setGeometry(100, 100, 1000, 700)
        self.setMinimumSize(800, 600)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal horizontal
        main_layout = QHBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Lado esquerdo - Personagem
        left_widget = QFrame()
        left_widget.setFixedWidth(320)  # Ajustado para o novo tamanho
        left_layout = QVBoxLayout()
        
        # Título do personagem
        titulo_personagem = QLabel("🎭 Personagem VLibras")
        titulo_personagem.setFont(QFont("Arial", 12, QFont.Bold))
        titulo_personagem.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        titulo_personagem.setAlignment(Qt.AlignCenter)
        
        # WebView do personagem
        self.webview = PersonagemWebView()
        
        left_layout.addWidget(titulo_personagem)
        left_layout.addWidget(self.webview)
        left_layout.addStretch()
        left_widget.setLayout(left_layout)
        
        # Lado direito - Controles
        right_widget = QFrame()
        right_layout = QVBoxLayout()
        
        # Status
        self.status_widget = StatusWidget()
        
        # Controles
        self.controles_widget = ControlesWidget()
        self.controles_widget.comando_enviado.connect(self.processar_comando)
        
        right_layout.addWidget(self.status_widget)
        right_layout.addWidget(self.controles_widget)
        right_widget.setLayout(right_layout)
        
        # Adicionar ao layout principal
        main_layout.addWidget(left_widget)
        main_layout.addWidget(right_widget, 1)  # Stretch factor
        
        central_widget.setLayout(main_layout)
        
        # Aplicar estilo geral
        self.aplicar_estilo()
        
    def aplicar_estilo(self):
        """Aplica estilo geral à aplicação"""
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #f8f9fa, stop: 1 #e9ecef);
            }
            QFrame {
                background-color: rgba(255, 255, 255, 0.8);
                border-radius: 10px;
                padding: 15px;
            }
        """)
        
    def init_timers(self):
        """Inicializa timers para verificação de status"""
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.verificar_status_api)
        self.status_timer.start(5000)  # Verificar a cada 5 segundos
        
        # Verificação inicial após 2 segundos
        QTimer.singleShot(2000, self.verificar_status_api)
        
    def processar_comando(self, texto):
        """Processa comando enviado pelo usuário"""
        self.status_widget.atualizar_status("📤 Enviando comando...", "#f39c12")
        
        # Executar em thread separada para não bloquear a UI
        thread = threading.Thread(target=self.enviar_comando_thread, args=(texto,))
        thread.daemon = True
        thread.start()
        
    def enviar_comando_thread(self, texto):
        """Envia comando em thread separada"""
        sucesso = self.api.enviar_comando(texto)
        
        # Atualizar status na thread principal
        if sucesso:
            QTimer.singleShot(0, lambda: self.status_widget.atualizar_status(
                f"✅ Enviado: {texto[:30]}{'...' if len(texto) > 30 else ''}", "#27ae60"))
        else:
            QTimer.singleShot(0, lambda: self.status_widget.atualizar_status(
                "❌ Erro ao enviar comando", "#e74c3c"))
            
    def verificar_status_api(self):
        """Verifica status da API"""
        if self.api.verificar_status():
            self.status_widget.atualizar_status("🌐 API Conectada", "#27ae60")
        else:
            self.status_widget.atualizar_status("⚠️ API Desconectada", "#e74c3c")
            
    def closeEvent(self, event):
        """Evento ao fechar a aplicação"""
        reply = QMessageBox.question(self, 'Fechar VLibras', 
                                    'Tem certeza que deseja fechar o VLibras Desktop?',
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()


def main():
    """Função principal"""
    # Verificar se os servidores estão rodando
    print("🤟 Iniciando VLibras Desktop...")
    print("=" * 50)
    print("📋 Verificações necessárias:")
    print("  🌐 API Flask: http://localhost:5000")
    print("  🎭 Servidor HTTP: http://localhost:8080")
    print("=" * 50)
    
    app = QApplication(sys.argv)
    app.setApplicationName("VLibras Desktop")
    app.setApplicationVersion("1.0.0")
    
    # Configurar ícone da aplicação (se existir)
    # app.setWindowIcon(QIcon("icon.png"))
    
    # Criar e mostrar janela principal
    window = VLibrasMainWindow()
    window.show()
    
    # Mensagem de início
    print("✅ VLibras Desktop iniciado com sucesso!")
    print("💡 Dica: Use Ctrl+Enter para enviar texto rapidamente")
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()