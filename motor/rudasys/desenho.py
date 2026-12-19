"""Cartão com mini-gráficos para o Telegram: candles e a figura que o motor detectou (caixa, LTB, triângulo)."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["font.family"] = ["Inter", "DejaVu Sans"]
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

FUNDO, CARTAO, TEXTO, SUB = "#0E1116", "#161B24", "#F2F5FA", "#9AA6B8"
ALTA, BAIXA, FIGURA, NIVEL = "#2EBD85", "#E0525E", "#5B9DFF", "#FFC247"

# gráfico no padrão do Rudá (conferido na tela da Aula 21, igual ao painel): fundo claro, alta branca com contorno
# preto, baixa preta. A figura vai em amarelo com contorno preto, para saltar aos olhos.
GRAF, GRADE, PRETO, AMARELO, AZUL = "#F4F4F4", "#E2E2E2", "#111111", "#FFC800", "#1E4FD8"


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
    corpo_min = (h.max() - l.min()) * 0.003
    ax.vlines(range(n), l, h, colors=PRETO, linewidth=0.9, zorder=3)
    ax.bar(range(n), [max(abs(b - a), corpo_min) for a, b in zip(o, c)], bottom=[min(a, b) for a, b in zip(o, c)],
           color=["#FFFFFF" if b >= a else PRETO for a, b in zip(o, c)], edgecolor=PRETO, linewidth=0.8, width=0.72, zorder=4)
    borda = [pe.Stroke(linewidth=3.4, foreground=PRETO), pe.Normal()]
    for k in geo.get("caixas", []):
        a, b = _pos(idx, k["de"]), min(_pos(idx, k["ate"]), n - 1)
        ax.add_patch(Rectangle((a - .5, k["fundo"]), b - a + 1, k["topo"] - k["fundo"], facecolor=AMARELO, alpha=.20, zorder=1))
        for nivel in (k["topo"], k["fundo"]):
            ax.plot([a - .5, b + .5], [nivel] * 2, color=AMARELO, linewidth=2.1, zorder=5, path_effects=borda, solid_capstyle="butt")
    for nome in ("linha", "lta"):
        p = geo.get(nome)
        if p:
            xa, xb = _pos(df.index, p[0]["data"]) - i0, _pos(df.index, p[-1]["data"]) - i0
            m = (p[-1]["preco"] - p[0]["preco"]) / (xb - xa)
            ini = max(xa, 0)
            ax.plot([ini, n + 4], [p[0]["preco"] + m * (ini - xa), p[0]["preco"] + m * (n + 4 - xa)], color=AMARELO,
                    linewidth=2.1, zorder=6, path_effects=borda, solid_capstyle="butt")
    ax.plot([n * .55, n + 5], [x["nivel"]] * 2, color=AZUL, linewidth=1.6, linestyle=(0, (4, 3)), zorder=7)
    folga = (h.max() - l.min()) * .08
    ax.set_ylim(min(l.min(), x["nivel"]) - folga, max(h.max(), x["nivel"]) + folga)
    ax.set_xlim(-1, n + 5)
    ax.set_facecolor(GRAF)
    ax.set_axisbelow(True)
    ax.grid(color=GRADE, linewidth=.8)
    ax.tick_params(length=0, labelbottom=False, labelleft=False)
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


def _icone(ax, x: float, y: float, figura: str) -> None:
    """Desenho da figura: caixa, LTB (linha descendo) ou triângulo ascendente. Unidades: 1 = altura da linha."""
    est = dict(color=FIGURA, linewidth=2.4, solid_capstyle="round", solid_joinstyle="round", zorder=3)
    if "caix" in figura:
        ax.add_patch(Rectangle((x - .55, y - .24), 1.1, .48, fill=False, edgecolor=FIGURA, linewidth=2.4, zorder=3))
        if "+" in figura:
            ax.add_patch(Rectangle((x + .1, y - .02), .45, .26, facecolor=FIGURA, zorder=3))
    elif figura.startswith("tri"):
        ax.plot([x - .55, x + .55, x - .55], [y + .24, y + .24, y - .26], **est)
    else:
        ax.plot([x - .55, x + .55], [y + .26, y - .12], **est)
        ax.plot([x - .5, x - .2, x + .1, x + .4], [y - .05, y - .28, y - .02, y - .24], color=SUB, linewidth=1.5, zorder=2)


def tabela(grupos: list[tuple[str, list[dict]]], titulo: str, sub: str, arquivo: str | Path, agora: bool = False,
           alertas: list[dict] | None = None) -> Path:
    """Tabela única: figura desenhada, os quatro selos e a distância até o nível. `grupos` = [(título, ações)].

    agora=True: a última coluna é o preço na hora e quanto passou (ou falta) do nível, e os avisos vão sob a figura.
    """
    grupos = [(n, g) for n, g in grupos if g]
    alertas = alertas or []
    extra = .85 * len(alertas)
    alt = 4.4 + extra + sum(len(g) + 1.0 for _, g in grupos) + .5
    fig = plt.figure(figsize=(10.8, alt * .52), dpi=100, facecolor=FUNDO)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 20.77); ax.set_ylim(alt, 0); ax.axis("off")
    t = lambda x, y, s, **k: ax.text(x, y, s, va="center", **{"color": TEXTO, "fontsize": 17, **k})
    t(.8, 1.0, titulo, fontsize=29, fontweight="bold")
    t(.8, 2.1, sub, color=SUB, fontsize=15)
    for i, a in enumerate(alertas):  # motivo para não entrar hoje, antes de qualquer ação
        cor = BAIXA if a["forte"] else NIVEL
        ax.add_patch(Rectangle((.4, 2.75 + .85 * i), 19.97, .72, facecolor=cor, alpha=.22, zorder=0))
        t(.8, 3.11 + .85 * i, a["texto"], fontsize=14 if len(a["texto"]) < 80 else 12, fontweight="bold")
    cols = [("obv", 11.4, "OBV"), ("acima_mm200", 13.1, "Acima\nMM200"), ("mm200_subindo", 14.8, "MM200\nsubindo"),
            ("volume_secando", 16.5, "Volume\nsecando")]
    for _, x, n in cols:
        t(x, 3.3 + extra, n, color=SUB, fontsize=12, ha="center")
    t(.8, 3.3 + extra, "Ação", color=SUB, fontsize=12); t(3.6, 3.3 + extra, "Figura", color=SUB, fontsize=12)
    t(19.97, 3.3 + extra, "Preço e\ndistância" if agora else "Falta p/\nromper", color=SUB, fontsize=12, ha="right")
    y = 4.5 + extra
    for n, g in grupos:
        t(.8, y, n, color=NIVEL, fontsize=14, fontweight="bold")
        y += 1.0
        for i, x in enumerate(g):
            if i % 2 == 0:
                ax.add_patch(Rectangle((.4, y - .5), 19.97, 1, facecolor=CARTAO, zorder=0))
            t(.8, y, x["simbolo"], fontweight="bold")
            _icone_inv(ax, 4.2, y, x["figura"])
            aviso = x.get("aviso")
            t(5.2, y - (.17 if aviso else 0), x["figura"], fontsize=14 if len(x["figura"]) < 20 else 12)
            if aviso:
                t(5.2, y + .24, aviso, fontsize=11 * min(1, 38 / len(aviso)), color=NIVEL)  # cabe antes da coluna do OBV
            for k, cx, _ in cols:
                if k == "obv" and x.get("obv") == "junto":
                    t(cx, y, "junto", fontsize=13, color=NIVEL, ha="center")
                elif x["selos"][k]:
                    ax.plot([cx - .2, cx - .04, cx + .26], [y + .02, y + .2, y - .2], color=ALTA, linewidth=3, solid_capstyle="round")
                else:
                    ax.plot([cx - .14, cx + .14], [y, y], color="#4A5568", linewidth=2.4, solid_capstyle="round")
            if agora:
                d = -x["dist_pct"]
                t(19.97, y - .18, f"{x['preco']:.2f}".replace(".", ","), ha="right", fontsize=15, fontweight="bold")
                t(19.97, y + .24, f"{'+' if d >= 0 else '−'}{abs(d):.1f}%".replace(".", ","), ha="right", fontsize=12,
                  color=ALTA if d > 0 else SUB)
            else:
                t(19.97, y, f"{x['dist_pct']:.1f}%".replace(".", ","), ha="right", fontweight="bold")
            y += 1
    fig.savefig(arquivo, facecolor=FUNDO)
    plt.close(fig)
    return Path(arquivo)


def _icone_inv(ax, x: float, y: float, figura: str) -> None:
    """O eixo da tabela cresce para baixo; espelha o ícone para ele sair de pé."""
    class Esp:
        def plot(self, xs, ys, **k): ax.plot(xs, [2 * y - v for v in ys], **k)
        def add_patch(self, r):
            r.set_y(2 * y - r.get_y() - r.get_height()); ax.add_patch(r)
    _icone(Esp(), x, y, figura)
