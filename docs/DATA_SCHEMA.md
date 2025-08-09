# Data Schema - Serah Definitiva

## 🗄️ Schema Completo dos Bancos de Dados

### **🏛️ Admin Database: `serah_system.db`**

```sql
-- ===============================================
-- SISTEMA DE PERFORMANCE E ORQUESTRAÇÃO
-- ===============================================

-- Métricas de performance dos agentes
CREATE TABLE agent_performance (
    agent_id TEXT PRIMARY KEY,
    agent_name TEXT NOT NULL,
    total_tasks INTEGER DEFAULT 0,
    successful_tasks INTEGER DEFAULT 0,
    failed_tasks INTEGER DEFAULT 0,
    avg_response_time REAL DEFAULT 0.0,
    min_response_time REAL DEFAULT 0.0,
    max_response_time REAL DEFAULT 0.0,
    total_processing_time REAL DEFAULT 0.0,
    success_rate REAL DEFAULT 1.0,
    load_score REAL DEFAULT 0.0,
    specialization TEXT,
    priority_level INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT TRUE,
    last_execution TEXT,
    last_updated TEXT DEFAULT (datetime('now')),
    created_at TEXT DEFAULT (datetime('now'))
);

-- Logs de orquestração do Serafim
CREATE TABLE orchestration_logs (
    plan_id TEXT PRIMARY KEY,
    execution_id TEXT,
    user_input TEXT,
    input_analysis TEXT, -- JSON com análise da solicitação
    primary_agents TEXT, -- JSON array
    secondary_agents TEXT, -- JSON array
    execution_sequence TEXT, -- JSON com sequência detalhada
    validation_criteria TEXT, -- JSON
    priority INTEGER DEFAULT 3,
    estimated_duration REAL,
    actual_duration REAL,
    success_rate REAL,
    total_agents_used INTEGER,
    complexity_score REAL,
    user_satisfaction REAL, -- Para feedback futuro
    lessons_learned TEXT, -- JSON
    timestamp TEXT DEFAULT (datetime('now'))
);

-- Configurações globais do sistema
CREATE TABLE system_config (
    config_key TEXT PRIMARY KEY,
    config_value TEXT,
    config_type TEXT DEFAULT 'string', -- string, int, float, boolean, json
    description TEXT,
    is_user_configurable BOOLEAN DEFAULT FALSE,
    last_modified TEXT DEFAULT (datetime('now'))
);

-- Estatísticas de uso do sistema
CREATE TABLE system_stats (
    stat_date TEXT,
    stat_key TEXT,
    stat_value REAL,
    metadata TEXT, -- JSON adicional
    PRIMARY KEY (stat_date, stat_key)
);

-- Cache de validações do sistema
CREATE TABLE component_validations (
    component_name TEXT,
    validation_type TEXT,
    is_valid BOOLEAN,
    error_message TEXT,
    last_validated TEXT DEFAULT (datetime('now')),
    PRIMARY KEY (component_name, validation_type)
);

-- Índices para otimização
CREATE INDEX idx_agent_performance_active ON agent_performance(is_active, load_score);
CREATE INDEX idx_orchestration_timestamp ON orchestration_logs(timestamp);
CREATE INDEX idx_orchestration_success ON orchestration_logs(success_rate);
CREATE INDEX idx_system_stats_date ON system_stats(stat_date);
```

### **🧠 User Database: `user_knowledge.db`**

