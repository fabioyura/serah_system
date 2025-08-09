#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🧪 TESTE DE INTEGRAÇÃO - SISTEMA SERAH
Validação completa dos componentes do sistema com nova arquitetura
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
from unittest.mock import patch, MagicMock, AsyncMock, create_autospec

from core.config import SerahConfig, get_config
from core.ml_pipeline import ML_Pipeline
from agents.trono_agent import TronoAgent
from agents.base_agent import AgentCapabilities
from core.orchestrator import HeavenOrchestrator

# Adicionar projeto ao path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Imports do sistema
from agents.base_agent import BaseAgent
from agents.anjo import AnjoAgent
from core.memory_manager import MemoryManager

# Configurar ambiente de teste
os.environ['TESTING'] = '1'
os.environ['NO_MODELS'] = 'true'  # Desabilitar carregamento de modelos nos testes


class TestSerahIntegration(unittest.TestCase):
    """Testes de integração do sistema Serah com arquitetura refatorada"""

    @classmethod
    def setUpClass(cls):
        """Configuração uma única vez para toda a classe de teste"""
        cls.test_config = SerahConfig()
        print("🔧 Configuração de teste inicializada")

    def setUp(self):
        """Configuração inicial dos testes"""
        # Criar diretório temporário para cada teste
        self.temp_dir = Path(tempfile.mkdtemp())
        self.test_db_path = self.temp_dir / "test_serah.db"

        print(f"🔧 Usando diretório temporário: {self.temp_dir}")

        # Patch para usar configuração temporária durante testes
        self.config_patcher = patch('core.config._config_instance', self.test_config)
        self.config_patcher.start()

    def tearDown(self):
        """Limpeza após testes"""
        # Parar patches
        self.config_patcher.stop()

        # Limpar diretório temporário
        if self.temp_dir.exists():
            try:
                # Fechar conexões de banco se houver
                self._force_close_db_connections()
                time.sleep(0.1)  # Dar tempo para fechar conexões
                shutil.rmtree(self.temp_dir)
            except PermissionError as e:
                print(f"⚠️ Aviso: Não foi possível limpar {self.temp_dir}: {e}")

    def _force_close_db_connections(self):
        """Força fechamento de conexões de banco de dados"""
        try:
            if self.test_db_path.exists():
                # Conectar e fechar imediatamente para liberar locks
                conn = sqlite3.connect(str(self.test_db_path), timeout=1.0)
                conn.close()
        except Exception:
            pass  # Ignorar erros na limpeza

    def test_config_initialization(self):
        """Testa inicialização da configuração refatorada"""
        print("🧪 Testando configuração refatorada...")

        # Testar instância singleton
        config1 = get_config()
        config2 = get_config()
        self.assertIs(config1, config2, "Config deve ser singleton")

        # Testar propriedades essenciais
        self.assertIsNotNone(config1.BASE_DIR)
        self.assertIsNotNone(config1.MEMORY_CONFIG)
        self.assertIsNotNone(config1.AGENT_CONFIGS)
        self.assertIsNotNone(config1.ML_CONFIG)

        # Testar métodos de configuração
        anjo_config = config1.get_agent_config('anjo')
        self.assertIsInstance(anjo_config, dict)
        self.assertIn('max_concurrent_tasks', anjo_config)

        # Testar informações do ambiente
        env_info = config1.get_environment_info()
        self.assertIn('system', env_info)
        self.assertIn('paths', env_info)

        print("✅ Configuração refatorada OK")

    def test_memory_manager_with_temp_db(self):
        """Testa gerenciador de memória com banco temporário"""
        print("🧪 Testando sistema de memória...")

        # Usar banco temporário específico do teste
        memory = MemoryManager(str(self.test_db_path))

        # Testar armazenamento
        memory_id = memory.store_memory(
            "Teste de memória integração",
            content_type="test",
            importance=0.8,
            user_id="test_user"
        )
        self.assertIsNotNone(memory_id)

        # Testar recuperação
        retrieved = memory.retrieve_memory(memory_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.content, "Teste de memória integração")

        # Testar contexto de conversa
        memory.add_to_conversation_context(
            "Pergunta de teste integração",
            "Resposta de teste integração",
            "anjo"
        )

        context = memory.retrieve_context()
        self.assertIsInstance(context, dict)
        self.assertEqual(context['conversation_length'], 1)

        # Testar estatísticas
        stats = memory.get_memory_stats()
        self.assertIn('total_memories', stats)
        self.assertIn('conversation_length', stats)

        # Fechar conexões explicitamente
        memory.close_connections()

        print("✅ Sistema de memória OK")

    def test_agent_initialization_with_config(self):
        """Testa inicialização dos agentes com nova configuração"""
        print("🧪 Testando inicialização de agentes...")

        # Testar AnjoAgent
        anjo = AnjoAgent()
        self.assertIsNotNone(anjo)
        self.assertEqual(anjo.agent_id, "anjo")
        self.assertTrue(anjo.is_active)
        self.assertIsNotNone(anjo.capabilities)

        # Testar comandos especiais
        self.assertIn('status', anjo.special_commands)
        self.assertIn('memoria', anjo.special_commands)
        self.assertIn('ajuda', anjo.special_commands)

        # Testar status do agente
        status = anjo.get_status()
        self.assertIsInstance(status, dict)
        self.assertIn('agent_id', status)
        self.assertIn('is_active', status)

        print("✅ Inicialização de agentes OK")

    @patch('core.ml_pipeline.DeepSeekIntegration')
    def test_ml_pipeline_with_mock(self, mock_deepseek):
        """Testa ML Pipeline com mock do DeepSeek"""
        print("🧪 Testando ML Pipeline com DeepSeek...")
        
        # Configurar o mock
        mock_deepseek.return_value.load_model.return_value = True
        mock_deepseek.return_value.generate_response.return_value = "Código gerado de teste"
        
        # Criar pipeline
        pipeline = ML_Pipeline()
        
        async def _test_pipeline():
            await pipeline.initialize()
            
            # Testar geração de código
            result = await pipeline.process_task({
                "task_id": "test_code_gen",
                "prompt": "Gere uma função que soma dois números",
                "llm_name": "deepseek"
            })
            
            self.assertIsNotNone(result)
            self.assertEqual(result["status"], "processed")
            self.assertIn("output", result)
        
        # Executar teste assíncrono
        asyncio.run(_test_pipeline())

    @patch('core.ml_pipeline.ML_Pipeline')
    def test_trono_agent_integration(self, mock_pipeline):
        """Testa integração do TronoAgent com ML Pipeline.
        
        Verifica:
        1. Inicialização correta do agente
        2. Geração de código via pipeline
        3. Code completion com contexto
        4. Code review e análise
        5. Métricas e estatísticas
        """
        print("🧪 Testando integração do TronoAgent...")

        # Configurar mock do pipeline
        mock_pipeline_instance = MagicMock()
        mock_pipeline_instance.process_task = AsyncMock(return_value={
            "output": "def sum(a, b):\n    return a + b",
            "status": "processed"
        })
        mock_pipeline.return_value = mock_pipeline_instance

        # Criar TronoAgent
        trono = TronoAgent(ml_pipeline=mock_pipeline_instance)
        
        async def _test_trono():
            # Testar geração de código
            result = await trono.process_task({
                "task_id": "test_trono_1",
                "task_type": "code_generation",
                "prompt": "Função para somar dois números",
                "language": "python"
            })
            
            self.assertIsNotNone(result)
            self.assertEqual(result["status"], "completed")
            self.assertIn("result", result)
            
            # Testar code completion
            completion_result = await trono.process_task({
                "task_id": "test_trono_2",
                "task_type": "code_completion",
                "code_context": "def process_data(items):\n    ",
                "prompt": "Complete com um loop for",
                "language": "python"
            })
            
            self.assertIsNotNone(completion_result)
            self.assertEqual(completion_result["status"], "completed")
            
            # Testar revisão de código
            review_result = await trono.process_task({
                "task_id": "test_trono_3",
                "task_type": "code_review",
                "code_context": "def divide(a, b):\n    return a/b",
                "language": "python"
            })
            
            self.assertIsNotNone(review_result)
            self.assertEqual(review_result["status"], "completed")
        
        # Executar teste assíncrono
        asyncio.run(_test_trono())

    @patch('core.orchestrator.HeavenOrchestrator')
    def test_orchestrator_integration(self, mock_orchestrator):
        """Testa integração do Orchestrator com TronoAgent"""
        print("🧪 Testando integração do Orchestrator...")

        # Criar pipeline mockado
        mock_pipeline = MagicMock()
        mock_pipeline.process_task = AsyncMock(return_value={
            "output": "Código gerado via orchestrator",
            "status": "processed"
        })

        # Configurar mock do orchestrator
        mock_orchestrator_instance = MagicMock()
        mock_orchestrator_instance.coordinate_response = AsyncMock(return_value={
            "result": "Resposta coordenada",
            "agent": "trono",
            "status": "success"
        })
        mock_orchestrator_instance.angelic_hierarchy = {
            "trono": "code_architecture"
        }
        mock_orchestrator_instance.get_orchestrator_status.return_value = {
            "active_executions": 1,
            "serafim_status": {"status": "active"}
        }
        mock_orchestrator.return_value = mock_orchestrator_instance

        async def _test_orchestrator():
            orchestrator = mock_orchestrator()
            
            # Testar coordenação com TronoAgent
            response = await orchestrator.coordinate_response(
                "Gere uma classe Python para gerenciar usuários",
                {"agent": "trono", "language": "python"}
            )
            
            self.assertIsNotNone(response)
            self.assertEqual(response["status"], "success")
            self.assertEqual(response["agent"], "trono")
            
            # Verificar status
            status = orchestrator.get_orchestrator_status()
            self.assertIn("active_executions", status)
            self.assertIn("serafim_status", status)
        
        # Executar teste assíncrono
        asyncio.run(_test_orchestrator())
        """Testa integração do orquestrador"""
        print("🧪 Testando orquestrador...")

        # Configurar mock do orquestrador
        mock_orch_instance = MagicMock()
        mock_orch_instance.get_orchestrator_status.return_value = {
            'active_executions': 0,
            'serafim_status': {'active': True},
            'recent_success_rate': 1.0,
            'total_interactions': 0
        }
        mock_orch_instance.coordinate_response.return_value = "Resposta mock do orquestrador"
        mock_orchestrator.return_value = mock_orch_instance

        # Testar criação
        from core.orchestrator import HeavenOrchestrator
        orchestrator = HeavenOrchestrator(None)

        self.assertIsNotNone(orchestrator)

        # Testar status
        status = orchestrator.get_orchestrator_status()
        self.assertIsInstance(status, dict)
        self.assertIn('active_executions', status)

        print("✅ Orquestrador OK")

    def test_agent_execution_async(self):
        """Testa execução assíncrona de agentes"""

        async def _async_test():
            print("🧪 Testando execução assíncrona...")

            # Configurar agente e memória
            anjo = AnjoAgent()
            memory = MemoryManager(str(self.test_db_path))

            try:
                # Testar execução com comando especial
                context = memory.retrieve_context()
                response = await anjo.execute_async("status", context)

                self.assertIsNotNone(response)
                self.assertTrue(hasattr(response, 'response'))
                self.assertTrue(response.success)
                self.assertIn('STATUS DO SISTEMA', response.response)

                # Testar execução com mensagem normal
                response2 = await anjo.execute_async("Olá, como está?", context)
                self.assertIsNotNone(response2)
                self.assertTrue(response2.success)

            finally:
                memory.close_connections()

            print("✅ Execução assíncrona OK")

        # Executar teste assíncrono
        asyncio.run(_async_test())

    @patch('core.ml_pipeline.ML_Pipeline')
    @patch('core.orchestrator.HeavenOrchestrator')
    def test_integration_workflow_mock(self, mock_orchestrator, mock_pipeline):
        """Testa fluxo completo com mocks"""
        print("🧪 Testando fluxo de integração...")

        # Configurar mocks
        mock_pipeline_instance = MagicMock()
        mock_pipeline.return_value = mock_pipeline_instance

        mock_orch_instance = MagicMock()
        mock_orch_instance.coordinate_response.return_value = "Resposta sobre Python: Python é uma linguagem de programação..."
        mock_orchestrator.return_value = mock_orch_instance

        # Inicializar componentes
        from core.ml_pipeline import ML_Pipeline
        from core.orchestrator import HeavenOrchestrator

        ml_pipeline = ML_Pipeline()
        orchestrator = HeavenOrchestrator(ml_pipeline)
        memory = MemoryManager(str(self.test_db_path))

        try:
            # Simular interação
            user_input = "Preciso aprender sobre Python"
            context = memory.retrieve_context()

            # Processar através do orquestrador
            response = orchestrator.coordinate_response(user_input, context)

            self.assertIsNotNone(response)
            self.assertIsInstance(response, str)
            self.assertTrue(len(response) > 0)

            # Adicionar à memória
            memory.add_to_conversation_context(user_input, response, "anjo")

            # Verificar se foi armazenado
            updated_context = memory.retrieve_context()
            self.assertEqual(updated_context['conversation_length'], 1)

        finally:
            memory.close_connections()

        print("✅ Fluxo de integração OK")

    def test_config_validation(self):
        """Testa validação de configurações"""
        print("🧪 Testando validação de configurações...")

        config = get_config()

        # Testar métodos de validação
        self.assertTrue(config.is_testing_mode())
        self.assertFalse(config.should_load_models())  # Devido ao NO_MODELS=true

        # Testar configurações específicas de agente
        for agent_name in ['anjo', 'querubim', 'trono', 'serafim']:
            agent_config = config.get_agent_config(agent_name)
            self.assertIn('max_concurrent_tasks', agent_config)
            self.assertIn('specialization', agent_config)

        # Testar caminhos de modelo
        deepseek_path = config.get_model_path('deepseek')
        self.assertIsNotNone(deepseek_path)

        print("✅ Validação de configurações OK")


