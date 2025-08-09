import os
import sys
import pytest
import asyncio
from unittest.mock import patch, AsyncMock, MagicMock
from pathlib import Path

# Adicionar diretório raiz ao path para importações
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Importar os módulos a serem testados
from core.llm_integration import (
    LLMIntegration,
    LocalModelIntegration,
    APIModelIntegration,
    DeepSeekIntegration,
    GPTHuggingFaceIntegration,
    LLMFactory
)


# Testes para a classe base abstrata LLMIntegration
class TestLLMIntegration:
    """
    Testes para a classe base abstrata LLMIntegration.
    Como é uma classe abstrata, testamos apenas a inicialização básica.
    """
    
    def test_abstract_methods(self):
        """Verifica se os métodos abstratos estão definidos corretamente"""
        # Não podemos instanciar diretamente uma classe abstrata
        with pytest.raises(TypeError):
            LLMIntegration("test_model")


# Testes para a classe LocalModelIntegration
class TestLocalModelIntegration:
    """
    Testes para a classe base LocalModelIntegration.
    Usamos uma subclasse concreta para testar os métodos.
    """
    
    class ConcreteLocalModel(LocalModelIntegration):
        """Implementação concreta para testes"""
        async def generate_response(self, prompt, **kwargs):
            return f"Resposta para: {prompt}"
    
    @pytest.mark.asyncio
    async def test_load_model_success(self):
        """Testa carregamento bem-sucedido do modelo"""
        model = self.ConcreteLocalModel("test/model/path")
        
        # Mock para AutoTokenizer e AutoModelForCausalLM
        with patch("core.llm_integration.AutoTokenizer") as mock_tokenizer, \
             patch("core.llm_integration.AutoModelForCausalLM") as mock_model:
            
            # Configurar mocks
            mock_tokenizer.from_pretrained.return_value = MagicMock()
            mock_tokenizer.from_pretrained.return_value.pad_token = None
            mock_tokenizer.from_pretrained.return_value.eos_token = "<eos>"
            
            mock_model.from_pretrained.return_value = MagicMock()
            
            # Executar método
            result = await model.load_model()
            
            # Verificar resultado
            assert result is True
            assert model.is_loaded is True
            assert model.tokenizer is not None
            assert model.model is not None
            
            # Verificar chamadas aos mocks
            mock_tokenizer.from_pretrained.assert_called_once_with("test/model/path")
            mock_model.from_pretrained.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_load_model_failure(self):
        """Testa falha no carregamento do modelo"""
        model = self.ConcreteLocalModel("test/model/path")
        
        # Mock para AutoTokenizer que lança exceção
        with patch("core.llm_integration.AutoTokenizer") as mock_tokenizer:
            mock_tokenizer.from_pretrained.side_effect = Exception("Erro simulado")
            
            # Executar método
            result = await model.load_model()
            
            # Verificar resultado
            assert result is False
            assert model.is_loaded is False
    
    def test_cleanup(self):
        """Testa limpeza de recursos"""
        model = self.ConcreteLocalModel("test/model/path")
        
        # Precisamos garantir que o atributo model exista antes de testar
        model.model = MagicMock()
        model.is_loaded = True  # Adicionar esta linha
        
        with patch("core.llm_integration.torch.cuda") as mock_cuda:
            mock_cuda.is_available.return_value = True
            
            # Executar método
            model.cleanup()
            
            # Verificar chamadas
            mock_cuda.empty_cache.assert_called_once()
            assert model.model is None
            assert model.is_loaded is False  # Verificar que is_loaded foi alterado


