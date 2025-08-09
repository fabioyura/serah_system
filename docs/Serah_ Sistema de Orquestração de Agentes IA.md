# Serah: Sistema de Orquestração de Agentes IA

Serah é um sistema de IA avançada, multi-agente, modular e escalável, projetado para ser um assistente pessoal inteligente, capaz de aprender, orquestrar tarefas e evoluir com o usuário. O sistema é orientado por uma hierarquia angelical de agentes especialistas, cada um com responsabilidades bem definidas, e um pipeline de ML moderno para processamento, roteamento e aprendizado contínuo.

## Arquitetura Geral

### 1. Núcleo de Processamento
- **Pipeline ML (`core/ml_components/ml_pipeline.py`)**: Processamento assíncrono, cache inteligente, análise de qualidade, roteamento de tarefas, geração de respostas via LLM local, aprendizado incremental e monitoramento de performance. Integra embeddings, busca semântica, avaliação de qualidade e recomendação de agentes.
- **Serafim (`agents/serafim.py`)**: Orquestrador central do sistema, responsável por registrar, ativar, balancear e rotear tarefas entre agentes especializados. Toda a orquestração e ciclo de vida dos agentes passa pelo Serafim.

### 2. Gerenciamento de Agentes (`agents/`)
- **BaseAgent**: Classe abstrata com integração ao pipeline ML, estatísticas, histórico de aprendizado e métodos assíncronos.
- **Agentes Específicos**:
    - **Semnome (CodeAgent)**: Especialista em arquitetura, análise e geração de código.
    - **Querubim**: Guardião do conhecimento, aprendizado e consolidação de saberes.
    - **Anjo (GeneralAgent)**: Interface principal, análise de intenção e redirecionamento.
    - **Outros agentes (Dominação, Virtude, Potestade, Principado, Arcanjo)**: Planejados para especializações futuras.

### 3. Banco de Dados Multi-Tenant (`db/`)
- **Admin DB**: Métricas de agentes, logs de orquestração, configs globais.
- **User DB**: Conhecimento pessoal vetorial, progresso de aprendizado, preferências.
- **ChromaDB**: Armazenamento vetorial de conhecimento e contexto de conversas.

### 4. Memória e Integrações
- **MemoryManager**: Gerencia memória de curto e longo prazo, persistência e consolidação.
- **APIManager**: Integração com APIs externas e LLMs locais.

## Configuração do Ambiente

Para configurar o ambiente de desenvolvimento, siga os passos abaixo:

1. Crie um ambiente virtual:
   ```bash
   python3 -m venv venv
   ```
2. Ative o ambiente virtual:
   ```bash
   source venv/bin/activate
   ```
3. Instale as dependências (a ser especificado no `requirements.txt`):
   ```bash
   pip install -r requirements.txt
   ```

## Uso

Detalhes sobre como usar o sistema Serah serão adicionados aqui à medida que o desenvolvimento avança.



## Como Executar os Testes de Integração

Para executar os testes de integração e verificar o funcionamento básico do sistema Serah, siga os passos abaixo:

1. Certifique-se de que todas as dependências listadas em `requirements.txt` estão instaladas.
2. Navegue até o diretório `serah_system` no seu terminal.
3. Execute o seguinte comando:
   ```bash
   export PYTHONPATH=$PYTHONPATH:$(pwd) && python3 test_integration.py
   ```

**Nota sobre o modelo DeepSeek:**
O sistema está configurado para integrar um modelo DeepSeek local. No arquivo `serah_system/deepseek_integration.py`, o caminho para o modelo (`"path/to/your/deepseek-model"`) é um placeholder. Para que a integração com o modelo DeepSeek funcione de fato, você precisará substituir este placeholder pelo caminho real do seu modelo DeepSeek baixado. Os testes de integração atuais simulam a resposta do DeepSeek para permitir a validação da arquitetura sem a necessidade de um modelo grande instalado.