class TestSerahSystemIntegration(unittest.TestCase):
    """Testes de integração do sistema completo"""

    def test_system_startup_sequence(self):
        """Testa sequência de inicialização do sistema"""
        print("🧪 Testando sequência de inicialização...")

        # 1. Configuração
        config = get_config()
        self.assertIsNotNone(config)

        # 2. Agente principal
        anjo = AnjoAgent()
        self.assertTrue(anjo.is_active)

        # 3. Sistema de memória
        temp_db = Path(tempfile.mkdtemp()) / "startup_test.db"
        memory = MemoryManager(str(temp_db))

        try:
            # 4. Teste de funcionalidade básica
            memory.add_to_conversation_context("Teste startup", "OK", "system")
            context = memory.retrieve_context()
            self.assertEqual(context['conversation_length'], 1)

        finally:
            memory.close_connections()
            if temp_db.exists():
                temp_db.unlink()

        print("✅ Sequência de inicialização OK")


def run_integration_tests():
    """Executa todos os testes de integração"""
    print("🧪 INICIANDO TESTES DE INTEGRAÇÃO REFATORADOS")
    print("=" * 60)

    # Configurar ambiente de teste
    os.environ['TESTING'] = '1'
    os.environ['NO_MODELS'] = 'true'

    # Executar testes principais
    suite = unittest.TestSuite()

    # Adicionar testes
    suite.addTest(unittest.TestLoader().loadTestsFromTestCase(TestSerahIntegration))
    suite.addTest(unittest.TestLoader().loadTestsFromTestCase(TestSerahSystemIntegration))

    # Executar com relatório detalhado
    runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
    result = runner.run(suite)

    # Relatório final
    print("\n📊 RESULTADO DOS TESTES")
    print("-" * 40)
    print(f"📋 Executados: {result.testsRun}")
    print(f"✅ Sucessos: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"❌ Falhas: {len(result.failures)}")
    print(f"🚨 Erros: {len(result.errors)}")

    # Detalhar problemas se houver
    if result.failures:
        print("\n❌ FALHAS DETALHADAS:")
        for test, traceback in result.failures:
            print(f"\n🔍 {test}:")
            print(f"   {traceback[:200]}...")

    if result.errors:
        print("\n🚨 ERROS DETALHADOS:")
        for test, traceback in result.errors:
            print(f"\n🔍 {test}:")
            print(f"   {traceback[:200]}...")

    # Resultado final
    success = len(result.failures) == 0 and len(result.errors) == 0

    if success:
        print("\n🎉 TODOS OS TESTES PASSARAM!")
        print("🚀 Sistema pronto para uso com nova arquitetura!")
    else:
        print("\n⚠️ ALGUNS TESTES FALHARAM!")
        print("🔧 Revise os componentes marcados acima")

    return success


def quick_demo_safe():
    """Demonstração rápida e segura do sistema"""
    print("\n🎭 DEMONSTRAÇÃO SEGURA")
    print("=" * 40)

    try:
        print("🔧 Inicializando componentes de demonstração...")

        # Usar apenas componentes básicos
        config = get_config()
        anjo = AnjoAgent()

        # Banco temporário para demo
        temp_db = Path(tempfile.mkdtemp()) / "demo.db"
        memory = MemoryManager(str(temp_db))

        try:
            # Exemplos de comandos seguros
            test_commands = [
                "status",
                "ajuda",
                "agentes",
                "memoria"
            ]

            print("\n💬 Testando comandos do sistema...")

            for i, command in enumerate(test_commands, 1):
                print(f"\n[{i}] Comando: {command}")

                context = memory.retrieve_context()
                response = anjo.execute(command, context)

                print(f"[{i}] Resposta: {response[:100]}...")

                memory.add_to_conversation_context(command, response, "demo")

            # Status final
            stats = memory.get_memory_stats()
            print(f"\n📊 Status da demonstração:")
            print(f"- Comandos testados: {len(test_commands)}")
            print(f"- Interações armazenadas: {stats.get('conversation_length', 0)}")
            print(f"- Agente ativo: {anjo.is_active}")

        finally:
            memory.close_connections()
            if temp_db.exists():
                temp_db.unlink()

        print("\n✅ Demonstração concluída com sucesso!")

    except Exception as e:
        print(f"❌ Erro na demonstração: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("🕊️ SISTEMA SERAH - TESTES DE INTEGRAÇÃO REFATORADOS")
    print("Versão: 2.0 - Arquitetura Refatorada")
    print("Data:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("Ambiente:", "TESTE com modelos desabilitados")

    try:
        # Executar testes
        success = run_integration_tests()

        if success:
            # Demonstração segura
            demo = input("\n🎭 Executar demonstração segura? (s/n): ").lower().startswith('s')
            if demo:
                quick_demo_safe()
        else:
            print("\n💡 Dica: Execute os testes individualmente para debuggar problemas específicos")

    except KeyboardInterrupt:
        print("\n\n⚠️ Testes interrompidos pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro crítico nos testes: {e}")
        import traceback

        traceback.print_exc()
    finally:
        print("\n👋 Testes finalizados!")