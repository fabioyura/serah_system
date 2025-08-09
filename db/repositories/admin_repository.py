from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime
from loguru import logger

from .base_repository import BaseRepository
from ..models.admin import (
    AgentPerformance,
    OrchestrationLog,
    SystemConfig,
    SystemStats,
    ComponentValidation
)

class AdminRepository(BaseRepository):
    def __init__(self, session: AsyncSession):
        super().__init__(session)

    # AgentPerformance Methods
    async def get_agent_performance(self, agent_id: str) -> Optional[AgentPerformance]:
        """Busca performance de um agente específico"""
        return await self.get_by_id(AgentPerformance, agent_id)

    async def update_agent_metrics(self, agent_id: str, metrics: dict) -> AgentPerformance:
        """Atualiza métricas de um agente"""
        metrics['last_updated'] = datetime.now().isoformat()
        agent = await self.get_agent_performance(agent_id)
        if agent:
            return await self.update(AgentPerformance, agent_id, metrics)
        metrics['agent_id'] = agent_id
        return await self.add(AgentPerformance(**metrics))

    async def get_active_agents(self) -> List[AgentPerformance]:
        """Retorna todos os agentes ativos"""
        try:
            result = await self.session.execute(
                select(AgentPerformance).filter_by(is_active=True)
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Erro ao buscar agentes ativos: {e}")
            raise

    # OrchestrationLog Methods
    async def log_orchestration(self, log_data: dict) -> OrchestrationLog:
        """Registra um log de orquestração"""
        try:
            log = OrchestrationLog(**log_data)
            return await self.add(log)
        except Exception as e:
            logger.error(f"Erro ao registrar log de orquestração: {e}")
            raise

    async def get_recent_orchestrations(self, limit: int = 10) -> List[OrchestrationLog]:
        """Retorna logs de orquestração recentes"""
        try:
            result = await self.session.execute(
                select(OrchestrationLog)
                .order_by(OrchestrationLog.timestamp.desc())
                .limit(limit)
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Erro ao buscar logs recentes: {e}")
            raise

    # SystemConfig Methods
    async def get_config(self, key: str) -> Optional[SystemConfig]:
        """Busca uma configuração do sistema"""
        return await self.get_by_id(SystemConfig, key)

    async def set_config(self, key: str, value: str, config_type: str = 'string',
                        description: str = None) -> SystemConfig:
        """Define ou atualiza uma configuração do sistema"""
        try:
            config = await self.get_config(key)
            if config:
                return await self.update(SystemConfig, key, {
                    'config_value': value,
                    'config_type': config_type,
                    'description': description,
                    'last_modified': datetime.now().isoformat()
                })
            return await self.add(SystemConfig(
                config_key=key,
                config_value=value,
                config_type=config_type,
                description=description
            ))
        except Exception as e:
            logger.error(f"Erro ao definir configuração: {e}")
            raise

    # SystemStats Methods
    async def record_stat(self, stat_key: str, stat_value: float,
                         metadata: dict = None) -> SystemStats:
        """Registra uma estatística do sistema"""
        try:
            today = datetime.now().date().isoformat()
            stat = SystemStats(
                stat_date=today,
                stat_key=stat_key,
                stat_value=stat_value,
                metadata=metadata
            )
            return await self.add(stat)
        except Exception as e:
            logger.error(f"Erro ao registrar estatística: {e}")
            raise

    # ComponentValidation Methods
    async def validate_component(self, component_name: str, validation_type: str,
                               is_valid: bool, error_message: str = None) -> ComponentValidation:
        """Registra validação de um componente"""
        try:
            validation = ComponentValidation(
                component_name=component_name,
                validation_type=validation_type,
                is_valid=is_valid,
                error_message=error_message,
                last_validated=datetime.now().isoformat()
            )
            return await self.add(validation)
        except Exception as e:
            logger.error(f"Erro ao registrar validação: {e}")
            raise
