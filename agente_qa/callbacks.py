from datetime import datetime, timezone
from typing import Any


def _registrar_evento(contexto: Any, etapa: str, dados: dict[str, Any] | None = None) -> None:
    nome_agente = getattr(contexto, "agent_name", "agente_desconhecido")
    evento = {
        "agente": nome_agente,
        "etapa": etapa,
        "invocacao": getattr(contexto, "invocation_id", ""),
        "momento": datetime.now(timezone.utc).isoformat(),
    }
    if dados:
        evento["dados"] = dados

    try:
        historico = list(contexto.state.get("historico_callbacks_qa", []))
        historico.append(evento)
        contexto.state["historico_callbacks_qa"] = historico
    except Exception:
        pass

    print(f"[callback:{etapa}] {nome_agente}")


def _texto_da_resposta(resposta: Any) -> str:
    partes = getattr(getattr(resposta, "content", None), "parts", None) or []
    textos = []

    for parte in partes:
        texto = getattr(parte, "text", None)
        if texto:
            textos.append(texto)

    return "\n".join(textos)


def _nome_da_ferramenta(ferramenta: Any) -> str:
    return (
        getattr(ferramenta, "name", None)
        or getattr(ferramenta, "__name__", None)
        or ferramenta.__class__.__name__
    )


def antes_do_agente(contexto: Any) -> None:
    """Executa antes do agent iniciar."""
    _registrar_evento(contexto, "antes")
    return None


def depois_do_agente(contexto: Any) -> None:
    """Executa depois do agent finalizar."""
    _registrar_evento(contexto, "depois")
    return None


def antes_do_modelo(contexto: Any, requisicao_llm: Any) -> None:
    """Executa antes da chamada ao modelo."""
    dados = {
        "modelo": getattr(requisicao_llm, "model", None),
        "quantidade_conteudos": len(getattr(requisicao_llm, "contents", []) or []),
    }

    try:
        config = getattr(requisicao_llm, "config", None)
        instrucao_atual = getattr(config, "system_instruction", None)
        instrucao_dinamica = (
            "Responda sempre em portugues do Brasil e nao exponha segredos, "
            "tokens, chaves ou dados sensiveis."
        )
        if config and not instrucao_atual:
            config.system_instruction = instrucao_dinamica
            dados["instrucao_dinamica"] = "adicionada"
    except Exception as erro:
        dados["erro_ao_ajustar_config"] = str(erro)

    _registrar_evento(contexto, "antes_modelo", dados)
    return None


def depois_do_modelo(contexto: Any, resposta_llm: Any) -> None:
    """Executa depois da resposta do modelo."""
    texto = _texto_da_resposta(resposta_llm)
    dados = {
        "modelo_versao": getattr(resposta_llm, "model_version", None),
        "finish_reason": str(getattr(resposta_llm, "finish_reason", "") or ""),
        "erro_codigo": getattr(resposta_llm, "error_code", None),
        "tamanho_resposta": len(texto),
    }

    _registrar_evento(contexto, "depois_modelo", dados)
    return None


def antes_da_ferramenta(ferramenta: Any, argumentos: dict[str, Any], contexto: Any) -> None:
    """Executa antes de uma ferramenta ser chamada."""
    nome_ferramenta = _nome_da_ferramenta(ferramenta)
    dados = {
        "ferramenta": nome_ferramenta,
        "argumentos": dict(argumentos),
    }

    _registrar_evento(contexto, "antes_ferramenta", dados)
    print(f"[tool:antes] {nome_ferramenta}")
    return None


def depois_da_ferramenta(
    ferramenta: Any,
    argumentos: dict[str, Any],
    contexto: Any,
    resultado: dict[str, Any],
) -> None:
    """Executa depois de uma ferramenta finalizar."""
    nome_ferramenta = _nome_da_ferramenta(ferramenta)
    resumo = {
        "ferramenta": nome_ferramenta,
        "argumentos": dict(argumentos),
        "tipo_resultado": type(resultado).__name__,
        "resultado": resultado,
    }

    try:
        contexto.state["ultimo_resultado_ferramenta_qa"] = resumo
    except Exception:
        pass

    _registrar_evento(contexto, "depois_ferramenta", resumo)
    print(f"[tool:depois] {nome_ferramenta}")
    return None
