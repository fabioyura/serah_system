from loguru import logger
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from datetime import datetime
import uuid
import logging
import asyncio
logger.add("../logs/serah_system.log", rotation="10 MB", compression="zip", level="INFO")

@dataclass
class AgentCapabilities:
    """Define as capacidades de um agente"""
    can_learn: bool = True
    can_execute_commands: bool = False
    can_access_files: bool = False
    can_use_llm: bool = True
    can_use_tools: bool = False
    specialization: str = "general"
    max_concurrent_tasks: int = 3
    priority_level: int = 1  # 1=baixa, 5=alta


@dataclass
class AgentTask:
    """Representa uma tarefa para o agente"""
    task_id: str
    message: str
    context: List[str]
    user_id: Optional[str]
    priority: int
    timestamp: datetime
    metadata: Dict[str, Any]


@dataclass
class AgentResponse:
    """Resposta do agente"""
    agent_id: str
    task_id: str
    response: str
    confidence: float
    processing_time: float
    success: bool
    learning_applied: bool
    error: Optional[str] = None
    metadata: Dict[str, Any] = None


class BaseAgent(ABC):
    """Agente base modernizado com integração ao MLPipeline"""

    def __init__(self, agent_id: str, agent_name: str, capabilities: AgentCapabilities):
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.capabilities = capabilities

        # Estado do agente
        self.is_active = True
        self.current_tasks: Dict[str, AgentTask] = {}
        self.task_queue: List[AgentTask] = []

        # Estatísticas
        self.execution_count = 0
        self.success_count = 0
        self.total_processing_time = 0.0

        # Histórico de aprendizado
        self.learning_history: List[Dict] = []
        self.performance_metrics: Dict[str, float] = {
            'avg_confidence': 0.7,
            'avg_processing_time': 1.0,
            'success_rate': 1.0
        }

        # Callbacks e integrações
        self.ml_pipeline = None
        self.learning_manager = None
        self.on_task_complete: Optional[Callable] = None

        logger.info(f"Agente {self.agent_name} ({self.agent_id}) inicializado")

    def set_ml_pipeline(self, ml_pipeline):
        """Define o pipeline ML para o agente"""
        self.ml_pipeline = ml_pipeline
        # Registrar callback no pipeline
        if hasattr(ml_pipeline, 'register_agent_callback'):
            ml_pipeline.register_agent_callback(self.agent_id, self._on_pipeline_result)

    def set_learning_manager(self, learning_manager):
        """Define o gerenciador de aprendizado"""
        self.learning_manager = learning_manager

    async def execute_async(self, message: str, context: Dict[str, Any]) -> AgentResponse:
        """Execução assíncrona da tarefa"""
        task = AgentTask(
            task_id=str(uuid.uuid4()),
            message=message,
            context=context.get('history', []),
            user_id=context.get('user_id'),
            priority=context.get('priority', 1),
            timestamp=datetime.now(),
            metadata=context
        )

        return await self._process_task_async(task)

    def execute(self, message: str, context: Dict[str, Any]) -> str:
        """Execução síncrona (compatibilidade)"""
        try:
            # Executar de forma assíncrona e aguardar resultado
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            response = loop.run_until_complete(self.execute_async(message, context))
            loop.close()

            return response.response if response.success else f"Erro: {response.error}"
        except Exception as e:
            logger.error(f"Erro na execução síncrona do agente {self.agent_id}: {e}")
            return f"Erro interno do agente: {str(e)}"

    async def _process_task_async(self, task: AgentTask) -> AgentResponse:
        """Processa uma tarefa de forma assíncrona"""
        start_time = datetime.now()

        # Verificar se agente está ativo
        if not self.is_active:
            return AgentResponse(
                agent_id=self.agent_id,
                task_id=task.task_id,
                response="Agente não está ativo",
                confidence=0.0,
                processing_time=0.0,
                success=False,
                learning_applied=False,
                error="Agent inactive"
            )

        # Verificar capacidade de processamento
        if len(self.current_tasks) >= self.capabilities.max_concurrent_tasks:
            self.task_queue.append(task)
            return AgentResponse(
                agent_id=self.agent_id,
                task_id=task.task_id,
                response="Tarefa adicionada à fila",
                confidence=0.0,
                processing_time=0.0,
                success=False,
                learning_applied=False,
                error="Task queued - agent busy"
            )

        # Adicionar à lista de tarefas atuais
        self.current_tasks[task.task_id] = task

        try:
            # Usar pipeline ML se disponível
            pipeline_result = None
            if self.ml_pipeline:
                pipeline_result = await self.ml_pipeline.process_message_async(
                    task.message,
                    task.context,
                    self.agent_id,
                    task.user_id
                )

            # Processar tarefa específica do agente
            agent_result = await self._process_agent_specific_task(task, pipeline_result)

            # Aplicar aprendizado se habilitado
            learning_applied = False
            if self.capabilities.can_learn and self.learning_manager:
                learning_applied = await self._apply_learning(task, agent_result, pipeline_result)

            # Calcular métricas
            processing_time = (datetime.now() - start_time).total_seconds()

            # Criar resposta
            response = AgentResponse(
                agent_id=self.agent_id,
                task_id=task.task_id,
                response=agent_result.get('response', 'Processado com sucesso'),
                confidence=agent_result.get('confidence', 0.7),
                processing_time=processing_time,
                success=True,
                learning_applied=learning_applied,
                metadata={
                    'pipeline_used': pipeline_result is not None,
                    'agent_specific_data': agent_result.get('metadata', {})
                }
            )

            # Atualizar estatísticas
            self._update_statistics(response)

            return response

        except Exception as e:
            logger.error(f"Erro no processamento da tarefa {task.task_id}: {e}")

            processing_time = (datetime.now() - start_time).total_seconds()

            return AgentResponse(
                agent_id=self.agent_id,
                task_id=task.task_id,
                response=f"Erro no processamento: {str(e)}",
                confidence=0.0,
                processing_time=processing_time,
                success=False,
                learning_applied=False,
                error=str(e)
            )

        finally:
            # Remover da lista de tarefas atuais
            if task.task_id in self.current_tasks:
                del self.current_tasks[task.task_id]

            # Processar próxima tarefa da fila se houver
            if self.task_queue:
                next_task = self.task_queue.pop(0)
                asyncio.create_task(self._process_task_async(next_task))

    @abstractmethod
    async def _process_agent_specific_task(self, task: AgentTask, pipeline_result=None) -> Dict[str, Any]:
        """Processa tarefa específica do agente - deve ser implementado pelas subclasses"""
        pass

    async def _apply_learning(self, task: AgentTask, agent_result: Dict, pipeline_result=None) -> bool:
        """Aplica aprendizado baseado na tarefa executada"""
        try:
            if not self.learning_manager:
                return False

            interaction_data = {
                'task': {
                    'message': task.message,
                    'context': task.context,
                    'user_id': task.user_id,
                    'timestamp': task.timestamp.isoformat()
                },
                'agent_result': agent_result,
                'pipeline_result': pipeline_result.__dict__ if pipeline_result else None,
                'agent_capabilities': self.capabilities.__dict__
            }

            learning_result = self.learning_manager.learn_from_agent_interaction(
                self.agent_id,
                interaction_data
            )

            if learning_result:
                self.learning_history.append({
                    'timestamp': datetime.now().isoformat(),
                    'task_id': task.task_id,
                    'learning_result': learning_result
                })

                return True

        except Exception as e:
            logger.error(f"Erro no aprendizado do agente {self.agent_id}: {e}")

        return False

    def _on_pipeline_result(self, pipeline_result):
        """Callback chamado quando pipeline processa resultado"""
        # Pode ser usado para ajustar comportamento baseado em resultados do pipeline
        pass

    def _update_statistics(self, response: AgentResponse):
        """Atualiza estatísticas do agente"""
        self.execution_count += 1
        if response.success:
            self.success_count += 1

        self.total_processing_time += response.processing_time

        # Atualizar métricas médias
        self.performance_metrics['success_rate'] = self.success_count / self.execution_count
        self.performance_metrics['avg_processing_time'] = self.total_processing_time / self.execution_count

        # Atualizar confiança média (média móvel)
        current_avg = self.performance_metrics['avg_confidence']
        self.performance_metrics['avg_confidence'] = (current_avg * 0.9) + (response.confidence * 0.1)

    def get_status(self) -> Dict[str, Any]:
        """Retorna status detalhado do agente"""
        return {
            'agent_id': self.agent_id,
            'agent_name': self.agent_name,
            'is_active': self.is_active,
            'capabilities': self.capabilities.__dict__,
            'current_tasks_count': len(self.current_tasks),
            'queued_tasks_count': len(self.task_queue),
            'execution_count': self.execution_count,
            'success_count': self.success_count,
            'performance_metrics': self.performance_metrics,
            'learning_history_size': len(self.learning_history),
            'integrations': {
                'ml_pipeline': self.ml_pipeline is not None,
                'learning_manager': self.learning_manager is not None
            }
        }

    def get_learning_insights(self) -> Dict[str, Any]:
        """Retorna insights de aprendizado do agente"""
        if not self.learning_history:
            return {'total_learning_sessions': 0, 'insights': []}

        recent_learning = self.learning_history[-10:]  # Últimas 10 sessões

        return {
            'total_learning_sessions': len(self.learning_history),
            'recent_sessions': len(recent_learning),
            'insights': recent_learning,
            'learning_enabled': self.capabilities.can_learn
        }

    def activate(self):
        """Ativa o agente"""
        self.is_active = True
        logger.info(f"Agente {self.agent_name} ativado")

    def deactivate(self):
        """Desativa o agente"""
        self.is_active = False
        # Limpar tarefas atuais
        self.current_tasks.clear()
        self.task_queue.clear()
        logger.info(f"Agente {self.agent_name} desativado")

    def reset_statistics(self):
        """Reseta estatísticas do agente"""
        self.execution_count = 0
        self.success_count = 0
        self.total_processing_time = 0.0
        self.performance_metrics = {
            'avg_confidence': 0.7,
            'avg_processing_time': 1.0,
            'success_rate': 1.0
        }
        logger.info(f"Estatísticas do agente {self.agent_name} resetadas")
