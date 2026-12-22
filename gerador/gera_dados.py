"""Gera os dados fictícios do projeto, no formato da exportação do GA4 para o BigQuery.

Saída em data/raw/:
  ga4/events_AAAAMMDD.json.gz   uma "tabela" por dia, com event_params aninhado, como na exportação real
  crm/leads.csv, crm/contratos.csv
  midia/custos.csv

Tudo sai de uma semente fixa: rodar de novo produz os mesmos arquivos. Os padrões (qual canal converte mais,
quanto tempo um contrato leva) foram escolhidos aqui, então mostram o método de análise, não o mercado.

    python gerador/gera_dados.py                  # base completa, cerca de 48 mil visitantes
    python gerador/gera_dados.py --usuarios 2000  # base pequena, para testes
"""
import argparse
import csv
import gzip
import json
import random
import shutil
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
INICIO, FIM = date(2025, 7, 1), date(2026, 6, 30)
BRT = timezone(timedelta(hours=-3))
SITE, SITE_INTERNO = "https://www.autotech.example", "https://staging.autotech.example"
FEIRA = (date(2026, 3, 9), date(2026, 3, 29))  # campanha extra da feira de frotas

# fatia: parte dos visitantes novos; cpc: custo por clique em R$; inicia/envia: formulário;
# demo/fecha: avanço no funil depois do lead; enterprise: parte dos leads que são empresas grandes
CANAIS = {
    "google_organico": dict(source="google", medium="organic", campanhas=[(None, 1, None)], fatia=.27, cpc=0, inicia=.050, envia=.52, demo=.40, fecha=.26, enterprise=.25),
    "google_ads": dict(source="google", medium="cpc", campanhas=[("frota_search", .5, "fleet"), ("concessionaria_search", .3, "dealership"), ("seguradora_search", .2, "insurance")], fatia=.21, cpc=18.0, inicia=.085, envia=.55, demo=.44, fecha=.24, enterprise=.22),
    "linkedin_ads": dict(source="linkedin", medium="paid_social", campanhas=[("abm_enterprise", 1, None)], fatia=.07, cpc=55.0, inicia=.045, envia=.50, demo=.52, fecha=.34, enterprise=.70),
    "meta_ads": dict(source="meta", medium="paid_social", campanhas=[("retarget_frota", .6, "fleet"), ("lookalike_gestores", .4, None)], fatia=.11, cpc=6.0, inicia=.028, envia=.40, demo=.25, fecha=.14, enterprise=.08),
    "direto": dict(source="(direct)", medium="(none)", campanhas=[(None, 1, None)], fatia=.13, cpc=0, inicia=.060, envia=.55, demo=.42, fecha=.27, enterprise=.30),
    "email": dict(source="newsletter", medium="email", campanhas=[("nutricao_mensal", 1, None)], fatia=.05, cpc=0, inicia=.090, envia=.60, demo=.50, fecha=.30, enterprise=.30),
    "parceiros": dict(source="portaldofrotista.example", medium="referral", campanhas=[(None, 1, "fleet")], fatia=.06, cpc=0, inicia=.075, envia=.58, demo=.50, fecha=.36, enterprise=.35),
    "youtube": dict(source="youtube", medium="video", campanhas=[("canal_autotech", 1, None)], fatia=.05, cpc=0, inicia=.020, envia=.40, demo=.30, fecha=.20, enterprise=.15),
    "bing_organico": dict(source="bing", medium="organic", campanhas=[(None, 1, None)], fatia=.05, cpc=0, inicia=.045, envia=.50, demo=.40, fecha=.25, enterprise=.25),
}
# por onde a pessoa volta ao site nas visitas seguintes (None = mesmo canal da primeira visita)
RETORNO = [("direto", .38), ("google_organico", .22), ("email", .14), ("meta_ads", .14), (None, .12)]
DISPOSITIVOS = [("desktop", .66, 1.0, "Windows"), ("mobile", .31, .6, "Android"), ("tablet", .03, .8, "iOS")]
SEGMENTOS = [("fleet", .50), ("dealership", .28), ("insurance", .22)]
PAGINA_SEGMENTO = {"fleet": "/solucoes/frotas", "dealership": "/solucoes/concessionarias", "insurance": "/solucoes/seguradoras"}
TITULOS = {
    "/": "AutoTech: gestão de veículos para empresas", "/solucoes/frotas": "Gestão de frotas", "/solucoes/concessionarias": "Para concessionárias",
    "/solucoes/seguradoras": "Para seguradoras", "/precos": "Planos e preços", "/clientes": "Clientes", "/blog/custo-por-km": "Blog: como calcular o custo por km",
    "/blog/telemetria": "Blog: telemetria na prática", "/demo": "Peça uma demonstração", "/contato": "Fale com a gente", "/obrigado": "Recebemos seu contato",
    "/agendar-demo": "Agende sua demonstração", "/demo-agendada": "Demonstração agendada",
}
NAVEGACAO = ["/", "/solucoes/frotas", "/solucoes/concessionarias", "/solucoes/seguradoras", "/precos", "/clientes", "/blog/custo-por-km", "/blog/telemetria"]
REGIOES = [("State of Sao Paulo", .38), ("State of Minas Gerais", .12), ("State of Rio de Janeiro", .11), ("State of Parana", .09), ("State of Rio Grande do Sul", .08), ("State of Mato Grosso", .06), ("State of Goias", .06), ("State of Bahia", .05), ("State of Santa Catarina", .05)]
PLANOS = {"basic": [2990.00], "pro": [5990.00], "enterprise": [14990.00, 19990.00]}
PLANO_POR_PORTE = {"smb": [("basic", .70), ("pro", .30)], "mid": [("pro", .70), ("basic", .15), ("enterprise", .15)], "enterprise": [("enterprise", .75), ("pro", .25)]}
DIAS_ATE_CONTRATO = {"smb": 18, "mid": 30, "enterprise": 55}  # mediana, depois da demonstração
HORAS = [(h, p) for h, p in zip(range(24), [1, 1, 1, 1, 1, 2, 4, 8, 14, 18, 20, 19, 14, 16, 19, 19, 17, 14, 10, 7, 6, 5, 3, 2])]


