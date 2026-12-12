# Retângulo grande (exemplos do Tulyo: NVDA jan/24, MA 2023, CBRE 2022-24) — 12/12/2026

Detector: motor/rudasys/setups/figuras_ruda.py::_retangulos. Maior caixa limpa até 500 candles, corpos,
>=3 toques no topo e >=2 no fundo espalhados, sem rampa (|drift|<=0,5), altura 8–45%, rompimento por fechamento,
stop no fundo anterior (10 candles), vetos comuns; topo histórico mede espaço pela projeção (T + altura).
Reproduz: NVDA 2024-01-08 A (caixa jun/23–jan/24, 50,4/38,8, 5/4 toques); MA 2023-07-12 e 2023-12-12 A;
CBRE caixona 2022-23 (8/8 toques), dez/23 recusado (stop 14%, trava), mar/24 A.

Backtest (S&P 500, dev 2007–24, cofre 25–26; R cortado):
- A: dev n=3503 +0,18R (IC mês +0,07..+0,28), acerto 45% | cofre n=330 −0,19R
- 94% dos A rompem para topo histórico; com obstáculo real (n=203): dev +0,14, cofre −0,29 (n=22)
- Por ano: perde em 2008, 2015, 2018, 2022, 2025, 2026 (regime).
Comparação: caixa A v4 (retângulo + espaço até obstáculo + MM200 subindo): dev +0,30, cofre +0,38.
Conclusão: o retângulo "bonito" acerta a figura, mas a vantagem dele é menor e não se sustentou no cofre.
