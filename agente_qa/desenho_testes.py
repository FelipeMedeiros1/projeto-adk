import os

from google.adk.agents import Agent

from ferramentas.ferramentas_qa import criar_caso_teste, criar_checklist_teste
from .callbacks import (
    antes_do_agente,
    antes_da_ferramenta,
    antes_do_modelo,
    depois_do_agente,
    depois_da_ferramenta,
    depois_do_modelo,
)

MODELO = os.getenv("MODEL", "gemini-2.0-flash")

agente_teste_manual = Agent(
    name="agente_teste_manual",
    model=MODELO,
    description="Cria cenarios e casos de teste manuais.",
    instruction=(
        "Voce cria casos de teste manuais claros. Responda sempre em "
        "portugues do Brasil. Inclua pre-condicoes, massa de dados, passos, "
        "resultado esperado e prioridade."
    ),
    tools=[criar_caso_teste],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
    before_tool_callback=antes_da_ferramenta,
    after_tool_callback=depois_da_ferramenta,
)

agente_teste_exploratorio = Agent(
    name="agente_teste_exploratorio",
    model=MODELO,
    description="Sugere charters de teste exploratorio.",
    instruction=(
        "Voce sugere sessoes de teste exploratorio. Responda sempre em "
        "portugues do Brasil. Foque em riscos, heuristicas, fluxos alternativos "
        "e comportamento inesperado."
    ),
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
    before_tool_callback=antes_da_ferramenta,
    after_tool_callback=depois_da_ferramenta,
)

agente_desenho_testes = Agent(
    name="agente_desenho_testes",
    model=MODELO,
    description="Planeja cobertura e desenha testes de QA.",
    instruction=(
        "Voce coordena o desenho dos testes. Use os subagents para casos "
        "manuais e exploratorios, e a ferramenta criar_checklist_teste para "
        "criar checklists. Responda sempre em portugues do Brasil."
    ),
    sub_agents=[agente_teste_manual, agente_teste_exploratorio],
    tools=[criar_checklist_teste],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
    before_tool_callback=antes_da_ferramenta,
    after_tool_callback=depois_da_ferramenta,
)
