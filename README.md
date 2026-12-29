# Projeto ADK

Estrutura base para criar agents com Google ADK.

## Setup

Crie e ative um ambiente virtual local. A pasta `.adk` nao deve ser
versionada nem copiada entre maquinas; em cada maquina ela deve ser recriada.

```powershell
python -m venv .adk
.\.adk\Scripts\Activate.ps1
pip install -r requirements.txt
```

Se estiver usando Git Bash:

```bash
python -m venv .adk
source .adk/Scripts/activate
pip install -r requirements.txt
```

Crie o arquivo `.env` a partir do exemplo e preencha sua chave:

```powershell
Copy-Item .env.example .env
```

No Git Bash:

```bash
cp .env.example .env
```

Variaveis principais para rodar local:

```env
GOOGLE_API_KEY=sua_chave_google
GOOGLE_GENAI_USE_VERTEXAI=FALSE
MODEL=gemini-2.0-flash
API_BASE_URL=
```

O Python, as dependencias do `requirements.txt` e o arquivo `.env` precisam
estar configurados em qualquer outra maquina onde o projeto for usado.

## Rodar

```powershell
adk web
```

No ADK Web, selecione o agent `agente_qa`.

## Estrutura

```text
agente_qa/
    agent.py
    analise.py
    desenho_testes.py
    automacao.py
    relatorios.py
agente_basico/
  agent.py
  __init__.py
ferramentas/
  ferramentas_qa.py
configuracoes/
testes/
roteiros/
```

## Hierarquia do agent de QA

```text
agente_raiz_qa
  agente_analise
    agente_requisitos_qa
    agente_riscos_qa
  agente_desenho_testes
    agente_teste_manual
      criar_caso_teste
    agente_teste_exploratorio
    criar_checklist_teste
  agente_automacao
    agente_api
      agente_contrato_api
      agente_cenarios_api
        criar_cenario_teste_api
      agente_pytest_api
        criar_template_pytest_api
    agente_ui
  agente_relatorios
    agente_relatorio_bug
      criar_relatorio_bug
    agente_resumo_testes
```

## Automacao de API

Execute os testes de API com:

```powershell
pytest testes/api
```

Configure a URL base da API no `.env`:

```env
API_BASE_URL=https://sua-api.com
```

Se `API_BASE_URL` nao estiver configurada no ambiente, o teste de exemplo usa
uma API local temporaria apenas para validar a estrutura.

## Callbacks dos agents

O projeto usa callbacks de ciclo de vida dos agents:

```text
before_agent_callback -> antes_do_agente
after_agent_callback  -> depois_do_agente
```

Tambem usa callbacks de interacao com o LLM:

```text
before_model_callback -> antes_do_modelo
after_model_callback  -> depois_do_modelo
```

Eles ficam em `agente_qa/callbacks.py`, registram eventos no estado da sessao
em `historico_callbacks_qa` e tambem imprimem logs no console do `adk web`.
O callback antes do modelo adiciona uma instrucao dinamica de seguranca quando
possivel. O callback depois do modelo registra metadados da resposta.

E tambem callbacks de ferramentas:

```text
before_tool_callback -> antes_da_ferramenta
after_tool_callback  -> depois_da_ferramenta
```

Eles registram tentativas de uso, argumentos, resultado da tool e salvam o
ultimo resultado em `ultimo_resultado_ferramenta_qa` no estado da sessao.

## Agent Engine

Arquivos adicionados para preparar deploy no Agent Engine:

```text
agent_engine/
  manifesto.yaml
  arquitetura.md
  avaliacao.yaml
configuracoes/
  agent_engine.py
roteiros/
  validar_agent_engine.py
  deploy_agent_engine.py
requirements-agent-engine.txt
.github/workflows/validacao.yml
```

Valide a configuracao local:

```powershell
python roteiros/validar_agent_engine.py
```

Configure o `.env`:

```env
GOOGLE_CLOUD_PROJECT=seu-projeto-gcp
GOOGLE_CLOUD_LOCATION=us-central1
AGENT_ENGINE_STAGING_BUCKET=gs://seu-bucket-staging
AGENT_ENGINE_DISPLAY_NAME=Agente QA
```

Instale as dependencias opcionais de deploy:

```powershell
pip install -r requirements-agent-engine.txt
```

Execute o deploy:

```powershell
python roteiros/deploy_agent_engine.py
```

Arquitetura operacional:

