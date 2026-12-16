import sys, collections, re
sys.path.insert(0, '/home/claude/rudasys-repo/motor'); sys.path.insert(0, '/home/claude/rudasys-repo/motor/scripts')
import pandas as pd, numpy as np
import recall_ruda as R
from validar_screener import contexto
from rudasys.screener_ruda import varrer
ctx = contexto()
r = pd.read_csv('universo/replays_ruda.csv')
r = r[r.timeframe.astype(str).str.startswith('1D') & (r.direcao.fillna('compra') == 'compra') & r.data_rompimento.notna()]
cache, res, vet = {}, [], collections.Counter()
for x in r.itertuples():
    classe, df = R.carregar(x.ativo)
    if df is None: continue
    ini, fim = R.janela(str(x.data_rompimento), df.index)
    if x.ativo not in cache:
        try:
            cache[x.ativo] = varrer(df, x.ativo, classe, '2006-01-01', ctx, so_candidatos=False, completo=True)
        except Exception as e:
            print('erro', x.ativo, e); cache[x.ativo] = pd.DataFrame()
    s = cache[x.ativo]
    w = s[(s.date >= ini) & (s.date <= fim)] if len(s) else s
    ent = int(len(w) > 0 and (w.status == 'entrar').any())
    if len(w): w.assign(caso=len(res), decisao=x.decisao, aula=x.aula, setup_ruda=x.setup).to_pickle(f'/tmp/fiel_caso_{len(res)}.pkl')
    res.append({'ativo': x.ativo, 'decisao': x.decisao, 'setup': x.setup, 'figura_vista': int(len(w) > 0), 'entrar': ent})
    if x.decisao == 'entra' and len(w) and not ent:
        mot = set()
        for v in w.vetos:
            for m in v: mot.add(re.sub(r'[0-9.,%()R$]+', '', m).strip()[:70])
        for m in mot: vet[m] += 1
D = pd.DataFrame(res); D.to_pickle('/tmp/fiel_casos.pkl')
print('casos:', len(D)); print(D.groupby('decisao')[['figura_vista','entrar']].mean().round(2).assign(n=D.groupby('decisao').size()))
n_ent = (D.decisao == 'entra').sum()
print(f'\nVetos que o screener fiel aplica nos casos em que o Rudá ENTROU (n={n_ent}):')
for m, k in vet.most_common(15): print(f'  {k:3d} ({k/n_ent:.0%})  {m}')
