import unittest
import asyncio
import sys
import os
from pathlib import Path
from unittest.mock import patch, MagicMock, AsyncMock
from agents.trono_agent import TronoAgent


# Adicionar projeto ao path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Imports do sistema
from agents.trono import TronoAgent
from core.ml_pipeline import ML_Pipeline

# Configurar ambiente de teste
os.environ['TESTING'] = '1'
os.environ['NO_MODELS'] = 'true'  # Desabilitar carregamento de modelos nos testes


class TestTronoAgent(unittest.TestCase):
    """Testes unitários para o TronoAgent - Arquiteto de Código"""

    def setUp(self):
        """Configuração inicial dos testes"""
        # Criar mock do ML Pipeline
        self.mock_ml_pipeline = MagicMock(spec=ML_Pipeline)
        self.mock_ml_pipeline.process_task = AsyncMock()
        
        # Inicializar o agente com o mock
        self.trono_agent = TronoAgent(ml_pipeline=self.mock_ml_pipeline)
        print(f"🔧 TronoAgent inicializado para testes")

    def tearDown(self):
        """Limpeza após testes"""
        self.trono_agent = None

    def test_initialization(self):
        """Testa inicialização correta do TronoAgent"""
        # Verificar atributos básicos
        self.assertEqual(self.trono_agent.name, "Trono")
        self.assertIsNotNone(self.trono_agent.architecture_metrics)
        self.assertIsNotNone(self.trono_agent.design_patterns)
        
        # Verificar métricas específicas
        self.assertIn("design_patterns_applied", self.trono_agent.architecture_metrics)
        self.assertIn("architecture_reviews", self.trono_agent.architecture_metrics)
        self.assertIn("code_optimizations", self.trono_agent.architecture_metrics)
        self.assertIn("documentation_generated", self.trono_agent.architecture_metrics)
        
        # Verificar biblioteca de design patterns
        self.assertIn("creational", self.trono_agent.design_patterns)
        self.assertIn("structural", self.trono_agent.design_patterns)
        self.assertIn("behavioral", self.trono_agent.design_patterns)

    async def _test_process_task(self, task_type, expected_method_call):
        """Helper para testar diferentes tipos de tarefas"""
        # Configurar mock para retornar um resultado simulado
        mock_result = {"result": "Resultado simulado"}
        method_mock = AsyncMock(return_value=mock_result)
        setattr(self.trono_agent, expected_method_call, method_mock)
        
        # Criar tarefa de teste
        task_data = {
            "task_id": "test_task_123",
            "task_type": task_type,
            "code_context": "def example(): pass",
            "language": "python"
        }
        
        # Adicionar parâmetros específicos para certos tipos de tarefas
        if task_type == "apply_design_pattern":
            task_data["pattern"] = "Factory"
        
        # Executar tarefa
        result = await self.trono_agent.process_task(task_data)
        
        # Verificar resultado
        self.assertEqual(result["task_id"], "test_task_123")
        self.assertEqual(result["agent"], "Trono")
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["task_type"], task_type)
        
        # Verificar que o método correto foi chamado
        method_mock.assert_called_once()
        
        return result

    def test_architecture_review(self):
        """Testa revisão de arquitetura de código"""
        # Configurar mock para retornar uma resposta simulada
        review_result = {
            "architecture_quality": "média",
            "design_patterns": ["Singleton detectado", "Factory sugerido"],
            "recommendations": ["Extrair interface", "Aplicar injeção de dependência"],
            "code_quality": "boa",
            "full_review": "Análise completa simulada"
        }
        self.trono_agent._review_architecture = AsyncMock(return_value=review_result)
        
        # Criar e executar tarefa
        task_data = {
            "task_id": "arch_review_123",
            "task_type": "architecture_review",
            "code_context": "class Singleton:\n    _instance = None\n    @staticmethod\n    def get_instance():\n        if Singleton._instance is None:\n            Singleton._instance = Singleton()\n        return Singleton._instance",
            "language": "python"
        }
        
        # Executar tarefa de forma síncrona para teste
        result = asyncio.run(self.trono_agent.process_task(task_data))
        
        # Verificar resultado
        self.assertEqual(result["task_id"], "arch_review_123")
        self.assertEqual(result["agent"], "Trono")
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["task_type"], "architecture_review")
        
        # Verificar que o método foi chamado com os parâmetros corretos
        self.trono_agent._review_architecture.assert_called_once_with(
            task_data["code_context"], task_data["language"]
        )
        
        # Verificar que a métrica foi incrementada
        self.assertEqual(self.trono_agent.architecture_metrics["architecture_reviews"], 1)

    def test_apply_design_pattern(self):
        """Testa aplicação de design pattern"""
        # Configurar mock para retornar uma resposta simulada
        pattern_result = {
            "refactored_code": "class Factory:\n    @staticmethod\n    def create_product(type):\n        if type == 'A':\n            return ProductA()\n        return ProductB()",
            "pattern_explanation": "O Factory Pattern permite criar objetos sem expor a lógica de criação",
            "changes": ["Adicionada classe Factory", "Extraída lógica de criação"],
            "full_response": "Resposta completa simulada"
        }
        self.trono_agent._apply_design_pattern = AsyncMock(return_value=pattern_result)
        
        # Criar e executar tarefa
        task_data = {
            "task_id": "pattern_123",
            "task_type": "apply_design_pattern",
            "code_context": "def create_product(type):\n    if type == 'A':\n        return ProductA()\n    return ProductB()",
            "pattern": "Factory",
            "language": "python"
        }
        
        # Executar tarefa de forma síncrona para teste
        result = asyncio.run(self.trono_agent.process_task(task_data))
        
        # Verificar resultado
        self.assertEqual(result["task_id"], "pattern_123")
        self.assertEqual(result["agent"], "Trono")
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["task_type"], "apply_design_pattern")
        
        # Verificar que o método foi chamado com os parâmetros corretos
        self.trono_agent._apply_design_pattern.assert_called_once_with(
            task_data["code_context"], task_data["pattern"], task_data["language"]
        )
        
        # Verificar que a métrica foi incrementada
        self.assertEqual(self.trono_agent.architecture_metrics["design_patterns_applied"], 1)

    def test_generate_documentation(self):
        """Testa geração de documentação técnica"""
        # Configurar mock para retornar uma resposta simulada
        doc_result = {
            "documentation": "# Documentação\n## Classe Example\nEsta classe implementa...",
            "format": "markdown",
            "completeness": "alta"
        }
        self.trono_agent._generate_documentation = AsyncMock(return_value=doc_result)
        
        # Criar e executar tarefa
        task_data = {
            "task_id": "doc_123",
            "task_type": "generate_documentation",
            "code_context": "class Example:\n    def __init__(self):\n        pass\n    def method(self):\n        return 'result'",
            "language": "python"
        }
        
        # Executar tarefa de forma síncrona para teste
        result = asyncio.run(self.trono_agent.process_task(task_data))
        
        # Verificar resultado
        self.assertEqual(result["task_id"], "doc_123")
        self.assertEqual(result["agent"], "Trono")
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["task_type"], "generate_documentation")
        
        # Verificar que o método foi chamado com os parâmetros corretos
        self.trono_agent._generate_documentation.assert_called_once_with(
            task_data["code_context"], task_data["language"]
        )
        
        # Verificar que a métrica foi incrementada
        self.assertEqual(self.trono_agent.architecture_metrics["documentation_generated"], 1)

    def test_optimize_code(self):
        """Testa otimização de código"""
        # Configurar mock para retornar uma resposta simulada
        optimize_result = {
            "optimized_code": "def calculate(x, y):\n    return x * y",
            "improvements": ["Removida variável temporária", "Simplificada expressão"],
            "performance_impact": "médio",
            "full_response": "Resposta completa simulada"
        }
        self.trono_agent._optimize_code = AsyncMock(return_value=optimize_result)
        
        # Criar e executar tarefa
        task_data = {
            "task_id": "optimize_123",
            "task_type": "optimize_code",
            "code_context": "def calculate(x, y):\n    result = 0\n    result = x * y\n    return result",
            "language": "python"
        }
        
        # Executar tarefa de forma síncrona para teste
        result = asyncio.run(self.trono_agent.process_task(task_data))
        
        # Verificar resultado
        self.assertEqual(result["task_id"], "optimize_123")
        self.assertEqual(result["agent"], "Trono")
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["task_type"], "optimize_code")
        
        # Verificar que o método foi chamado com os parâmetros corretos
        self.trono_agent._optimize_code.assert_called_once_with(
            task_data["code_context"], task_data["language"]
        )
        
        # Verificar que a métrica foi incrementada
        self.assertEqual(self.trono_agent.architecture_metrics["code_optimizations"], 1)

    def test_fallback_to_code_agent(self):
        """Testa fallback para CodeAgent quando o tipo de tarefa não é específico"""
        # Configurar mock para o método do CodeAgent
        generate_result = {
            "code": "def example(): return True",
            "explanation": "Função de exemplo"
        }
        self.trono_agent._generate_code = AsyncMock(return_value=generate_result)
        
        # Criar e executar tarefa com tipo não específico do TronoAgent
        task_data = {
            "task_id": "fallback_123",
            "task_type": "code_generation",  # Tipo do CodeAgent, não específico do TronoAgent
            "prompt": "Crie uma função de exemplo",
            "language": "python"
        }
        
        # Executar tarefa de forma síncrona para teste
        result = asyncio.run(self.trono_agent.process_task(task_data))
        
        # Verificar resultado
        self.assertEqual(result["task_id"], "fallback_123")
        self.assertEqual(result["agent"], "Trono")
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["task_type"], "code_generation")

    def test_get_status(self):
        """Testa obtenção do status do agente"""
        # Obter status
        status = self.trono_agent.get_status()
        
        # Verificar campos específicos do TronoAgent
        self.assertIn('design_patterns', status)
        self.assertIn('architecture_metrics', status)
        
        # Verificar campos herdados do CodeAgent
        self.assertIn('supported_languages', status)
        self.assertIn('code_metrics', status)


if __name__ == "__main__":
    unittest.main()