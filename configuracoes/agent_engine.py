import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ConfiguracaoAgentEngine:
    projeto: str
    regiao: str
    bucket_staging: str
    nome_exibicao: str
    recurso: str


def carregar_configuracao_agent_engine() -> ConfiguracaoAgentEngine:
    return ConfiguracaoAgentEngine(
        projeto=os.getenv("GOOGLE_CLOUD_PROJECT", ""),
        regiao=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1"),
        bucket_staging=os.getenv("AGENT_ENGINE_STAGING_BUCKET", ""),
        nome_exibicao=os.getenv("AGENT_ENGINE_DISPLAY_NAME", "Agente QA"),
        recurso=os.getenv("AGENT_ENGINE_RESOURCE_NAME", ""),
    )


def validar_configuracao_deploy(configuracao: ConfiguracaoAgentEngine) -> list[str]:
    pendencias = []

    if not configuracao.projeto:
        pendencias.append("GOOGLE_CLOUD_PROJECT")

    if not configuracao.regiao:
        pendencias.append("GOOGLE_CLOUD_LOCATION")

    if not configuracao.bucket_staging:
        pendencias.append("AGENT_ENGINE_STAGING_BUCKET")

    return pendencias