```text
Cliente / API / ADK Web
  -> agente_qa
  -> Agent Engine
  -> Observabilidade
  -> Avaliacao
  -> CI/CD
```

Referencias oficiais:

- Agent Platform para escala, runtime, sessoes, memoria, observabilidade e avaliacao:
  https://docs.cloud.google.com/gemini-enterprise-agent-platform/scale
- Deploy de agents no Agent Runtime:
  https://docs.cloud.google.com/gemini-enterprise-agent-platform/scale/runtime/deploy-an-agent
- Tracing, logging e monitoring:
  https://docs.cloud.google.com/gemini-enterprise-agent-platform/scale/runtime/tracing
  https://docs.cloud.google.com/gemini-enterprise-agent-platform/scale/runtime/logging
  https://docs.cloud.google.com/gemini-enterprise-agent-platform/scale/runtime/monitoring
- Avaliacao de agents:
  https://docs.cloud.google.com/gemini-enterprise-agent-platform/optimize/evaluation/evaluate-agents

## Quality Insights
O novo subagente de relatórios analisa métricas de execução e candidatos a flakiness
sobre dados sanitizados (sem chamadas de rede pela ferramenta determinística).
Execute `python -m pytest testes/unit` para validar a lógica sem credenciais.
Consulte [docs/quality-insights.md](docs/quality-insights.md) para o contrato de
evidência e os limites de comparação. O envio semanal e SharePoint não estão implementados.

### Seleção contextual de ferramentas e PoC

O agente de automação agora delega decisões de ferramentas a
`agente_selecao_ferramentas`, que usa a função determinística
`recomendar_ferramenta_qa`. Antes da recomendação, identifica propósito,
objetivo, critérios de sucesso e pré-requisitos, além do tipo de aplicação,
escopo, integração, equipe e restrições. Com pesos explícitos e evidências
da mesma avaliação (`context_id`), compara candidatos, elimina os que
falham em critérios obrigatórios, sinaliza empates e propõe uma PoC para
critérios não avaliados. A ferramenta em uso pode ser recomendada
provisoriamente, sem afirmar superioridade ou ignorar restrições.
O resultado não autoriza compras, instalações ou migrações.
Não foram executadas PoCs comparativas reais ou chamadas ao modelo nesta
validação local; os testes cobrem a lógica de decisão.

#### Plano de execução da PoC

A função também retorna `poc_lifecycle`, com sete marcos: definição da ideia,
critérios de sucesso, recursos, cronograma, construção/execução do protótipo,
avaliação e melhoria, e apresentação da PoC. Os critérios pendentes por
candidato alimentam o plano de testes. Datas e responsáveis individuais
não confirmados ficam null; sugestões de papéis são referências.
`poc_progress` registra status e evidência de cada etapa, e
`poc_resources` descreve recursos e disponibilidade. Etapas declaradas
concluídas exigem responsável, referência de evidência e revisor; a
ferramenta não comprova aprovação externa ou execução real. O agente deve
solicitar os elementos faltantes e jamais inventar prazos ou resultados.

## Automacao tradicional e assistida por IA

O especialista `agente_maturidade_ia` compara cinco dimensoes: criacao de scripts,
manutencao, cobertura, execucao e dados de teste. A ferramenta
`avaliar_automacao_ia` exige contexto, fonte, execucao, revisor, resultado e
referencia do modelo (quando houver IA). A ausencia de evidencia nao equivale
a capacidade comprovada; falhas e resultados inconclusivos exigem revisao.
As evidencias sao declaradas pelo chamador e nao verificadas externamente.

O agente pode recomendar geracao de cenarios, reparos de seletores, priorizacao
por risco e dados sinteticos, mas nao implementa self-healing autonomo nem omite
a regressao obrigatoria. Scripts e ajustes propostos exigem validacao e revisao
humana, e dados sinteticos exigem isolamento e privacidade. Nao ha benchmark
comparativo ou ganho de desempenho comprovado nesta funcionalidade.

## Arquitetura de automacao de testes

O especialista `agente_arquitetura_testes` usa a ferramenta
`avaliar_arquitetura_testes` para mapear plataforma, paradigma, componentes,
tecnologias, propriedades externas, documentacao e dependencias. Recomenda
niveis de teste por tipo de componente, aponta lacunas de rastreabilidade
e propaga o impacto de mudancas declaradas do provedor aos consumidores.
Mapeamentos exigem referencia de origem. A ferramenta diferencia inventario
ausente de uma lista de dependencias explicitamente vazia. A estrategia
inclui testabilidade desde o desenho, CI, observabilidade, mocks e dados.
O grafo depende do inventario fornecido; testes mapeados nao comprovam
execucao ou cobertura e nao autorizam omitir regressao obrigatoria.

