"""Modelo Resultado (versão 1): dado um rompimento, quanto ele deve render em R (expectativa)?

    python scripts/treinar_resultado.py            (cofre fechado: só valida no período de desenvolvimento)
    python scripts/treinar_resultado.py --abrir-cofre   (UMA vez, no fim: avalia nos últimos 2 anos)

Regras anti-autoengano da arquitetura:
  - walk-forward com purga: cada ano é testado com um modelo treinado só no passado,
    com 90 dias de folga (embargo) para o resultado de um trade não vazar para o seguinte;
  - cofre: os últimos 2 anos ficam trancados até a avaliação final;
  - o modelo de ML só entra se vencer a baseline simples (logística) e a regra pura do Rudá;
  - teste de permutação: embaralha os rótulos; se o modelo "acerta" igual, é sorte;
  - Sharpe deflacionado: desconta o número de tentativas que fizemos.
Explicação (SHAP): contribuição média de cada número da caixa nas previsões do LightGBM.

Saída: dados/_modelo.md
"""
from __future__ import annotations

import argparse
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd

EMBARGO = pd.Timedelta(days=90)
COFRE_ANOS = 2
PRIMEIRO_TESTE = 2012


def preparar(base: pd.DataFrame):
    b = base[base["r"].notna() & ~base["tipo_saida"].isin(["em_aberto", "sem_risco", "sem_futuro"])].copy()
    b = b.sort_values("date").reset_index(drop=True)
    feats = [c for c in b.columns if c.startswith("f_")]
    b["y"] = b["r"].clip(-3, 10)   # alvo: R realizado (cortado nos extremos para um gap raro não dominar)
    for c in ("acao", "commodity", "forex", "indice", "cripto"):
        b[f"f_classe_{c}"] = (b["classe_ativo"] == c).astype(float)
    feats += [f"f_classe_{c}" for c in ("acao", "commodity", "forex", "indice", "cripto")]
    X = b[feats].astype(float).replace([np.inf, -np.inf], np.nan)
    return b, X, feats


def modelos():
    from lightgbm import LGBMRegressor
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return {
        "linear (baseline)": lambda: make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=50.0)),
        "lightgbm": lambda: LGBMRegressor(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=100,
                                          subsample=0.8, subsample_freq=1, colsample_bytree=0.7, reg_lambda=5.0,
                                          objective="huber", alpha=2.0, verbose=-1),
    }


def walk_forward(b, X, fabrica, anos):
    """Previsões fora da amostra, ano a ano (purga + embargo)."""
    pred = pd.Series(np.nan, index=b.index)
    for ano in anos:
        ini, fim = pd.Timestamp(f"{ano}-01-01"), pd.Timestamp(f"{ano + 1}-01-01")
        treino = b["date"] < ini - EMBARGO
        teste = (b["date"] >= ini) & (b["date"] < fim)
        if treino.sum() < 500 or teste.sum() == 0:
            continue
        m = fabrica()
        m.fit(X[treino], b.loc[treino, "y"])
        pred[teste] = m.predict(X[teste])
    return pred


def ic(y, p):
    """Correlação de postos entre o previsto e o R realizado (0 = nada; 0,05+ já é útil em trading)."""
    ok = p.notna()
    return float(pd.Series(p[ok]).corr(pd.Series(y[ok]), method="spearman")) if ok.sum() > 50 else float("nan")


def economico(b, p, frac=0.3):
    """Expectativa em R dos trades que o modelo mais gosta (top 30% de cada ano) vs todos."""
    d = b.assign(p=p)[p.notna()]
    d["ano"] = d["date"].dt.year
    corte = d.groupby("ano")["p"].transform(lambda s: s.quantile(1 - frac))
    top = d[d["p"] >= corte]
    return {"exp_todos": d["r"].mean(), "exp_top": top["r"].mean(), "n_top": len(top),
            "acerto_top": (top["r"] > 0).mean(), "r_top": top["r"].to_numpy()}