```sql
-- ===============================================
-- SISTEMA DE CONHECIMENTO PESSOAL
-- ===============================================

-- Base de conhecimento vetorial pessoal
CREATE TABLE personal_knowledge (
    knowledge_id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    content_hash TEXT UNIQUE, -- Para evitar duplicação
    embedding TEXT, -- JSON array do embedding
    domain TEXT, -- mathematics, programming, english, etc.
    subdomain TEXT, -- calculus, python, grammar, etc.
    topic TEXT, -- derivatives, functions, tenses, etc.
    knowledge_type TEXT, -- concept, example, exercise, explanation
    source TEXT, -- user_input, agent_generated, external
    source_agent TEXT, -- qual agente criou/processou
    difficulty_level TEXT DEFAULT 'intermediate', -- basic, intermediate, advanced
    mastery_level REAL DEFAULT 0.5, -- 0.0 a 1.0
    confidence_score REAL DEFAULT 0.8,
    review_count INTEGER DEFAULT 0,
    last_reviewed TEXT,
    next_review_date TEXT,
    retention_score REAL DEFAULT 1.0, -- Curva de esquecimento
    is_favorite BOOLEAN DEFAULT FALSE,
    tags TEXT, -- JSON array
    metadata TEXT, -- JSON com dados extras
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

-- Progresso de aprendizado por domínio
CREATE TABLE learning_progress (
    progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT DEFAULT 'default_user',
    domain TEXT NOT NULL,
    subdomain TEXT,
    topic TEXT,
    current_level REAL DEFAULT 0.0, -- 0.0 a 1.0
    target_level REAL DEFAULT 1.0,
    study_hours REAL DEFAULT 0.0,
    exercises_completed INTEGER DEFAULT 0,
    exercises_correct INTEGER DEFAULT 0,
    concepts_mastered INTEGER DEFAULT 0,
    concepts_total INTEGER DEFAULT 0,
    difficulty_preference TEXT DEFAULT 'adaptive',
    learning_style TEXT, -- visual, auditory, kinesthetic, mixed
    pace_preference TEXT DEFAULT 'normal', -- slow, normal, fast
    last_studied TEXT,
    study_streak INTEGER DEFAULT 0,
    best_streak INTEGER DEFAULT 0,
    motivation_level REAL DEFAULT 0.8,
    notes TEXT, -- Observações pessoais
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now')),
    UNIQUE(user_id, domain, subdomain, topic)
);

-- Preferências de aprendizado personalizadas
CREATE TABLE user_preferences (
    preference_key TEXT PRIMARY KEY,
    preference_value TEXT,
    preference_type TEXT DEFAULT 'string',
    category TEXT, -- learning, ui, behavior, notifications
    description TEXT,
    is_system_managed BOOLEAN DEFAULT FALSE,
    last_modified TEXT DEFAULT (datetime('now'))
);

-- Histórico de interações para análise
CREATE TABLE interaction_history (
    interaction_id TEXT PRIMARY KEY,
    user_input TEXT,
    processed_input TEXT, -- Input normalizado
    agent_responses TEXT, -- JSON com respostas de cada agente
    final_response TEXT,
    user_satisfaction REAL, -- 0.0 a 1.0
    response_time REAL,
    agents_involved TEXT, -- JSON array
    learning_domains_detected TEXT, -- JSON array
    knowledge_applied TEXT, -- IDs de conhecimento usado
    knowledge_created TEXT, -- IDs de conhecimento criado
    complexity_level REAL,
    was_helpful BOOLEAN,
    user_feedback TEXT,
    session_id TEXT,
    metadata TEXT, -- JSON
    timestamp TEXT DEFAULT (datetime('now'))
);

-- Planos de estudo personalizados
CREATE TABLE study_plans (
    plan_id TEXT PRIMARY KEY,
    plan_name TEXT,
    domain TEXT,
    subdomain TEXT,
    target_level REAL,
    estimated_duration_hours REAL,
    sessions TEXT, -- JSON array com sessões planejadas
    current_session INTEGER DEFAULT 0,
    completion_percentage REAL DEFAULT 0.0,
    created_by_agent TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    start_date TEXT,
    target_completion_date TEXT,
    actual_completion_date TEXT,
    notes TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

-- Recursos de aprendizado recomendados
CREATE TABLE learning_resources (
    resource_id TEXT PRIMARY KEY,
    resource_name TEXT,
    resource_type TEXT, -- video, article, book, course, exercise
    resource_url TEXT,
    domain TEXT,
    subdomain TEXT,
    difficulty_level TEXT,
    quality_rating REAL,
    estimated_time_minutes INTEGER,
    is_free BOOLEAN DEFAULT TRUE,
    language TEXT DEFAULT 'pt',
    recommended_by_agent TEXT,
    user_rating REAL,
    completion_status TEXT DEFAULT 'not_started', -- not_started, in_progress, completed
    notes TEXT,
    tags TEXT, -- JSON array
    created_at TEXT DEFAULT (datetime('now'))
);

-- Metas de aprendizado
CREATE TABLE learning_goals (
    goal_id TEXT PRIMARY KEY,
    goal_title TEXT,
    goal_description TEXT,
    domain TEXT,
    target_date TEXT,
    priority INTEGER DEFAULT 3, -- 1=baixa, 3=média, 5=alta
    current_progress REAL DEFAULT 0.0,
    success_criteria TEXT, -- JSON
    is_completed BOOLEAN DEFAULT FALSE,
    completion_date TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

-- Índices para otimização
CREATE INDEX idx_personal_knowledge_domain ON personal_knowledge(domain, subdomain);
CREATE INDEX idx_personal_knowledge_mastery ON personal_knowledge(mastery_level);
CREATE INDEX idx_personal_knowledge_review ON personal_knowledge(next_review_date);
CREATE INDEX idx_learning_progress_domain ON learning_progress(domain, current_level);
CREATE INDEX idx_interaction_timestamp ON interaction_history(timestamp);
CREATE INDEX idx_interaction_satisfaction ON interaction_history(user_satisfaction);
CREATE INDEX idx_study_plans_active ON study_plans(is_active, domain);
CREATE INDEX idx_learning_goals_priority ON learning_goals(priority, is_completed);

-- Triggers para manter consistência
CREATE TRIGGER update_personal_knowledge_timestamp 
    AFTER UPDATE ON personal_knowledge
    BEGIN
        UPDATE personal_knowledge SET updated_at = datetime('now') WHERE knowledge_id = NEW.knowledge_id;
    END;

CREATE TRIGGER update_learning_progress_timestamp 
    AFTER UPDATE ON learning_progress
    BEGIN
        UPDATE learning_progress SET updated_at = datetime('now') WHERE progress_id = NEW.progress_id;
    END;
```

