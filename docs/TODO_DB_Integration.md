# TODO: Integração de Bancos de Dados no Sistema Serah

## Status Atual
- Esquema de dados completo definido em `DATA_SCHEMA.md`
- Arquitetura multi-tenant definida em `DATABASE_ARCHITECTURE.md`
- Necessidade de implementação prática

## Plano de Ação

### 1. Implementação da Estrutura Base (Alta Prioridade)
- [x] Criar classe `DatabaseManager` seguindo a arquitetura multi-tenant:
  ```python
  class DatabaseManager:
      def __init__(self):
          self.admin_db = None  # serah_system.db
          self.user_db = None   # user_knowledge.db
          self.chroma_client = None
  ```
- [x] Implementar migrations usando os schemas de `DATA_SCHEMA.md`:
  - [x] Configuração do sistema de migrations
  - [x] Estrutura base para Admin e User DB
  - [ ] ChromaDB collections
- [x] Implementar health checks para cada DB
- [x] Criar modelos SQLAlchemy para Admin e User DB

✅ Criada estrutura base de diretórios
✅ Implementado DatabaseManager com Singleton
✅ Criado sistema de configuração (database.yml)
✅ Implementado health check básico

### 2. ChromaDB e Vetores (Alta Prioridade)

#### 2.1 Collections Base
- [ ] Implementar collections fundamentais:
  - [ ] system_performance_vectors (métricas e padrões do sistema)
  - [ ] orchestration_patterns (padrões de orquestração bem-sucedidos)
  - [ ] personal_knowledge_vectors (base de conhecimento do usuário)
  - [ ] conversation_context (histórico de conversas)

#### 2.2 Casos de Uso Específicos
- [ ] Memória e Contexto:
  ```python
  class ContextManager:
      async def store_conversation(self, conversation: dict):
          # Vetoriza e armazena conversa
      
      async def find_similar_contexts(self, current_context: str):
          # Busca contextos similares
  ```

- [ ] Aprendizado Personalizado:
  ```python
  class LearningVectorizer:
      async def store_knowledge(self, content: str, domain: str):
          # Vetoriza e armazena conhecimento
      
      async def find_related_concepts(self, concept: str):
          # Busca conceitos relacionados
  ```

- [ ] Otimização de Orquestração:
  ```python
  class OrchestrationOptimizer:
      async def store_pattern(self, pattern: dict):
          # Armazena padrão de sucesso
      
      async def find_similar_patterns(self, situation: str):
          # Busca padrões similares
  ```

#### 2.3 Funcionalidades Avançadas
- [ ] Análise de Sentimentos:
  - [ ] Vetorização de feedback do usuário
  - [ ] Identificação de padrões de satisfação

- [ ] Clusterização e Tópicos:
  - [ ] Agrupamento automático de tipos de perguntas
  - [ ] Identificação de domínios de conhecimento

- [ ] Sistema de Recomendação:
  - [ ] Recomendação de recursos por similaridade
  - [ ] Identificação de gaps de conhecimento

#### 2.4 Infraestrutura
- [ ] Implementar gestão de embeddings
- [ ] Configurar backups automáticos
- [ ] Implementar cache de queries frequentes

### 3. Implementação do User Database (Alta Prioridade)
- [ ] Implementar models SQLAlchemy baseados no schema:
  ```python
  class PersonalKnowledge(Base):
      __tablename__ = 'personal_knowledge'
      # Schema do DATA_SCHEMA.md
  
  class LearningProgress(Base):
      __tablename__ = 'learning_progress'
      # Schema do DATA_SCHEMA.md
  ```
- [ ] Implementar as views definidas:
  - [ ] learning_dashboard
  - [ ] progress_overview

### 4. AdminDB (Média Prioridade)
- [ ] Definir esquema completo
- [ ] Implementar sistema de logs
- [ ] Criar dashboard de métricas
- [ ] Adicionar gerenciamento de permissões
- [ ] Implementar auditoria de operações

### 5. Integração com Pipeline (Alta Prioridade)
- [ ] Criar interfaces padronizadas para cada DB
- [ ] Implementar eventos para sincronização
- [ ] Adicionar sistema de fila para operações pesadas
- [ ] Desenvolver middleware de cache
- [ ] Implementar circuit breaker pattern

### 6. Integração com Agentes (Alta Prioridade)
- [x] Criar camada de abstração para acesso dos agentes aos DBs
  - [x] AdminRepository para Serafim e AgentManager
  - [x] UserRepository para Querubim e outros agentes
  - [x] ChromaRepository para busca semântica
- [ ] Implementar sistema de permissões por agente
- [ ] Adicionar rate limiting
- [ ] Desenvolver sistema de logging específico
- [ ] Criar métricas de uso por agente

### 7. Segurança e Performance (Alta Prioridade)
- [ ] Implementar encryption at rest
- [ ] Adicionar connection pooling
- [ ] Criar índices otimizados
- [ ] Implementar query caching
- [ ] Adicionar monitoramento de performance

### 8. Testes (Alta Prioridade)
- [ ] Criar suite de testes para cada DB
- [ ] Implementar testes de integração
- [ ] Adicionar testes de performance
- [ ] Criar ambientes de teste isolados
- [ ] Implementar mocks para testes unitários

### 9. Documentação (Média Prioridade)
- [ ] Documentar esquema de cada DB
- [ ] Criar guias de migração
- [ ] Documentar APIs de acesso
- [ ] Adicionar exemplos de uso
- [ ] Criar documentação de troubleshooting

## Estrutura de Arquivos Proposta
```
db/
├── core/
│   ├── __init__.py
│   ├── database_manager.py
│   ├── connection_pool.py
│   └── base_repository.py
├── migrations/
│   ├── versions/
│   └── env.py
├── repositories/
│   ├── user_repository.py
│   ├── chroma_repository.py
│   └── admin_repository.py
├── models/
│   ├── user.py
│   ├── interaction.py
│   └── settings.py
└── config/
    ├── database.yml
    └── migrations.yml
```

## Próximos Passos Imediatos
1. Criar `DatabaseManager` como ponto central de gestão
2. Implementar migrations básicas para cada DB
3. Estabelecer conexão real com ChromaDB
4. Migrar UserDB para ORM
5. Implementar testes básicos

## Métricas de Sucesso
- [ ] 100% dos DBs com migrations implementadas
- [ ] Cobertura de testes > 80%
- [ ] Tempo de resposta < 100ms para operações comuns
- [ ] Zero perda de dados em falhas
- [ ] Monitoramento completo implementado
