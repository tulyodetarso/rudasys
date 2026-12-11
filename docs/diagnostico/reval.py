import pandas as pd, numpy as np, os, sys
sys.path.insert(0,'/home/claude/rudasys-repo/motor')
from rudasys.backtest import resultado, ParamsSaida
B=pd.read_parquet('/tmp/base_drift.parquet'); D='/home/claude/rudasys-repo/motor/dados/acao/'
P0=ParamsSaida(invalidacao=False)
rows=[]
for s,g in B.groupby('simbolo'):
    df=pd.read_parquet(D+s+'.parquet'); df=df[df.index.notna()]
    for r in g.itertuples():
        t=df.index.get_loc(pd.Timestamp(r.date))
        x=resultado(df,t,r.entrada,r.stop,r.topo,r.fundo,P0)
        rows.append((r.Index,x.get('r'),x.get('tipo_saida'),x.get('dias')))
X=pd.DataFrame(rows,columns=['i','r2','tipo2','dias2']).set_index('i')
B=B.join(X); B.to_parquet('/tmp/base_r2.parquet')
B=B[B.r2.notna()]
def t(q):
    x=B.query(q); print(f'{q:55s} n={len(x):6d} | antigo acerto {(x.r>0).mean():.2f} R {x.r.mean():+.3f} | sem invalidação acerto {(x.r2>0).mean():.2f} R {x.r2.mean():+.3f} | merc {x[x.mercado_favor==True].r2.mean():+.3f}')
for q in ["classe_regra=='A'","classe_regra=='B'","classe_regra=='A' and drift<=0.5 and vis>=2","classe_regra=='B' and drift<=0.5 and vis>=3","drift<=0.5 and vis>=3"]: t(q)
print(B.groupby('tipo2').r2.agg(['size','mean']).round(2))
