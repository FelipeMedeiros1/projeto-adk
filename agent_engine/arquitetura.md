# Arquitetura Agent Engine

Este projeto esta organizado para evoluir de um agent ADK local para um agent
publicado em Agent Engine.

## Fluxo

```text
Cliente / API / ADK Web
  -> agente_qa
  -> Agent Engine
  -> Observabilidade
  -> Avaliacao
  -> CI/CD
```

## Componentes

| Componente | Papel no projeto |
| --- | --- |
| `agente_qa` | Agent ADK principal com subagents de QA. |
| `agent_engine/manifesto.yaml` | Metadados operacionais do agent. |
| `roteiros/validar_agent_engine.py` | Validacao local antes do deploy. |
| `roteiros/deploy_agent_engine.py` | Publicacao no Agent Engine quando GCP estiver configurado. |
| `agente_qa/callbacks.py` | Eventos de agent, modelo e ferramentas. |
| `testes/api` | Base de automacao usada no pipeline. |

## Observabilidade

Os callbacks gravam eventos no estado da sessao:

```text
historico_callbacks_qa
ultimo_resultado_ferramenta_qa
```

Em ambiente Agent Engine, estes eventos complementam a observabilidade nativa
do runtime, como traces, logs e metricas.

## Avaliacao

O arquivo `agent_engine/avaliacao.yaml` define criterios iniciais de qualidade
para avaliar respostas do agent:

```text
clareza
cobertura_de_qa
acao_recomendada
seguranca
portugues_br
```

## CI/CD

O workflow `.github/workflows/validacao.yml` executa:

```text
pip install -r requirements.txt
python roteiros/validar_agent_engine.py
pytest testes/api
```

O deploy fica separado e deve ser executado apenas quando as credenciais e
variaveis de GCP estiverem configuradas.