def sharpe_deflacionado(r: np.ndarray, n_tentativas: int, sr_tentativas_var: float) -> dict:
    """Probabilidade de o Sharpe (por trade) ser > 0 de verdade, descontando quantas
    variantes testamos (Bailey & López de Prado, 2014)."""
    from scipy.stats import kurtosis, norm, skew
    r = r[np.isfinite(r)]
    n = len(r)
    if n < 30 or r.std() == 0:
        return {}
    sr = r.mean() / r.std()
    g3, g4 = skew(r), kurtosis(r, fisher=False)
    euler = 0.5772156649
    sr0 = math.sqrt(max(sr_tentativas_var, 1e-12)) * (
        (1 - euler) * norm.ppf(1 - 1 / n_tentativas) + euler * norm.ppf(1 - 1 / (n_tentativas * math.e)))
    z = (sr - sr0) * math.sqrt(n - 1) / math.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)
    return {"sharpe_por_trade": sr, "sharpe_limiar": sr0, "dsr": float(norm.cdf(z))}


def permutacao(b, X, fabrica, anos, n=30, semente=3):
    rng = np.random.default_rng(semente)
    reais = ic(b["y"], walk_forward(b, X, fabrica, anos))
    falsos = []
    for _ in range(n):
        bp = b.copy()
        bp["y"] = rng.permutation(bp["y"].to_numpy())
        falsos.append(ic(bp["y"], walk_forward(bp, X, fabrica, anos)))
    falsos = np.array(falsos)
    return reais, float(np.mean(falsos)), float((np.sum(falsos >= reais) + 1) / (n + 1))