def sorteia(rng, opcoes):
    """Escolhe um item de uma lista de (item, peso)."""
    return rng.choices([o[0] for o in opcoes], weights=[o[1] for o in opcoes])[0]


def horario(rng, dia):
    return datetime.combine(dia, time(sorteia(rng, HORAS), rng.randrange(60), rng.randrange(60)), BRT)


def param(chave, valor):
    v = {"string_value": None, "int_value": None, "float_value": None, "double_value": None}
    v["int_value" if isinstance(valor, int) else "string_value"] = valor
    return {"key": chave, "value": v}


class Gerador:
    def __init__(self, usuarios, semente=42):
        self.rng = random.Random(semente)
        self.n = usuarios
        self.eventos = defaultdict(list)  # dia -> linhas
        self.leads, self.contratos = [], []
        self.custos = defaultdict(float)

    def campanha(self, canal):
        c = CANAIS[canal]["campanhas"]
        nome = self.rng.choices([x[0] for x in c], weights=[x[1] for x in c])[0]
        return nome, next(x[2] for x in c if x[0] == nome)

    def dias_de_chegada(self):
        """Mais visitantes em dia útil e crescimento de 50% ao longo do período."""
        dias = [INICIO + timedelta(d) for d in range((FIM - INICIO).days + 1)]
        pesos = [(1 + .5 * i / len(dias)) * (1.0 if d.weekday() < 5 else .33) * (1.35 if FEIRA[0] <= d <= FEIRA[1] else 1) for i, d in enumerate(dias)]
        return sorted(self.rng.choices(dias, weights=pesos, k=self.n))

    def roda(self):
        for i, dia in enumerate(self.dias_de_chegada()):
            self.usuario(i, dia)
        return self

    def usuario(self, i, dia):
        rng = self.rng
        canal = "google_ads" if FEIRA[0] <= dia <= FEIRA[1] and rng.random() < .26 else sorteia(rng, [(k, v["fatia"]) for k, v in CANAIS.items()])
        c = CANAIS[canal]
        campanha, segmento = ("feira_frotas_2026", "fleet") if FEIRA[0] <= dia <= FEIRA[1] and canal == "google_ads" and rng.random() < .6 else self.campanha(canal)
        segmento = segmento or sorteia(rng, SEGMENTOS)
        dispositivo, _, fator, sistema = rng.choices(DISPOSITIVOS, weights=[d[1] for d in DISPOSITIVOS])[0]
        inicia = rng.random() < c["inicia"] * fator
        envia = inicia and rng.random() < c["envia"]
        u = dict(
            pseudo=f"{rng.randrange(10**9, 2 * 10**9)}.{rng.randrange(1_700_000_000, 1_780_000_000)}", user_id=None,
            aquisicao={"source": c["source"], "medium": c["medium"], "name": campanha or "(organic)" if c["medium"] == "organic" else campanha or "(direct)" if canal == "direto" else campanha or "(referral)"},
            dispositivo={"category": dispositivo, "operating_system": sistema}, regiao=sorteia(rng, REGIOES), segmento=segmento,
            # problemas de coleta comuns no GA4, só em quem não vira lead: sem consentimento e tráfego interno
            sem_sessao=not inicia and rng.random() < .005, interno=not inicia and rng.random() < .004,
        )
        visitas = sorteia(rng, [(1, .34), (2, .27), (3, .18), (4, .11), (5, .06), (6, .04)]) if envia else sorteia(rng, [(1, .76), (2, .15), (3, .05), (4, .03), (5, .01)])
        quando, numero = horario(rng, dia), 0
        for v in range(visitas):
            if v:
                quando = horario(rng, (quando + timedelta(days=rng.expovariate(1 / 4.0) + .05)).date())
                volta = sorteia(rng, RETORNO)
                canal_v = volta or canal
                campanha_v = campanha if volta is None else self.campanha(canal_v)[0]
            else:
                canal_v, campanha_v = canal, campanha
            if quando.date() > FIM:
                return
            numero += 1
            ultima = v == visitas - 1
            fim = self.sessao(u, quando, numero, canal_v, campanha_v, formulario=ultima and inicia, lead=ultima and envia)
        if not envia:
            return

        # a pessoa virou lead: o CRM registra, e parte agenda demonstração e fecha contrato
        porte = "enterprise" if rng.random() < c["enterprise"] else sorteia(rng, [("smb", .6), ("mid", .4)])
        lead = dict(lead_id=f"L{len(self.leads) + 1:05d}", user_id=u["user_id"], criado_em=fim + timedelta(seconds=rng.randrange(5, 120)), porte=porte, segmento=segmento, status="new")
        self.leads.append(lead)
        if rng.random() >= c["demo"]:
            lead["status"] = "disqualified" if rng.random() < .35 else "new"
            return
        quando = horario(rng, (fim + timedelta(days=rng.lognormvariate(1.1, .7) + .3)).date())
        if quando.date() > FIM:
            return
        lead["status"] = "qualified"
        via = "email" if rng.random() < .6 else "direto"
        self.sessao(u, quando, numero + 1, via, "agendamento_demo" if via == "email" else None, demo=True)
        if rng.random() >= c["fecha"] * (1.15 if porte == "enterprise" else 1):
            return
        assinado = quando + timedelta(days=rng.lognormvariate(0, .5) * DIAS_ATE_CONTRATO[porte])
        if assinado.date() > FIM:
            return  # ainda em negociação quando os dados foram extraídos
        plano = sorteia(rng, PLANO_POR_PORTE[porte])
        prazo = sorteia(rng, [(12, .35), (24, .40), (36, .25)] if porte == "enterprise" else [(12, .65), (24, .30), (36, .05)])
        self.contratos.append(dict(contrato_id=f"C{len(self.contratos) + 1:05d}", lead_id=lead["lead_id"], assinado_em=assinado, plano=plano, mensalidade=rng.choice(PLANOS[plano]), prazo_meses=prazo))

    def sessao(self, u, inicio, numero, canal, campanha, formulario=False, lead=False, demo=False):
        """Monta os eventos de uma visita e devolve o horário do último."""
        rng, c = self.rng, CANAIS[canal]
        base = SITE_INTERNO if u["interno"] else SITE
        ga_session_id = int(inicio.timestamp())
        coletado = None if canal == "direto" else {"manual_source": c["source"], "manual_medium": c["medium"], "manual_campaign_name": campanha}
        if c["cpc"] and campanha and not u["interno"]:
            self.custos[(inicio.date(), c["source"], c["medium"], campanha)] += c["cpc"] * rng.uniform(.8, 1.25)

        if demo:
            paginas = ["/agendar-demo"]
        else:
            entrada = PAGINA_SEGMENTO[u["segmento"]] if c["cpc"] else rng.choice(["/blog/custo-por-km", "/blog/telemetria", "/"]) if canal in ("email", "youtube") else rng.choice(["/", "/", PAGINA_SEGMENTO[u["segmento"]], "/blog/custo-por-km"])
            extras = 0 if rng.random() < .46 else min(6, 1 + int(rng.expovariate(1 / 1.4)))
            paginas = [entrada] + [rng.choice(NAVEGACAO) for _ in range(extras + (1 if formulario else 0))]
        engajada = len(paginas) > 1 or formulario or demo or rng.random() < .25
        agora, linhas = inicio, []

        def evento(nome, pagina, extra=(), com_origem=False):
            nonlocal agora
            p = [param("page_location", base + pagina), param("page_title", TITULOS[pagina])]
            if not u["sem_sessao"]:
                p += [param("ga_session_id", ga_session_id), param("ga_session_number", numero)]
            if engajada:
                p.append(param("session_engaged", "1"))
            linhas.append({
                "event_date": agora.strftime("%Y%m%d"), "event_timestamp": int(agora.timestamp() * 1_000_000), "event_name": nome,
                "event_params": p + list(extra), "user_pseudo_id": u["pseudo"], "user_id": u["user_id"], "device": u["dispositivo"],
                "geo": {"country": "Brazil", "region": u["regiao"]}, "traffic_source": u["aquisicao"],
                "collected_traffic_source": coletado if com_origem else None, "platform": "WEB",
            })
            agora += timedelta(seconds=rng.uniform(.4, 3))

        if numero == 1:
            evento("first_visit", paginas[0], com_origem=True)
        evento("session_start", paginas[0], com_origem=True)
        for i, pagina in enumerate(paginas):
            evento("page_view", pagina, com_origem=i == 0)
            if pagina in PAGINA_SEGMENTO.values():
                evento("view_item", pagina, [param("item_id", next(k for k, v in PAGINA_SEGMENTO.items() if v == pagina))])
            tempo = int(rng.lognormvariate(2.9, .8) * 1000) if engajada else rng.randrange(800, 9000)
            agora += timedelta(milliseconds=tempo)
            evento("user_engagement", pagina, [param("engagement_time_msec", tempo)])
        if formulario:
            form, pagina = ("demo", "/demo") if rng.random() < .8 else ("contato", "/contato")
            evento("page_view", pagina)
            agora += timedelta(seconds=rng.uniform(4, 25))
            evento("form_start", pagina, [param("form_name", form)])
            if lead:
                agora += timedelta(seconds=rng.uniform(25, 140))
                u["user_id"] = f"crm_{rng.randrange(10**7, 10**8)}"  # o site passa a enviar o user_id depois do cadastro
                evento("form_submit", pagina, [param("form_name", form)])
                evento("page_view", "/obrigado")
                evento("lead_generated", "/obrigado", [param("form_name", form)])
        if demo:
            agora += timedelta(seconds=rng.uniform(20, 90))
            evento("demo_requested", "/agendar-demo")
            evento("page_view", "/demo-agendada")

        for linha in linhas:
            dia = linha["event_date"]
            self.eventos[dia].append(linha)
            if rng.random() < .003:  # o GA4 às vezes exporta o mesmo evento duas vezes
                self.eventos[dia].append(linha)
        return agora

    def grava(self, destino):
        if destino.exists():
            shutil.rmtree(destino)
        for pasta in ("ga4", "crm", "midia"):
            (destino / pasta).mkdir(parents=True)
        for dia, linhas in sorted(self.eventos.items()):
            linhas.sort(key=lambda l: l["event_timestamp"])
            with gzip.GzipFile(destino / "ga4" / f"events_{dia}.json.gz", "wb", mtime=0) as f:
                f.write("".join(json.dumps(l, ensure_ascii=False, separators=(",", ":")) + "\n" for l in linhas).encode())
        fmt = lambda d: d.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        with open(destino / "crm" / "leads.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["lead_id", "user_id", "created_at", "company_size", "segment", "status"])
            w.writerows([l["lead_id"], l["user_id"], fmt(l["criado_em"]), l["porte"], l["segmento"], l["status"]] for l in self.leads)
        with open(destino / "crm" / "contratos.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["contract_id", "lead_id", "signed_at", "plan_type", "monthly_revenue", "contract_term_months"])
            w.writerows([c["contrato_id"], c["lead_id"], fmt(c["assinado_em"]), c["plano"], f"{c['mensalidade']:.2f}", c["prazo_meses"]] for c in self.contratos)
        with open(destino / "midia" / "custos.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["date", "source", "medium", "campaign", "cost"])
            w.writerows([d.isoformat(), s, m, c, f"{v:.2f}"] for (d, s, m, c), v in sorted(self.custos.items()))
        return sum(len(l) for l in self.eventos.values())


if __name__ == "__main__":
    args = argparse.ArgumentParser(description="Gera os dados fictícios do projeto")
    args.add_argument("--usuarios", type=int, default=48000)
    args.add_argument("--destino", type=Path, default=RAIZ / "data" / "raw")
    a = args.parse_args()
    g = Gerador(a.usuarios).roda()
    print(f"{g.grava(a.destino)} eventos, {len(g.leads)} leads e {len(g.contratos)} contratos em {a.destino}")
