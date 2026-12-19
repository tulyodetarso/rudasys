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
import tempfile
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from rudasys import eventos  # noqa: E402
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
    m += [f"⛔ {e['texto']}" if e["forte"] else f"⚠️ {e['texto']}" for e in eventos.avisos(date.fromisoformat(r["pregao"]))]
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
            print(f"(Telegram não configurado; mensagem de {len(msg)} caracteres não enviada)")  # o log é público
            continue
        try:
            r = requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", timeout=30,
                              json={"chat_id": chat, "text": msg, "parse_mode": "HTML", "disable_web_page_preview": True})
        except requests.RequestException as e:
            sys.exit(f"Telegram: falha de rede ({type(e).__name__})")
        if not r.ok:
            sys.exit(f"Telegram recusou: {r.status_code} {r.json().get('description', '')}")
    return bool(tok and chat)


PREVIA: Path | None = None  # com --previa, as imagens vão para uma pasta e nada é enviado


def _api(metodo: str, dados: dict, arquivos: dict | None = None) -> None:
    if PREVIA:
        if arquivos:
            PREVIA.mkdir(parents=True, exist_ok=True)
            (PREVIA / f"{len(list(PREVIA.glob('*.png'))) + 1}.png").write_bytes(arquivos["photo"])
        return
    tok, chat = os.environ["TELEGRAM_BOT_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]
    try:
        r = requests.post(f"https://api.telegram.org/bot{tok}/{metodo}", data={"chat_id": chat, **dados}, files=arquivos, timeout=60)
    except requests.RequestException as e:  # o texto do erro traz a URL com o token: só o tipo sai daqui
        raise RuntimeError(f"falha de rede ({type(e).__name__})") from None
    if not r.ok:
        raise RuntimeError(f"{metodo}: {r.status_code} {r.json().get('description', '')}")


def enviar_visual(grupos: list, titulo: str, sub: str, legenda: str, agora: bool = False,
                  alertas: list[dict] | None = None) -> bool:
    """Tabela em imagem, gráficos das 12 primeiras e botões para o TradingView. True se a tabela chegou."""
    itens = [x for _, g in grupos for x in g]
    if not itens or not (PREVIA or (os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"))):
        return False
    pasta = Path(tempfile.mkdtemp())
    try:
        from rudasys.desenho import cartao, tabela
        img = tabela(grupos, titulo, sub, pasta / "tabela.png", agora, alertas)
        _api("sendPhoto", {"caption": legenda, "parse_mode": "HTML"}, {"photo": img.read_bytes()})
    except Exception as e:
        print(f"!! tabela em imagem falhou, vai em texto: {type(e).__name__}: {e}")
        return False
    try:  # daqui para baixo é extra: se falhar, a tabela já chegou
        botoes = [{"text": x["simbolo"], "url": f"https://www.tradingview.com/chart/?symbol={x['simbolo']}"} for x in itens[:60]]
        _api("sendMessage", {"text": "Abrir no TradingView:", "reply_markup": json.dumps(
            {"inline_keyboard": [botoes[i:i + 4] for i in range(0, len(botoes), 4)]})})
        from rodada_agora import baixar
        top = [x for x in itens if x.get("geo")][:12]
        dfs = {k.replace("-", "."): v for k, v in baixar([x["simbolo"].replace(".", "-") for x in top]).items()}
        for x in top:
            d = x["dist_pct"]
            x["nota"] = f"{x['n_selos']}/4 · {'falta ' if d >= 0 else '+'}{abs(d):.1f}%".replace(".", ",")
        for i in range(0, len(top), 6):
            f = cartao(top[i:i + 6], dfs, titulo, sub, pasta / f"c{i}.png")
            _api("sendPhoto", {}, {"photo": f.read_bytes()})
    except Exception as e:
        print(f"!! gráficos ou botões falharam: {type(e).__name__}: {e}")
    return True


def juntar(*partes: str) -> str:
    return " · ".join(p for p in partes if p)


def com_noticias(itens: list[dict]) -> str:
    """Põe o alerta de notícia no aviso de cada ação e devolve a linha de links para a legenda."""
    from rudasys.noticias import alertas
    try:
        achou, falhas = alertas([x["simbolo"] for x in itens])
    except Exception as e:
        print(f"!! notícias: {type(e).__name__}")
        return "\nNão consegui checar as notícias hoje."
    print(f"notícias: {len(achou)} alertas em {len(itens)} ações, {falhas} sem checar")
    for x in itens:
        if x["simbolo"] in achou:
            x["aviso"] = juntar("notícia: " + achou[x["simbolo"]]["tema"], x.get("aviso", ""))
    links = [f'<a href="{html.escape(a["url"])}">{s}</a>' for s, a in achou.items() if a.get("url")][:12]
    return ("\n📰 Ler antes: " + ", ".join(links) if links else "") \
        + ("\nNão consegui checar as notícias de todas." if falhas > len(itens) / 4 else "")


def por_balanco(itens: list[dict]) -> list[dict]:
    for x in itens:
        x["aviso"] = juntar(f"balanço em {_dia(x['proximo_balanco'])}" if x.get("proximo_balanco") else "balanço perto", x.get("aviso", ""))
    return itens


def visual_agora(r: dict) -> bool:
    if r["status"] == "fechado":
        return False
    todas = [x for x in r["linhas"] if x["obv"] != "não"]
    for x in todas:
        x["aviso"] = " · ".join(t for t, c in (("esticado", x["esticado"]),
                                ("sem candle cheio", x["estado"] == "rompendo" and not x["candle_cheio"]),
                                ("preço do Yahoo", r.get("fonte") == "Tiingo" and not x.get("ao_vivo"))) if c)
    ok = [x for x in todas if not x["vetado_balanco"]]
    veto = por_balanco([x for x in todas if x["vetado_balanco"]])
    noticias = com_noticias(ok)
    grupos = [(f"Rompendo · {sum(x['estado'] == 'rompendo' for x in ok)}", [x for x in ok if x["estado"] == "rompendo"]),
              ("Quase, até 0,5% do nível", [x for x in ok if x["estado"] == "quase"]),
              ("Não entraria: balanço nos próximos 5 pregões", veto)]
    evs = eventos.avisos(date.fromisoformat(r["pregao"]))
    aviso = {"simulação": "⚠️ <b>TESTE</b>: pregão já fechado, não é de agora.\n", "incompleto": "⚠️ Faltou preço de muitas ações.\n"}.get(r["status"], "")
    return enviar_visual(grupos, "Rompendo agora" + (" (teste)" if r["status"] == "simulação" else ""),
                         f"Pregão de {_dia(r['pregao'])} · preços das {r['dado_de_ny'][11:]} de NY ({r.get('fonte', 'Yahoo')})",
                         aviso + ("" if r.get("fonte") == "Tiingo" else "⚠️ Preços do Yahoo: podem vir atrasados.\n")
                         + "OBV ✓ = rompeu antes do preço. “Junto” = só hoje, volume parcial.\n"
                         + "Confira o preço às 15h55 de NY: o rompimento pode voltar." + noticias, agora=True, alertas=evs)


def visual_lista(titulo: str, r: dict, itens: list[dict], veto: list[dict], semana: bool) -> bool:
    n = len(itens)
    prox = eventos.proximo_pregao(date.fromisoformat(r["pregao"]))
    evs = eventos.da_semana(prox) if semana else eventos.avisos(prox)
    noticias = com_noticias(itens)
    grupos = [(f"{k} de 4 selos", [x for x in itens if x["n_selos"] == k]) for k in (4, 3, 2, 1)]
    grupos.append(("Não entraria: balanço nos próximos 5 pregões", por_balanco(veto)))
    return enviar_visual(grupos, titulo, f"{n} {'ação' if n == 1 else 'ações'} armando, com OBV · pregão de {_dia(r['pregao'])}",
                         "Lista de observação. A decisão de entrada é no fechamento, com o preço acima do nível." + noticias, alertas=evs)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("tipo", choices=["agora", "noite", "semana", "falhou"])
    ap.add_argument("--json")
    ap.add_argument("--estado")
    ap.add_argument("--previa", help="pasta para salvar as imagens em vez de enviar (só no tipo agora)")
    a = ap.parse_args()
    if a.tipo == "falhou":
        enviar(["⚠️ <b>A rodada do radar deu erro</b>\nA lista não saiu. Tente o botão “Rodar agora” no painel:\n"
                "https://rudasys.vercel.app/#/agora"])
        return
    if a.previa:
        global PREVIA
        PREVIA = Path(a.previa)
        if a.tipo != "agora":
            ap.error("--previa só funciona com o tipo agora")
    r = json.loads(Path(a.json).read_text(encoding="utf-8"))
    if a.tipo == "agora":
        if not visual_agora(r) and not PREVIA:
            enviar(linhas_agora(r))
        return
    ef = Path(a.estado)
    est = json.loads(ef.read_text()) if ef.exists() else {"pregao": None, "vistos": []}
    lista, veto = lista_obv(r["radar"]), lista_obv(r["radar"], vetados=True)
    if a.tipo == "semana":
        ok = visual_lista("Radar da semana", r, lista, veto, True) or enviar(
            linhas_lista(f"Radar, lista da semana (pregão de {_dia(r['pregao'])})", lista))
        vistos = []
    else:
        if est["pregao"] == r["pregao"]:  # a reserva e o botão não repetem a mensagem do mesmo pregão
            print("noite: este pregão já foi enviado")
            return
        vistos = est["vistos"]
        novos = [x for x in lista if x["simbolo"] not in vistos]
        ok = visual_lista("Novidades do radar", r, novos, [x for x in veto if x["simbolo"] not in vistos], False) or enviar(linhas_lista(f"Radar, novidades de {_dia(r['pregao'])}", novos) if novos
                    else [f"Radar, {_dia(r['pregao'])}: nada novo hoje."])
    if ok:  # só registra o que foi mesmo enviado
        ef.parent.mkdir(parents=True, exist_ok=True)
        ef.write_text(json.dumps({"pregao": r["pregao"], "vistos": sorted(set(vistos) | {x["simbolo"] for x in lista + veto})}))


if __name__ == "__main__":
    main()
