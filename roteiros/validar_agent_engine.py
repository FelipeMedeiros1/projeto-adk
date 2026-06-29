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

    print(f"Agent carregado: {root_agent.name}")
    print(f"Subagents: {[agent.name for agent in root_agent.sub_agents]}")
    print(f"Projeto: {configuracao.projeto or 'nao configurado'}")
    print(f"Regiao: {configuracao.regiao}")
    print(f"Bucket staging: {configuracao.bucket_staging or 'nao configurado'}")

    if pendencias:
        print("Pendencias para deploy:")
        for item in pendencias:
            print(f"- {item}")
        return

    print("Configuracao minima para Agent Engine pronta.")


if __name__ == "__main__":
    main()
