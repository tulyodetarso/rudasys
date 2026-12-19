"""Monta a prévia do formato novo (texto + cartões) sem mandar nada ao Telegram."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from rodada_agora import baixar  # noqa: E402
from rudasys.desenho import cartao  # noqa: E402
from rudasys.resumo_radar import lista_obv  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--json", required=True)
ap.add_argument("--saida", required=True)
a = ap.parse_args()
r = json.loads(Path(a.json).read_text(encoding="utf-8"))
s = Path(a.saida); s.mkdir(parents=True, exist_ok=True)
lista = lista_obv(r["radar"])[:12]
for x in lista:
    x["nota"] = f"{x['n_selos']}/4 selos · a {x['dist_pct']:.1f}%".replace(".", ",")
dfs = {k.replace("-", "."): v for k, v in baixar([x["simbolo"].replace(".", "-") for x in lista]).items()}
for i in range(0, len(lista), 6):
    cartao(lista[i:i + 6], dfs, "Radar da semana", f"Armando, com OBV · pregão de {r['pregao'][8:]}/{r['pregao'][5:7]}", s / f"cartao{i // 6 + 1}.png")
print(len(lista), len(dfs))
