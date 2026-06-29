import sys
from pathlib import Path

RAIZ_PROJETO = Path(__file__).resolve().parents[1]
if str(RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROJETO))

from agente_qa.agent import root_agent
from configuracoes.agent_engine import (
    carregar_configuracao_agent_engine,
    validar_configuracao_deploy,
)


def main() -> None:
    configuracao = carregar_configuracao_agent_engine()
    pendencias = validar_configuracao_deploy(configuracao)

    if pendencias:
        nomes = ", ".join(pendencias)
        raise SystemExit(f"Configure as variaveis obrigatorias antes do deploy: {nomes}")

    try:
        import vertexai
        from vertexai import agent_engines
        from vertexai.preview import reasoning_engines
    except ModuleNotFoundError as erro:
        raise SystemExit(
            "Dependencias do Agent Engine nao instaladas. Execute: "
            "pip install -r requirements-agent-engine.txt"
        ) from erro

    vertexai.init(
        project=configuracao.projeto,
        location=configuracao.regiao,
        staging_bucket=configuracao.bucket_staging,
    )

    app = reasoning_engines.AdkApp(
        agent=root_agent,
        enable_tracing=True,
    )

    remote_agent = agent_engines.create(
        agent_engine=app,
        display_name=configuracao.nome_exibicao,
        requirements=[
            "google-adk",
            "python-dotenv",
            "requests",
        ],
        extra_packages=[
            "agente_qa",
            "configuracoes",
            "ferramentas",
        ],
    )

    print("Agent publicado no Agent Engine.")
    print(remote_agent.resource_name)


if __name__ == "__main__":
    main()
