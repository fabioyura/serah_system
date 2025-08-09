# run_serah.py - Launcher Principal do Sistema
# !/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🕊️ SERAH SYSTEM LAUNCHER
Inicializador principal do sistema com verificação de dependências
"""

import sys
import os
import subprocess
import importlib
from pathlib import Path
import logging

# Adicionar diretório do projeto ao path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


def check_dependencies():
    """Verifica e instala dependências necessárias"""
    required_packages = [
        'loguru',
        'asyncio',
        'sqlite3',  # Geralmente já incluído
        'tkinter',  # Geralmente já incluído
        'pathlib'  # Geralmente já incluído
    ]

    optional_packages = [
        'transformers',
        'torch',
        'sentence-transformers'
    ]

    missing_packages = []

    print("🔍 Verificando dependências...")

    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} - AUSENTE")

    for package in optional_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package} (opcional)")
        except ImportError:
            print(f"⚠️  {package} (opcional) - não instalado")

    if missing_packages:
        print(f"\n🚨 Dependências obrigatórias ausentes: {', '.join(missing_packages)}")
        install = input("Deseja tentar instalar automaticamente? (s/n): ").lower().startswith('s')

        if install:
            for package in missing_packages:
                try:
                    if package not in ['tkinter', 'sqlite3', 'pathlib', 'asyncio']:
                        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
                        print(f"✅ {package} instalado com sucesso")
                except subprocess.CalledProcessError:
                    print(f"❌ Falha ao instalar {package}")
                    return False
        else:
            return False

    return True


def setup_logging():
    """Configura sistema de logging"""
    log_dir = PROJECT_ROOT / "logs"
    log_dir.mkdir(exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / "serah_launcher.log"),
            logging.StreamHandler()
        ]
    )


def check_system_requirements():
    """Verifica requisitos do sistema"""
    print("🔧 Verificando requisitos do sistema...")

    # Verificar Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ requerido")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")

    # Verificar espaço em disco (básico)
    try:
        import shutil
        total, used, free = shutil.disk_usage(PROJECT_ROOT)
        free_mb = free // (1024 * 1024)
        if free_mb < 100:  # 100MB mínimo
            print(f"⚠️  Pouco espaço em disco: {free_mb}MB livre")
        else:
            print(f"✅ Espaço em disco: {free_mb}MB livre")
    except:
        print("⚠️  Não foi possível verificar espaço em disco")

    return True


def run_system():
    """Executa o sistema principal"""
    try:
        print("\n🚀 Iniciando Sistema SERAH...")
        print("=" * 50)

        # Importar e executar GUI principal
        from main import SerahGUI

        print("🕊️ Carregando interface gráfica...")
        app = SerahGUI()

        print("✅ Sistema inicializado com sucesso!")
        print("💡 A interface gráfica será aberta em instantes...")

        # Executar aplicação
        app.run()

    except ImportError as e:
        print(f"❌ Erro de importação: {e}")
        print("🔧 Verifique se todos os arquivos do sistema estão presentes")
        return False
    except Exception as e:
        print(f"❌ Erro na inicialização: {e}")
        logging.exception("Erro crítico na inicialização")
        return False

    return True


def show_banner():
    """Mostra banner do sistema"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                     🕊️ SISTEMA SERAH 🕊️                      ║
    ║                 HIERARQUIA ANGELICAL DE IA                   ║
    ║                                                              ║
    ║  🔥 PRIMEIRA ESFERA  ║  ⚡ SEGUNDA ESFERA  ║  📨 TERCEIRA     ║
    ║  • Serafim          ║  • Dominação       ║  • Principado    ║
    ║  • Querubim         ║  • Virtude         ║  • Arcanjo       ║
    ║  • Trono            ║  • Potestade       ║  • Anjo          ║
    ║                                                              ║
    ║          Sistema de Orquestração Multi-Agente IA            ║
    ║                      Versão 1.0 MVP                         ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def main():
    """Função principal do launcher"""
    show_banner()
    setup_logging()

    print("\n🔍 VERIFICAÇÃO INICIAL")
    print("-" * 30)

    # Verificações pré-inicialização
    if not check_system_requirements():
        print("❌ Requisitos do sistema não atendidos")
        input("Pressione Enter para sair...")
        return False

    if not check_dependencies():
        print("❌ Dependências não satisfeitas")
        input("Pressione Enter para sair...")
        return False

    print("\n✅ Todos os requisitos atendidos!")
    print("\n🎯 INICIALIZANDO SISTEMA")
    print("-" * 30)

    # Executar sistema principal
    success = run_system()

    if success:
        print("\n✅ Sistema finalizado normalmente")
    else:
        print("\n❌ Sistema finalizado com erros")
        input("Pressione Enter para sair...")

    return success


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Sistema interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro crítico: {e}")
        logging.exception("Erro crítico no launcher")
    finally:
        print("\n👋 Obrigado por usar o Sistema SERAH!")