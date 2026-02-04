"""
Script de inicialização do VLibras Desktop
Facilita a execução da aplicação
"""

import os
import sys
import subprocess
import threading
import time
import webbrowser
from pathlib import Path

def verificar_dependencias():
    """Verifica se as dependências estão instaladas"""
    try:
        import PyQt5
        import requests
        return True
    except ImportError:
        return False

def instalar_dependencias():
    """Instala as dependências necessárias"""
    print("📦 Instalando dependências...")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✅ Dependências instaladas com sucesso!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Erro ao instalar dependências")
        return False

def iniciar_api():
    """Inicia a API Flask em background"""
    print("🌐 Iniciando API Flask...")
    
    # Voltar ao diretório pai para executar a API
    api_path = Path(__file__).parent.parent / "vlibras_api.py"
    
    if api_path.exists():
        try:
            subprocess.Popen([
                sys.executable, str(api_path)
            ], cwd=str(api_path.parent))
            print("✅ API iniciada")
            return True
        except Exception as e:
            print(f"❌ Erro ao iniciar API: {e}")
            return False
    else:
        print("❌ Arquivo vlibras_api.py não encontrado!")
        return False

def iniciar_servidor_http():
    """Inicia o servidor HTTP em background"""
    print("🌐 Iniciando servidor HTTP...")
    
    # Voltar ao diretório pai para servir arquivos
    pasta_pai = Path(__file__).parent.parent
    
    try:
        subprocess.Popen([
            sys.executable, "-m", "http.server", "8080"
        ], cwd=str(pasta_pai))
        print("✅ Servidor HTTP iniciado")
        return True
    except Exception as e:
        print(f"❌ Erro ao iniciar servidor HTTP: {e}")
        return False

def aguardar_servicos():
    """Aguarda os serviços ficarem online"""
    print("⏳ Aguardando serviços ficarem online...")
    
    import requests
    
    for tentativa in range(10):
        try:
            # Testar API
            response = requests.get("http://localhost:5000/status", timeout=2)
            if response.status_code == 200:
                print("✅ API online!")
                break
        except:
            pass
            
        time.sleep(1)
        print(f"  Tentativa {tentativa + 1}/10...")
    else:
        print("⚠️  API pode não estar respondendo")
    
    time.sleep(2)  # Aguardar um pouco mais para estabilizar

def main():
    """Função principal de inicialização"""
    print("\n🤟 VLibras Desktop - Inicialização")
    print("=" * 50)
    
    # Verificar dependências
    if not verificar_dependencias():
        print("📦 Dependências não encontradas. Instalando...")
        if not instalar_dependencias():
            print("❌ Falha na instalação. Execute manualmente:")
            print("   pip install -r requirements.txt")
            return
    
    # Iniciar serviços
    print("\n🚀 Iniciando serviços...")
    
    # API Flask
    api_iniciada = iniciar_api()
    time.sleep(2)
    
    # Servidor HTTP
    http_iniciado = iniciar_servidor_http()
    time.sleep(2)
    
    if api_iniciada and http_iniciado:
        print("\n🌐 Serviços iniciados com sucesso!")
        
        # Aguardar serviços ficarem online
        aguardar_servicos()
        
        print("\n🎯 Iniciando aplicação desktop...")
        print("=" * 50)
        
        # Iniciar aplicação desktop
        try:
            from vlibras_desktop import main as desktop_main
            desktop_main()
        except Exception as e:
            print(f"❌ Erro ao iniciar desktop: {e}")
            print("\n💡 Tente executar manualmente:")
            print("   python vlibras_desktop.py")
    
    else:
        print("\n❌ Falha ao iniciar serviços")
        print("\n💡 Execute manualmente:")
        print("   1. python ../vlibras_api.py")
        print("   2. python -m http.server 8080 (na pasta pai)")
        print("   3. python vlibras_desktop.py")

if __name__ == "__main__":
    main()