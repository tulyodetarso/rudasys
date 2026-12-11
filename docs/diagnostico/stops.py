import pandas as pd, numpy as np, sys
sys.path.insert(0,'/home/claude/rudasys-repo/motor')
from rudasys.backtest import resultado, ParamsSaida
B=pd.read_parquet('/tmp/base_r2.parquet'); D='/home/claude/rudasys-repo/motor/dados/acao/'
B=B[(B.drift<=0.5)&(B.vis>=2)&B.classe_regra.isin(['A','B'])]
P0=ParamsSaida(invalidacao=False)
rows=[]
for s,g in B.groupby('simbolo'):
    df=pd.read_parquet(D+s+'.parquet'); df=df[df.index.notna()]
    h,l,c,o=(df[k].to_numpy() for k in ('high','low','close','open'))
    tr=np.maximum(h-l,np.maximum(abs(h-np.r_[c[0],c[:-1]]),abs(l-np.r_[c[0],c[:-1]])))
    atr=pd.Series(tr).rolling(14).mean().to_numpy()
    for r in g.itertuples():
        t=df.index.get_loc(pd.Timestamp(r.date)); a=atr[t]; e=r.entrada
        gap = o[t]>h[t-1]
        cand={'caixinha':r.stop,
              'candle':l[t]-0.1*a,
              'gap_ou_candle':(h[t-1]-0.1*a) if gap else l[t]-0.1*a,
              'gap_ou_caixinha':(min(h[t-1],r.caixinha_fundo)-0.1*a) if gap else r.stop,
              'meio_caixa':(r.topo+r.fundo)/2-0.1*a}
        # "fundo anterior": menor mínima dos últimos 5 candles
        cand['fundo5']=l[t-5:t+1].min()-0.1*a
        alvo=r.topo+(r.topo-r.fundo)
        for k,st in cand.items():
            if not st<e: continue
            x=resultado(df,t,e,st,r.topo,r.fundo,P0)
            rows.append((r.Index,k,x.get('r'),(alvo-e)/(e-st),(e-st)/a,r.classe_regra,r.mercado_favor,r.vis))
X=pd.DataFrame(rows,columns=['i','stop','r','espaco','risco_atr','cl','merc','vis']).dropna(subset=['r'])
X.to_parquet('/tmp/stops.parquet')
print(X.groupby('stop').agg(n=('r','size'),acerto=('r',lambda v:(v>0).mean()),R=('r','mean'),risco_atr=('risco_atr','median')).round(3))
for lim in [1,1.5,2,3]:
    print('espaço >=',lim); print(X[X.espaco>=lim].groupby('stop').agg(n=('r','size'),R=('r','mean'),R_merc=('r',lambda v: v[X.loc[v.index,'merc']==True].mean())).round(3))
