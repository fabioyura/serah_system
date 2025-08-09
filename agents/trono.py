from typing import Dict, Any, List, Optional
from loguru import logger
import asyncio
import re

from agents.base_agent import BaseAgent, AgentCapabilities, AgentTask
from agents.code_agent import CodeAgent
from core.ml_pipeline import ML_Pipeline

logger.add("../logs/serah_system.log", rotation="10 MB", compression="zip", level="INFO")


class TronoAgent(CodeAgent):
    """Trono - Arquiteto de Código e Especialista em Desenvolvimento
    
    Este agente é uma especialização do CodeAgent, focado em:
    - Arquitetura de software e design patterns
    - Análise e refatoração de código
    - Geração de código baseado em descrições
    - Documentação técnica e boas práticas
    - Integração com ferramentas de desenvolvimento
    """

    def __init__(self, ml_pipeline=None):
        # Inicializa com o nome "Trono" e passa o pipeline ML
        capabilities = AgentCapabilities(
            can_learn=True,
            can_execute_commands=True,
            can_access_files=True,
            can_use_llm=True,
            can_use_tools=True,
            specialization="code_architecture",
            max_concurrent_tasks=3,
            priority_level=5  # Alta prioridade para tarefas de código
        )
        
        # Inicializa o CodeAgent base passando o nome, ml_pipeline e capabilities
        super().__init__(name="Trono", ml_pipeline=ml_pipeline, capabilities=capabilities)
        
        # Define o atributo name
        self.name = "Trono"
        
        # Métricas específicas para arquitetura
        self.architecture_metrics = {
            "design_patterns_applied": 0,
            "architecture_reviews": 0,
            "code_optimizations": 0,
            "documentation_generated": 0
        }
        
        # Biblioteca de design patterns
        self.design_patterns = {
            "creational": ["Factory", "Abstract Factory", "Builder", "Prototype", "Singleton"],
            "structural": ["Adapter", "Bridge", "Composite", "Decorator", "Facade", "Flyweight", "Proxy"],
            "behavioral": ["Chain of Responsibility", "Command", "Interpreter", "Iterator", "Mediator", 
                          "Memento", "Observer", "State", "Strategy", "Template Method", "Visitor"]
        }
        
        logger.info(f"🏗️ {self.name} inicializado - Arquiteto de Código e Especialista em Desenvolvimento")
    
    async def process_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Processa uma tarefa relacionada a arquitetura de código."""
        task_id = task_data.get("task_id")
        task_type = task_data.get("task_type", "code_generation")
        
        # Verificar se é uma tarefa específica de arquitetura
        if task_type == "architecture_review":
            result = await self._review_architecture(task_data.get("code_context", ""), 
                                                  task_data.get("language", "python"))
            self.architecture_metrics["architecture_reviews"] += 1
        
        elif task_type == "apply_design_pattern":
            result = await self._apply_design_pattern(task_data.get("code_context", ""),
                                                   task_data.get("pattern", ""),
                                                   task_data.get("language", "python"))
            self.architecture_metrics["design_patterns_applied"] += 1
        
        elif task_type == "generate_documentation":
            result = await self._generate_documentation(task_data.get("code_context", ""),
                                                     task_data.get("language", "python"))
            self.architecture_metrics["documentation_generated"] += 1
        
        elif task_type == "optimize_code":
            result = await self._optimize_code(task_data.get("code_context", ""),
                                            task_data.get("language", "python"))
            self.architecture_metrics["code_optimizations"] += 1
        
        else:
            # Usar a implementação base do CodeAgent para outros tipos de tarefas
            return await super().process_task(task_data)
        
        response = {
            "task_id": task_id,
            "agent": self.name,
            "status": "completed",
            "result": result,
            "language": task_data.get("language", "python"),
            "task_type": task_type
        }
        
        await self.update_stats(True)
        await self.add_learning_entry({
            "task_id": task_id, 
            "type": task_type, 
            "language": task_data.get("language", "python"),
            "success": True
        })
        
        logger.info(f"TronoAgent concluiu a tarefa {task_id}.")
        return response
    
    async def _review_architecture(self, code: str, language: str) -> Dict[str, Any]:
        """Analisa a arquitetura de código e fornece recomendações."""
        if not self.ml_pipeline:
            # Simulação se não houver pipeline ML
            await asyncio.sleep(0.5)
            return {
                "architecture_quality": "média",
                "design_patterns": ["Singleton detectado", "Factory sugerido"],
                "recommendations": ["Recomendação simulada 1", "Recomendação simulada 2"],
                "code_quality": "boa"
            }
        
        # Formatar o prompt para o modelo DeepSeek
        formatted_prompt = f"""### Instruction:
        Analise a arquitetura do seguinte código em {language} e forneça uma avaliação detalhada:
        
        ```{language}
        {code}
        ```
        
        Forneça:
        1. Qualidade geral da arquitetura (baixa, média, alta)
        2. Design patterns identificados ou sugeridos
        3. Recomendações de melhoria arquitetural
        4. Avaliação da qualidade do código (baixa, média, alta)
        
        ### Response:
        """
        
        # Chamar o modelo DeepSeek através do pipeline ML
        task_data = {
            "task_id": f"arch_review_{hash(code) % 10000}",
            "prompt": formatted_prompt,
            "llm_name": "deepseek"
        }
        
        result = await self.ml_pipeline.process_task(task_data)
        review_text = result.get("output", "Não foi possível analisar a arquitetura do código")
        
        # Processar o texto da revisão para extrair informações estruturadas
        architecture_quality = re.findall(r"Qualidade geral da arquitetura:?\s*(baixa|média|alta)", review_text, re.IGNORECASE)
        design_patterns = re.findall(r"Design patterns:?\s*(.+?)(?=Recomendações|Avaliação|$)", review_text, re.DOTALL)
        recommendations = re.findall(r"Recomendações:?\s*(.+?)(?=Qualidade|Design patterns|Avaliação|$)", review_text, re.DOTALL)
        code_quality = re.findall(r"Avaliação da qualidade do código:?\s*(baixa|média|alta)", review_text, re.IGNORECASE)
        
        # Extrair itens de listas
        design_patterns_list = self._extract_list_items(design_patterns[0] if design_patterns else "")
        recommendations_list = self._extract_list_items(recommendations[0] if recommendations else "")
        
        return {
            "architecture_quality": architecture_quality[0].lower() if architecture_quality else "média",
            "design_patterns": design_patterns_list,
            "recommendations": recommendations_list,
            "code_quality": code_quality[0].lower() if code_quality else "média",
            "full_review": review_text
        }
    
    async def _apply_design_pattern(self, code: str, pattern: str, language: str) -> Dict[str, Any]:
        """Aplica um design pattern específico ao código."""
        if not self.ml_pipeline:
            # Simulação se não houver pipeline ML
            await asyncio.sleep(0.5)
            return {
                "refactored_code": f"# Código com {pattern} aplicado\ndef pattern_example():\n    pass",
                "pattern_explanation": f"Explicação simulada do pattern {pattern}",
                "changes": ["Mudança simulada 1", "Mudança simulada 2"]
            }
        
        # Verificar se o pattern é válido
        all_patterns = []
        for category in self.design_patterns.values():
            all_patterns.extend(category)
        
        if pattern not in all_patterns and pattern != "":
            return {
                "error": f"Design pattern '{pattern}' não reconhecido",
                "available_patterns": all_patterns
            }
        
        # Formatar o prompt para o modelo DeepSeek
        pattern_instruction = f"Aplique o design pattern '{pattern}'" if pattern else "Identifique e aplique o design pattern mais apropriado"
        
        formatted_prompt = f"""### Instruction:
        {pattern_instruction} ao seguinte código em {language}:
        
        ```{language}
        {code}
        ```
        
        Forneça:
        1. O código refatorado com o design pattern aplicado
        2. Uma explicação do design pattern e como ele foi implementado
        3. Lista de mudanças realizadas
        
        ### Response:
        """
        
        # Chamar o modelo DeepSeek através do pipeline ML
        task_data = {
            "task_id": f"apply_pattern_{hash(code) % 10000}",
            "prompt": formatted_prompt,
            "llm_name": "deepseek"
        }
        
        result = await self.ml_pipeline.process_task(task_data)
        response_text = result.get("output", "Não foi possível aplicar o design pattern")
        
        # Extrair o código refatorado
        refactored_code = ""
        code_blocks = re.findall(r"```(?:\w+)?\s*(.+?)\s*```", response_text, re.DOTALL)
        if code_blocks:
            refactored_code = code_blocks[0]
        
        # Extrair explicação do pattern
        pattern_explanation = re.findall(r"(?:Explicação|Explanation):?\s*(.+?)(?=Lista|Mudanças|Changes|```|$)", response_text, re.DOTALL)
        
        # Extrair lista de mudanças
        changes_section = re.findall(r"(?:Mudanças|Changes|Lista de mudanças):?\s*(.+?)(?=Explicação|Explanation|```|$)", response_text, re.DOTALL)
        changes = self._extract_list_items(changes_section[0] if changes_section else "")
        
        return {
            "refactored_code": refactored_code,
            "pattern_explanation": pattern_explanation[0].strip() if pattern_explanation else response_text,
            "changes": changes,
            "full_response": response_text
        }
    
    async def _generate_documentation(self, code: str, language: str) -> Dict[str, Any]:
        """Gera documentação técnica para o código."""
        if not self.ml_pipeline:
            # Simulação se não houver pipeline ML
            await asyncio.sleep(0.5)
            return {
                "documentation": "# Documentação Simulada\n## Funções\n- `example_function()`: Faz algo\n## Classes\n- `ExampleClass`: Uma classe de exemplo",
                "format": "markdown",
                "completeness": "média"
            }
        
        # Formatar o prompt para o modelo DeepSeek
        formatted_prompt = f"""### Instruction:
        Gere documentação técnica completa para o seguinte código em {language}:
        
        ```{language}
        {code}
        ```
        
        A documentação deve incluir:
        1. Visão geral do código
        2. Descrição de todas as funções/métodos
        3. Descrição de todas as classes
        4. Parâmetros e tipos de retorno
        5. Exemplos de uso quando apropriado
        
        Formate a documentação em Markdown.
        
        ### Response:
        """
        
        # Chamar o modelo DeepSeek através do pipeline ML
        task_data = {
            "task_id": f"generate_docs_{hash(code) % 10000}",
            "prompt": formatted_prompt,
            "llm_name": "deepseek"
        }
        
        result = await self.ml_pipeline.process_task(task_data)
        documentation = result.get("output", "Não foi possível gerar documentação")
        
        # Avaliar completude da documentação
        completeness = "alta"
        if len(documentation.split()) < 100:
            completeness = "baixa"
        elif len(documentation.split()) < 300:
            completeness = "média"
        
        return {
            "documentation": documentation,
            "format": "markdown",
            "completeness": completeness
        }
    
    async def _optimize_code(self, code: str, language: str) -> Dict[str, Any]:
        """Otimiza o código para melhor performance e legibilidade."""
        if not self.ml_pipeline:
            # Simulação se não houver pipeline ML
            await asyncio.sleep(0.5)
            return {
                "optimized_code": "# Código otimizado simulado\ndef optimized_function():\n    pass",
                "improvements": ["Melhoria simulada 1", "Melhoria simulada 2"],
                "performance_impact": "médio"
            }
        
        # Formatar o prompt para o modelo DeepSeek
        formatted_prompt = f"""### Instruction:
        Otimize o seguinte código em {language} para melhor performance e legibilidade:
        
        ```{language}
        {code}
        ```
        
        Forneça:
        1. O código otimizado
        2. Lista de melhorias implementadas
        3. Impacto estimado na performance (baixo, médio, alto)
        
        ### Response:
        """
        
        # Chamar o modelo DeepSeek através do pipeline ML
        task_data = {
            "task_id": f"optimize_code_{hash(code) % 10000}",
            "prompt": formatted_prompt,
            "llm_name": "deepseek"
        }
        
        result = await self.ml_pipeline.process_task(task_data)
        response_text = result.get("output", "Não foi possível otimizar o código")
        
        # Extrair o código otimizado
        optimized_code = ""
        code_blocks = re.findall(r"```(?:\w+)?\s*(.+?)\s*```", response_text, re.DOTALL)
        if code_blocks:
            optimized_code = code_blocks[0]
        
        # Extrair lista de melhorias
        improvements_section = re.findall(r"(?:Melhorias|Improvements|Lista de melhorias):?\s*(.+?)(?=Impacto|Impact|```|$)", response_text, re.DOTALL)
        improvements = self._extract_list_items(improvements_section[0] if improvements_section else "")
        
        # Extrair impacto na performance
        performance_impact = re.findall(r"(?:Impacto|Impact):?\s*(baixo|médio|alto|low|medium|high)", response_text, re.IGNORECASE)
        
        return {
            "optimized_code": optimized_code,
            "improvements": improvements,
            "performance_impact": performance_impact[0].lower() if performance_impact else "médio",
            "full_response": response_text
        }
    
    async def update_stats(self, success: bool):
        """Atualiza estatísticas do agente."""
        await super().update_stats(success)
        
        # Atualizar métricas específicas de arquitetura
        total_arch_tasks = sum(self.architecture_metrics.values())
        if total_arch_tasks > 0:
            self.performance_metrics['architecture_task_distribution'] = {
                task_type: count / total_arch_tasks 
                for task_type, count in self.architecture_metrics.items()
            }

    def get_status(self) -> Dict[str, Any]:
        """Retorna status detalhado do agente."""
        base_status = super().get_status()
        
        # Adicionar métricas específicas de arquitetura
        arch_status = {
            'design_patterns': self.design_patterns,
            'architecture_metrics': self.architecture_metrics,
        }
        
        # Combinar com status base
        base_status.update(arch_status)
        return base_status

    async def _process_agent_specific_task(self, task: AgentTask, pipeline_result=None) -> Dict[str, Any]:
        """Implementação do método abstrato exigido por BaseAgent.
        Processa tarefas específicas do TronoAgent, delegando para métodos especializados."""
        
        # Extrair informações da tarefa
        message = task.message
        context = task.context
        
        # Determinar o tipo de tarefa com base na mensagem
        if "arquitetura" in message.lower() or "review" in message.lower():
            code_context = self._extract_code_from_message(message)
            language = self._detect_language(code_context)
            result = await self._review_architecture(code_context, language)
            self.architecture_metrics["architecture_reviews"] += 1
            
        elif "design pattern" in message.lower() or "padrão de projeto" in message.lower():
            code_context = self._extract_code_from_message(message)
            language = self._detect_language(code_context)
            pattern = self._detect_pattern_request(message)
            result = await self._apply_design_pattern(code_context, pattern, language)
            self.architecture_metrics["design_patterns_applied"] += 1
            
        elif "documentação" in message.lower() or "documentation" in message.lower():
            code_context = self._extract_code_from_message(message)
            language = self._detect_language(code_context)
            result = await self._generate_documentation(code_context, language)
            self.architecture_metrics["documentation_generated"] += 1
            
        elif "otimizar" in message.lower() or "optimize" in message.lower():
            code_context = self._extract_code_from_message(message)
            language = self._detect_language(code_context)
            result = await self._optimize_code(code_context, language)
            self.architecture_metrics["code_optimizations"] += 1
            
        else:
            # Para outros tipos de tarefas, usar o pipeline ML para gerar uma resposta
            if pipeline_result:
                result = {
                    'response': pipeline_result.get('output', 'Não foi possível processar a tarefa'),
                    'confidence': pipeline_result.get('confidence', 0.7)
                }
            else:
                # Resposta padrão se não houver resultado do pipeline
                result = {
                    'response': f"Olá, sou o {self.name}, especialista em arquitetura de software. Como posso ajudar?",
                    'confidence': 0.7
                }
        
        return result
    
    def _extract_code_from_message(self, message: str) -> str:
        """Extrai código de uma mensagem."""
        # Implementação simples - procura por blocos de código entre ```
        code_blocks = re.findall(r"```(?:\w+)?\s*(.+?)\s*```", message, re.DOTALL)
        if code_blocks:
            return code_blocks[0]
        return message
    
    def _detect_language(self, code: str) -> str:
        """Detecta a linguagem de programação do código."""
        # Implementação simples - verificar palavras-chave comuns
        if "def " in code or "import " in code or "class " in code and ":" in code:
            return "python"
        elif "function" in code or "var" in code or "const" in code or "let" in code:
            return "javascript"
        elif "public class" in code or "private" in code or "protected" in code:
            return "java"
        return "python"  # Padrão
    
    def _detect_pattern_request(self, message: str) -> str:
        """Detecta qual design pattern foi solicitado na mensagem."""
        # Verificar todos os padrões conhecidos na mensagem
        all_patterns = []
        for category in self.design_patterns.values():
            all_patterns.extend(category)
            
        for pattern in all_patterns:
            if pattern.lower() in message.lower():
                return pattern
                
        return ""  # Retorna vazio se nenhum padrão específico for detectado