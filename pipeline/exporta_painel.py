"""Gera site/dados.json, que alimenta o painel, a partir dos marts do dbt."""
import json
from decimal import Decimal
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent

CONSULTAS = {
    "funil": """SELECT trimestre, sessoes, sessoes_engajadas, formularios_iniciados, leads, demos, contratos, valor_contratado
                FROM mart_funil ORDER BY trimestre""",
    "canais": "SELECT trimestre, canal, sessoes, custo FROM mart_canais ORDER BY 1, 2",
    "atribuicao": """SELECT trimestre, modelo, canal, ROUND(leads, 4), ROUND(contratos, 4), ROUND(valor_contratado, 2)
                     FROM mart_atribuicao ORDER BY 1, 2, 3""",
    "mensal": "SELECT STRFTIME(mes, '%Y-%m'), sessoes, custo, leads, contratos, valor_contratado FROM mart_mensal ORDER BY 1",
    "jornada": "SELECT trimestre, sessoes_ate_o_lead, COUNT(*) FROM mart_leads GROUP BY ALL ORDER BY 1, 2",
    # medianas não podem ser somadas: cada recorte vem calculado ('' = período todo)
    "tempo": """SELECT COALESCE(trimestre, ''), porte, COUNT(*), ROUND(QUANTILE_CONT(dias_do_lead_ao_contrato, 0.25)),
                       ROUND(MEDIAN(dias_do_lead_ao_contrato)), ROUND(QUANTILE_CONT(dias_do_lead_ao_contrato, 0.75))
                FROM mart_leads WHERE fechou_contrato GROUP BY GROUPING SETS ((trimestre, porte), (porte)) ORDER BY 1, 2""",
    "segmentos": """SELECT trimestre, segmento, COUNT(*), COUNT(*) FILTER (WHERE teve_demo), COUNT(*) FILTER (WHERE fechou_contrato),
                           COALESCE(SUM(valor_contrato), 0)
                    FROM mart_leads GROUP BY ALL ORDER BY 1, 2""",
    "troca_de_canal": """SELECT trimestre, COUNT(*) FILTER (WHERE canal_primeiro_toque <> canal_ultimo_nao_direto), COUNT(*)
                         FROM mart_leads GROUP BY ALL ORDER BY 1""",
}


def limpa(v):
    return float(v) if isinstance(v, Decimal) else v


def main():
    with duckdb.connect(str(RAIZ / "autotech.duckdb"), read_only=True) as con:
        dados = {nome: [[limpa(v) for v in linha] for linha in con.execute(sql).fetchall()] for nome, sql in CONSULTAS.items()}
        cursor = con.execute("SELECT * FROM mart_qualidade_da_coleta")
        dados["qualidade"] = dict(zip([c[0] for c in cursor.description], cursor.fetchone()))
        dados["periodo"] = con.execute("SELECT STRFTIME(MIN(data_sessao), '%Y-%m-%d'), STRFTIME(MAX(data_sessao), '%Y-%m-%d') FROM int_sessoes").fetchone()
        dados["modelos_dbt"], dados["testes_dbt"] = contagem_dbt()
        for arquivo in sorted((RAIZ / "analises").glob("*.sql")):  # as consultas de exemplo precisam continuar rodando
            con.execute(arquivo.read_text(encoding="utf-8")).fetchall()

    # o que vai para o painel precisa fechar com o funil
    total_sessoes = sum(l[1] for l in dados["funil"])
    assert sum(l[2] for l in dados["canais"]) == total_sessoes, "sessões por canal não fecham com o funil"
    for modelo in ("primeiro_toque", "ultimo_nao_direto", "linear"):
        leads = sum(l[3] for l in dados["atribuicao"] if l[1] == modelo)
        assert abs(leads - sum(l[4] for l in dados["funil"])) < 0.01, f"leads do modelo {modelo} não fecham com o funil"

    destino = RAIZ / "site" / "dados.json"
    destino.write_text(json.dumps(dados, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{destino.relative_to(RAIZ)} atualizado")


def contagem_dbt():
    """Conta modelos e testes no manifesto do dbt, para o painel não citar um número desatualizado."""
    manifesto = json.loads((RAIZ / "autotech_dbt" / "target" / "manifest.json").read_text(encoding="utf-8"))
    tipos = [n["resource_type"] for n in manifesto["nodes"].values()]
    return tipos.count("model"), tipos.count("test")


if __name__ == "__main__":
    main()
