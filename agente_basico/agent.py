import os

from google.adk.agents import Agent

from configuracoes.env import carregar_env_do_projeto

carregar_env_do_projeto()

root_agent = Agent(
    name="agente_basico",
    model=os.getenv("MODEL", "gemini-2.0-flash"),
    description="Um agente inicial ADK.",
    instruction=(
        "Voce e um agente assistente util. Responda sempre em portugues do "
        "Brasil, com clareza, e pergunte detalhes quando uma tarefa estiver "
        "ambigua."
    ),
)