## 🔗 Conexões ChromaDB

### **Admin ChromaDB Collections**
```python
# Collection para métricas de sistema
collection_system_metrics = client.get_or_create_collection(
    name="system_performance_vectors",
    metadata={"description": "Embeddings para análise de performance"}
)

# Collection para logs de orquestração
collection_orchestration = client.get_or_create_collection(
    name="orchestration_patterns",
    metadata={"description": "Padrões de orquestração bem-sucedidos"}
)
```

### **User ChromaDB Collections**
```python
# Collection principal de conhecimento pessoal
collection_user_knowledge = client.get_or_create_collection(
    name="personal_knowledge_vectors",
    metadata={"description": "Base de conhecimento vetorial do usuário"}
)

# Collection para contexto de conversações
collection_conversations = client.get_or_create_collection(
    name="conversation_context",
    metadata={"description": "Contexto de conversações para recuperação"}
)
```

## 📊 Views e Consultas Úteis

### **Admin Database Views**
```sql
-- View para dashboard de agentes
CREATE VIEW agent_dashboard AS
SELECT 
    agent_id,
    agent_name,
    total_tasks,
    ROUND(success_rate * 100, 2) as success_percentage,
    ROUND(avg_response_time, 3) as avg_response_seconds,
    specialization,
    CASE 
        WHEN is_active THEN 'Ativo' 
        ELSE 'Inativo' 
    END as status
FROM agent_performance
ORDER BY load_score ASC;

-- View para análise de orquestração
CREATE VIEW orchestration_analysis AS
SELECT 
    DATE(timestamp) as date,
    COUNT(*) as total_orchestrations,
    AVG(success_rate) as avg_success_rate,
    AVG(actual_duration) as avg_duration,
    AVG(complexity_score) as avg_complexity
FROM orchestration_logs
GROUP BY DATE(timestamp)
ORDER BY date DESC;
```

### **User Database Views**
```sql
-- View para dashboard de aprendizado
CREATE VIEW learning_dashboard AS
SELECT 
    domain,
    COUNT(*) as total_concepts,
    AVG(mastery_level) as avg_mastery,
    SUM(CASE WHEN mastery_level >= 0.8 THEN 1 ELSE 0 END) as mastered_concepts,
    MAX(last_reviewed) as last_activity
FROM personal_knowledge
GROUP BY domain
ORDER BY avg_mastery DESC;

-- View para progresso geral
CREATE VIEW progress_overview AS
SELECT 
    domain,
    subdomain,
    current_level,
    target_level,
    study_hours,
    ROUND((exercises_correct * 1.0 / NULLIF(exercises_completed, 0)) * 100, 1) as accuracy_percentage,
    study_streak,
    last_studied
FROM learning_progress
WHERE current_level < target_level
ORDER BY current_level DESC;
```

Este schema completo oferece uma base sólida para o sistema Serah, permitindo rastreamento detalhado de performance, aprendizado personalizado e otimização contínua.