# Testes para a classe APIModelIntegration
class TestAPIModelIntegration:
    """
    Testes para a classe base APIModelIntegration.
    Usamos uma subclasse concreta para testar os métodos.
    """
    
    class ConcreteAPIModel(APIModelIntegration):
        """Implementação concreta para testes"""
        async def generate_response(self, prompt, **kwargs):
            return f"API resposta para: {prompt}"
    
    @pytest.mark.asyncio
    async def test_load_model_success(self):
        """Testa configuração bem-sucedida do cliente API"""
        model = self.ConcreteAPIModel("test-model", "fake-api-key", "https://api.example.com")
        
        # Mock para OpenAI
        with patch("core.llm_integration.OpenAI") as mock_openai:
            mock_openai.return_value = MagicMock()
            
            # Executar método
            result = await model.load_model()
            
            # Verificar resultado
            assert result is True
            assert model.is_loaded is True
            assert model.client is not None
            
            # Verificar chamadas aos mocks
            mock_openai.assert_called_once_with(
                base_url="https://api.example.com", 
                api_key="fake-api-key"
            )
    
    @pytest.mark.asyncio
    async def test_load_model_no_base_url(self):
        """Testa configuração sem URL base"""
        model = self.ConcreteAPIModel("test-model", "fake-api-key")
        
        # Mock para OpenAI
        with patch("core.llm_integration.OpenAI") as mock_openai:
            mock_openai.return_value = MagicMock()
            
            # Executar método
            result = await model.load_model()
            
            # Verificar resultado
            assert result is True
            assert model.is_loaded is True
            
            # Verificar chamadas aos mocks
            mock_openai.assert_called_once_with(api_key="fake-api-key")
    
    @pytest.mark.asyncio
    async def test_load_model_failure(self):
        """Testa falha na configuração do cliente API"""
        model = self.ConcreteAPIModel("test-model", "fake-api-key")
        
        # Mock para OpenAI que lança exceção
        with patch("core.llm_integration.OpenAI") as mock_openai:
            mock_openai.side_effect = Exception("Erro simulado")
            
            # Executar método
            result = await model.load_model()
            
            # Verificar resultado
            assert result is False
            assert model.is_loaded is False


# Testes para a classe DeepSeekIntegration
class TestDeepSeekIntegration:
    """
    Testes para a implementação concreta DeepSeekIntegration.
    """
    
    @pytest.mark.asyncio
    async def test_generate_response_success(self):
        """Testa geração de resposta bem-sucedida"""
        model = DeepSeekIntegration("test/deepseek/path")
        model.is_loaded = True
        model.tokenizer = MagicMock()
        model.model = MagicMock()
        model.device = MagicMock()
        
        # Configurar mocks
        model.tokenizer.return_value = {"input_ids": MagicMock()}
        model.tokenizer.decode.return_value = "### Instruction:\nTeste\n\n### Response:\nResposta de teste"
        model.model.generate.return_value = [MagicMock()]
        
        # Executar método
        response = await model.generate_response("Teste")
        
        # Verificar resultado
        assert response == "Resposta de teste"
        assert model.model.generate.called
    
    @pytest.mark.asyncio
    async def test_generate_response_not_loaded(self):
        """Testa geração quando o modelo não está carregado"""
        model = DeepSeekIntegration("test/deepseek/path")
        model.is_loaded = False
        
        # Mock para load_model
        with patch.object(model, "load_model") as mock_load:
            mock_load.return_value = False
            
            # Executar método
            response = await model.generate_response("Teste")
            
            # Verificar resultado
            assert "Erro" in response
            mock_load.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_generate_response_exception(self):
        """Testa geração quando ocorre uma exceção"""
        model = DeepSeekIntegration("test/deepseek/path")
        model.is_loaded = True
        model.tokenizer = MagicMock()
        model.tokenizer.side_effect = Exception("Erro simulado")
        
        # Executar método
        response = await model.generate_response("Teste")
        
        # Verificar resultado
        assert "Erro na geração" in response


