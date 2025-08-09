from typing import Optional
import asyncio
from loguru import logger
import chromadb
from sqlalchemy import text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

logger.add("../logs/serah_system.log", rotation="10 MB", compression="zip", level="INFO")

class DatabaseManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
            
        logger.info("Inicializando DatabaseManager")
        self.admin_db_engine = None
        self.user_db_engine = None
        self.chroma_client = None
        self.admin_session_maker = None
        self.user_session_maker = None
        self._initialized = True

    async def initialize(self):
        """Inicializa todas as conexões com os bancos de dados"""
        try:
            # Inicializa SQLite databases
            self.admin_db_engine = create_async_engine(
                "sqlite+aiosqlite:///serah_system.db",
                echo=True
            )
            self.user_db_engine = create_async_engine(
                "sqlite+aiosqlite:///user_knowledge.db",
                echo=True
            )

            # Cria session makers
            self.admin_session_maker = sessionmaker(
                self.admin_db_engine, class_=AsyncSession, expire_on_commit=False
            )
            self.user_session_maker = sessionmaker(
                self.user_db_engine, class_=AsyncSession, expire_on_commit=False
            )

            # Inicializa ChromaDB
            self.chroma_client = chromadb.Client()

            logger.success("✅ DatabaseManager inicializado com sucesso")
        except Exception as e:
            logger.error(f"❌ Erro ao inicializar DatabaseManager: {e}")
            raise

    async def get_admin_session(self) -> AsyncSession:
        """Retorna uma sessão do banco de dados administrativo"""
        if not self.admin_session_maker:
            raise RuntimeError("DatabaseManager não foi inicializado")
        return self.admin_session_maker()

    async def get_user_session(self) -> AsyncSession:
        """Retorna uma sessão do banco de dados do usuário"""
        if not self.user_session_maker:
            raise RuntimeError("DatabaseManager não foi inicializado")
        return self.user_session_maker()

    async def health_check(self) -> dict:
        """Verifica a saúde de todas as conexões"""
        status = {
            "admin_db": False,
            "user_db": False,
            "chroma_db": False
        }

        try:
            # Verifica Admin DB
            session = await self.get_admin_session()
            async with session.begin():
                await session.execute(text("SELECT 1"))
                status["admin_db"] = True

            # Verifica User DB
            session = await self.get_user_session()
            async with session.begin():
                await session.execute(text("SELECT 1"))
                status["user_db"] = True

            # Verifica ChromaDB
            if self.chroma_client:
                self.chroma_client.heartbeat()
                status["chroma_db"] = True

        except Exception as e:
            logger.error(f"Erro no health check: {e}")

        return status

    async def close(self):
        """Fecha todas as conexões"""
        if self.admin_db_engine:
            await self.admin_db_engine.dispose()
        if self.user_db_engine:
            await self.user_db_engine.dispose()
        # ChromaDB não precisa ser fechado explicitamente

if __name__ == "__main__":
    async def test_database_manager():
        db_manager = DatabaseManager()
        await db_manager.initialize()
        
        health_status = await db_manager.health_check()
        print(f"Status de saúde: {health_status}")
        
        await db_manager.close()

    asyncio.run(test_database_manager())