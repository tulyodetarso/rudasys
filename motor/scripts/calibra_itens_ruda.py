import glob, collections, sys
sys.path.insert(0, '/home/claude/rudasys-repo/motor')
import pandas as pd, numpy as np
from rudasys.screener_ruda import PAINEL, NAO_DECIDEM
W = pd.concat([pd.read_pickle(f) for f in glob.glob('/tmp/fiel_caso_*.pkl')], ignore_index=True)
def falhas(itens): return {i['n'] for i in itens if i['decide'] and i['passou'] is False}
W['falhas'] = W['itens'].map(falhas); W['nf'] = W['falhas'].map(len)
melhor = W.sort_values('nf').groupby('caso').head(1)
ent = melhor[melhor.decisao == 'entra']; neg = melhor[melhor.decisao == 'nao_entra']
print('casos em que o Rudá ENTROU e o screener viu a figura:', len(ent), '| NÃO entrou:', len(neg))
cnt = collections.Counter(n for f in ent.falhas for n in f)
print('\nItem | falha nas entradas do Rudá | texto')
for n, k in sorted(cnt.items(), key=lambda x: -x[1]):
    print(f'{n:3d} | {k:2d} ({k/len(ent):.0%}) | {PAINEL[n][2][:70]}')
print('\nfalhas por caso (melhor candidato):', ent.nf.value_counts().sort_index().to_dict())
REB = {n for n, k in cnt.items() if k / len(ent) > 0.15 and n != 1}
print('\nrebaixados (falham em >15% das entradas do Rudá):', sorted(REB))
for nome, g in (('ENTROU', melhor[melhor.decisao == 'entra']), ('NÃO entrou', neg), ('pullback', melhor[melhor.decisao == 'pullback'])):
    ok = g.falhas.map(lambda f: len(f - REB - {1}) == 0)
    print(f'{nome}: passaria em {ok.mean():.0%} ({ok.sum()}/{len(g)})')
