import asyncio
from loguru import logger
from typing import Dict, Any

from core.ml_pipeline import ML_Pipeline

logger.add("../logs/serah_system.log", rotation="10 MB", compression="zip", level="INFO")

class Serafim:
    def __init__(self, ml_pipeline):
        logger.info("Inicializando Serafim (Orquestrador Central)")
        self.ml_pipeline = ml_pipeline
        self.registered_agents: Dict[str, Any] = {}

    def register_agent(self, agent_name: str, agent_instance: Any):
        logger.info(f"Registrando agente: {agent_name}")
        self.registered_agents[agent_name] = agent_instance

    async def orchestrate_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        logger.info(f"Orquestrando tarefa: {task_data.get('task_id')}")
        # Exemplo de roteamento simples (a ser expandido com lógica de ML)
        agent_name = task_data.get("target_agent", "Anjo") # Default para Anjo

        if agent_name not in self.registered_agents:
            logger.warning(f"Agente {agent_name} não registrado. Roteando para Anjo.")
            agent_name = "Anjo"

        agent = self.registered_agents.get(agent_name)
        if not agent:
            logger.error(f"Falha ao encontrar agente {agent_name} mesmo após fallback.")
            return {"task_id": task_data.get('task_id'), "status": "failed", "error": "Agent not found"}

        logger.info(f"Roteando tarefa {task_data.get('task_id')} para o agente {agent_name}")
        # Simula o processamento da tarefa pelo agente
        try:
            result = await agent.process_task(task_data)
            # O pipeline ML pode ser usado para análise pós-processamento ou aprendizado
            await self.ml_pipeline.incremental_learning({"task_id": task_data.get('task_id'), "result": result})
            return result
        except Exception as e:
            logger.error(f"Erro ao processar tarefa com agente {agent_name}: {e}")
            return {"task_id": task_data.get('task_id'), "status": "failed", "error": str(e)}

    async def balance_load(self):
        logger.info("Balanceando carga entre agentes (placeholder)...")
        # Lógica futura para balanceamento de carga
        pass


if __name__ == "__main__":

    class MockAgent:
        def __init__(self, name):
            self.name = name
            logger.info(f"MockAgent {self.name} inicializado.")

        async def process_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
            logger.info(f"MockAgent {self.name} processando tarefa: {task_data.get('task_id')}")
            await asyncio.sleep(0.05)
            return {"task_id": task_data.get('task_id'), "agent": self.name, "status": "completed", "data": task_data.get('data')}

    async def main():
        ml_pipeline = ML_Pipeline()
        serafim = Serafim(ml_pipeline)

        anjo_agent = MockAgent("Anjo")
        code_agent = MockAgent("CodeAgent")

        serafim.register_agent("Anjo", anjo_agent)
        serafim.register_agent("CodeAgent", code_agent)

        task1 = {"task_id": "task_001", "data": "Hello World", "target_agent": "Anjo"}
        task2 = {"task_id": "task_002", "data": "Generate Python code", "target_agent": "CodeAgent"}
        task3 = {"task_id": "task_003", "data": "Unknown agent task"} # Teste de fallback

        results = await asyncio.gather(
            serafim.orchestrate_task(task1),
            serafim.orchestrate_task(task2),
            serafim.orchestrate_task(task3)
        )

        for res in results:
            print(f"Resultado da orquestração: {res}")

    asyncio.run(main())

