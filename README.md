 (cd "$(git rev-parse --show-toplevel)" && git apply --3way <<'EOF' 
diff --git a/polymarket_system/README.md b/polymarket_system/README.md
new file mode 100644
index 0000000000000000000000000000000000000000..29545a630fe87470ad75bc6ec8f0d744efb8f802
--- /dev/null
+++ b/polymarket_system/README.md
@@ -0,0 +1,82 @@
+# Polymarket Auto Trader (Quant + Execução + Risco)
+
+Plataforma modular em Python para negociação automática no Polymarket, com foco em **valor esperado positivo** e **controle de risco**.
+
+## Arquitetura
+
+- `data_feed/`: WebSocket + polling de metadados; persiste book/trades/snapshots.
+- `feature_engineering/`: recursos microestruturais (desequilíbrio de book, spread, EWMA vol, tendências e fluxo agressivo).
+- `strategies/`: market making com gestão de inventário, order-flow imbalance, arbitragem estrutural e value betting.
+- `risk/`: limites por mercado/categoria/direção, stop diário, max drawdown, sizing tipo Kelly fracionário.
+- `execution/`: converte ordens lógicas para `py-clob-client`; cancela ordens envelhecidas.
+- `backtest/`: replay com slippage dependente de spread/profundidade + relatório.
+- `llm/`: camada opcional para sinais de notícias (auxiliar, nunca decisor final).
+- `dashboard/`: API FastAPI para P&L, ordens e healthcheck.
+- `scripts/`: ingestão histórica, backtest, paper trading e live runner.
+
+## Fundamentos quantitativos refletidos no design
+
+1. **Order book imbalance e fluxo agressivo** são usados como preditores de curtíssimo prazo (mercados eletrônicos e LOB).
+2. **Market making com skew de inventário** prioriza captura de spread sem acumular risco direcional excessivo.
+3. **Arbitragem estrutural (SIM + NÃO)** detecta inconsistências de precificação e monta carteiras hedgeadas.
+4. **Apostas de valor** exigem divergência relevante entre probabilidade estimada e probabilidade implícita de mercado.
+5. Em mercados de menor liquidez, o simulador penaliza execução com slippage por profundidade para reduzir sobreajuste.
+
+## Instalação
+
+```bash
+cd polymarket_system
+python -m venv .venv
+source .venv/bin/activate
+pip install -e .
+cp .env.example .env
+```
+
+## Configuração de credenciais
+
+Preencha no `.env`:
+
+- `POLYMARKET_PRIVATE_KEY`
+- `POLYMARKET_API_KEY`, `POLYMARKET_API_SECRET`, `POLYMARKET_PASSPHRASE`
+- `POLYMARKET_PROXY_ADDRESS` (se necessário)
+- `DATABASE_URL`
+
+## Execução
+
+### Ingestão de metadados/histórico
+```bash
+python -m polymarket_system.scripts.ingest_historical
+```
+
+### Backtest
+```bash
+python -m polymarket_system.scripts.run_backtest
+```
+
+### Paper trading
+```bash
+python -m polymarket_system.scripts.run_paper_trading
+```
+
+### Live trading
+> Só depois de validação por janela suficiente de backtest + paper trading.
+```bash
+python -m polymarket_system.scripts.run_live_trading
+```
+
+### Dashboard
+```bash
+uvicorn polymarket_system.dashboard.app:app --reload --port 8080
+```
+
+## Como adicionar novas estratégias
+
+1. Crie uma classe em `strategies/` herdando `Strategy`.
+2. Retorne lista de `Signal` com lógica paramétrica.
+3. Registre a estratégia em `strategies/router.py`.
+4. Ajuste `risk/manager.py` para limites/validação específicos.
+5. Adicione cenários de replay no `backtest/` e testes no `tests/`.
+
+## Aviso
+
+Não há garantia de lucro. Mercados de previsão podem ser eficientes; edge real é raro. A robustez depende de disciplina em risco, execução e avaliação fora da amostra.
 
EOF
)