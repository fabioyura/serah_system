# Arquitetura de Banco de Dados - Serah Definitiva

## 🎯 Visão Geral

A nova arquitetura de DB foi desenhada para suportar uma estrutura **multi-tenant**, com separação clara entre dados do sistema e do usuário. Esta abordagem garante:
- **Privacidade**: Dados do usuário são isolados
- **Performance**: Otimizações específicas para cada tipo de dado
- **Escalabilidade**: Facilidade para adicionar novos usuários e métricas
- **Modularidade**: Cada componente do DB pode ser gerenciado independentemente

## 🗄️ Estrutura Multi-Tenant

### **1. 🏛️ Admin Database (`serah_system.db`)**
- **Propósito**: Armazenar dados operacionais, de performance e de configuração do sistema
- **Gerenciado por**: **Serafim** e **AgentManager**
- **Conteúdo**:
  - Métricas de performance dos agentes
  - Logs de orquestração
  - Configurações globais
  - Histórico de validações

### **2. 🧠 User Database (`user_knowledge.db`)**
- **Propósito**: Armazenar todo conhecimento pessoal do usuário
- **Gerenciado por**: **Querubim** e agentes especializados
- **Conteúdo**:
  - Base de conhecimento pessoal (vetorial)
  - Preferências de aprendizado
  - Progresso em áreas de estudo
  - Histórico de interações

## 🔗 Diagrama de Conexão

```mermaid
graph TD
    subgraph SERAFIM - Orchestrator
        A[Orchestration] --> B{Admin DB}
    end
    
    subgraph AGENT_MANAGER
        C[Agent Performance] --> B
    end
    
    subgraph QUERUBIM - Knowledge Guardian
        D[Personal Knowledge] --> E{User DB}
    end
    
    subgraph AGENTES ESPECIALIZADOS
        F[Learning/Interaction Data] --> E
    end
    
    B --> |System Tuning| A
    E --> |Personalized Context| D
```

## 📊 Data Schema Detalhado

### **Admin Database (`serah_system.db`)**

#### **Tabelas Principais:**

1.  **`agent_performance`**: Métricas de performance por agente
    - `agent_id` (TEXT, PK)
    - `total_tasks` (INTEGER)
    - `successful_tasks` (INTEGER)
    - `avg_response_time` (REAL)
    - `last_updated` (TEXT)

2.  **`orchestration_logs`**: Histórico de planos de orquestração
    - `plan_id` (TEXT, PK)
    - `primary_agents` (TEXT)
    - `execution_sequence` (TEXT)
    - `success_rate` (REAL)
    - `timestamp` (TEXT)

3.  **`system_config`**: Configurações globais do sistema
    - `config_key` (TEXT, PK)
    - `config_value` (TEXT)

### **User Database (`user_knowledge.db`)**

#### **Tabelas Principais:**

1.  **`personal_knowledge`**: Base de conhecimento vetorial
    - `knowledge_id` (TEXT, PK)
    - `content` (TEXT)
    - `embedding` (TEXT)
    - `domain` (TEXT)
    - `mastery_level` (REAL)

2.  **`learning_progress`**: Progresso em áreas de estudo
    - `progress_id` (INTEGER, PK)
    - `domain` (TEXT)
    - `subdomain` (TEXT)
    - `current_level` (REAL)
    - `last_studied` (TEXT)

3.  **`user_preferences`**: Preferências de aprendizado
    - `preference_key` (TEXT, PK)
    - `preference_value` (TEXT)

## 🛠️ Integração com a Arquitetura Angelical

### **🕊️ Serafim (Orquestrador)**
- **Leitura**: `system_config` para otimizar planos
- **Escrita**: `orchestration_logs` para registrar decisões

### **👥 AgentManager**
- **Leitura/Escrita**: `agent_performance` para balanceamento de carga

### **👁️ Querubim (Guardião do Conhecimento)**
- **Leitura/Escrita**:
  - `personal_knowledge` para consolidar aprendizado
  - `learning_progress` para acompanhar evolução
  - `user_preferences` para personalizar estratégias

### **🏛️ Agentes Especializados (Trono, Virtude, Potestade)**
- **Leitura**: `personal_knowledge` para contexto
- **Escrita**: Novos `personal_knowledge` com aprendizados específicos

## 🚀 Exemplo de Fluxo Integrado

**Usuário**: "Me explique derivadas em Python"

1.  **Serafim**:
    - **Lê** `system_config` para ver se há otimizações para Python
    - **Cria plano**: `[Querubim, Trono]`
    - **Escreve** em `orchestration_logs`

2.  **AgentManager**:
    - **Lê** `agent_performance` para escolher a melhor instância de Trono

3.  **Querubim**:
    - **Lê** `learning_progress` para ver nível de Python do usuário
    - **Lê** `personal_knowledge` por conhecimento relacionado
    - **Cria estratégia** de aprendizado

4.  **Trono**:
    - **Gera código** de exemplo para derivadas
    - **Escreve** o exemplo como um novo `personal_knowledge`

5.  **Serafim (Síntese)**:
    - Combina explicação do Querubim com código do Trono
    - Gera resposta final

6.  **Pós-Execução**:
    - **AgentManager** atualiza `agent_performance`
    - **Querubim** atualiza `learning_progress`

Esta nova arquitetura oferece a **flexibilidade e robustez** necessárias para um sistema de IA verdadeiramente personalizado e em constante evolução.
