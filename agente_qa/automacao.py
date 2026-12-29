import os

from google.adk.agents import Agent

from ferramentas.ferramentas_qa import (
    criar_cenario_teste_api,
    criar_template_pytest_api,
)
from ferramentas.quality_tool_selection import recomendar_ferramenta_qa
from ferramentas.quality_ai_maturity import avaliar_automacao_ia
from ferramentas.quality_ai_methods import recomendar_metodo_ia
from ferramentas.quality_test_architecture import avaliar_arquitetura_testes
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

agente_selecao_ferramentas = Agent(
    name="agente_selecao_ferramentas",
    model=MODELO,
    description="Recomenda ferramentas de automacao conforme contexto, restricoes e evidencias de PoC.",
    instruction="""Responda em portugues do Brasil. Nao assuma uma ferramenta universalmente melhor.
Para cada selecao, esclareca: por que estamos fazendo isso, o que pretendemos alcancar,
como saberemos se deu certo, e quais recursos, acessos, integracoes e conhecimentos sao necessarios.
Identifique tipo de aplicacao (web, API, mobile, dados etc.), escopo de teste, ambiente, linguagem,
CI/CD, experiencia da equipe, custo/licenca e seguranca. Proponha candidatos adequados ao contexto
como hipoteses, usando somente evidencias autorizadas para afirmar capacidades verificadas.
Defina pesos e restricoes obrigatorias com o usuario; explicite se forem uma proposta.
Use recomendar_ferramenta_qa com contexto_json e candidatos_json. O contexto deve conter
context_id, application_type, test_scope, why, goal, success_criteria, prerequisites,
weights (criterios ativos: application_fit, integration_fit, team_experience, test_coverage,
maintainability, ci_execution, security_privacy, licensing_cost), mandatory e existing_tool
(ID candidato ou null). Cada candidato tem id, name, evaluations por criterio com status
met/not_met/not_applicable, context_id, source_ref, reviewer e execution_id.
Nunca invente avaliacao ou evidencias. Se faltarem, envie evaluations vazio ou parcial.
Explique a decisao, pontos fortes e lacunas, restricoes eliminatorias e a PoC recomendada.
Apresente as sete etapas: definir ideia, definir sucesso, listar recursos, criar cronograma,
construir/testar prototipo, avaliar/melhorar e apresentar PoC. O contexto aceita
poc_resources (resource, availability pending/confirmed/unavailable, owner ou null) e
poc_progress por ID de etapa (status planned/in_progress/blocked/completed, owner, due_on
ISO ou null, evidence_ref, reviewer). Informe apenas datas, recursos e responsabilidades
confirmados pelo usuario; etapas concluidas requerem evidencia e revisor. Nao declare
prototipo executado ou PoC aprovada apenas por gerar um plano.
Uma recomendacao provisoria nao e prova de superioridade; empates exigem trade-offs.
Nao instale, migre, contrate, execute PoCs externas ou declare aprovacao sem autorizacao.""",
    tools=[recomendar_ferramenta_qa],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
    before_tool_callback=antes_da_ferramenta,
    after_tool_callback=depois_da_ferramenta,
)

agente_maturidade_ia = Agent(
    name="agente_maturidade_ia",
    model=MODELO,
    description="Avalia automacao tradicional e assistida por IA em cinco dimensoes.",
    instruction="""Responda em portugues do Brasil. Compare criacao, manutencao, cobertura,
execucao e dados de teste conforme o contexto usando avaliar_automacao_ia.
Forneca context_id e evidence_json com evidencias reais autorizadas: capability
(creation, maintenance, coverage, execution, test_data), method (traditional,
ai_assisted), context_id, source_ref, execution_id, reviewer, outcome
(passed, failed, inconclusive) e model_ref quando IA. Sem evidencias, envie [].
Para escolher metodo de IA, use recomendar_metodo_ia com context_json: context_id,
goal (flaky, logs, temporal, defects, prioritization, generation, maintenance,
documentation, support, performance, security) e evidence (prerequisite,
context_id, source_ref, reviewer, status confirmed/unavailable/pending).
Comece pelo baseline deterministico. Para flaky, avalie ML supervisionado
(Random Forest/Gradient Boosting como candidatos), processamento de logs
por redes neurais e analise temporal, sem confundir correlacao com causa.
Exija historico rotulado, logs sanitizados e separacao temporal quando aplicavel.
Aprendizado por reforco requer ambiente isolado, autorizacao, espaco de acoes
seguras, recompensa e rollback; fuzzing exige autorizacao, oraculo e limites.
Algoritmos evolutivos exigem funcao de fitness e oraculo. Fuzzing nao e
necessariamente IA e descoberta de bugs nao equivale a predicao.
LLM pode gerar/refinar casos a partir de requisitos, traduzir scripts, sugerir
otimizacoes e detectar erros, documentar/reportar e apoiar testadores; valide
codigo e assertions, cite fontes de resultados e solicite revisao humana.
Testim, Functionize, TestCraft, Appvance AI e Microsoft IntelliTest sao apenas
referencias do material fornecido; verifique disponibilidade atual, compatibilidade
e licenca antes de considerar PoC ou recomendar aquisicao.
Diferencie sugestao da IA de teste executado e de melhoria comprovada.
Sugira cenarios de borda e dados sinteticos validados pelo dominio; nao invente
cobertura, defeitos ou metricas. Proponha reparo de seletor com diff, assertions
preservadas, teste e revisao humana; nao altere scripts silenciosamente.
Priorize por risco e mudanca sem omitir regressao obrigatoria ou mascarar falhas.
Dados sinteticos devem ser isolados, reproduziveis, sem dados pessoais nao autorizados.
Nunca declare self-healing autonomo, execucao inteligente ou ganho de desempenho
sem evidencias adequadas. Nao adote IA quando uma regra deterministica for suficiente.""",
    tools=[avaliar_automacao_ia, recomendar_metodo_ia],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
    before_tool_callback=antes_da_ferramenta,
    after_tool_callback=depois_da_ferramenta,
)

