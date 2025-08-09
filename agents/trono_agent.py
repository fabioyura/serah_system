from typing import Dict, Any, List, Optional
from loguru import logger
import asyncio
import re
from datetime import datetime

from agents.base_agent import BaseAgent, AgentCapabilities, AgentTask
from core.ml_pipeline import ML_Pipeline

logger.add("../logs/serah_system.log", rotation="10 MB", compression="zip", level="INFO")

class TronoAgent(BaseAgent):
    """Trono - Arquiteto de Código e Especialista em Desenvolvimento
    
    Este agente é responsável por tarefas de código usando o modelo DeepSeek:
    - Arquitetura de software e design patterns
    - Análise e refatoração de código
    - Geração de código baseado em descrições
    - Sugestões de completions (similar ao GitHub Copilot)
    - Documentação técnica e boas práticas
    - Otimização e melhoria de código
    - Revisão e análise de qualidade
    - Integração com sistemas existentes
    
    Utiliza o modelo DeepSeek Coder para todas as tarefas de código,
    aproveitando suas capacidades avançadas de programação.
    - Integração com ferramentas de desenvolvimento
    """
    
    def __init__(self, name="Trono", ml_pipeline=None):
        # Criar capabilities para o TronoAgent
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
        
        # Passar agent_id, agent_name e capabilities para o BaseAgent
        super().__init__(name.lower(), name, capabilities)
        
        # Configurar o ML Pipeline
        self.ml_pipeline = ml_pipeline
        self.name = name  # Garantir que o nome está definido
        
        logger.info(f"🏗️ {self.name} inicializado - Arquiteto de Código")
        
        # Configurações específicas para tarefas de código
        self.supported_languages = [
            "python", "javascript", "typescript", "java", "c", "cpp",
            "csharp", "go", "rust", "php", "ruby", "swift",
            "kotlin", "sql", "html", "css"
        ]
        
        # Métricas específicas para tarefas de código
        self.code_metrics = {
            "code_generations": 0,
            "code_completions": 0,
            "code_reviews": 0,
            "code_refactorings": 0,
            "code_explanations": 0
        }
        
        # Métricas específicas para arquitetura
        self.architecture_metrics = {
            "design_patterns_applied": 0,
            "architecture_reviews": 0,
            "code_optimizations": 0,
            "documentation_generated": 0
        }
        
        # Biblioteca de design patterns
        self.design_patterns = {
            "creational": [
                "Factory", "Abstract Factory", "Builder", 
                "Prototype", "Singleton"
            ],
            "structural": [
                "Adapter", "Bridge", "Composite", "Decorator",
                "Facade", "Flyweight", "Proxy"
            ],
            "behavioral": [
                "Chain of Responsibility", "Command", "Interpreter",
                "Iterator", "Mediator", "Memento", "Observer", 
                "State", "Strategy", "Template Method", "Visitor"
            ]
        }

    async def process_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Processa uma tarefa relacionada a código ou arquitetura."""
        task_id = task_data.get("task_id")
        task_type = task_data.get("task_type", "code_generation")
        prompt = task_data.get("prompt", "")
        code_context = task_data.get("code_context", "")
        language = task_data.get("language", "python")
        
        logger.info(
            f"Trono processando: {task_type} ({task_id}) em {language}"
        )
        
        try:
            # Executar tarefa específica
            result = None
            
            # Tarefas de arquitetura
            if task_type == "architecture_review":
                result = await self._review_architecture(
                    code_context,
                    language
                )
                self.architecture_metrics["architecture_reviews"] += 1
            
            elif task_type == "apply_design_pattern":
                result = await self._apply_design_pattern(
                    code_context,
                    task_data.get("pattern", ""),
                    language
                )
                self.architecture_metrics["design_patterns_applied"] += 1
            
            elif task_type == "generate_documentation":
                result = await self._generate_documentation(
                    code_context,
                    language
                )
                self.architecture_metrics["documentation_generated"] += 1
            
            elif task_type == "optimize_code":
                result = await self._optimize_code(code_context, language)
                self.architecture_metrics["code_optimizations"] += 1
            
            # Tarefas de código padrão
            elif task_type == "code_generation":
                result = await self._generate_code(prompt, language)
                self.code_metrics["code_generations"] += 1
            
            elif task_type == "code_completion":
                result = await self._complete_code(
                    code_context,
                    prompt,
                    language
                )
                self.code_metrics["code_completions"] += 1
            
            elif task_type == "code_review":
                result = await self._review_code(
                    code_context,
                    language
                )
                self.code_metrics["code_reviews"] += 1
            
            elif task_type == "code_refactoring":
                result = await self._refactor_code(
                    code_context,
                    prompt,
                    language
                )
                self.code_metrics["code_refactorings"] += 1
            
            elif task_type == "code_explanation":
                result = await self._explain_code(
                    code_context,
                    language
                )
                self.code_metrics["code_explanations"] += 1
            
            else:
                # Fallback para geração genérica
                result = await self._generate_code(prompt, language)
                self.code_metrics["code_generations"] += 1
            
            response = {
                "task_id": task_id,
                "agent": self.name,
                "status": "completed",
                "result": result,
                "language": language,
                "task_type": task_type
            }
            
            await self.update_stats(True)
            await self.add_learning_entry({
                "task_id": task_id, 
                "type": task_type, 
                "language": language,
                "success": True
            })
            
            logger.info(f"Trono: Tarefa {task_id} concluída")
            return response
            
        except Exception as e:
            err_msg = f"Erro ao processar tarefa {task_id}: {e}"
            logger.error(err_msg)
            
            await self.update_stats(False)
            await self.add_learning_entry({
                "task_id": task_id,
                "type": task_type,
                "language": language,
                "success": False,
                "error": str(e)
            })
            
            return {
                "task_id": task_id,
                "agent": self.name,
                "status": "failed",
                "error": str(e)
            }

    async def _generate_code(
        self,
        prompt: str,
        language: str
    ) -> Dict[str, Any]:
        """Gera código com base em uma descrição."""
        if not self.ml_pipeline:
            # Simulação se não houver pipeline ML
            await asyncio.sleep(0.5)
            return {
                "code": f"# Código gerado para: {prompt}\ndef example_function():\n    pass",
                "explanation": "Este é um código de exemplo simulado."
            }
        
        # Formatar o prompt para o modelo DeepSeek
        formatted_prompt = f"""### Instruction:
        Gere código em {language} para a seguinte tarefa: {prompt}
        Forneça apenas o código, sem explicações adicionais.
        
        ### Response:
        """
        
        # Chamar o modelo DeepSeek através do pipeline ML
        task_data = {
            "task_id": f"code_gen_{hash(prompt) % 10000}",
            "prompt": formatted_prompt,
            "llm_name": "deepseek"  # Especifica o uso do modelo DeepSeek
        }
        
        result = await self.ml_pipeline.process_task(task_data)
        generated_code = result.get("output", "# Não foi possível gerar código")
        
        # Formatar o prompt para obter uma explicação do código
        explanation_prompt = f"""### Instruction:
        Explique o seguinte código em {language} de forma concisa:
        
        ```{language}
        {generated_code}
        ```
        
        ### Response:
        """
        
        explanation_task = {
            "task_id": f"code_explain_{hash(prompt) % 10000}",
            "prompt": explanation_prompt,
            "llm_name": "deepseek"
        }
        
        explanation_result = await self.ml_pipeline.process_task(explanation_task)
        explanation = explanation_result.get("output", "Sem explicação disponível")
        
        return {
            "code": generated_code,
            "explanation": explanation
        }

    async def _complete_code(
        self,
        code_context: str,
        prompt: str,
        language: str
    ) -> Dict[str, Any]:
        """Completa código existente (similar ao GitHub Copilot)."""
        if not self.ml_pipeline:
            # Simulação se não houver pipeline ML
            await asyncio.sleep(0.5)
            return {
                "completion": (
                    "    # Código completado\n"
                    "    return result"
                ),
                "alternatives": [
                    "    # Alternativa 1\n    return value",
                    "    # Alternativa 2\n    return None"
                ]
            }
        
        # Formatar o prompt para o modelo DeepSeek
        formatted_prompt = f"""### Instruction:
        Complete o seguinte código em {language}. Forneça a continuação mais provável:
        
        ```{language}
        {code_context}
        ```
        
        Contexto adicional: {prompt}
        
        ### Response:
        """
        
        # Chamar o modelo DeepSeek através do pipeline ML
        task_data = {
            "task_id": f"code_complete_{hash(code_context) % 10000}",
            "prompt": formatted_prompt,
            "llm_name": "deepseek"
        }
        
        result = await self.ml_pipeline.process_task(task_data)
        completion = result.get("output", "# Não foi possível completar o código")
        
        # Gerar alternativas (opcional)
        alternatives = []
        for i in range(2):  # Gerar 2 alternativas
            alt_prompt = f"{formatted_prompt}\nGere uma alternativa diferente da anterior."
            alt_task = {
                "task_id": f"code_complete_alt{i}_{hash(code_context) % 10000}",
                "prompt": alt_prompt,
                "llm_name": "deepseek"
            }
            
            alt_result = await self.ml_pipeline.process_task(alt_task)
            alt_completion = alt_result.get("output", "# Alternativa não disponível")
            alternatives.append(alt_completion)
        
        return {
            "completion": completion,
            "alternatives": alternatives
        }

    async def _review_code(self, code: str, language: str) -> Dict[str, Any]:
        """Analisa e revisa código existente."""
        if not self.ml_pipeline:
            # Simulação se não houver pipeline ML
            await asyncio.sleep(0.5)
            return {
                "issues": ["Problema simulado 1", "Problema simulado 2"],
                "suggestions": ["Sugestão simulada 1", "Sugestão simulada 2"],
                "complexity": "média"
            }
        
        # Formatar o prompt para o modelo DeepSeek
        formatted_prompt = f"""### Instruction:
        Analise o seguinte código em {language} e identifique problemas, bugs potenciais, 
        e oportunidades de melhoria. Forneça uma análise detalhada:
        
        ```{language}
        {code}
        ```
        
        Estruture sua resposta em três seções:
        1. Problemas encontrados (lista de problemas)
        2. Sugestões de melhoria (lista de sugestões)
        3. Complexidade do código (baixa, média, alta)
        
        ### Response:
        """
        
        # Chamar o modelo DeepSeek através do pipeline ML
        task_data = {
            "task_id": f"code_review_{hash(code) % 10000}",
            "prompt": formatted_prompt,
            "llm_name": "deepseek"
        }
        
        result = await self.ml_pipeline.process_task(task_data)
        review_text = result.get("output", "Não foi possível analisar o código")
        
        # Processar o texto da revisão para extrair informações estruturadas
        issues = re.findall(r"Problemas encontrados:?\s*(.+?)(?=Sugestões|Complexidade|$)", review_text, re.DOTALL)
        suggestions = re.findall(r"Sugestões de melhoria:?\s*(.+?)(?=Problemas|Complexidade|$)", review_text, re.DOTALL)
        complexity = re.findall(r"Complexidade do código:?\s*(.+?)(?=Problemas|Sugestões|$)", review_text, re.DOTALL)
        
        # Extrair itens de listas
        issues_list = self._extract_list_items(issues[0] if issues else "")
        suggestions_list = self._extract_list_items(suggestions[0] if suggestions else "")
        complexity_value = complexity[0].strip() if complexity else "média"
        
        return {
            "issues": issues_list,
            "suggestions": suggestions_list,
            "complexity": complexity_value,
            "full_review": review_text
        }

    async def _refactor_code(self, code: str, instructions: str, language: str) -> Dict[str, Any]:
        """Refatora código existente com base em instruções."""
        if not self.ml_pipeline:
            # Simulação se não houver pipeline ML
            await asyncio.sleep(0.5)
            return {
                "refactored_code": f"# Código refatorado\ndef better_function():\n    pass",
                "changes": ["Mudança simulada 1", "Mudança simulada 2"]
            }
        
        # Formatar o prompt para o modelo DeepSeek
        formatted_prompt = f"""### Instruction:
        Refatore o seguinte código em {language} de acordo com as instruções fornecidas:
        
        ```{language}
        {code}
        ```
        
        Instruções para refatoração: {instructions}
        
        Forneça o código refatorado e uma lista das mudanças realizadas.
        
        ### Response:
        """
        
        # Chamar o modelo DeepSeek através do pipeline ML
        task_data = {
            "task_id": f"code_refactor_{hash(code) % 10000}",
            "prompt": formatted_prompt,
            "llm_name": "deepseek"
        }
        
        result = await self.ml_pipeline.process_task(task_data)
        response_text = result.get("output", "Não foi possível refatorar o código")
        
        # Extrair o código refatorado e as mudanças
        refactored_code = ""
        code_blocks = re.findall(r"```(?:\w+)?\s*(.+?)\s*```", response_text, re.DOTALL)
        if code_blocks:
            refactored_code = code_blocks[0]
        
        # Extrair lista de mudanças
        changes_section = re.findall(r"(?:Mudanças|Changes|Alterações):\s*(.+?)(?=```|$)", response_text, re.DOTALL)
        changes = self._extract_list_items(changes_section[0] if changes_section else "")
        
        return {
            "refactored_code": refactored_code,
            "changes": changes,
            "full_response": response_text
        }

    async def _explain_code(
        self,
        code: str,
        language: str
    ) -> Dict[str, Any]:
        """Explica o funcionamento de um código."""
        if not self.ml_pipeline:
            # Simulação se não houver pipeline ML
            await asyncio.sleep(0.5)
            return {
                "explanation": "Este código simulado faz X, Y e Z.",
                "complexity": "média",
                "key_concepts": ["Conceito simulado 1", "Conceito simulado 2"]
            }
        
        # Formatar o prompt para o modelo DeepSeek
        formatted_prompt = f"""### Instruction:
        Explique o seguinte código em {language} de forma detalhada e didática:
        
        ```{language}
        {code}
        ```
        
        Forneça:
        1. Uma explicação geral do que o código faz
        2. Uma análise linha por linha ou função por função
        3. Conceitos-chave utilizados no código
        4. Nível de complexidade (baixo, médio, alto)
        
        ### Response:
        """
        
        # Chamar o modelo DeepSeek através do pipeline ML
        task_data = {
            "task_id": f"code_explain_{hash(code) % 10000}",
            "prompt": formatted_prompt,
            "llm_name": "deepseek"
        }
        
        result = await self.ml_pipeline.process_task(task_data)
        explanation_text = result.get("output", "Não foi possível explicar o código")
        
        # Extrair informações estruturadas da explicação
        general_explanation = re.findall(r"(?:Explicação geral|O que o código faz):\s*(.+?)(?=Análise|Conceitos|Nível|$)", explanation_text, re.DOTALL)
        key_concepts_section = re.findall(r"Conceitos-chave:\s*(.+?)(?=Explicação|Análise|Nível|$)", explanation_text, re.DOTALL)
        complexity = re.findall(r"(?:Nível de complexidade|Complexidade):\s*(baixo|médio|alto|baixa|média|alta)", explanation_text, re.IGNORECASE)
        
        # Extrair conceitos-chave como lista
        key_concepts = self._extract_list_items(key_concepts_section[0] if key_concepts_section else "")
        
        return {
            "explanation": general_explanation[0].strip() if general_explanation else explanation_text,
            "complexity": complexity[0].lower() if complexity else "média",
            "key_concepts": key_concepts,
            "full_explanation": explanation_text
        }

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

    def _extract_list_items(self, text: str) -> List[str]:
        """Extrai itens de uma lista a partir de um texto."""
        # Tenta encontrar itens numerados ou com marcadores
        items = re.findall(r"(?:^|\n)\s*(?:\d+\.|-|\*|•)\s*(.+?)(?=\n\s*(?:\d+\.|-|\*|•)|$)", text, re.DOTALL)
        
        # Se não encontrar no formato de lista, divide por linhas
        if not items:
            items = [line.strip() for line in text.split('\n') if line.strip()]
        
        return [item.strip() for item in items if item.strip()]

    async def update_stats(self, success: bool):
        """Atualiza estatísticas do agente."""
        # Atualizar estatísticas básicas do agente
        # Não chama super().update_stats() porque não existe no BaseAgent
        if success:
            self.success_count += 1
        self.execution_count += 1
        
        # Atualizar métricas de sucesso
        if self.execution_count > 0:
            self.performance_metrics['success_rate'] = self.success_count / self.execution_count
        
        # Atualizar métricas específicas de código
        total_code_tasks = sum(self.code_metrics.values())
        if total_code_tasks > 0:
            self.performance_metrics['code_task_distribution'] = {
                task_type: count / total_code_tasks 
                for task_type, count in self.code_metrics.items()
            }
        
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
        
        # Adicionar métricas específicas de código e arquitetura
        agent_status = {
            'supported_languages': self.supported_languages,
            'code_metrics': self.code_metrics,
            'design_patterns': self.design_patterns,
            'architecture_metrics': self.architecture_metrics,
        }
        
        # Combinar com status base
        base_status.update(agent_status)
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
            
        elif "gerar código" in message.lower() or "code generation" in message.lower():
            result = await self._generate_code(message, self._detect_language(message))
            self.code_metrics["code_generations"] += 1
            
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
                    'response': f"Olá, sou o {self.name}, especialista em arquitetura de software e desenvolvimento de código. Como posso ajudar?",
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

    async def add_learning_entry(self, entry_data: Dict[str, Any]):
        """Adiciona uma entrada ao histórico de aprendizado."""
        if not hasattr(self, 'learning_history'):
            self.learning_history = []
            
        self.learning_history.append({
            'timestamp': datetime.now().isoformat(),
            **entry_data
        })