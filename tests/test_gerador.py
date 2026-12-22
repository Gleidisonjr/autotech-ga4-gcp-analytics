import hashlib
import sys
from datetime import datetime
from pathlib import Path

import duckdb
import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "gerador"))
sys.path.insert(0, str(RAIZ / "pipeline"))
from carga import carregar  # noqa: E402
from gera_dados import FIM, INICIO, Gerador  # noqa: E402


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    pasta = tmp_path_factory.mktemp("dados")
    g = Gerador(3000).roda()
    g.grava(pasta / "raw")
    carregar(pasta / "t.duckdb", pasta / "raw")
    return g, pasta


def resumo(pasta):
    h = hashlib.md5()
    for arquivo in sorted(Path(pasta).rglob("*.*")):
        h.update(arquivo.read_bytes())
    return h.hexdigest()


def test_mesma_semente_gera_os_mesmos_arquivos(base, tmp_path):
    Gerador(3000).roda().grava(tmp_path / "raw")
    assert resumo(tmp_path / "raw") == resumo(base[1] / "raw")


def test_todo_contrato_vem_de_um_lead_qualificado(base):
    g, _ = base
    status = {l["lead_id"]: l["status"] for l in g.leads}
    assert g.contratos and all(status[c["lead_id"]] == "qualified" for c in g.contratos)


def test_nada_acontece_fora_do_periodo(base):
    g, _ = base
    dias = [datetime.strptime(d, "%Y%m%d").date() for d in g.eventos]
    assert min(dias) >= INICIO and max(dias) <= FIM
    assert all(c["assinado_em"].date() <= FIM for c in g.contratos)


def test_carga_mantem_os_parametros_aninhados(base):
    g, pasta = base
    with duckdb.connect(str(pasta / "t.duckdb"), read_only=True) as con:
        eventos, com_sessao = con.execute("""
            SELECT COUNT(*), COUNT(*) FILTER (WHERE list_contains(list_transform(event_params, lambda p: p.key), 'ga_session_id'))
            FROM bruto.ga4_eventos
        """).fetchone()
        leads = con.execute("SELECT COUNT(*) FROM bruto.crm_leads").fetchone()[0]
    assert eventos == sum(len(l) for l in g.eventos.values())
    assert 0 < eventos - com_sessao < eventos * 0.05  # poucos eventos sem sessão, como em uma coleta real
    assert leads == len(g.leads)


def test_usuario_so_recebe_user_id_depois_do_cadastro(base):
    _, pasta = base
    with duckdb.connect(str(pasta / "t.duckdb"), read_only=True) as con:
        fora_de_ordem = con.execute("""
            WITH cadastro AS (
                SELECT user_pseudo_id, MIN(event_timestamp) AS quando FROM bruto.ga4_eventos WHERE event_name = 'form_submit' GROUP BY 1
            )
            SELECT COUNT(*) FROM bruto.ga4_eventos e LEFT JOIN cadastro c USING (user_pseudo_id)
            WHERE e.user_id IS NOT NULL AND (c.quando IS NULL OR e.event_timestamp < c.quando)
        """).fetchone()[0]
    assert fora_de_ordem == 0
