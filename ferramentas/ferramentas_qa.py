def criar_checklist_teste(funcionalidade: str, nivel_risco: str = "medio") -> dict:
    """Cria uma checklist basica de QA para uma funcionalidade."""
    return {
        "funcionalidade": funcionalidade,
        "nivel_risco": nivel_risco,
        "itens": [
            "validar fluxo feliz",
            "validar campos obrigatorios",
            "validar mensagens de erro",
            "validar permissoes e regras de negocio",
            "validar responsividade quando houver interface",
            "validar regressao em areas relacionadas",
        ],
    }


def criar_caso_teste(titulo: str, pre_condicao: str = "") -> dict:
    """Cria um caso de teste manual em formato padrao."""
    return {
        "titulo": titulo,
        "pre_condicao": pre_condicao or "usuario com acesso valido ao sistema",
        "passos": [
            "acessar a funcionalidade",
            "preencher os dados necessarios",
            "executar a acao principal",
            "observar o resultado apresentado",
        ],
        "resultado_esperado": (
            "o sistema deve executar a acao com sucesso e exibir feedback claro"
        ),
    }


def criar_relatorio_bug(titulo: str, severidade: str = "media") -> dict:
    """Cria um template de bug report para QA."""
    return {
        "titulo": titulo,
        "severidade": severidade,
        "secoes": [
            "ambiente",
            "versao/build",
            "pre-condicoes",
            "passos para reproduzir",
            "resultado atual",
            "resultado esperado",
            "evidencias",
            "impacto",
        ],
    }


def criar_cenario_teste_api(
    metodo: str,
    endpoint: str,
    status_esperado: int = 200,
) -> dict:
    """Cria um cenario base para automacao de API."""
    return {
        "metodo": metodo.upper(),
        "endpoint": endpoint,
        "status_esperado": status_esperado,
        "validacoes": [
            "validar status code",
            "validar tempo de resposta aceitavel",
            "validar schema do response quando houver contrato",
            "validar campos obrigatorios do payload",
            "validar mensagens de erro para entradas invalidas",
        ],
    }


def criar_template_pytest_api(
    metodo: str,
    endpoint: str,
    status_esperado: int = 200,
) -> dict:
    """Gera um template simples de teste de API com pytest e requests."""
    metodo_lower = metodo.lower()
    nome_teste = endpoint.strip("/").replace("/", "_") or "api"
    return {
        "nome_arquivo": f"test_{nome_teste}.py",
        "codigo": (
            "import os\n\n"
            "import requests\n\n\n"
            f"def test_{metodo_lower}_{nome_teste}():\n"
            "    base_url = os.getenv(\"API_BASE_URL\")\n"
            "    assert base_url, \"API_BASE_URL nao configurada\"\n\n"
            f"    response = requests.{metodo_lower}(f\"{{base_url}}{endpoint}\", timeout=10)\n\n"
            f"    assert response.status_code == {status_esperado}\n"
        ),
    }