# Testes para a classe GPTHuggingFaceIntegration
class TestGPTHuggingFaceIntegration:
    """
    Testes para a implementação concreta GPTHuggingFaceIntegration.
    """
    
    def test_init_no_api_key(self, monkeypatch):
        """Testa inicialização sem API key"""
        # Remover variável de ambiente
        monkeypatch.delenv("HF_API_KEY", raising=False)
        
        # Verificar que inicialização falha
        with pytest.raises(ValueError, match="HF_API_KEY não encontrada"):
            GPTHuggingFaceIntegration()
    
    def test_init_with_api_key(self, monkeypatch):
        """Testa inicialização com API key"""
        # Configurar variável de ambiente
        monkeypatch.setenv("HF_API_KEY", "fake-api-key")
        
        # Inicializar modelo
        model = GPTHuggingFaceIntegration()
        
        # Verificar atributos
        assert model.model_name == "openai/gpt-oss-20b:novita"
        assert model.api_key == "fake-api-key"
        assert model.base_url == "https://router.huggingface.co/v1"
    
    @pytest.mark.asyncio
    async def test_generate_response_success(self, monkeypatch):
        """Testa geração de resposta bem-sucedida"""
        # Configurar variável de ambiente
        monkeypatch.setenv("HF_API_KEY", "fake-api-key")
        
        # Inicializar modelo
        model = GPTHuggingFaceIntegration()
        model.is_loaded = True
        
        # Criar mock para o cliente e resposta
        mock_message = MagicMock()
        mock_message.content = "Paris é a capital da França"
        
        mock_choice = MagicMock()
        mock_choice.message = mock_message
        
        mock_completion = MagicMock()
        mock_completion.choices = [mock_choice]
        
        mock_chat = MagicMock()
        mock_chat.completions.create.return_value = mock_completion
        
        mock_client = MagicMock()
        mock_client.chat = mock_chat
        
        model.client = mock_client
        
        # Executar método
        response = await model.generate_response("Qual é a capital da França?")
        
        # Verificar resultado
        assert response == "Paris é a capital da França"
        mock_chat.completions.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_generate_response_not_loaded(self, monkeypatch):
        """Testa geração quando o cliente não está configurado"""
        # Configurar variável de ambiente
        monkeypatch.setenv("HF_API_KEY", "fake-api-key")
        
        # Inicializar modelo
        model = GPTHuggingFaceIntegration()
        model.is_loaded = False
        
        # Mock para load_model
        with patch.object(model, "load_model") as mock_load:
            mock_load.return_value = False
            
            # Executar método
            response = await model.generate_response("Teste")
            
            # Verificar resultado
            assert "Erro" in response
            mock_load.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_generate_response_exception(self, monkeypatch):
        """Testa geração quando ocorre uma exceção"""
        # Configurar variável de ambiente
        monkeypatch.setenv("HF_API_KEY", "fake-api-key")
        
        # Inicializar modelo
        model = GPTHuggingFaceIntegration()
        model.is_loaded = True
        
        # Configurar mock que lança exceção
        mock_chat = MagicMock()
        mock_chat.completions.create.side_effect = Exception("Erro simulado")
        
        mock_client = MagicMock()
        mock_client.chat = mock_chat
        
        model.client = mock_client
        
        # Executar método
        response = await model.generate_response("Teste")
        
        # Verificar resultado
        assert "Erro na geração" in response


