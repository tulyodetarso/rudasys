"""Publica no Supabase o que o motor calculou: ativos, candles recentes e sinais.

Usa a API REST do Supabase com a chave SECRETA (só no GitHub Actions, nunca no painel).
Variáveis de ambiente:
    SUPABASE_URL         ex.: https://sctixbtukmndevmgzwia.supabase.co
    SUPABASE_SECRET_KEY  chave secreta do projeto (Project Settings > API Keys)
"""
from __future__ import annotations

import json
import math
import os
from datetime import date, datetime

import pandas as pd
import requests


class Supabase:
    def __init__(self, url: str | None = None, chave: str | None = None):
        self.url = (url or os.environ["SUPABASE_URL"]).rstrip("/")
        chave = (chave or os.environ["SUPABASE_SECRET_KEY"]).strip()
        tipo = ("secreta" if chave.startswith("sb_secret_") else "publicável (errada para o motor)"
                if chave.startswith("sb_publishable_") else "JWT antiga" if chave.startswith("eyJ") else "desconhecida")
        print(f"chave do Supabase: {tipo}, {len(chave)} caracteres")
        # chaves novas (sb_secret_...) não são JWT: vão só no cabeçalho apikey; as antigas (eyJ...) também no Bearer
        self.h = {"apikey": chave, "Content-Type": "application/json"}
        if chave.startswith("eyJ"):
            self.h["Authorization"] = f"Bearer {chave}"

    def upsert(self, tabela: str, linhas: list[dict], conflito: str, lote: int = 500) -> int:
        if not linhas:
            return 0
        h = {**self.h, "Prefer": "resolution=merge-duplicates,return=minimal"}
        for i in range(0, len(linhas), lote):
            r = requests.post(f"{self.url}/rest/v1/{tabela}", params={"on_conflict": conflito},
                              headers=h, data=json.dumps(linhas[i:i + lote], default=_json), timeout=120)
            if r.status_code >= 300:
                raise RuntimeError(f"{tabela}: {r.status_code} {r.text[:300]}")
        return len(linhas)

    def inserir(self, tabela: str, linha: dict) -> dict:
        h = {**self.h, "Prefer": "return=representation"}
        r = requests.post(f"{self.url}/rest/v1/{tabela}", headers=h, data=json.dumps(linha, default=_json), timeout=60)
        if r.status_code >= 300:
            raise RuntimeError(f"{tabela}: {r.status_code} {r.text[:300]}")
        return r.json()[0]

    def atualizar(self, tabela: str, filtro: dict, valores: dict) -> None:
        params = {k: f"eq.{v}" for k, v in filtro.items()}
        r = requests.patch(f"{self.url}/rest/v1/{tabela}", params=params, headers=self.h,
                           data=json.dumps(valores, default=_json), timeout=60)
        r.raise_for_status()


def _json(v):
    if isinstance(v, (pd.Timestamp, datetime, date)):
        return v.isoformat()[:10] if not isinstance(v, datetime) or v.time() == datetime.min.time() else v.isoformat()
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    if hasattr(v, "item"):  # numpy
        return _json(v.item())
    return str(v)


def _limpo(v):
    if v is None:
        return None
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    if hasattr(v, "item"):
        return _limpo(v.item())
    if isinstance(v, pd.Timestamp):
        return v.date().isoformat()
    return v


def linhas_candles(simbolo: str, df: pd.DataFrame, ultimos: int = 300) -> list[dict]:
    d = df.tail(ultimos)
    return [{"simbolo": simbolo, "data": idx.date().isoformat(), "open": _limpo(r.open), "high": _limpo(r.high),
             "low": _limpo(r.low), "close": _limpo(r.close), "volume": _limpo(r.volume)}
            for idx, r in d.iterrows()]


