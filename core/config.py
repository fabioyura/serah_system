# core/config.py
import os
import sys
import platform
from pathlib import Path
from typing import Dict, Any, Optional
from loguru import logger


class SerahConfig:
    """Configuração centralizada e avançada do sistema Serah"""

    def __init__(self):
        # Diretório base do projeto
        self.BASE_DIR = Path(__file__).parent.parent
        self._create_directories()

        # Configurações dos modelos
        self._setup_model_paths()

        # Configurações do sistema
        self._setup_system_configs()

        # Validar e reportar configurações
        self._validation_results = self._validate_config()

    def _create_directories(self):
        """Cria diretórios necessários do sistema"""
        required_dirs = [
            "logs", "data", "backups", "models", "cache", "temp"
        ]

        for dir_name in required_dirs:
            directory = self.BASE_DIR / dir_name
            directory.mkdir(parents=True, exist_ok=True)

    def _setup_model_paths(self):
        """Configura caminhos dos modelos com fallbacks inteligentes"""
        # Configurações base dos modelos
        model_configs = {
            'deepseek': {
                'local_path': self.BASE_DIR / "models" / "deepseek-ai--deepseek-coder-1.3b-instruct" / "snapshots" / "e063262dac8366fc1f28a4da0ff3c50ea66259ca",
                'hf_name': 'deepseek-ai/deepseek-coder-1.3b-instruct',
                'env_var': 'DEEPSEEK_MODEL_PATH'
            },
            'gpt_oss': {
                'local_path': Path("C:/work/projects/Python/gpt-oss-20b/original"),
                'hf_name': 'microsoft/DialoGPT-large',
                'env_var': 'GPT_OSS_MODEL_PATH'
            }
        }

        # Determinar caminhos finais
        self.DEEPSEEK_MODEL_PATH = self._resolve_model_path(model_configs['deepseek'])
        self.GPT_OSS_20B_MODEL_PATH = self._resolve_model_path(model_configs['gpt_oss'])

    def _resolve_model_path(self, model_config: Dict[str, Any]) -> str:
        """Resolve caminho do modelo com prioridades: ENV -> Local -> HuggingFace"""
        # 1. Tentar variável de ambiente
        env_path = os.getenv(model_config['env_var'])
        if env_path and Path(env_path).exists():
            return env_path

        # 2. Tentar caminho local
        local_path = model_config['local_path']
        if local_path.exists():
            return str(local_path)

        # 3. Usar nome do HuggingFace (download automático)
        return model_config['hf_name']

    def _setup_system_configs(self):
        """Configura todas as configurações do sistema"""

        # Configurações de logging
        self.LOGGING_CONFIG = {
            'log_file': str(self.BASE_DIR / "logs" / "serah_system.log"),
            'rotation': "10 MB",
            'compression': "zip",
            'level': "INFO",
            'format': '{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}'
        }

        # Configurações de memória
        self.MEMORY_CONFIG = {
            'db_path': str(self.BASE_DIR / "data" / "serah_memory.db"),
            'backup_path': str(self.BASE_DIR / "backups"),
            'max_short_term_memories': 1000,
            'max_conversation_length': 50,
            'backup_interval_hours': 24,
            'connection_timeout': 30.0,
            'enable_wal_mode': True
        }

        # Configurações base dos agentes
        self.AGENT_BASE_CONFIG = {
            'default_timeout_seconds': 30,
            'max_retries': 3,
            'learning_enabled': True,
            'async_execution': True,
            'performance_monitoring': True
        }

        # Configurações específicas por agente
        self.AGENT_CONFIGS = {
            'anjo': {
                'max_concurrent_tasks': 10,
                'priority_level': 1,
                'specialization': 'general_interface',
                'can_learn': True,
                'can_execute_commands': True,
                'can_access_files': True,
                'can_use_llm': True,
                'can_use_tools': True
            },
            'querubim': {
                'max_concurrent_tasks': 5,
                'priority_level': 4,
                'specialization': 'knowledge_learning',
                'can_learn': True,
                'can_execute_commands': False,
                'can_access_files': True,
                'can_use_llm': True,
                'can_use_tools': True
            },
            'trono': {
                'max_concurrent_tasks': 3,
                'priority_level': 5,
                'specialization': 'code_architecture',
                'can_learn': True,
                'can_execute_commands': True,
                'can_access_files': True,
                'can_use_llm': True,
                'can_use_tools': True
            },
            'serafim': {
                'max_concurrent_tasks': 15,
                'priority_level': 5,
                'specialization': 'orchestration',
                'can_learn': True,
                'can_execute_commands': True,
                'can_access_files': True,
                'can_use_llm': True,
                'can_use_tools': True
            }
        }

        # Configurações da GUI
        self.GUI_CONFIG = {
            'theme': 'dark',
            'window_size': (1000, 700),
            'font_family': 'Consolas',
            'font_size': 10,
            'update_interval_ms': 100,
            'enable_animations': True,
            'save_window_state': True
        }

        # Configurações do ML Pipeline
        self.ML_CONFIG = {
            'cache_enabled': True,
            'max_cache_size': 1000,
            'cache_ttl_seconds': 3600,
            'embedding_model': 'sentence-transformers/all-MiniLM-L6-v2',
            'default_max_tokens': 150,
            'default_temperature': 0.7,
            'enable_gpu': True,
            'batch_processing': False
        }

        # Configurações de desenvolvimento
        self.DEV_CONFIG = {
            'debug_mode': os.getenv('DEBUG', '').lower() == 'true',
            'testing_mode': os.getenv('TESTING', '').lower() == '1',
            'verbose_logging': os.getenv('VERBOSE', '').lower() == 'true',
            'disable_model_loading': os.getenv('NO_MODELS', '').lower() == 'true'
        }

    def _validate_config(self) -> Dict[str, bool]:
        """Valida todas as configurações do sistema"""
        validation_results = {}

        # Validar diretórios
        validation_results['directories'] = all(
            (self.BASE_DIR / dirname).exists()
            for dirname in ['logs', 'data', 'models', 'cache']
        )

        # Validar modelos
        validation_results['deepseek_model'] = (
            Path(self.DEEPSEEK_MODEL_PATH).exists()
            if not self.DEEPSEEK_MODEL_PATH.startswith('deepseek-ai/')
            else True  # HF model, will be downloaded
        )

        validation_results['gpt_oss_model'] = (
            Path(self.GPT_OSS_20B_MODEL_PATH).exists()
            if not self.GPT_OSS_20B_MODEL_PATH.startswith('microsoft/')
            else True  # HF model, will be downloaded
        )

        # Validar banco de dados
        db_dir = Path(self.MEMORY_CONFIG['db_path']).parent
        validation_results['database_directory'] = db_dir.exists()

        # Reportar problemas encontrados
        self._report_validation_issues(validation_results)

        return validation_results

    def _report_validation_issues(self, results: Dict[str, bool]):
        """Reporta problemas de validação encontrados"""
        if not results.get('deepseek_model', True):
            print(f"⚠️  Modelo DeepSeek não encontrado: {self.DEEPSEEK_MODEL_PATH}")
            print("   Será baixado automaticamente do HuggingFace na primeira execução")

        if not results.get('gpt_oss_model', True):
            print(f"⚠️  Modelo GPT-OSS não encontrado: {self.GPT_OSS_20B_MODEL_PATH}")
            print("   Funcionará com modelo padrão do HuggingFace")

        if not results.get('directories', True):
            print("⚠️  Alguns diretórios necessários não foram criados")

    # Métodos públicos para acesso às configurações

    def get_agent_config(self, agent_name: str) -> Dict[str, Any]:
        """Retorna configuração completa de um agente específico"""
        if agent_name not in self.AGENT_CONFIGS:
            raise ValueError(f"Agente '{agent_name}' não encontrado nas configurações")

        # Combinar configurações base com específicas
        config = self.AGENT_BASE_CONFIG.copy()
        config.update(self.AGENT_CONFIGS[agent_name])

        return config

    def get_model_path(self, model_name: str) -> Optional[str]:
        """Retorna caminho de um modelo específico"""
        model_paths = {
            'deepseek': self.DEEPSEEK_MODEL_PATH,
            'gpt_oss': self.GPT_OSS_20B_MODEL_PATH
        }
        return model_paths.get(model_name.lower())

    def is_model_available(self, model_name: str) -> bool:
        """Verifica se um modelo está disponível"""
        return self._validation_results.get(f'{model_name}_model', False)

    def get_environment_info(self) -> Dict[str, Any]:
        """Retorna informações completas do ambiente"""
        return {
            'system': {
                'python_version': sys.version,
                'platform': platform.platform(),
                'architecture': platform.architecture()[0],
                'processor': platform.processor()
            },
            'paths': {
                'base_directory': str(self.BASE_DIR),
                'logs_directory': str(self.BASE_DIR / "logs"),
                'data_directory': str(self.BASE_DIR / "data"),
                'models_directory': str(self.BASE_DIR / "models")
            },
            'models': {
                'deepseek_path': self.DEEPSEEK_MODEL_PATH,
                'gpt_oss_path': self.GPT_OSS_20B_MODEL_PATH
            },
            'validation': self._validation_results,
            'development': self.DEV_CONFIG
        }

    def get_database_url(self) -> str:
        """Retorna URL de conexão do banco de dados"""
        return f"sqlite:///{self.MEMORY_CONFIG['db_path']}"

    def is_debug_mode(self) -> bool:
        """Verifica se está em modo debug"""
        return self.DEV_CONFIG['debug_mode']

    def is_testing_mode(self) -> bool:
        """Verifica se está em modo de teste"""
        return self.DEV_CONFIG['testing_mode']

    def should_load_models(self) -> bool:
        """Verifica se deve carregar modelos"""
        return not self.DEV_CONFIG['disable_model_loading']

    def __repr__(self) -> str:
        """Representação da configuração"""
        return f"SerahConfig(base_dir='{self.BASE_DIR}', models_available={sum(self._validation_results.values())})"


# Instância global - Singleton
_config_instance = None


def get_config() -> SerahConfig:
    """Retorna instância única da configuração"""
    global _config_instance
    if _config_instance is None:
        _config_instance = SerahConfig()
    return _config_instance


# Para compatibilidade com código existente
config = get_config()
DEEPSEEK_MODEL_PATH = config.DEEPSEEK_MODEL_PATH