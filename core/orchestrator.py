#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Serah Definitiva - Serafim (Orquestrador Principal)
Hierarquia angelical integrada ao sistema existente
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
from agents.serafim import Serafim
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SerafimOrchestrationPlan:
    """Plano de orquestração criado pelo Serafim"""
    task_id: str
    primary_agents: List[str]
    secondary_agents: List[str]
    execution_sequence: List[Dict[str, Any]]
    priority: int
    estimated_duration: float
    user_context: Dict[str, Any]


class HeavenOrchestrator:
    """
    SERAFIM - O Orquestrador Supremo da Hierarquia Angelical
    Coordena todos os agentes especializados baseado na hierarquia bíblica
    """

    def __init__(self, ml_pipeline=None):
        # Usar Serafim como gerenciador central de agentes
        self.serafim = Serafim(ml_pipeline)
        self.workflow_state = {}

        # Hierarquia angelical definida
        self.angelic_hierarchy = {
            # Primeira Esfera - Contemplação de Deus
            'serafim': 'orchestration',  # Coordenação suprema
            'querubim': 'knowledge_learning',  # Guardião do conhecimento
            'trono': 'code_architecture',  # Arquiteto de código

            # Segunda Esfera - Governadores
            'dominacao': 'file_system',  # Gestor de arquivos e sistema
            'virtude': 'language_learning',  # Facilitador de idiomas
            'potestade': 'mathematics',  # Analista matemático

            # Terceira Esfera - Mensageiros e Executores
            'principado': 'psychological_support',  # Mentor psicológico
            'arcanjo': 'task_execution',  # Executor de tarefas
            'anjo': 'general_interface'  # Assistente geral
        }

        # Contexto global para aprendizado
        self.global_context = {
            'user_preferences': {},
            'learning_patterns': {},
            'interaction_history': [],
            'system_performance': {}
        }

        logger.info("🕊️ SERAFIM (Orquestrador Supremo) inicializado com hierarquia angelical")
        print("🕊️ SERAFIM - Orquestrador Supremo da Hierarquia Angelical inicializado.")

    def coordinate_response(self, user_input: str, context: Dict[str, Any]) -> str:
        """
        Coordena resposta usando o Serafim e pipeline ML como núcleo.

        Args:
            user_input: The user's input message
            context: Additional context information

        Returns:
            str: The coordinated response
        """
        try:
            # 1. Criar plano de execução
            plan = self.create_execution_plan(user_input, context)

            # 2. Executar através do Serafim
            results = self.execute_plan(plan)

            # 3. Aprender com a execução
            self.learn_from_execution(plan, results)

            # 4. Sintetizar resposta final
            return self.synthesize_response(results)

        except Exception as e:
            logger.error(f"Erro na orquestração: {e}")
            return "Desculpe, ocorreu um erro interno na orquestração."

    def create_execution_plan(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Cria plano de execução baseado na análise do input"""
        # Obter recomendações do Serafim
        recommended_agents = self.serafim.get_agent_recommendations(user_input)

        plan = {
            'user_input': user_input,
            'context': context,
            'required_agents': recommended_agents,
            'primary_agent': recommended_agents[0] if recommended_agents else 'anjo_agent',
            'priority': context.get('priority', 'normal'),
            'execution_id': f"exec_{hash(user_input) % 10000}",
            'timestamp': datetime.now()
        }

        logger.debug(f"Plano criado: agente primário {plan['primary_agent']}")
        return plan

    def execute_plan(self, plan: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Executa o plano usando o Serafim"""
        results = []
        primary_agent = plan['primary_agent']

        try:
            # Executar agente primário
            response = self.serafim.execute_agent(
                primary_agent,
                plan['user_input'],
                plan['context']
            )

            results.append({
                'agent': primary_agent,
                'result': response,
                'success': True,
                'primary': True
            })

            logger.info(f"Execução bem-sucedida com agente {primary_agent}")

        except Exception as e:
            logger.error(f"Erro na execução do agente {primary_agent}: {e}")

            # Tentar agente de fallback
            try:
                fallback_response = self.serafim.execute_agent(
                    'anjo_agent',
                    plan['user_input'],
                    plan['context']
                )

                results.append({
                    'agent': 'anjo_agent',
                    'result': fallback_response,
                    'success': True,
                    'fallback': True
                })

            except Exception as fallback_error:
                results.append({
                    'agent': primary_agent,
                    'result': f"Erro: {str(e)}",
                    'success': False,
                    'error': str(e)
                })

        return results

    def learn_from_execution(self, plan: Dict[str, Any], results: List[Dict[str, Any]]):
        """Aprende com os resultados da execução"""
        execution_id = plan['execution_id']

        # Calcular taxa de sucesso
        successful_results = [r for r in results if r['success']]
        success_rate = len(successful_results) / len(results) if results else 0.0

        # Armazenar dados de execução
        self.workflow_state[execution_id] = {
            'plan': plan,
            'results': results,
            'success_rate': success_rate,
            'timestamp': datetime.now(),
            'primary_agent': plan['primary_agent']
        }

        # Atualizar contexto global
        self.global_context['interaction_history'].append({
            'execution_id': execution_id,
            'user_input': plan['user_input'][:100],  # Primeiros 100 chars
            'success_rate': success_rate,
            'primary_agent': plan['primary_agent']
        })

        # Limpar histórico antigo (manter apenas últimas 100 execuções)
        if len(self.workflow_state) > 100:
            oldest_keys = sorted(self.workflow_state.keys())[:10]
            for key in oldest_keys:
                del self.workflow_state[key]

        # Limitar histórico de interações
        if len(self.global_context['interaction_history']) > 1000:
            self.global_context['interaction_history'] = \
                self.global_context['interaction_history'][-500:]

    def synthesize_response(self, results: List[Dict[str, Any]]) -> str:
        """Sintetiza resposta final dos resultados"""
        if not results:
            return "Desculpe, não consegui processar sua solicitação."

        # Filtrar resultados bem-sucedidos
        successful_results = [r for r in results if r['success']]

        if not successful_results:
            return "Houve um problema ao processar sua solicitação. Tente novamente."

        # Se há apenas um resultado bem-sucedido, retorná-lo
        if len(successful_results) == 1:
            result = successful_results[0]
            response = result['result']

            # Adicionar informação sobre fallback se necessário
            if result.get('fallback'):
                response += "\n\n(Resposta gerada pelo agente de fallback)"

            return response

        # Combinar múltiplos resultados
        combined = "Baseado na análise de múltiplos agentes:\n\n"
        for i, result in enumerate(successful_results, 1):
            agent_name = result['agent'].replace('_agent', '').title()
            combined += f"{i}. **{agent_name}**: {result['result']}\n\n"

        return combined.strip()

    def get_orchestrator_status(self) -> Dict[str, Any]:
        """Retorna status do orquestrador"""
        return {
            'active_executions': len(self.workflow_state),
            'serafim_status': self.serafim.get_status(),
            'recent_success_rate': self._calculate_recent_success_rate(),
            'total_interactions': len(self.global_context['interaction_history']),
            'angelic_hierarchy': self.angelic_hierarchy
        }

    def _calculate_recent_success_rate(self) -> float:
        """Calcula taxa de sucesso das execuções recentes"""
        if not self.workflow_state:
            return 0.0

        recent_executions = list(self.workflow_state.values())[-10:]  # Últimas 10 execuções
        if not recent_executions:
            return 0.0

        total_success_rate = sum(exec['success_rate'] for exec in recent_executions)
        return total_success_rate / len(recent_executions)

    # Métodos de compatibilidade com a interface antiga
    @property
    def agent_manager(self):
        """Propriedade para compatibilidade - retorna o Serafim"""
        return self.serafim