def calibracao(r, p, faixas=10):
    d = pd.DataFrame({"r": r, "p": p}).dropna()
    d["faixa"] = pd.qcut(d["p"], faixas, labels=False, duplicates="drop")
    return d.groupby("faixa").agg(r_previsto=("p", "mean"), r_real=("r", "mean"), acerto=("r", lambda x: (x > 0).mean()),
                                  trades=("r", "size"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", default="dados")
    ap.add_argument("--abrir-cofre", action="store_true")
    ap.add_argument("--permutacoes", type=int, default=20)
    a = ap.parse_args()
    base = pd.read_parquet(Path(a.dados) / "_base_caixote.parquet")
    b, X, feats = preparar(base)
    fim_dados = b["date"].max()
    cofre_ini = pd.Timestamp(f"{fim_dados.year - COFRE_ANOS + 1}-01-01")
    dev = b["date"] < cofre_ini - EMBARGO
    anos = list(range(PRIMEIRO_TESTE, cofre_ini.year))
    bd, Xd = b[dev].reset_index(drop=True), X[dev].reset_index(drop=True)

    md = ["# Modelo Resultado — versão 1", "",
          f"{len(b)} rompimentos com resultado ({(b['r'] > 0).mean():.0%} deram lucro). Rótulo: R realizado após custos.",
          f"Desenvolvimento: até {(cofre_ini - EMBARGO).date()}. Cofre (trancado): {cofre_ini.date()} → {fim_dados.date()}.",
          f"Validação: walk-forward anual {anos[0]}–{anos[-1]}, embargo de 90 dias.", "",
          "## Comparação fora da amostra", ""]
    fabs = modelos()
    linhas, preds = [], {}
    for nome, fab in fabs.items():
        p = walk_forward(bd, Xd, fab, anos)
        preds[nome] = p
        e = economico(bd, p)
        linhas.append({"modelo": nome, "IC": ic(bd["y"], p),
                       "expectativa_todos_R": e["exp_todos"], "expectativa_top30_R": e["exp_top"],
                       "acerto_top30": e["acerto_top"], "trades_top30": e["n_top"]})
    # a regra pura do Rudá como "modelo": A/B = sim
    regra = bd["classe_regra"].isin(["A", "B"])
    avaliados = bd["date"].dt.year.isin(anos)
    linhas.append({"modelo": "regra do Rudá (A/B)", "IC": float("nan"),
                   "expectativa_todos_R": bd.loc[avaliados, "r"].mean(),
                   "expectativa_top30_R": bd.loc[avaliados & regra, "r"].mean(),
                   "acerto_top30": (bd.loc[avaliados & regra, "r"] > 0).mean(),
                   "trades_top30": int((avaliados & regra).sum())})
    md += [pd.DataFrame(linhas).to_markdown(index=False, floatfmt=".3f"), "",
           "Leitura: IC 0 = o modelo não ordena nada; 0,05+ já ajuda. 'top30' = os 30% de rompimentos de que o modelo mais gosta "
           "(na linha da regra: os que ela classifica como A ou B).", ""]

    # permutação (na logística, que é rápida)
    real, falso, pval = permutacao(bd, Xd, fabs["linear (baseline)"], anos, n=a.permutacoes)
    md += ["## Teste de permutação (modelo linear)", "",
           f"IC real {real:.3f} · IC com rótulos embaralhados {falso:.3f} · p-valor {pval:.3f} "
           f"({'sinal real' if pval < 0.05 else 'não dá para descartar sorte'})", ""]

    # Sharpe deflacionado do melhor top30
    melhor = max((l for l in linhas[:2]), key=lambda l: l["expectativa_top30_R"])
    r_top = economico(bd, preds[melhor["modelo"]])["r_top"]
    srs = [economico(bd, preds[k])["r_top"] for k in preds]
    var_sr = float(np.var([x.mean() / x.std() for x in srs if len(x) > 1])) if len(srs) > 1 else 0.0
    dsr = sharpe_deflacionado(r_top, n_tentativas=6, sr_tentativas_var=var_sr)
    if dsr:
        md += ["## Sharpe deflacionado (melhor modelo, top 30%)", "",
               f"Sharpe por trade {dsr['sharpe_por_trade']:.3f} · limiar por {6} tentativas {dsr['sharpe_limiar']:.3f} · "
               f"probabilidade de ser real {dsr['dsr']:.0%}", ""]

    # calibração e SHAP do LightGBM treinado em todo o desenvolvimento
    md += ["## Calibração (LightGBM, fora da amostra)", "",
           calibracao(bd["r"], preds["lightgbm"]).to_markdown(floatfmt=".3f"), "",
           "Se 'r_real' sobe junto com 'r_previsto', o modelo ordena bem; se os valores batem, dá para ler ao pé da letra.", ""]
    m = fabs["lightgbm"]()
    m.fit(Xd, bd["y"])
    contrib = m.booster_.predict(Xd, pred_contrib=True)[:, :-1]
    imp = pd.Series(np.abs(contrib).mean(axis=0), index=feats).sort_values(ascending=False)
    direcao = pd.Series([np.corrcoef(Xd[f].fillna(Xd[f].median()), contrib[:, i])[0, 1] if Xd[f].std() > 0 else np.nan
                         for i, f in enumerate(feats)], index=feats)
    top = pd.DataFrame({"importancia": imp.head(15), "efeito": direcao[imp.head(15).index]
                        .map(lambda c: "quanto maior, melhor" if c > 0.2 else "quanto maior, pior" if c < -0.2 else "misto")})
    top.index = [i[2:] for i in top.index]
    md += ["## O que mais pesa (SHAP do LightGBM)", "", top.to_markdown(floatfmt=".4f"), ""]

    if a.abrir_cofre:
        bc, Xc = b[b["date"] >= cofre_ini], X[b["date"] >= cofre_ini]
        pc = pd.Series(m.predict(Xc), index=bc.index)
        e = economico(bc, pc)
        md += ["## COFRE ABERTO (avaliação final, não repetir)", "",
               f"IC {ic(bc['y'], pc):.3f} · expectativa todos {e['exp_todos']:.3f}R · top30 {e['exp_top']:.3f}R", ""]
    else:
        md += ["Cofre continua trancado.", ""]

    texto = "\n".join(md)
    Path(a.dados, "_modelo.md").write_text(texto)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(texto)
    print(texto)


if __name__ == "__main__":
    main()
