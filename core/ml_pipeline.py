#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import asyncio
import logging
from loguru import logger
from typing import Optional

from core.api_manager import APIManager
from core import config
from core.llm_integration import DeepSeekIntegration, GPTHuggingFaceIntegration  # Importa a classe refatorada

# Configuração básica de logging
logger.add("../logs/serah_system.log", rotation="10 MB", compression="zip", level="INFO")


class ML_Pipeline:
    """
    Pipeline de Machine Learning do sistema Serah.
    Gerencia o carregamento de modelos, processamento de tarefas,
    embeddings, cache e outras funcionalidades.
    """

    def __init__(self):
        """
        Construtor síncrono da classe. Apenas inicializa atributos.
        """
        logger.info("Inicializando ML_Pipeline (construtor síncrono)")
        self.config = config.get_config()
        self.cache = {}
        self.api_manager = APIManager()
        # Adiciona atributos para ambos os modelos
        self.deepseek_model: Optional[DeepSeekIntegration] = None
        # self.gpt_model: Optional[GPTHuggingFaceIntegration] = None
        self._is_initialized = False

    async def initialize(self):
        """
        Método assíncrono para carregar os modelos e recursos.
        """
        if self._is_initialized:
            logger.info("Pipeline já inicializado.")
            return

        if not self.config.should_load_models():
            logger.warning("Modo de teste: Carregamento de modelos ML desabilitado. Ignorando inicialização.")
            self._is_initialized = True
            return

        try:
            # Carrega e registra o modelo DeepSeek
            logger.info("Iniciando carregamento assíncrono do modelo DeepSeek...")
            self.deepseek_model = DeepSeekIntegration(self.config.DEEPSEEK_MODEL_PATH)
            await self.deepseek_model.load_model()
            await self.api_manager.register_local_llm("deepseek", self.deepseek_model)

            # Carrega e registra o modelo GPT-OSS
            logger.info("Iniciando carregamento assíncrono do modelo GPT-OSS...")
           # self.gpt_oss_model = GptOssIntegration(self.config.GPT_OSS_20B_MODEL_PATH)
          #  await self.gpt_oss_model.load_model()
           # await self.api_manager.register_local_llm("gpt-oss", self.gpt_oss_model)

            # Carrega e registra o modelo GPT via API Hugging Face
            logger.info("Iniciando configuração do cliente API para GPT...")
            # self.gpt_model = GPTHuggingFaceIntegration()
            # await self.gpt_model.load_model()
            # await self.api_manager.register_local_llm("gpt", self.gpt_model)
            self._is_initialized = True
            logger.success("✅ ML_Pipeline e modelos inicializados com sucesso.")
        except Exception as e:
            logger.error(f"❌ Falha crítica ao inicializar o ML_Pipeline: {e}")
            raise

    async def process_task(self, task_data: dict) -> dict:
        """Processa uma tarefa usando o LLM e a lógica do pipeline."""
        if not self._is_initialized:
            raise RuntimeError("Pipeline não inicializado. Chame 'await pipeline.initialize()' primeiro.")

        logger.info(f"Processando tarefa: {task_data.get('task_id')}")
        await asyncio.sleep(0.1)

        task_id = task_data.get("task_id")
        if task_id in self.cache:
            logger.info(f"Tarefa {task_id} encontrada no cache.")
            return self.cache[task_id]

        prompt = task_data.get("prompt", "")
        # A escolha do modelo pode ser baseada em um parâmetro da tarefa
        llm_name = task_data.get("llm_name", "deepseek")

        llm_response = "Simulated output"
        if prompt:
            # Usa o APIManager para gerar a resposta, de forma genérica
            llm_response = await self.api_manager.generate_text_with_llm(llm_name, prompt)

        result = {"task_id": task_id, "status": "processed", "output": llm_response, "llm_used": llm_name}

        self.cache[task_id] = result
        logger.info(f"Tarefa {task_id} processada e adicionada ao cache.")
        return result

    # Os outros métodos (get_embeddings, semantic_search, etc.) não precisam de alteração
    async def get_embeddings(self, text: str):
        """Gera embeddings para o texto fornecido."""
        if not self._is_initialized:
            raise RuntimeError("Pipeline não inicializado.")
        logger.info(f"Gerando embeddings para texto (primeiros 20 chars): {text[:20]}...")
        await asyncio.sleep(0.05)
        return [0.1] * 768

    async def semantic_search(self, query_embedding: list, knowledge_base):
        """Realiza uma busca semântica."""
        if not self._is_initialized:
            raise RuntimeError("Pipeline não inicializado.")
        logger.info("Realizando busca semântica...")
        await asyncio.sleep(0.05)
        return {"results": ["knowledge_item_1", "knowledge_item_2"]}

    async def evaluate_quality(self, output: dict) -> float:
        """Avalia a qualidade da saída do modelo."""
        if not self._is_initialized:
            raise RuntimeError("Pipeline não inicializado.")
        logger.info("Avaliando qualidade da saída...")
        await asyncio.sleep(0.02)
        return 0.95

    async def incremental_learning(self, data: dict):
        """Executa aprendizado incremental."""
        if not self._is_initialized:
            raise RuntimeError("Pipeline não inicializado.")
        logger.info("Realizando aprendizado incremental...")
        await asyncio.sleep(0.03)
        pass

    async def monitor_performance(self):
        """Monitora a performance do pipeline."""
        if not self._is_initialized:
            raise RuntimeError("Pipeline não inicializado.")
        logger.info("Monitorando performance do pipeline...")
        await asyncio.sleep(0.01)
        return {"cpu_usage": "10%", "memory_usage": "20%"}


# Bloco de demonstração para testar ambos os modelos
if __name__ == "__main__":
    async def main():
        pipeline = ML_Pipeline()
        await pipeline.initialize()

        # Exemplo de tarefa usando DeepSeek
        task_ds = {"task_id": "task_ds", "prompt": "Explique a orquestração de agentes IA.", "llm_name": "deepseek"}
        result_ds = await pipeline.process_task(task_ds)
        print(f"Resultado do DeepSeek: {result_ds}")

        # Exemplo de tarefa usando GPT via API
        task_gpt = {"task_id": "task_gpt", "prompt": "Qual é a importância da segurança em IA?", "llm_name": "gpt"}
        result_gpt = await pipeline.process_task(task_gpt)
        print(f"Resultado do GPT: {result_gpt}")


    asyncio.run(main())