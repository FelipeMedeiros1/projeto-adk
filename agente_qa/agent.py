import os

from google.adk.agents import Agent

from configuracoes.env import carregar_env_do_projeto
from .analise import agente_analise
from .automacao import agente_automacao
from .callbacks import (
    antes_do_agente,
    antes_do_modelo,
    depois_do_agente,
    depois_do_modelo,
)
from .desenho_testes import agente_desenho_testes
from .relatorios import agente_relatorios

carregar_env_do_projeto()

root_agent = Agent(
    name="agente_raiz_qa",
    model=os.getenv("MODEL", "gemini-2.0-flash"),
    description="Agente raiz para um sistema multi-agent de QA.",
    instruction=(
        "Voce e o agente principal de QA. Responda sempre em portugues do "
        "Brasil. Entenda a necessidade do usuario e delegue para "
        "agente_analise quando for analise de requisitos ou riscos, "
        "agente_desenho_testes quando for planejamento, checklist ou casos "
        "de teste, agente_automacao quando for estrategia de automacao, selecao de ferramentas ou PoC contextual, e "
        "agente_relatorios quando for relatorio de bug, evidencias ou resumo "
        "de execucao, tendencias de qualidade ou pipelines flaky. Se faltarem dados, faca perguntas objetivas."
    ),
    sub_agents=[
        agente_analise,
        agente_desenho_testes,
        agente_automacao,
        agente_relatorios,
    ],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
)
