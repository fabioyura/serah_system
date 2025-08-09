import asyncio
import os
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from pathlib import Path

from loguru import logger
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from openai import OpenAI
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

# Configuração de logging
try:
    logger.add("logs/serah_system.log", rotation="10 MB", compression="zip", level="INFO")
except Exception as e:
    # Se falhar, usa logging básico
    import logging
    logging.basicConfig(level=logging.INFO)


# --- Classe Base Abstrata para Integração de LLMs ---
class LLMIntegration(ABC):
    """
    Classe base abstrata para integração de Large Language Models (LLMs).
    Define a interface comum para todos os tipos de modelos (locais ou API).
    """

    def __init__(self, model_name: str):
        """
        Inicializa atributos comuns a todos os modelos.
        
        Args:
            model_name: Nome ou identificador do modelo
        """
        self.model_name = model_name
        self.is_loaded = False
        logger.info(f"LLM base inicializado para o modelo: {self.model_name}")

    @abstractmethod
    async def load_model(self) -> bool:
        """Carrega o modelo ou configura a API. Subclasses devem implementar."""
        pass

    @abstractmethod
    async def generate_response(self, prompt: str, **kwargs) -> str:
        """Gera uma resposta textual com base em um prompt. Subclasses devem implementar."""
        pass

    def cleanup(self):
        """Limpa recursos utilizados pelo modelo. Subclasses podem sobrescrever."""
        logger.info(f"Limpeza básica para o modelo {self.model_name}")


# --- Implementação para Modelos Locais ---
class LocalModelIntegration(LLMIntegration):
    """
    Classe base para integração de modelos locais usando Transformers.
    """

    def __init__(self, model_path: str):
        """
        Inicializa um modelo local.
        
        Args:
            model_path: Caminho para o modelo local ou nome do modelo no HuggingFace
        """
        super().__init__(model_path)
        self.model_path = model_path
        self.tokenizer: Optional[AutoTokenizer] = None
        self.model: Optional[AutoModelForCausalLM] = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Modelo local inicializado. Dispositivo: {self.device}")

    async def load_model(self) -> bool:
        """
        Carrega o tokenizer e o modelo local.
        Retorna True se o carregamento for bem-sucedido, False caso contrário.
        """
        if self.is_loaded:
            logger.info(f"Modelo {self.model_name} já carregado.")
            return True

        try:
            logger.info(f"Carregando tokenizer do modelo {self.model_name}...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)

            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token

            logger.info(f"Carregando modelo {self.model_name}...")
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_path,
                torch_dtype=torch.float16 if self.device.type == "cuda" else torch.float32,
                device_map="auto" if self.device.type == "cuda" else None
            )

            if self.device.type != "cuda":
                self.model = self.model.to(self.device)

            self.is_loaded = True
            logger.success(f"Modelo {self.model_name} carregado com sucesso.")
            return True

        except Exception as e:
            logger.error(f"Erro ao carregar o modelo {self.model_name}: {e}")
            self.is_loaded = False
            return False

    def cleanup(self):
        """Limpa a memória da GPU, se aplicável."""
        if hasattr(self, 'model') and self.model is not None:
            del self.model
            self.model = None  # Garantir que o atributo seja None após a limpeza
            self.is_loaded = False  # Atualizar o estado para não carregado
        
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        logger.info(f"Memória GPU liberada para o modelo {self.model_name}.")


# --- Implementação para API de Modelos ---
class APIModelIntegration(LLMIntegration):
    """
    Classe base para integração de modelos via API.
    """

    def __init__(self, model_name: str, api_key: str, base_url: Optional[str] = None):
        """
        Inicializa um modelo via API.
        
        Args:
            model_name: Nome do modelo na API
            api_key: Chave de API
            base_url: URL base da API (opcional)
        """
        super().__init__(model_name)
        self.api_key = api_key
        self.base_url = base_url
        self.client = None
        logger.info(f"Modelo API {model_name} inicializado.")

    async def load_model(self) -> bool:
        """
        Configura o cliente da API.
        Retorna True se a configuração for bem-sucedida, False caso contrário.
        """
        try:
            if self.base_url:
                self.client = OpenAI(base_url=self.base_url, api_key=self.api_key)
            else:
                self.client = OpenAI(api_key=self.api_key)
                
            self.is_loaded = True
            logger.success(f"Cliente API para {self.model_name} configurado com sucesso.")
            return True
        except Exception as e:
            logger.error(f"Erro ao configurar cliente API para {self.model_name}: {e}")
            self.is_loaded = False
            return False


