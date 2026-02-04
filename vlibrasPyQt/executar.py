"""
Lançador simples do VLibras Desktop
Executa apenas a aplicação (assumindo que API e HTTP já estão rodando)
"""

import sys
import os

# Adicionar o diretório atual ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    print("\n🤟 VLibras Desktop")
    print("=" * 40)
    print("📋 Pré-requisitos:")
    print("  🌐 API: http://localhost:5000")
    print("  🎭 HTTP: http://localhost:8080")
    print("=" * 40)
    
    try:
        from vlibras_desktop import main as desktop_main
        desktop_main()
    except ImportError as e:
        print(f"❌ Erro de importação: {e}")
        print("\n💡 Instale as dependências:")
        print("   pip install PyQt5 PyQtWebEngine requests")
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    main()