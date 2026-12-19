"""Calendário de eventos que pesam na entrada: payroll, inflação (CPI), Fed (FOMC) e feriados da bolsa.

Datas copiadas em 19/12/2026 das páginas oficiais:
  payroll  https://www.bls.gov/schedule/news_release/empsit.htm   (8h30 de NY)
  CPI      https://www.bls.gov/schedule/news_release/cpi.htm      (8h30 de NY)
  Fed      https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm  (decisão às 14h de NY do 2º dia)
  bolsa    https://www.nyse.com/trade/hours-calendars
O que é do Rudá: não abrir na véspera do payroll (A28a 14:44) e atenção a fim de semana prolongado (A05 1:18:07).
Fed e CPI são cautela nossa [I]: ele não deu regra para eles.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

_d = lambda txt: {date.fromisoformat(x) for x in txt.split()}
PAYROLL = _d("2027-01-08 2027-02-05 2027-03-05 2027-04-02 2027-05-07 2027-06-04 2027-07-02 2027-08-06 2027-09-03 2027-10-08 "
             "2027-11-05 2027-12-03")
CPI = _d("2027-01-13 2027-02-11 2027-03-10 2027-04-13 2027-05-12 2027-06-10 2027-07-14 2027-08-11 2027-09-14 2027-10-14 "
         "2027-11-10 2027-12-10")
FED = _d("2027-01-27 2027-03-17 2027-04-28 2027-06-09 2027-07-28 2027-09-15 2027-10-27 2027-11-17 2028-01-26")
FERIADOS = _d("2026-12-25 2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 2027-07-05 2027-09-06 2027-11-25 2027-12-24")
MEIO_PREGAO = _d("2026-12-24 2027-11-26")
VALIDO_ATE = date(2027, 12, 31)
SEMANA = ("seg", "ter", "qua", "qui", "sex", "sáb", "dom")


def proximo_pregao(d: date) -> date:
    d += timedelta(days=1)
    while d.weekday() >= 5 or d in FERIADOS:
        d += timedelta(days=1)
    return d


def _dia(d: date) -> str:
    return f"{SEMANA[d.weekday()]} {d:%d/%m}"


def _hora_br(d: date, hora: int, minuto: int = 0) -> str:
    t = pd.Timestamp(d.year, d.month, d.day, hora, minuto, tz="America/New_York").tz_convert("America/Sao_Paulo")
    return f"{t.hour}h{t.minute:02d}" if t.minute else f"{t.hour}h"


def avisos(entrada: date) -> list[dict]:
    """Motivos para não abrir posição no fechamento de `entrada`. [{'forte': bool, 'texto': str}]."""
    if entrada > VALIDO_ATE:
        return [{"forte": False, "texto": "Calendário de eventos vencido: confira Fed, payroll e inflação por conta própria"}]
    prox = proximo_pregao(entrada)
    entre = [entrada + timedelta(days=i) for i in range(1, (prox - entrada).days + 1)]
    out = []
    for d in entre:
        if d in PAYROLL:
            out.append({"forte": True, "texto": f"Não entraria: payroll {_dia(d)}, {_hora_br(d, 8, 30)} (regra do Rudá)"})
        if d in CPI:
            out.append({"forte": True, "texto": f"Não entraria: inflação dos EUA (CPI) {_dia(d)}, {_hora_br(d, 8, 30)}"})
        if d in FED:
            out.append({"forte": True, "texto": f"Não entraria: Fed decide juros {_dia(d)}, {_hora_br(d, 14)}"})
    if entrada in FED:
        out.append({"forte": True, "texto": f"Não entraria: dia de Fed, decisão de juros às {_hora_br(entrada, 14)}"})
    if any(d in FERIADOS for d in entre):
        out.append({"forte": False, "texto": f"Atenção: feriado, a bolsa só volta {_dia(prox)}"})
    if entrada in MEIO_PREGAO:
        out.append({"forte": False, "texto": f"Meio pregão {_dia(entrada)}: fecha às {_hora_br(entrada, 13)}"})
    return out


def da_semana(primeiro: date, pregoes: int = 5) -> list[dict]:
    """O que há nos próximos pregões, para a lista de domingo."""
    out, d = [], primeiro
    fim = primeiro
    for _ in range(pregoes - 1):
        fim = proximo_pregao(fim)
    while d <= fim:
        for datas, nome in ((PAYROLL, "payroll"), (CPI, "inflação (CPI)"), (FED, "decisão do Fed"), (FERIADOS, "feriado, bolsa fechada"),
                            (MEIO_PREGAO, "meio pregão")):
            if d in datas:
                out.append(f"{_dia(d)}: {nome}")
        d += timedelta(days=1)
    return [{"forte": False, "texto": "Na semana: " + " · ".join(out)}] if out else []
