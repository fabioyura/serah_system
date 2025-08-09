from pathlib import Path
from alembic import command
from alembic.config import Config
from loguru import logger

def run_migrations():
    """Executa as migrations pendentes para todos os bancos de dados"""
    try:
        # Configuração para Admin DB
        admin_config = Config()
        admin_config.set_main_option("script_location", "migrations/admin")
        admin_config.set_main_option("sqlalchemy.url", "sqlite+aiosqlite:///serah_system.db")
        
        # Configuração para User DB
        user_config = Config()
        user_config.set_main_option("script_location", "migrations/user")
        user_config.set_main_option("sqlalchemy.url", "sqlite+aiosqlite:///user_knowledge.db")
        
        # Executa migrations do Admin DB
        logger.info("Executando migrations do Admin DB...")
        command.upgrade(admin_config, "head")
        
        # Executa migrations do User DB
        logger.info("Executando migrations do User DB...")
        command.upgrade(user_config, "head")
        
        logger.success("✅ Todas as migrations foram executadas com sucesso")
    except Exception as e:
        logger.error(f"❌ Erro ao executar migrations: {e}")
        raise

def create_migration(name: str, db_type: str):
    """Cria uma nova migration para o banco de dados especificado"""
    try:
        if db_type not in ["admin", "user"]:
            raise ValueError("db_type deve ser 'admin' ou 'user'")
        
        config = Config()
        config.set_main_option("script_location", f"migrations/{db_type}")
        
        if db_type == "admin":
            config.set_main_option("sqlalchemy.url", "sqlite+aiosqlite:///serah_system.db")
        else:
            config.set_main_option("sqlalchemy.url", "sqlite+aiosqlite:///user_knowledge.db")
        
        # Cria diretório de migrations se não existir
        migrations_dir = Path(__file__).parent.parent / "migrations" / db_type
        migrations_dir.mkdir(parents=True, exist_ok=True)
        
        # Cria a migration
        command.revision(config, autogenerate=True, message=name)
        logger.success(f"✅ Migration '{name}' criada para {db_type} DB")
    except Exception as e:
        logger.error(f"❌ Erro ao criar migration: {e}")
        raise

if __name__ == "__main__":
    # Exemplo de uso
    # create_migration("initial_schema", "admin")
    # create_migration("initial_schema", "user")
    # run_migrations()
