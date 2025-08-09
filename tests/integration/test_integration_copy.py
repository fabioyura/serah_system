#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🧪 TESTE DE INTEGRAÇÃO - SISTEMA SERAH
Validação completa dos componentes do sistema com nova arquitetura

Este arquivo de teste de integração garante que os principais componentes do sistema
Serah (Configuração, Memória, Agentes, ML Pipeline e Orquestrador) funcionam
corretamente quando interagem uns com os outros.

A arquitetura de teste utiliza mocks para simular componentes complexos
como modelos de ML, permitindo execuções rápidas e eficientes.
Uma flag booleana central permite alternar entre o modo mock e o modo de
teste com a implementação real do modelo.
"""

import asyncio
import unittest
import sys
import os
from pathlib import Path
from datetime import datetime
import tempfile
import shutil
import sqlite3
import time
from unittest.mock import patch, MagicMock, AsyncMock

# Adicionar projeto ao path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Imports dos módulos do sistema
from core.config import SerahConfig, get_config
from agents.base_agent import BaseAgent
from agents.anjo import AnjoAgent
from core.memory_manager import MemoryManager
from core.ml_pipeline import ML_Pipeline
from core.orchestrator import HeavenOrchestrator

# --- CONFIGURAÇÃO GLOBAL DE TESTE ---
# Esta flag controla se o teste usará um mock para o DeepSeek ou a implementação real.
# Altere para 'False' para testar com o modelo real (requer os modelos instalados).
USE_DEEPSEEK_MOCK = False

# Desabilitar carregamento de modelos para testes padrão (mock)
os.environ['TESTING'] = '1'
if USE_DEEPSEEK_MOCK:
    os.environ['NO_MODELS'] = 'true'
else:
    # Apenas para testes com o modelo real
    os.environ['NO_MODELS'] = 'false'

class TestSerahIntegration(unittest.TestCase):
    """Testes de integração do sistema Serah com arquitetura refatorada"""

    @classmethod
    def setUpClass(cls):
        """Configuração uma única vez para toda a classe de teste."""
        cls.test_config = SerahConfig()
        print("🔧 Configuração de teste inicializada")

    def setUp(self):
        """Configuração inicial para cada método de teste."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.test_db_path = self.temp_dir / "test_serah.db"
        print(f"🔧 Usando diretório temporário: {self.temp_dir}")

        self.config_patcher = patch('core.config._config_instance', self.test_config)
        self.config_patcher.start()

    def tearDown(self):
        """Limpeza após cada método de teste."""
        self.config_patcher.stop()
        if self.temp_dir.exists():
            try:
                self._force_close_db_connections()
                time.sleep(0.1)
                shutil.rmtree(self.temp_dir)
            except PermissionError as e:
                print(f"⚠️ Aviso: Não foi possível limpar {self.temp_dir}: {e}")

    def _force_close_db_connections(self):
        """Força o fechamento de conexões de banco de dados para evitar erros de permissão."""
        try:
            if self.test_db_path.exists():
                conn = sqlite3.connect(str(self.test_db_path), timeout=1.0)
                conn.close()
        except Exception:
            pass

    # --- TESTES DE COMPONENTES BÁSICOS ---

    def test_config_initialization(self):
        """Testa a inicialização da configuração do sistema."""
        print("🧪 Testando configuração refatorada...")
        config1 = get_config()
        config2 = get_config()
        self.assertIs(config1, config2, "A configuração deve ser um singleton.")
        self.assertIsNotNone(config1.BASE_DIR)
        anjo_config = config1.get_agent_config('anjo')
        self.assertIsInstance(anjo_config, dict)
        self.assertIn('max_concurrent_tasks', anjo_config)
        self.assertTrue(config1.is_testing_mode())
        print("✅ Configuração refatorada OK")

    def test_memory_manager_with_temp_db(self):
        """Testa o armazenamento e a recuperação de memória no banco de dados temporário."""
        print("🧪 Testando sistema de memória...")
        memory = MemoryManager(str(self.test_db_path))
        memory_id = memory.store_memory("Teste de memória integração", content_type="test")
        self.assertIsNotNone(memory_id)
        retrieved = memory.retrieve_memory(memory_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.content, "Teste de memória integração")
        memory.add_to_conversation_context("Pergunta de teste", "Resposta de teste", "anjo")
        context = memory.retrieve_context()
        self.assertEqual(context['conversation_length'], 1)
        memory.close_connections()
        print("✅ Sistema de memória OK")

    def test_agent_initialization(self):
        """Testa a inicialização do agente Anjo."""
        print("🧪 Testando inicialização de agentes...")
        anjo = AnjoAgent()
        self.assertIsNotNone(anjo)
        self.assertEqual(anjo.agent_id, "anjo")
        self.assertTrue(anjo.is_active)
        self.assertIn('status', anjo.special_commands)
        print("✅ Inicialização de agentes OK")

    # --- TESTE DO ML PIPELINE (MOCK vs. REAL) ---

    def test_ml_pipeline_with_deepseek_behavior(self):
        """Testa o ML Pipeline, alternando entre mock e implementação real."""
        print("🧪 Testando ML Pipeline com DeepSeek (alternável)...")

        async def _async_ml_test_logic():
            if USE_DEEPSEEK_MOCK:
                # ... (lógica do mock, que já está funcionando) ...
                with patch('core.ml_pipeline.DeepSeekIntegration') as mock_deepseek:
                    mock_deepseek_instance = MagicMock()
                    mock_deepseek_instance.load_model.return_value = AsyncMock(return_value=True)()
                    mock_deepseek.return_value = mock_deepseek_instance

                    pipeline = ML_Pipeline()
                    self.assertIsNotNone(pipeline)
                    self.assertTrue(hasattr(pipeline, 'cache'))
                    self.assertIsInstance(pipeline.cache, dict)
                print("✅ ML Pipeline com MOCK OK")
            else:
                # Teste com a implementação real do modelo
                print("⚠️ ATENÇÃO: Testando ML Pipeline com DeepSeek REAL. Isso pode demorar...")
                # Garante que os modelos estão habilitados para o modo real.
                self.assertTrue(get_config().should_load_models(),
                                "O carregamento de modelos deve estar habilitado para o teste real.")
                try:
                    pipeline = ML_Pipeline()
                    await pipeline.initialize()  # Chama a inicialização real
                    self.assertIsNotNone(pipeline)
                    self.assertTrue(pipeline._is_initialized)

                    # 1. Preparar um prompt de teste
                    prompt_de_teste = "Qual é a capital da França?"
                    task = {"task_id": "test_real_llm", "prompt": prompt_de_teste}

                    # 2. Chamar o método process_task para obter a resposta
                    response = await pipeline.process_task(task)

                    # 3. Validar a resposta
                    self.assertIn('output', response, "A resposta deve conter a chave 'output'.")
                    self.assertIsInstance(response['output'], str, "A saída deve ser uma string.")
                    self.assertTrue(len(response['output']) > 10, "A saída do LLM deve ter mais de 10 caracteres.")

                    # Opcional: Imprimir a resposta para verificação manual
                    print(f"\nPrompt: {prompt_de_teste}")
                    print(f"🤖 Resposta do modelo real: {response['output']}")

                    print("✅ ML Pipeline com DeepSeek REAL OK")

                except Exception as e:
                    self.fail(f"❌ Falha ao testar o ML_Pipeline com modelo real: {e}")

        # Executa a lógica de teste em um loop de eventos
        asyncio.run(_async_ml_test_logic())

    # --- TESTES DE INTEGRAÇÃO DO FLUXO COMPLETO ---

    @patch('core.ml_pipeline.ML_Pipeline')
    @patch('core.orchestrator.HeavenOrchestrator')
    def test_integration_workflow_mock(self, mock_orchestrator, mock_pipeline):
        """Testa o fluxo completo de interação com mocks."""
        print("🧪 Testando fluxo de integração com mocks...")

        # A instrução @patch já injetou uma classe mock no parâmetro mock_pipeline.
        # Remova a importação da classe real, pois isso anula o mock.
        from core.orchestrator import HeavenOrchestrator

        # Configurar o mock do ML_Pipeline para evitar a execução de código real.
        mock_pipeline_instance = MagicMock()
        mock_pipeline.return_value = mock_pipeline_instance

        # Configurar o mock do HeavenOrchestrator.
        mock_orch_instance = MagicMock()
        mock_orch_instance.coordinate_response.return_value = "Resposta sobre Python: Python é uma linguagem de programação..."
        mock_orchestrator.return_value = mock_orch_instance

        # Inicializar componentes usando os mocks
        # Agora você passa a instância mockada de ML_Pipeline para o HeavenOrchestrator
        orchestrator = HeavenOrchestrator(mock_pipeline_instance)  # Use o mock aqui
        memory = MemoryManager(str(self.test_db_path))

        try:
            user_input = "Preciso aprender sobre Python"
            response = orchestrator.coordinate_response(user_input, memory.retrieve_context())
            self.assertIsNotNone(response)
            self.assertIsInstance(response, str)
            memory.add_to_conversation_context(user_input, response, "anjo")
            updated_context = memory.retrieve_context()
            self.assertEqual(updated_context['conversation_length'], 1)
        finally:
            memory.close_connections()
        print("✅ Fluxo de integração OK")

    def test_agent_execution_async(self):
        """Testa a execução assíncrona de comandos de agente."""
        print("🧪 Testando execução assíncrona de agentes...")

        async def _async_agent_test():
            anjo = AnjoAgent()
            memory = MemoryManager(str(self.test_db_path))
            try:
                response = await anjo.execute_async("status", memory.retrieve_context())
                self.assertTrue(response.success)
                self.assertIn('STATUS DO SISTEMA', response.response)
            finally:
                memory.close_connections()

        asyncio.run(_async_agent_test())
        print("✅ Execução assíncrona OK")