def linhas_sinais(simbolo: str, sinais: pd.DataFrame) -> list[dict]:
    out = []
    for _, s in sinais.iterrows():
        itens = {k[5:]: bool(s[k]) for k in s.index if k.startswith("item_")}
        fase = "descartado" if s["classe_trade"] == "descartar" else (
            "esticado" if "esticado" in str(s.get("observacoes", "")) else "rompendo")
        out.append({
            "simbolo": simbolo, "setup": "caixote", "data": _limpo(s["date"]), "fase": fase,
            "topo": _limpo(s["topo"]), "fundo": _limpo(s["fundo"]), "inicio_caixa": _limpo(s["inicio_caixa"]),
            "candles_caixa": _limpo(s["candles_caixa"]), "tipo_caixa": s["tipo_caixa"], "nota": _limpo(s["nota"]),
            "classe_trade": s["classe_trade"], "entrada": _limpo(s["entrada"]), "stop": _limpo(s["stop"]),
            "risco_por_acao": _limpo(s["risco_por_acao"]), "obstaculo": _limpo(s["obstaculo"]),
            "espaco_r": _limpo(s["espaco_r"]), "itens": itens, "observacoes": s.get("observacoes") or None,
        })
    return out


def linhas_sinais_v3(simbolo: str, sinais: list[dict]) -> list[dict]:
    """Sinais da caixa do Rudá v3 / LTB (rompendo, pullback, armando) no formato da tabela `sinais`."""
    out = []
    for s in sinais:
        tipo = s.get("entrada_tipo", "")
        obs = s.get("observacoes") or ""
        fase = ("armando" if tipo == "armando" else "descartado" if s["classe_trade"] == "descartar"
                else "esticado" if "esticado" in obs or "cansado" in obs else "rompendo")
        esp = s.get("espaco_r")
        itens = {
            "faixa": True,
            "estrutura": bool(s.get("f_5050", 1.0) or tipo in ("pullback", "armando")),
            "volume": bool((s.get("f_vol_x") or 0) >= 1.3) if s.get("f_vol_x") == s.get("f_vol_x") and s.get("f_vol_x") is not None else "OBV não aponta" not in obs,
            "obv": bool(s.get("f_obv_lider") or s.get("f_obv20")) if s.get("f_obv20") is not None else ("OBV na máxima" in obs or "OBV rompeu" in obs),
            "medias": bool(s.get("f_mm50", 1.0)),
            "ignicao": "cansado" not in obs and "esticado" not in obs,
            "espaco": esp is not None and isinstance(esp, (int, float)) and not math.isnan(esp) and esp >= 1.5,
            "alvo": _limpo(s.get("alvo")),
        }
        out.append({
            "simbolo": simbolo, "setup": s.get("setup", "caixa_ruda"), "data": _limpo(s["date"]), "fase": fase,
            "topo": _limpo(s["topo"]), "fundo": _limpo(s["fundo"]), "inicio_caixa": _limpo(s["inicio_caixa"]),
            "candles_caixa": _limpo(s["candles_caixa"]),
            "tipo_caixa": {"rompimento": "caixona + caixinha", "pullback": "pullback", "caixinha+LTB": "LT + caixinha",
                           "armando": "armando"}.get(tipo, tipo),
            "nota": _limpo(s.get("nota")), "classe_trade": s["classe_trade"], "entrada": _limpo(s["entrada"]),
            "stop": _limpo(s["stop"]), "risco_por_acao": _limpo(s["risco_por_acao"]),
            "obstaculo": _limpo(s.get("obstaculo")), "espaco_r": _limpo(esp), "itens": itens,
            "observacoes": obs or None,
        })
    # 12/12: a tabela tem chave única (simbolo, setup, data). Dois sinais no mesmo dia (ex.: rompimento e
    # pullback) derrubavam o upsert inteiro do ativo. Fica o melhor: A > B > descartar; rompendo antes de armando.
    ordem_c = {"A": 0, "B": 1, "descartar": 2}
    ordem_f = {"rompendo": 0, "esticado": 1, "armando": 2, "descartado": 3}
    melhor: dict = {}
    for x in out:
        k = (x["setup"], x["data"])
        chave = (ordem_c.get(x["classe_trade"], 9), ordem_f.get(x["fase"], 9))
        if k not in melhor or chave < melhor[k][0]:
            melhor[k] = (chave, x)
    return [v[1] for v in melhor.values()]