# Testes para a classe LLMFactory
class TestLLMFactory:
    """
    Testes para a fábrica de modelos LLM.
    """
    
    def test_create_deepseek_model(self, monkeypatch):
        """Testa criação de modelo DeepSeek"""
        # Mock para DeepSeekIntegration
        with patch("core.llm_integration.DeepSeekIntegration") as mock_deepseek:
            mock_deepseek.return_value = MagicMock()
            
            # Criar modelo
            model = LLMFactory.create_model("deepseek")
            
            # Verificar resultado
            assert mock_deepseek.called
            assert model is mock_deepseek.return_value
    
    def test_create_gpt_model(self, monkeypatch):
        """Testa criação de modelo GPT"""
        # Configurar variável de ambiente
        monkeypatch.setenv("HF_API_KEY", "fake-api-key")
        
        # Mock para GPTHuggingFaceIntegration
        with patch("core.llm_integration.GPTHuggingFaceIntegration") as mock_gpt:
            mock_gpt.return_value = MagicMock()
            
            # Criar modelo
            model = LLMFactory.create_model("gpt")
            
            # Verificar resultado
            assert mock_gpt.called
            assert model is mock_gpt.return_value
    
    def test_create_invalid_model(self):
        """Testa criação com tipo inválido"""
        with pytest.raises(ValueError, match="Tipo de modelo não suportado"):
            LLMFactory.create_model("modelo_inexistente")
    
    def test_create_deepseek_with_custom_path(self):
        """Testa criação de DeepSeek com caminho personalizado"""
        # Mock para DeepSeekIntegration
        with patch("core.llm_integration.DeepSeekIntegration") as mock_deepseek:
            mock_deepseek.return_value = MagicMock()
            
            # Criar modelo com caminho personalizado
            model = LLMFactory.create_model("deepseek", model_path="/caminho/personalizado")
            
            # Verificar resultado
            mock_deepseek.assert_called_once_with("/caminho/personalizado")
    
    def test_create_gpt_with_custom_name(self, monkeypatch):
        """Testa criação de GPT com nome personalizado"""
        # Configurar variável de ambiente
        monkeypatch.setenv("HF_API_KEY", "fake-api-key")
        
        # Mock para GPTHuggingFaceIntegration
        with patch("core.llm_integration.GPTHuggingFaceIntegration") as mock_gpt:
            mock_gpt.return_value = MagicMock()
            
            # Criar modelo com nome personalizado
            model = LLMFactory.create_model("gpt", model_name="modelo-personalizado")
            
            # Verificar resultado
            mock_gpt.assert_called_once_with(model_name="modelo-personalizado")


# Testes de integração para o fluxo completo
class TestLLMIntegrationFlow:
    """
    Testes de integração para o fluxo completo de uso dos modelos.
    """
    
    @pytest.mark.asyncio
    async def test_complete_flow(self, monkeypatch):
        """Testa fluxo completo de uso dos modelos"""
        # Configurar variável de ambiente
        monkeypatch.setenv("HF_API_KEY", "fake-api-key")
        
        # Mocks para as classes concretas
        with patch("core.llm_integration.DeepSeekIntegration") as mock_deepseek, \
             patch("core.llm_integration.GPTHuggingFaceIntegration") as mock_gpt:
            
            # Configurar mocks
            mock_deepseek_instance = AsyncMock()
            mock_deepseek_instance.load_model.return_value = True
            mock_deepseek_instance.generate_response.return_value = "Resposta do DeepSeek"
            mock_deepseek.return_value = mock_deepseek_instance
            
            mock_gpt_instance = AsyncMock()
            mock_gpt_instance.load_model.return_value = True
            mock_gpt_instance.generate_response.return_value = "Resposta do GPT"
            mock_gpt.return_value = mock_gpt_instance
            
            # Criar modelos usando a fábrica
            deepseek_model = LLMFactory.create_model("deepseek")
            gpt_model = LLMFactory.create_model("gpt")
            
            # Carregar modelos
            await deepseek_model.load_model()
            await gpt_model.load_model()
            
            # Gerar respostas
            prompt = "Qual é a capital da França?"
            response_ds = await deepseek_model.generate_response(prompt)
            response_gpt = await gpt_model.generate_response(prompt)
            
            # Verificar resultados
            assert response_ds == "Resposta do DeepSeek"
            assert response_gpt == "Resposta do GPT"
            
            # Verificar chamadas
            mock_deepseek_instance.load_model.assert_called_once()
            mock_deepseek_instance.generate_response.assert_called_once_with(prompt)
            
            mock_gpt_instance.load_model.assert_called_once()
            mock_gpt_instance.generate_response.assert_called_once_with(prompt)
            
            # Limpeza
            deepseek_model.cleanup()


# Executar testes se o arquivo for executado diretamente
if __name__ == "__main__":
    pytest.main(['-xvs', __file__])