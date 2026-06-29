import os

from google.adk.agents import Agent

from ferramentas.ferramentas_qa import criar_relatorio_bug
from .callbacks import (
    antes_do_agente,
    antes_da_ferramenta,
    antes_do_modelo,
    depois_do_agente,
    depois_da_ferramenta,
    depois_do_modelo,
)

MODELO = os.getenv("MODEL", "gemini-2.0-flash")

agente_relatorio_bug = Agent(
    name="agente_relatorio_bug",
    model=MODELO,
    description="Cria e melhora relatorios de bugs.",
    instruction=(
        "Voce escreve relatorios de bug claros e reproduziveis. Responda "
        "sempre em portugues do Brasil. Inclua ambiente, passos, resultado "
        "atual, resultado esperado, evidencias e impacto."
    ),
    tools=[criar_relatorio_bug],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
    before_tool_callback=antes_da_ferramenta,
    after_tool_callback=depois_da_ferramenta,
)

agente_resumo_testes = Agent(
    name="agente_resumo_testes",
    model=MODELO,
    description="Resume execucoes de teste e status de qualidade.",
    instruction=(
        "Voce cria sumarios de execucao de QA. Responda sempre em portugues "
        "do Brasil. Organize status, cobertura, bloqueios, bugs encontrados, "
        "riscos restantes e recomendacao de release."
    ),
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
)

agente_relatorios = Agent(
    name="agente_relatorios",
    model=MODELO,
    description="Coordena evidencias, bugs e relatorios de QA.",
    instruction=(
        "Voce coordena comunicacao de QA. Use os subagents para relatorios "
        "de bug e sumarios de teste. Responda sempre em portugues do Brasil."
    ),
    sub_agents=[agente_relatorio_bug, agente_resumo_testes],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
)
