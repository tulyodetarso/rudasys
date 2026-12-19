"""Alerta simples de notícia por ação, pelas manchetes do Yahoo dos últimos 3 dias.

É busca por palavra-chave na manchete, não leitura da notícia: pode deixar passar e pode dar alarme falso.
Por isso só avisa; não tira ninguém da lista.
"""
from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

TEMAS = [  # o primeiro que casar vale
    ("fusão/compra", r"\b(acquir\w+|acquisition|merger|takeover|buyout|to be bought|go(ing)? private|spin-?off)\b"),
    ("processo", r"\b(lawsuit|sues|sued|probe|investigat\w+|subpoena|fraud|antitrust|recall\w*|short[- ]seller|data breach|settle\w*)\b"),
    ("projeção menor", r"\b(cuts?|lowers?|slashes|withdraws|weak|disappoint\w+)\b.{0,40}\b(guidance|outlook|forecast)\b|\bprofit warning\b"),
    ("rebaixamento", r"\bdowngrad\w+\b|\b(cut|lowered) to (sell|hold|neutral|underperform|underweight)\b"),
    ("troca de CEO/CFO", r"\b(ceo|cfo)\b.{0,30}\b(resign\w*|steps? down|ousted|depart\w*|fired)\b"),
    ("oferta de ações", r"\b(secondary|public|stock|share) offering\b|\bprices offering\b"),
    ("FDA", r"\bFDA\b|\bphase (2|3|ii|iii)\b"),
]
GENERICAS = {"inc", "corp", "corporation", "company", "group", "holdings", "the", "plc", "ltd", "co", "international", "class", "and"}


def classificar(titulo: str) -> str | None:
    for nome, rx in TEMAS:
        if re.search(rx, titulo, re.I):
            return nome
    return None


def fala_da_empresa(titulo: str, simbolo: str, nome: str) -> bool:
    """A lista do Yahoo mistura outras empresas: exige o ticker ou a 1ª palavra forte do nome na manchete."""
    if len(simbolo) >= 3 and re.search(rf"\b{re.escape(simbolo)}\b", titulo):
        return True
    fortes = [p for p in re.findall(r"[A-Za-z&'\-]+", nome or "") if p.lower() not in GENERICAS and len(p) >= 3]
    return bool(fortes) and re.search(rf"\b{re.escape(fortes[0])}\b", titulo, re.I) is not None


def _uma(simbolo: str, desde: pd.Timestamp) -> dict | None:
    import yfinance as yf
    try:
        t = yf.Ticker(simbolo.replace(".", "-"))
        itens = t.news or []
        if not itens:
            return None
        nome = (t.info or {}).get("shortName") or ""
        for n in itens:
            c = n.get("content") or n
            quando = pd.to_datetime(c.get("pubDate") or pd.Timestamp(c.get("providerPublishTime", 0), unit="s"), utc=True)
            titulo = c.get("title") or ""
            tema = classificar(titulo)
            if quando >= desde and tema and fala_da_empresa(titulo, simbolo, nome):
                url = ((c.get("canonicalUrl") or {}) if isinstance(c.get("canonicalUrl"), dict) else {}).get("url") or c.get("link")
                return {"tema": tema, "url": url}
    except Exception:  # notícia é extra: nunca derruba a lista
        return {"erro": True}
    return None


def alertas(simbolos: list[str], dias: int = 3) -> tuple[dict[str, dict], int]:
    """({simbolo: {'tema', 'url'}}, quantas não deu para checar)."""
    desde = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=dias)
    with ThreadPoolExecutor(8) as ex:
        r = dict(zip(simbolos, ex.map(lambda s: _uma(s, desde), simbolos)))
    return {s: x for s, x in r.items() if x and "tema" in x}, sum(bool(x and x.get("erro")) for x in r.values())
