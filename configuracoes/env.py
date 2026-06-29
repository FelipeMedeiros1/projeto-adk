def carregar_env_do_projeto() -> None:
    """Carrega o .env quando python-dotenv estiver instalado."""
    try:
        from dotenv import load_dotenv
    except ModuleNotFoundError:
        return

    load_dotenv()

