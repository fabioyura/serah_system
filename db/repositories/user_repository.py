from typing import Optional, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime
from loguru import logger

from .base_repository import BaseRepository
from ..models.user import (
    PersonalKnowledge,
    LearningProgress,
    UserPreferences,
    InteractionHistory,
    StudyPlan,
    LearningResource,
    LearningGoal
)

class UserRepository(BaseRepository):
    def __init__(self, session: AsyncSession):
        super().__init__(session)

    # PersonalKnowledge Methods
    async def add_knowledge(self, knowledge_data: Dict) -> PersonalKnowledge:
        """Adiciona novo conhecimento"""
        try:
            knowledge = PersonalKnowledge(**knowledge_data)
            return await self.add(knowledge)
        except Exception as e:
            logger.error(f"Erro ao adicionar conhecimento: {e}")
            raise

    async def get_knowledge_by_domain(self, domain: str) -> List[PersonalKnowledge]:
        """Busca conhecimento por domínio"""
        try:
            result = await self.session.execute(
                select(PersonalKnowledge)
                .filter_by(domain=domain)
                .order_by(PersonalKnowledge.mastery_level.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Erro ao buscar conhecimento por domínio: {e}")
            raise

    # LearningProgress Methods
    async def get_progress(self, user_id: str, domain: str,
                          subdomain: str = None) -> Optional[LearningProgress]:
        """Busca progresso de aprendizado"""
        try:
            query = select(LearningProgress).filter_by(
                user_id=user_id,
                domain=domain
            )
            if subdomain:
                query = query.filter_by(subdomain=subdomain)
            result = await self.session.execute(query)
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Erro ao buscar progresso: {e}")
            raise

    async def update_progress(self, progress_data: Dict) -> LearningProgress:
        """Atualiza progresso de aprendizado"""
        try:
            progress = await self.get_progress(
                progress_data['user_id'],
                progress_data['domain'],
                progress_data.get('subdomain')
            )
            if progress:
                progress_id = progress.progress_id
                progress_data['updated_at'] = datetime.now().isoformat()
                return await self.update(LearningProgress, progress_id, progress_data)
            return await self.add(LearningProgress(**progress_data))
        except Exception as e:
            logger.error(f"Erro ao atualizar progresso: {e}")
            raise

    # UserPreferences Methods
    async def get_preferences(self, category: str = None) -> List[UserPreferences]:
        """Busca preferências do usuário"""
        try:
            query = select(UserPreferences)
            if category:
                query = query.filter_by(category=category)
            result = await self.session.execute(query)
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Erro ao buscar preferências: {e}")
            raise

    # InteractionHistory Methods
    async def log_interaction(self, interaction_data: Dict) -> InteractionHistory:
        """Registra uma nova interação"""
        try:
            interaction = InteractionHistory(**interaction_data)
            return await self.add(interaction)
        except Exception as e:
            logger.error(f"Erro ao registrar interação: {e}")
            raise

    # StudyPlan Methods
    async def get_active_plans(self, user_id: str) -> List[StudyPlan]:
        """Busca planos de estudo ativos"""
        try:
            result = await self.session.execute(
                select(StudyPlan)
                .filter_by(is_active=True)
                .order_by(StudyPlan.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Erro ao buscar planos ativos: {e}")
            raise

    async def create_study_plan(self, plan_data: Dict) -> StudyPlan:
        """Cria novo plano de estudo"""
        try:
            plan = StudyPlan(**plan_data)
            return await self.add(plan)
        except Exception as e:
            logger.error(f"Erro ao criar plano de estudo: {e}")
            raise

    # LearningResource Methods
    async def add_resource(self, resource_data: Dict) -> LearningResource:
        """Adiciona novo recurso de aprendizado"""
        try:
            resource = LearningResource(**resource_data)
            return await self.add(resource)
        except Exception as e:
            logger.error(f"Erro ao adicionar recurso: {e}")
            raise

    async def get_resources_by_domain(self, domain: str,
                                    difficulty: str = None) -> List[LearningResource]:
        """Busca recursos por domínio e dificuldade"""
        try:
            query = select(LearningResource).filter_by(domain=domain)
            if difficulty:
                query = query.filter_by(difficulty_level=difficulty)
            result = await self.session.execute(query)
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Erro ao buscar recursos: {e}")
            raise

    # LearningGoal Methods
    async def get_active_goals(self) -> List[LearningGoal]:
        """Busca metas de aprendizado ativas"""
        try:
            result = await self.session.execute(
                select(LearningGoal)
                .filter_by(is_completed=False)
                .order_by(LearningGoal.priority.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Erro ao buscar metas ativas: {e}")
            raise
