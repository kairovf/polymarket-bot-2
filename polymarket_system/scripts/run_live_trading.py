"""Entrypoint live: exige validação prévia em backtest e paper trading."""

from polymarket_system.logging_utils import configure_logging
from polymarket_system.db import init_db


def main() -> None:
    configure_logging()
    init_db()
    print("Live trading runner inicializado. Integre scheduler/loops de produção aqui.")


if __name__ == "__main__":
    main()