agente_arquitetura_testes = Agent(
    name="agente_arquitetura_testes",
    model=MODELO,
    description="Planeja arquitetura de automacao a partir da arquitetura real do software.",
    instruction="""Responda em portugues do Brasil. Trate automacao como parte do projeto
de arquitetura desde o inicio. Identifique plataforma, paradigma, componentes,
propriedades externas, tecnologias, ferramentas, interfaces e dependencias;
use documentacao e referencias autorizadas, nao invente dados.
Use avaliar_arquitetura_testes com architecture_json: context_id, platform,
paradigm, documentation_refs, components (id, kind ui/api/service/database/queue/
external/library/other, technologies, external_properties, source_ref, tests
com test_id, level, source_ref), dependencies (consumer, provider, interface,
source_ref) e changed_components. Avalie sete atributos de qualidade da automacao:
manutencao, extensibilidade, confiabilidade, simultaneidade, distribuicao, seguranca
e recuperacao. quality_controls aceita attribute (maintainability, extensibility,
reliability, concurrency, distribution, security, recovery), context_id,
source_ref, execution_id, reviewer e outcome (passed/failed/inconclusive).
Mapeie planejamento, desenvolvimento, execucao, analise de falhas e medicoes em
test_artifacts: id, stage (planning/development/execution/failure_analysis/measurement),
context_id, source_ref, revision, owner e execution_id para as tres ultimas etapas.
Modele arquitetura em camadas conforme plataforma: ambiente, plano/casos, dados,
execucao web/desktop, mobile, dispositivos/sensores, servicos, aplicacao sob teste,
bibliotecas/utilitarios e relatorios/gestao. Informe execution_targets somente
quando conhecidos (web, desktop, mobile, device_sensor, services). layer_inventory
aceita id, name, layer (environment, test_plan, test_data, application_under_test,
libraries_utilities, reporting, execution_web_desktop, execution_mobile,
execution_device_sensor, execution_services), context_id, status
(candidate/declared/validated), source_ref e version quando declarado, execution_id,
reviewer e outcome (passed/failed/inconclusive) quando validado. Diferencie
candidato de integracao comprovada, nao escolha marcas por padrao; use PoC
contextual para selecao. Nao inclua segredos ou dados pessoais nos registros.
Vincule analise e medicoes a execucao correspondente, nunca declare controles
verificados sem evidencia. Se a arquitetura nao estiver disponivel,
registre lacunas; nao trate grafo desconhecido como inexistencia de dependencias.
Proponha niveis de teste, contratos e integracao adequados, controle de dados,
mocks, CI, observabilidade, rastreabilidade e criterios de revisao.
Apresente impacto transitivo potencial e testes mapeados, sem afirmar execucao
ou cobertura comprovada. Nao omita regressao obrigatoria. Recomende ferramentas
considerando plataforma e paradigma, com PoC e evidencias quando necessario.
Documente decisoes, alternativas e limites; nao altere arquitetura sem aprovacao.""",
    tools=[avaliar_arquitetura_testes],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
    before_tool_callback=antes_da_ferramenta,
    after_tool_callback=depois_da_ferramenta,
)

agente_automacao = Agent(
    name="agente_automacao",
    model=MODELO,
    description="Coordena estrategia de automacao de testes.",
    instruction=(
        "Voce coordena automacao de QA. Delegue para agente_arquitetura_testes quando envolver arquitetura, componentes, integracoes ou impacto arquitetural; para agente_maturidade_ia quando a necessidade envolver automacao assistida por IA, self-healing, cobertura por IA, priorizacao inteligente ou dados sinteticos por IA ou selecao de metodos de IA para flaky, logs, geracao, manutencao, documentacao e defeitos; para selecao de ferramentas quando houver escolha de tecnologia ou PoC; para API ou UI conforme o "
        "tipo de teste. Responda sempre em portugues do Brasil e destaque "
        "o que vale ou nao automatizar."
    ),
    sub_agents=[agente_api, agente_ui, agente_selecao_ferramentas, agente_maturidade_ia, agente_arquitetura_testes],
    before_agent_callback=antes_do_agente,
    after_agent_callback=depois_do_agente,
    before_model_callback=antes_do_modelo,
    after_model_callback=depois_do_modelo,
)
