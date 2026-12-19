"""Cartão com mini-gráficos para o Telegram: candles e a figura que o motor detectou (caixa, LTB, triângulo)."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

FUNDO, CARTAO, TEXTO, SUB = "#0E1116", "#161B24", "#F2F5FA", "#9AA6B8"
ALTA, BAIXA, FIGURA, NIVEL = "#2EBD85", "#E0525E", "#5B9DFF", "#FFC247"


def _pos(idx: pd.DatetimeIndex, d: str) -> int:
    return int(idx.searchsorted(pd.Timestamp(d)))


def _mini(ax, df: pd.DataFrame, x: dict) -> None:
    geo = x["geo"]
    datas = [c["de"] for c in geo.get("caixas", [])] + [p["data"] for k in ("linha", "lta") for p in geo.get(k, [])]
    i0 = max(0, min([_pos(df.index, d) for d in datas] + [len(df) - 60]) - 10)
    i0 = max(i0, len(df) - 170)
    d = df.iloc[i0:]
    n, idx = len(d), d.index
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    cor = [ALTA if b >= a else BAIXA for a, b in zip(o, c)]
    ax.vlines(range(n), l, h, colors=cor, linewidth=0.9, zorder=2)
    ax.bar(range(n), [max(abs(b - a), (h.max() - l.min()) * 0.002) for a, b in zip(o, c)], bottom=[min(a, b) for a, b in zip(o, c)],
           color=cor, width=0.7, zorder=3)
    for k in geo.get("caixas", []):
        a, b = _pos(idx, k["de"]), min(_pos(idx, k["ate"]), n - 1)
        ax.add_patch(Rectangle((a - .5, k["fundo"]), b - a + 1, k["topo"] - k["fundo"], facecolor=FIGURA, alpha=.16, zorder=1))
        ax.add_patch(Rectangle((a - .5, k["fundo"]), b - a + 1, k["topo"] - k["fundo"], fill=False, edgecolor=FIGURA, linewidth=1.8, zorder=4))
    for nome in ("linha", "lta"):
        p = geo.get(nome)
        if p:
            todos = df.index
            xa, xb = _pos(todos, p[0]["data"]) - i0, _pos(todos, p[-1]["data"]) - i0
            m = (p[-1]["preco"] - p[0]["preco"]) / (xb - xa)
            ini = max(xa, 0)
            ax.plot([ini, n + 4], [p[0]["preco"] + m * (ini - xa), p[0]["preco"] + m * (n + 4 - xa)], color=FIGURA, linewidth=2.2, zorder=5)
    ax.plot([n * .55, n + 5], [x["nivel"]] * 2, color=NIVEL, linewidth=1.2, linestyle=(0, (4, 3)), zorder=5)
    folga = (h.max() - l.min()) * .08
    ax.set_ylim(min(l.min(), x["nivel"]) - folga, max(h.max(), x["nivel"]) + folga)
    ax.set_xlim(-1, n + 5)
    ax.set_facecolor(CARTAO)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def cartao(itens: list[dict], dfs: dict[str, pd.DataFrame], titulo: str, sub: str, arquivo: str | Path) -> Path:
    """Até 6 ações por imagem (2 x 3), retrato, para ler no celular."""
    itens = [x for x in itens if x["simbolo"] in dfs and x.get("geo")][:6]
    linhas = max(1, -(-len(itens) // 2))
    alt = 1.5 + 3.75 * linhas
    fig = plt.figure(figsize=(10.8, alt), dpi=100, facecolor=FUNDO)
    fig.text(.04, 1 - .55 / alt, titulo, color=TEXTO, fontsize=27, fontweight="bold", va="center")
    fig.text(.04, 1 - 1.05 / alt, sub, color=SUB, fontsize=15, va="center")
    for i, x in enumerate(itens):
        li, co = divmod(i, 2)
        topo = alt - 1.4 - li * 3.75
        x0 = .04 + co * .47
        fig.text(x0, (topo - .22) / alt, x["simbolo"], color=TEXTO, fontsize=22, fontweight="bold", va="center")
        fig.text(x0 + .45, (topo - .22) / alt, x["nota"], color=NIVEL, fontsize=14, fontweight="bold", va="center", ha="right")
        fig.text(x0, (topo - .58) / alt, x["figura"], color=FIGURA, fontsize=14, va="center")
        fig.text(x0 + .45, (topo - .58) / alt, f"nível {x['nivel']:.2f}".replace(".", ","), color=SUB, fontsize=13, va="center", ha="right")
        _mini(fig.add_axes([x0, (topo - 3.5) / alt, .45, 2.7 / alt]), dfs[x["simbolo"]], x)
    fig.savefig(arquivo, facecolor=FUNDO)
    plt.close(fig)
    return Path(arquivo)