O controle da arquitetura inclui sete atributos: manutencao, extensibilidade,
confiabilidade, simultaneidade, distribuicao, seguranca e recuperacao.
`quality_controls` registra evidencias declaradas por contexto, fonte, execucao,
revisor e resultado. A ferramenta separa ausencia de evidencia de falha ou
resultado inconclusivo. `test_artifacts` mapeia planejamento, desenvolvimento,
execucao, analise de falhas e medicoes por ID, fonte, revisao e responsavel;
analise e medicoes exigem referencia a uma execucao mapeada. Esses registros
nao comprovam conclusao da etapa nem executam controles de seguranca,
paralelizacao ou recuperacao. O repositorio e a revisao identificam a configuracao
dos artefatos, sem alterar automaticamente o codigo-fonte.

A arquitetura em camadas inclui ambiente, planejamento, dados, aplicacao sob
teste, bibliotecas/utilitarios e relatorios, com adaptadores de execucao
selecionados por alvo declarado (`execution_targets`: web, desktop, mobile,
device_sensor, services). O `layer_inventory` distingue candidatos, componentes
declarados com fonte/versao e validacoes relatadas com execucao/revisor/resultado.
Alvos desconhecidos exigem contexto; camadas fora do escopo nao sao escolhidas
automaticamente. A ferramenta aponta inventario ausente e resultados que exigem
revisao. Ela nao instala ferramentas nem implementa integracoes externas;
a escolha depende da PoC e das restricoes de cada projeto.

## Selecao contextual de metodos de IA para QA

`recomendar_metodo_ia` compara baseline deterministico, ML supervisionado,
redes neurais para logs, analise temporal, aprendizado por reforco, busca
evolutiva, LLM/NLP e fuzzing conforme objetivo e pre-requisitos declarados.
O retorno traz lacunas, conflitos e planos de validacao para PoC; nao treina
modelos nem executa experimentos. Para flaky, exige fontes apropriadas,
rotulos/historico e divisao temporal quando pertinentes. Fuzzing e RL exigem
autorizacao e ambiente isolado; RL requer limites de acao e rollback.
LLM pode propor casos, traducao/manutencao de scripts, relatorios e suporte,
com revisao humana e validacao. Fuzzing nao e necessariamente IA.
Testim, Functionize, TestCraft, Appvance AI e Microsoft IntelliTest aparecem
apenas como referencias do material fornecido, sem verificacao atual de
disponibilidade, licenca ou compatibilidade e sem integracoes instaladas.

## QA RTK: compactador local de output para agentes

Utilitario Python independente, inspirado na ideia de reduzir ruido no output
de terminal antes de envia-lo a um LLM. Nao requer chave de API nem dependencias
adicionais. Pode ser chamado a partir de qualquer repositorio usando o caminho
absoluto do script.

```bash
python roteiros/qa_rtk.py --stats -- git status --short
python roteiros/qa_rtk.py --stats -- python -m pytest testes/api testes/unit
python roteiros/qa_rtk.py --profile diff-summary --stats -- git diff
python roteiros/qa_rtk.py --raw -- git diff
```

O modo seguro reduz somente repeticoes consecutivas identicas nao diagnosticas;
stderr e stdout de comandos com falha sao preservados integralmente. O modo
`diff-summary` e opt-in: mantem os cabecalhos de arquivos/hunks e indica
explicitamente as linhas de patch omitidas. Para revisao, auditoria de cobertura
ou alteracao de codigo, consulte o diff completo. O utilitario nao omite a
execucao de testes e propaga o exit code do processo. `--stats` mede bytes,
nao tokens exatos. `--raw-dir` permite salvar logs em um diretorio novo,
somente quando autorizado; logs podem conter segredos e nao devem ser
versionados. Sem essa opcao, nada e salvo. O comando e executado sem shell;
nao e indicado para comandos interativos e captura a saida em memoria.
As instrucoes `AGENTS.md` orientam agentes de codigo neste repositorio.
Nenhum hook global, configuracao do Codex ou pipeline CI e alterado.
