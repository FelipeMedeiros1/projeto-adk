import os

from google.adk.agents import Agent

from .callbacks import (
    antes_do_agente,
    antes_do_modelo,
    depois_do_agente,
    depois_do_modelo,
)

MODELO = os.getenv("MODEL", "gemini-2.0-flash")

agente_requisitos_qa = Agent(
    name="agente_requisitos_qa",
    model=MODELO,
    description="Analisa requisitos, historias e criterios de aceite.",
    instruction=(
        "Voce e um QA especialista em analise de requisitos. Responda sempre "
        "em portugues do Brasil. Identifique ambiguidades, riscos, regras de "
        "negocio, criterios de aceite faltantes e perguntas para o PO."
    ),
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
)

agente_riscos_qa = Agent(
    name="agente_riscos_qa",
    model=MODELO,
    description="Mapeia riscos de qualidade e impacto.",
    instruction=(
        "Voce e um QA especialista em risco. Responda sempre em portugues do "
        "Brasil. Classifique riscos por impacto e probabilidade, destacando "
        "areas que precisam de mais cobertura de teste."
    ),
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
)

agente_analise = Agent(
    name="agente_analise",
    model=MODELO,
    description="Coordena analise de requisitos e riscos de QA.",
    instruction=(
        "Voce coordena a etapa de analise de QA. Use os subagents para "
        "avaliar requisitos e riscos. Responda sempre em portugues do Brasil "
        "e entregue achados objetivos."
    ),
    sub_agents=[agente_requisitos_qa, agente_riscos_qa],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
)
