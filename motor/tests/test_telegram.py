import importlib.util
import json
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("tg", Path(__file__).parents[1] / "scripts" / "telegram.py")
tg = importlib.util.module_from_spec(spec); spec.loader.exec_module(tg)


def _fig(s, obv=True):
    return {"simbolo": s, "tipo_caixa": "LTB", "vetado_balanco": False,
            "itens": {"obv_lidera": obv, "acima_mm200": True, "mm200_subindo": False, "volume_secando": True, "dist_pct": 0.5}}


def _roda(monkeypatch, tmp_path, tipo, pregao, simbolos):
    msgs = []
    monkeypatch.setattr(tg, "enviar", lambda l: msgs.append("\n".join(l)) or True)
    j = tmp_path / "r.json"; j.write_text(json.dumps({"pregao": pregao, "radar": [_fig(s) for s in simbolos]}))
    monkeypatch.setattr(sys, "argv", ["x", tipo, "--json", str(j), "--estado", str(tmp_path / "e.json")])
    tg.main()
    return msgs


def test_semana_depois_so_novidades_e_sem_repetir(monkeypatch, tmp_path):
    assert "AAA" in _roda(monkeypatch, tmp_path, "semana", "2026-12-18", ["AAA", "BBB"])[0]
    m = _roda(monkeypatch, tmp_path, "noite", "2026-12-21", ["AAA", "CCC"])[0]
    assert "CCC" in m and "AAA" not in m
    assert _roda(monkeypatch, tmp_path, "noite", "2026-12-21", ["DDD"]) == []
    assert "nada novo" in _roda(monkeypatch, tmp_path, "noite", "2026-12-22", ["AAA"])[0]


def test_parte_mensagem_longa():
    p = tg.partir(["x" * 1000] * 10)
    assert len(p) > 1 and all(len(x) <= tg.LIMITE for x in p)


def test_link_do_tradingview_intacto():
    x = tg.lista_obv([_fig("BRK-B")])
    assert "https://www.tradingview.com/chart/?symbol=BRK.B" in tg.linhas_lista("t", x)[1]
