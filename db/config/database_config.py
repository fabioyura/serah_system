from typing import Dict, Any
import yaml
import os

class DatabaseConfig:
    def __init__(self, config_path: str = None):
        self.config_path = config_path or os.path.join(
            os.path.dirname(__file__), 
            'database.yml'
        )
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Carrega configurações do arquivo YAML"""
        if not os.path.exists(self.config_path):
            return self._create_default_config()
        
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)

    def _create_default_config(self) -> Dict[str, Any]:
        """Cria configuração padrão"""
        config = {
            'admin_db': {
                'url': os.getenv("DATABASE_URL", "sqlite+aiosqlite:///serah_system.db"),
                'echo': True,
                'pool_size': 5,
                'max_overflow': 10
            },
            'user_db': {
                'url': 'sqlite+aiosqlite:///user_knowledge.db',
                'echo': True,
                'pool_size': 5,
                'max_overflow': 10
            },
            'chroma_db': {
                'persist_directory': './chroma_storage',
                'collection_names': [
                    'system_performance_vectors',
                    'orchestration_patterns',
                    'personal_knowledge_vectors',
                    'conversation_context'
                ]
            }
        }
        
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, 'w') as f:
            yaml.safe_dump(config, f)
        
        return config

    def get_admin_db_config(self) -> Dict[str, Any]:
        """Retorna configurações do Admin DB"""
        return self.config.get('admin_db', {})

    def get_user_db_config(self) -> Dict[str, Any]:
        """Retorna configurações do User DB"""
        return self.config.get('user_db', {})

    def get_chroma_config(self) -> Dict[str, Any]:
        """Retorna configurações do ChromaDB"""
        return self.config.get('chroma_db', {})
