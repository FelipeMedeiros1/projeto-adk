import os

from google.adk.agents import Agent

from ferramentas.ferramentas_qa import (
    criar_cenario_teste_api,
    criar_template_pytest_api,
)
from .callbacks import (
    antes_do_agente,
    antes_da_ferramenta,
    antes_do_modelo,
    depois_do_agente,
    depois_da_ferramenta,
    depois_do_modelo,
)

MODELO = os.getenv("MODEL", "gemini-2.0-flash")

agente_contrato_api = Agent(
    name="agente_contrato_api",
    model=MODELO,
    description="Analisa contratos de API para automacao.",
    instruction=(
        "Voce e um QA especialista em contrato de API. Responda sempre em "
        "portugues do Brasil. Analise endpoints, metodos HTTP, status codes, "
        "schemas, headers, autenticacao, erros e compatibilidade."
    ),
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
    before_tool_callback=antes_da_ferramenta,
    after_tool_callback=depois_da_ferramenta,
)

agente_cenarios_api = Agent(
    name="agente_cenarios_api",
    model=MODELO,
    description="Cria cenarios de teste automatizado para API.",
    instruction=(
        "Voce cria cenarios de automacao de API. Responda sempre em portugues "
        "do Brasil. Cubra fluxo feliz, validacoes, erros, autorizacao, "
        "payloads invalidos, paginacao, filtros, idempotencia e limites."
    ),
    tools=[criar_cenario_teste_api],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
    before_tool_callback=antes_da_ferramenta,
    after_tool_callback=depois_da_ferramenta,
)

agente_pytest_api = Agent(
    name="agente_pytest_api",
    model=MODELO,
    description="Gera exemplos de automacao de API com pytest e requests.",
    instruction=(
        "Voce gera testes automatizados de API usando pytest e requests. "
        "Responda sempre em portugues do Brasil. Prefira codigo simples, "
        "asserts objetivos, uso de API_BASE_URL e dados de teste claros."
    ),
    tools=[criar_template_pytest_api],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
    before_tool_callback=antes_da_ferramenta,
    after_tool_callback=depois_da_ferramenta,
)

agente_api = Agent(
    name="agente_api",
    model=MODELO,
    description="Coordena automacao de testes de API.",
    instruction=(
        "Voce coordena automacao de API. Responda sempre em portugues do "
        "Brasil. Delegue para contrato, cenarios ou geracao de pytest conforme "
        "a necessidade. Oriente cobertura de status codes, payloads, "
        "autenticacao, erros, idempotencia, limites e contratos."
    ),
    sub_agents=[agente_contrato_api, agente_cenarios_api, agente_pytest_api],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
)

agente_ui = Agent(
    name="agente_ui",
    model=MODELO,
    description="Planeja testes automatizados de interface.",
    instruction=(
        "Voce e um QA de automacao UI. Responda sempre em portugues do Brasil. "
        "Sugira fluxos E2E, seletores estaveis, dados de teste e pontos de "
        "assertividade."
    ),
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
)

agente_automacao = Agent(
    name="agente_automacao",
    model=MODELO,
    description="Coordena estrategia de automacao de testes.",
    instruction=(
        "Voce coordena automacao de QA. Delegue para API ou UI conforme o "
        "tipo de teste. Responda sempre em portugues do Brasil e destaque "
        "o que vale ou nao automatizar."
    ),
    sub_agents=[agente_api, agente_ui],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
)
