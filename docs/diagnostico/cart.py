import pandas as pd, numpy as np, sys
sys.path.insert(0,'/home/claude/rudasys-repo/motor/scripts'); sys.path.insert(0,'/home/claude/rudasys-repo/motor')
from carteira import simular
X=pd.read_parquet('/tmp/obst.parquet'); B=pd.read_parquet('/tmp/base_r2.parquet')
X=X.join(B[['simbolo','classe_regra']],on='i')
u=pd.read_csv('/home/claude/rudasys-repo/motor/universo/sp500.csv'); col=[c for c in u.columns if c.lower() in('simbolo','symbol','ticker')][0]
X=X.merge(u[[col,'setor']].rename(columns={col:'simbolo'}),on='simbolo',how='left')
X['date']=pd.to_datetime(X.date); X['saida']=pd.to_datetime(X.saida2); X['prioridade']=-X.esp.fillna(0)
for esp in [1.5,2]:
  for merc in [False,True]:
    for risco in ['classe','todos2']:
      s=X[(X.esp>=esp)&((X.merc==True) if merc else True)].copy()
      if risco=='todos2': s['classe_regra']='A'
      for nome,p in [('dev 2008-24',s[(s.date>='2008')&(s.date<'2025')]),('cofre 25-26',s[s.date>='2025'])]:
        r=simular(p,'r100')
        print(f'esp>={esp} merc={merc!s:5} risco={risco:6s} {nome}: trades={r['trades']} /ano={r['trades_ano']:.0f} acerto={r['acerto']:.2f} R={r['expectativa_R']:+.3f} ao_ano={r['ao_ano']:+.1%} pior_queda={r['pior_queda']:.1%}')