# --- Implementação Concreta para o Modelo DeepSeek ---
class DeepSeekIntegration(LocalModelIntegration):
    """
    Integração específica para o modelo DeepSeek Coder.
    """

    def __init__(self, model_path: str):
        super().__init__(model_path)
        logger.info(f"Inicializando DeepSeekIntegration com modelo em: {self.model_path}")

    async def generate_response(self, prompt: str, max_new_tokens: int = 150, **kwargs) -> str:
        """
        Gera uma resposta usando o modelo DeepSeek Coder.
        Formata o prompt e utiliza os parâmetros de geração.
        """
        if not self.is_loaded:
            logger.warning("Modelo DeepSeek não carregado. Tentando carregar...")
            success = await self.load_model()
            if not success:
                return "Erro: Modelo DeepSeek não pôde ser carregado."

        logger.info(f"Gerando resposta com DeepSeek para prompt (primeiros 50 chars): {prompt[:50]}...")

        try:
            formatted_prompt = f"### Instruction:\n{prompt}\n\n### Response:\n"

            inputs = self.tokenizer(
                formatted_prompt,
                return_tensors="pt",
                truncation=True,
                max_length=2048
            )

            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_new_tokens,
                    temperature=kwargs.get('temperature', 0.7),
                    do_sample=kwargs.get('do_sample', True),
                    top_p=kwargs.get('top_p', 0.9),
                    repetition_penalty=kwargs.get('repetition_penalty', 1.1),
                    pad_token_id=self.tokenizer.pad_token_id,
                    eos_token_id=self.tokenizer.eos_token_id
                )

            full_response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            response = full_response[len(formatted_prompt):].strip()

            logger.info("Resposta do DeepSeek gerada com sucesso.")
            return response

        except Exception as e:
            logger.error(f"Erro ao gerar resposta com DeepSeek: {e}")
            return f"Erro na geração: {e}"


# --- Implementação Concreta para o Modelo GPT via API Hugging Face ---
class GPTHuggingFaceIntegration(APIModelIntegration):
    """
    Integração específica para o modelo GPT via API do Hugging Face.
    """

    def __init__(self, model_name: str = "openai/gpt-oss-20b:novita"):
        # Obtém a chave de API do ambiente
        api_key = os.getenv("HF_API_KEY")
        if not api_key:
            raise ValueError("HF_API_KEY não encontrada nas variáveis de ambiente")
            
        super().__init__(
            model_name=model_name,
            api_key=api_key,
            base_url="https://router.huggingface.co/v1"
        )
        logger.info(f"Inicializando GPTHuggingFaceIntegration com modelo: {self.model_name}")

    async def generate_response(self, prompt: str, **kwargs) -> str:
        """
        Gera uma resposta usando a API do Hugging Face para o modelo GPT.
        """
        if not self.is_loaded:
            logger.warning("Cliente API para GPT não configurado. Tentando configurar...")
            success = await self.load_model()
            if not success:
                return "Erro: Cliente API para GPT não pôde ser configurado."

        logger.info(f"Gerando resposta com GPT via API para prompt (primeiros 50 chars): {prompt[:50]}...")

        try:
            # Prepara os parâmetros para a chamada da API
            messages = [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
            
            # Parâmetros opcionais
            temperature = kwargs.get('temperature', 0.7)
            max_tokens = kwargs.get('max_tokens', 150)
            
            # Faz a chamada à API
            completion = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # Extrai a resposta
            response = completion.choices[0].message.content
            
            logger.info("Resposta do GPT via API gerada com sucesso.")
            return response

        except Exception as e:
            logger.error(f"Erro ao gerar resposta com GPT via API: {e}")
            return f"Erro na geração: {e}"


# --- Fábrica de Modelos ---
class LLMFactory:
    """
    Fábrica para criar instâncias de modelos LLM.
    """
    
    @staticmethod
    def create_model(model_type: str, **kwargs) -> LLMIntegration:
        """
        Cria uma instância de modelo LLM com base no tipo especificado.
        
        Args:
            model_type: Tipo de modelo ('deepseek' ou 'gpt')
            **kwargs: Argumentos adicionais para o construtor do modelo
            
        Returns:
            Uma instância de LLMIntegration
        """
        if model_type.lower() == 'deepseek':
            # Caminho padrão para o modelo DeepSeek local
            model_path = kwargs.get('model_path', str(Path(__file__).parent.parent / "models" / "deepseek-ai--deepseek-coder-1.3b-instruct"))
            return DeepSeekIntegration(model_path)
        
        elif model_type.lower() == 'gpt':
            # Nome do modelo GPT na API do Hugging Face
            model_name = kwargs.get('model_name', "openai/gpt-oss-20b:novita")
            return GPTHuggingFaceIntegration(model_name=model_name)
        
        else:
            raise ValueError(f"Tipo de modelo não suportado: {model_type}")


# --- Bloco de Execução de Demonstração ---
if __name__ == "__main__":
    async def main():
        """Script de demonstração para testar a integração de LLMs."""
        try:
            # Criar instâncias dos modelos usando a fábrica
            print("🔄 Criando instâncias dos modelos...")
            deepseek_model = LLMFactory.create_model('deepseek')
            gpt_model = LLMFactory.create_model('gpt')
            
            # Carregar modelos
            print("🔄 Carregando modelo DeepSeek...")
            await deepseek_model.load_model()
            print("🔄 Configurando cliente API para GPT...")
            await gpt_model.load_model()
            
            # Testar geração de respostas
            prompt = "Escreva um trecho de código Python para reverter uma string."
            
            print("\n--- Testando DeepSeek ---")
            response_ds = await deepseek_model.generate_response(prompt)
            print(f"🤖 Resposta do DeepSeek:\n{response_ds}")
            
            print("\n--- Testando GPT via API ---")
            response_gpt = await gpt_model.generate_response(prompt)
            print(f"🤖 Resposta do GPT:\n{response_gpt}")
            
            # Limpeza
            deepseek_model.cleanup()
            print("\n🧹 Limpeza concluída.")
            
        except Exception as e:
            print(f"❌ Erro durante execução: {e}")

    asyncio.run(main())