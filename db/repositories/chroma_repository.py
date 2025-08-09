from typing import Optional, List, Dict
from chromadb import Collection
from loguru import logger

class ChromaRepository:
    def __init__(self, chroma_client):
        self.client = chroma_client
        self.collections: Dict[str, Collection] = {}
        self._initialize_collections()

    def _initialize_collections(self):
        """Inicializa as collections fundamentais"""
        try:
            # Collections do Admin
            self.collections['system_performance'] = self.client.get_or_create_collection(
                name="system_performance_vectors",
                metadata={"description": "Embeddings para análise de performance"}
            )
            
            self.collections['orchestration_patterns'] = self.client.get_or_create_collection(
                name="orchestration_patterns",
                metadata={"description": "Padrões de orquestração bem-sucedidos"}
            )
            
            # Collections do User
            self.collections['personal_knowledge'] = self.client.get_or_create_collection(
                name="personal_knowledge_vectors",
                metadata={"description": "Base de conhecimento vetorial do usuário"}
            )
            
            self.collections['conversation_context'] = self.client.get_or_create_collection(
                name="conversation_context",
                metadata={"description": "Contexto de conversações para recuperação"}
            )
            
            logger.success("✅ Collections ChromaDB inicializadas com sucesso")
        except Exception as e:
            logger.error(f"❌ Erro ao inicializar collections ChromaDB: {e}")
            raise

    async def add_system_performance(self, embedding: List[float], metadata: Dict,
                                   id: str) -> None:
        """Adiciona métricas de performance do sistema"""
        try:
            self.collections['system_performance'].add(
                embeddings=[embedding],
                metadatas=[metadata],
                ids=[id]
            )
        except Exception as e:
            logger.error(f"Erro ao adicionar performance: {e}")
            raise

    async def add_orchestration_pattern(self, embedding: List[float], metadata: Dict,
                                      id: str) -> None:
        """Adiciona padrão de orquestração"""
        try:
            self.collections['orchestration_patterns'].add(
                embeddings=[embedding],
                metadatas=[metadata],
                ids=[id]
            )
        except Exception as e:
            logger.error(f"Erro ao adicionar padrão: {e}")
            raise

    async def add_personal_knowledge(self, embedding: List[float], metadata: Dict,
                                   id: str) -> None:
        """Adiciona conhecimento pessoal"""
        try:
            self.collections['personal_knowledge'].add(
                embeddings=[embedding],
                metadatas=[metadata],
                ids=[id]
            )
        except Exception as e:
            logger.error(f"Erro ao adicionar conhecimento: {e}")
            raise

    async def add_conversation_context(self, embedding: List[float], metadata: Dict,
                                     id: str) -> None:
        """Adiciona contexto de conversação"""
        try:
            self.collections['conversation_context'].add(
                embeddings=[embedding],
                metadatas=[metadata],
                ids=[id]
            )
        except Exception as e:
            logger.error(f"Erro ao adicionar contexto: {e}")
            raise

    async def query_similar_patterns(self, embedding: List[float],
                                   n_results: int = 5) -> List[Dict]:
        """Busca padrões de orquestração similares"""
        try:
            results = self.collections['orchestration_patterns'].query(
                query_embeddings=[embedding],
                n_results=n_results
            )
            return [
                {"id": id, "metadata": metadata, "distance": distance}
                for id, metadata, distance in zip(
                    results['ids'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                )
            ]
        except Exception as e:
            logger.error(f"Erro ao buscar padrões similares: {e}")
            raise

    async def query_similar_knowledge(self, embedding: List[float],
                                    n_results: int = 5) -> List[Dict]:
        """Busca conhecimentos similares"""
        try:
            results = self.collections['personal_knowledge'].query(
                query_embeddings=[embedding],
                n_results=n_results
            )
            return [
                {"id": id, "metadata": metadata, "distance": distance}
                for id, metadata, distance in zip(
                    results['ids'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                )
            ]
        except Exception as e:
            logger.error(f"Erro ao buscar conhecimentos similares: {e}")
            raise

    async def query_similar_contexts(self, embedding: List[float],
                                   n_results: int = 5) -> List[Dict]:
        """Busca contextos de conversação similares"""
        try:
            results = self.collections['conversation_context'].query(
                query_embeddings=[embedding],
                n_results=n_results
            )
            return [
                {"id": id, "metadata": metadata, "distance": distance}
                for id, metadata, distance in zip(
                    results['ids'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                )
            ]
        except Exception as e:
            logger.error(f"Erro ao buscar contextos similares: {e}")
            raise

    def get_collection(self, name: str) -> Optional[Collection]:
        """Retorna uma collection específica"""
        return self.collections.get(name)