class SerahTestRunner:
    """Classe para executar os testes e a demonstração."""
    def run_tests(self):
        """Executa todos os testes de integração."""
        print("🧪 INICIANDO TESTES DE INTEGRAÇÃO REFATORADOS")
        print("=" * 60)
        suite = unittest.TestSuite()
        suite.addTest(unittest.TestLoader().loadTestsFromTestCase(TestSerahIntegration))
        runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
        result = runner.run(suite)
        return len(result.failures) == 0 and len(result.errors) == 0

    def quick_demo_safe(self):
        """Demonstração rápida e segura do sistema."""
        print("\n🎭 DEMONSTRAÇÃO SEGURA")
        print("=" * 40)
        try:
            print("🔧 Inicializando componentes de demonstração...")
            anjo = AnjoAgent()
            temp_db = Path(tempfile.mkdtemp()) / "demo.db"
            memory = MemoryManager(str(temp_db))
            try:
                test_commands = ["status", "ajuda", "agentes"]
                print("\n💬 Testando comandos do sistema...")
                for i, command in enumerate(test_commands, 1):
                    print(f"\n[{i}] Comando: {command}")
                    response = anjo.execute(command, memory.retrieve_context())
                    print(f"[{i}] Resposta: {response[:100]}...")
                    memory.add_to_conversation_context(command, response, "demo")
                stats = memory.get_memory_stats()
                print(f"\n📊 Status da demonstração: {stats.get('conversation_length', 0)} interações armazenadas.")
            finally:
                memory.close_connections()
                if temp_db.exists():
                    temp_db.unlink()
            print("\n✅ Demonstração concluída com sucesso!")
        except Exception as e:
            print(f"❌ Erro na demonstração: {e}")
            import traceback; traceback.print_exc()

if __name__ == "__main__":
    print("🕊️ SISTEMA SERAH - TESTES DE INTEGRAÇÃO REFATORADOS")
    print("Versão: 2.0 - Arquitetura Refatorada")
    print("Data:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("Ambiente:", "TESTE com modelos desabilitados" if USE_DEEPSEEK_MOCK else "TESTE com modelos reais")

    runner = SerahTestRunner()
    try:
        success = runner.run_tests()
        if success:
            print("\n🎉 TODOS OS TESTES PASSARAM!")
            demo = input("\n🎭 Executar demonstração segura? (s/n): ").lower().startswith('s')
            if demo:
                runner.quick_demo_safe()
        else:
            print("\n⚠️ ALGUNS TESTES FALHARAM! Revise os componentes marcados acima.")
    except KeyboardInterrupt:
        print("\n\n⚠️ Testes interrompidos pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro crítico nos testes: {e}")
        import traceback; traceback.print_exc()
    finally:
        print("\n👋 Testes finalizados!")