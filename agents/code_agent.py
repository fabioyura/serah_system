from typing import Dict, Any, List, Optional
from loguru import logger
import asyncio
import re

from agents.base_agent import BaseAgent, AgentCapabilities
from core.ml_pipeline import ML_Pipeline

logger.add("../logs/serah_system.log", rotation="10 MB", compression="zip", level="INFO")

class CodeAgent(BaseAgent):
    """Agente Trono: Especializado em tarefas de código usando o modelo DeepSeek.
    
    Este agente é responsável por:
    - Geração de código baseado em descrições
    - Análise e revisão de código existente
    - Sugestões de completions (similar ao GitHub Copilot)
    - Refatoração e otimização de código
    - Explicação de código
    """
    
    def __init__(self, name="Trono", ml_pipeline=None, capabilities=None):
        # Criar capabilities para o CodeAgent se não for fornecido
        if capabilities is None:
            capabilities = AgentCapabilities(
                can_learn=True,
                can_execute_commands=True,
                can_access_files=True,
                can_use_llm=True,
                can_use_tools=True,
                specialization="code_generation",
                max_concurrent_tasks=5,
                priority_level=3
            )
        
        # Passar agent_id, agent_name e capabilities para o BaseAgent
        super().__init__(name.lower(), name, capabilities)
        
        # Configurar o ML Pipeline
        self.ml_pipeline = ml_pipeline
        
        logger.info(f"CodeAgent ({name}) inicializado: Especialista em arquitetura, análise e geração de código.")
        
        # Configurações específicas para tarefas de código
        self.supported_languages = [
            "python", "javascript", "typescript", "java", "c", "cpp", "csharp", 
            "go", "rust", "php", "ruby", "swift", "kotlin", "sql", "html", "css"
        ]
        
        # Métricas específicas para tarefas de código
        self.code_metrics = {
            "code_generations": 0,
            "code_completions": 0,
            "code_reviews": 0,
            "code_refactorings": 0,
            "code_explanations": 0
        }

    async def process_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Processa uma tarefa relacionada a código."""
        task_id = task_data.get("task_id")
        task_type = task_data.get("task_type", "code_generation")
        prompt = task_data.get("prompt", "")
        code_context = task_data.get("code_context", "")
        language = task_data.get("language", "python")
        
        logger.info(f"CodeAgent processando tarefa {task_id}: {task_type} em {language}")
        
        try:
            # Determinar qual função específica chamar com base no tipo de tarefa
            result = None
            
            if task_type == "code_generation":
                result = await self._generate_code(prompt, language)
                self.code_metrics["code_generations"] += 1
            
            elif task_type == "code_completion":
                result = await self._complete_code(code_context, prompt, language)
                self.code_metrics["code_completions"] += 1
            
            elif task_type == "code_review":
                result = await self._review_code(code_context, language)
                self.code_metrics["code_reviews"] += 1
            
            elif task_type == "code_refactoring":
                result = await self._refactor_code(code_context, prompt, language)
                self.code_metrics["code_refactorings"] += 1
            
            elif task_type == "code_explanation":
                result = await self._explain_code(code_context, language)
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
            
            logger.info(f"CodeAgent concluiu a tarefa {task_id}.")
            return response
            
        except Exception as e:
            logger.error(f"Erro no CodeAgent ao processar tarefa {task_id}: {e}")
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

    async def _generate_code(self, prompt: str, language: str) -> Dict[str, Any]:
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

    async def _complete_code(self, code_context: str, prompt: str, language: str) -> Dict[str, Any]:
        """Completa código existente (similar ao GitHub Copilot)."""
        if not self.ml_pipeline:
            # Simulação se não houver pipeline ML
            await asyncio.sleep(0.5)
            return {
                "completion": "    # Código completado\n    return result",
                "alternatives": ["    # Alternativa 1\n    return value", "    # Alternativa 2\n    return None"]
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

    async def _explain_code(self, code: str, language: str) -> Dict[str, Any]:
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
        await super().update_stats(success)
        
        # Atualizar métricas específicas de código
        total_code_tasks = sum(self.code_metrics.values())
        if total_code_tasks > 0:
            self.performance_metrics['code_task_distribution'] = {
                task_type: count / total_code_tasks 
                for task_type, count in self.code_metrics.items()
            }

    def get_status(self) -> Dict[str, Any]:
        """Retorna status detalhado do agente."""
        base_status = super().get_status()
        
        # Adicionar métricas específicas de código
        code_status = {
            'supported_languages': self.supported_languages,
            'code_metrics': self.code_metrics,
        }
        
        # Combinar com status base
        base_status.update(code_status)
        return base_status


