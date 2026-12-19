"""Manda as listas do rudasys para o Telegram do Tulyo, sem depender de nenhum agente (19/12/2026).

    python scripts/telegram.py agora  --json /tmp/agora/agora.json
    python scripts/telegram.py noite  --json dados/_radar_do_dia.json --estado /tmp/tg/estado.json
    python scripts/telegram.py semana --json /tmp/radar/radar_do_dia.json --estado /tmp/tg/estado.json

noite = só as ações novas desde a última lista da semana; semana = lista completa, e zera o registro.
Precisa de TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID; sem eles só mostra a mensagem. Nunca imprime o token.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import sys
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rudasys.resumo_radar import NOMES_SELO, lista_obv  # noqa: E402

LIMITE = 3900  # o Telegram aceita 4096 caracteres por mensagem


def _dia(iso: str) -> str:
    return date.fromisoformat(iso).strftime("%d/%m")


def _tv(s: str) -> str:
    return f'<a href="https://www.tradingview.com/chart/?symbol={html.escape(s)}"><b>{html.escape(s)}</b></a>'


def _pct(v: float) -> str:
    return f"{v:.1f}%".replace(".", ",")


def _falta(selos: dict) -> str:
    f = [NOMES_SELO[k] for k, ok in selos.items() if not ok]
    return f"\n   falta: {', '.join(f)}" if f else ""


def linhas_agora(r: dict) -> list[str]:
    if r["status"] == "fechado":
        return [f"Rompendo agora: pregão fechado na hora da rodada ({r['gerado_em_ny']} em NY)."]
    ok = [x for x in r["linhas"] if x["obv"] != "não" and not x["vetado_balanco"]]
    rom, quase = ([x for x in ok if x["estado"] == e] for e in ("rompendo", "quase"))
    aviso = {"simulação": "\n⚠️ SIMULAÇÃO com pregão já fechado", "incompleto": "\n⚠️ Faltou preço de muitas ações"}.get(r["status"], "")
    m = [f"<b>Rompendo agora, {_dia(r['pregao'])}</b>\nPreços das {r['dado_de_ny'][11:]} de NY{aviso}\n"]
    for x in rom:
        at = [t for t, c in (("esticado", x["esticado"]), ("candle não está cheio", not x["candle_cheio"])) if c]
        obv = "OBV antes do preço" if x["obv"] == "antes" else "OBV junto (parcial)"
        m.append(f"{_tv(x['simbolo'])} · {x['figura']} · {x['n_selos']}/4\n   {obv}" + _falta(x["selos"])
                 + (f"\n   atenção: {', '.join(at)}" if at else ""))
    if not rom:
        m.append("Nenhuma rompendo com OBV.")
    if quase:
        m.append("\n<b>Quase</b> (até 0,5%): " + ", ".join(_tv(x["simbolo"]) for x in quase))
    return m + ["\nConfira o preço às 15h55 de NY. O rompimento ainda pode voltar."]


def linhas_lista(titulo: str, itens: list[dict]) -> list[str]:
    return [f"<b>{titulo}</b>\nArmando, perto de romper, com OBV\n"] + [
        f"{_tv(x['simbolo'])} · {x['figura']} · {x['n_selos']}/4 · a {_pct(x['dist_pct'])} do nível" + _falta(x["selos"])
        for x in itens]


def partir(linhas: list[str]) -> list[str]:
    out, atual = [], ""
    for x in linhas:
        if atual and len(atual) + len(x) + 1 > LIMITE:
            out.append(atual); atual = ""
        atual = f"{atual}\n{x}" if atual else x
    return out + [atual]


def enviar(linhas: list[str]) -> bool:
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    for msg in partir(linhas):
        if not (tok and chat):
            print("(Telegram ainda não configurado; a mensagem seria:)\n" + msg)
            continue
        try:
            r = requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", timeout=30,
                              json={"chat_id": chat, "text": msg, "parse_mode": "HTML", "disable_web_page_preview": True})
        except requests.RequestException as e:
            sys.exit(f"Telegram: falha de rede ({type(e).__name__})")
        if not r.ok:
            sys.exit(f"Telegram recusou: {r.status_code} {r.json().get('description', '')}")
    return bool(tok and chat)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("tipo", choices=["agora", "noite", "semana"])
    ap.add_argument("--json", required=True)
    ap.add_argument("--estado")
    a = ap.parse_args()
    r = json.loads(Path(a.json).read_text(encoding="utf-8"))
    if a.tipo == "agora":
        enviar(linhas_agora(r))
        return
    ef = Path(a.estado)
    est = json.loads(ef.read_text()) if ef.exists() else {"pregao": None, "vistos": []}
    lista = lista_obv(r["radar"])
    if a.tipo == "semana":
        ok = enviar(linhas_lista(f"Radar, lista da semana (pregão de {_dia(r['pregao'])})", lista))
        vistos = []
    else:
        if est["pregao"] == r["pregao"]:  # a reserva e o botão não repetem a mensagem do mesmo pregão
            print("noite: este pregão já foi enviado")
            return
        vistos = est["vistos"]
        novos = [x for x in lista if x["simbolo"] not in vistos]
        ok = enviar(linhas_lista(f"Radar, novidades de {_dia(r['pregao'])}", novos) if novos
                    else [f"Radar, {_dia(r['pregao'])}: nada novo hoje."])
    if ok:  # só registra o que foi mesmo enviado
        ef.parent.mkdir(parents=True, exist_ok=True)
        ef.write_text(json.dumps({"pregao": r["pregao"], "vistos": sorted(set(vistos) | {x["simbolo"] for x in lista})}))


if __name__ == "__main__":
    main()
