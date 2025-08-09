import asyncio
from core.llm_integration import DeepSeekIntegration
from core.config import config


async def simple_test():
    """Teste mais simples, sem verificações complexas"""
    print("🔄 Inicializando DeepSeek...")
    deepseek = DeepSeekIntegration(config.DEEPSEEK_MODEL_PATH)

    print("📚 Carregando modelo...")
    loaded = await deepseek.load_model()

    print(f"✅ Status do carregamento: {loaded}")

    # Teste direto de geração
    prompt = "Qual é o papel do Serafim na arquitetura Serah?"
    print(f"\n❓ Pergunta: {prompt}")
    print("🤖 Gerando resposta...")

    try:
        response = await deepseek.generate_response(prompt)

        print("\n" + "=" * 60)
        print("🎯 RESPOSTA DO DEEPSEEK:")
        print("=" * 60)
        print(response)
        print("=" * 60)

        # Verificar se é resposta real ou simulada
        if "Simulated generation" in response or "Simulated" in response:
            print("\n⚠️  NOTA: Esta é uma resposta simulada")
            print("Para ver resposta real, substitua o arquivo llm_integration.py")
        else:
            print("\n✅ Esta é uma resposta REAL do modelo DeepSeek!")

    except Exception as e:
        print(f"❌ Erro ao gerar resposta: {e}")


if __name__ == "__main__":
    asyncio.run(simple_test())