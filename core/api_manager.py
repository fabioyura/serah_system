import asyncio
from loguru import logger
from typing import Dict, Optional

# Configuração de logging mais robusta
try:
    logger.add("../logs/serah_system.log", rotation="10 MB", compression="zip", level="INFO")
except Exception as e:
    # Se falhar, usa logging básico
    import logging

    logging.basicConfig(level=logging.INFO)


class APIManager:
    def __init__(self):
        logger.info("Inicializando APIManager: Integração com APIs externas e LLMs locais.")
        self.local_llms = {}
        self.external_apis = {}

    async def register_local_llm(self, name: str, llm_instance):
        """Registra um LLM local para uso no sistema"""
        self.local_llms[name] = llm_instance
        logger.info(f"Registrando LLM local: {name}")

    async def register_external_api(self, name: str, api_config: dict):
        """Registra uma API externa"""
        self.external_apis[name] = api_config
        logger.info(f"Registrando API externa: {name}")

    async def generate_text_with_llm(self, llm_name: str, prompt: str, **kwargs) -> str:
        """Gera texto usando um LLM local registrado"""
        logger.info(f"Gerando texto com LLM local {llm_name} para prompt (primeiros 50 chars): {prompt[:50]}...")

        if llm_name not in self.local_llms:
            logger.error(f"LLM local '{llm_name}' não encontrado.")
            return f"Erro: LLM '{llm_name}' não registrado."

        try:
            llm_instance = self.local_llms[llm_name]

            # Verificar se o LLM tem o método generate_response
            if hasattr(llm_instance, 'generate_response'):
                response = await llm_instance.generate_response(prompt, **kwargs)
            else:
                # Fallback para simulação se o método não existir
                await asyncio.sleep(0.5)  # Simula tempo de processamento
                response = f"Resposta do {llm_name} para '{prompt[:20]}...': Simulated LLM output."

            logger.info(f"Texto gerado com sucesso usando {llm_name}.")
            return response

        except Exception as e:
            logger.error(f"Erro ao gerar texto com LLM {llm_name}: {e}")
            return f"Erro na geração com {llm_name}: {e}"

    async def call_external_api(self, api_name: str, endpoint: str, data: dict) -> dict:
        """Chama uma API externa registrada"""
        logger.info(f"Chamando API externa: {api_name} no endpoint {endpoint}")

        if api_name not in self.external_apis:
            logger.error(f"API externa '{api_name}' não encontrada.")
            return {"error": f"API '{api_name}' não registrada."}

        # Simulação de chamada de API externa
        await asyncio.sleep(0.2)
        return {"status": "success", "data": f"Resposta simulada da {api_name}"}

    def get_registered_llms(self) -> list:
        """Retorna lista de LLMs locais registrados"""
        return list(self.local_llms.keys())

    def get_registered_apis(self) -> list:
        """Retorna lista de APIs externas registradas"""
        return list(self.external_apis.keys())


if __name__ == "__main__":
    async def main():
        api_manager = APIManager()

        # Simulação de uso
        await api_manager.register_external_api("openai", {"api_key": "fake_key", "base_url": "https://api.openai.com"})

        # Teste de chamada de API externa
        result = await api_manager.call_external_api("openai", "/v1/chat/completions", {"model": "gpt-3.5-turbo"})
        print(f"Resultado da API externa: {result}")

        print(f"LLMs registrados: {api_manager.get_registered_llms()}")
        print(f"APIs registradas: {api_manager.get_registered_apis()}")


    asyncio.run(main())