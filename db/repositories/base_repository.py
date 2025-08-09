from typing import TypeVar, Type, Optional, List, Any, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete
from loguru import logger

T = TypeVar('T')

class BaseRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, entity: T) -> T:
        """Adiciona uma nova entidade"""
        try:
            self.session.add(entity)
            await self.session.commit()
            await self.session.refresh(entity)
            return entity
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Erro ao adicionar entidade: {e}")
            raise

    async def get_by_id(self, model: Type[T], id_value: Any) -> Optional[T]:
        """Busca uma entidade pelo ID"""
        try:
            result = await self.session.execute(
                select(model).filter_by(id=id_value)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Erro ao buscar entidade por ID: {e}")
            raise

    async def get_all(self, model: Type[T]) -> List[T]:
        """Retorna todas as entidades do modelo"""
        try:
            result = await self.session.execute(select(model))
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Erro ao buscar todas as entidades: {e}")
            raise

    async def update(self, model: Type[T], id_value: Any, values: Dict[str, Any]) -> Optional[T]:
        """Atualiza uma entidade"""
        try:
            await self.session.execute(
                update(model)
                .where(model.id == id_value)
                .values(**values)
            )
            await self.session.commit()
            return await self.get_by_id(model, id_value)
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Erro ao atualizar entidade: {e}")
            raise

    async def delete(self, model: Type[T], id_value: Any) -> bool:
        """Remove uma entidade"""
        try:
            result = await self.session.execute(
                delete(model).where(model.id == id_value)
            )
            await self.session.commit()
            return result.rowcount > 0
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Erro ao deletar entidade: {e}")
            raise

    async def exists(self, model: Type[T], **kwargs) -> bool:
        """Verifica se existe uma entidade com os critérios especificados"""
        try:
            result = await self.session.execute(
                select(model).filter_by(**kwargs)
            )
            return result.first() is not None
        except Exception as e:
            logger.error(f"Erro ao verificar existência de entidade: {e}")
            raise
