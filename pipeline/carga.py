"""Carrega os arquivos de data/raw no DuckDB, no esquema bruto, sem transformar nada.

Os eventos mantêm o formato da exportação do GA4: uma linha por evento e os parâmetros em lista (event_params).
A coluna tabela_origem guarda de qual arquivo diário a linha veio, como o _TABLE_SUFFIX do BigQuery.
"""
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
BANCO = RAIZ / "autotech.duckdb"

COLUNAS_GA4 = """{
    event_date: 'VARCHAR', event_timestamp: 'BIGINT', event_name: 'VARCHAR',
    event_params: 'STRUCT("key" VARCHAR, "value" STRUCT(string_value VARCHAR, int_value BIGINT, float_value DOUBLE, double_value DOUBLE))[]',
    user_pseudo_id: 'VARCHAR', user_id: 'VARCHAR',
    device: 'STRUCT(category VARCHAR, operating_system VARCHAR)',
    geo: 'STRUCT(country VARCHAR, region VARCHAR)',
    traffic_source: 'STRUCT(source VARCHAR, medium VARCHAR, name VARCHAR)',
    collected_traffic_source: 'STRUCT(manual_source VARCHAR, manual_medium VARCHAR, manual_campaign_name VARCHAR)',
    platform: 'VARCHAR'
}"""


def carregar(banco=BANCO, origem=RAIZ / "data" / "raw"):
    origem = Path(origem)
    with duckdb.connect(str(banco)) as con:
        con.execute("CREATE SCHEMA IF NOT EXISTS bruto")
        con.execute(f"""
            CREATE OR REPLACE TABLE bruto.ga4_eventos AS
            SELECT * EXCLUDE (filename), regexp_extract(filename, 'events_(\\d{{8}})', 1) AS tabela_origem
            FROM read_json('{origem.as_posix()}/ga4/events_*.json.gz', format = 'newline_delimited', columns = {COLUNAS_GA4}, filename = true)
        """)
        for tabela, arquivo, tipos in [
            ("crm_leads", "crm/leads.csv", "{'created_at': 'TIMESTAMP'}"),
            ("crm_contratos", "crm/contratos.csv", "{'signed_at': 'TIMESTAMP', 'monthly_revenue': 'DECIMAL(12,2)'}"),
            ("midia_custos", "midia/custos.csv", "{'cost': 'DECIMAL(12,2)'}"),
        ]:
            con.execute(f"CREATE OR REPLACE TABLE bruto.{tabela} AS SELECT * FROM read_csv('{(origem / arquivo).as_posix()}', types = {tipos})")
        return {t: con.execute(f"SELECT COUNT(*) FROM bruto.{t}").fetchone()[0] for t in ("ga4_eventos", "crm_leads", "crm_contratos", "midia_custos")}


if __name__ == "__main__":
    for tabela, linhas in carregar().items():
        print(f"{tabela}: {linhas} linhas")
