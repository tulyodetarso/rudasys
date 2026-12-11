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
        gap=o[t]>h[t-1]
        st=(min(h[t-1],r.caixinha_fundo)-0.1*a) if gap else r.stop
        if not st<e: continue
        risco=e-st; ob=r.obstaculo
        esp=(ob-e)/risco if pd.notna(ob) else np.nan
        x1=resultado(df,t,e,st,r.topo,r.fundo,P0)
        # alvo no obstáculo: topo + mult*(altura) = ob  -> mult
        x2={'r':np.nan}
        if pd.notna(ob) and ob>e:
            m=(ob-r.topo)/(r.topo-r.fundo)
            x2=resultado(df,t,e,st,r.topo,r.fundo,ParamsSaida(invalidacao=False,alvo_mult=m))
        rows.append((r.Index,str(r.date)[:10],esp,risco/a,x1.get('r'),x2.get('r'),r.mercado_favor,r.vis,df.index[min(len(df)-1,t+int(x1.get('dias') or 0))]))
X=pd.DataFrame(rows,columns=['i','date','esp','risco_atr','r100','robst','merc','vis','saida2'])
X['ano']=X.date.str[:4].astype(int); X.to_parquet('/tmp/obst.parquet')
for cond in ['esp>=1','esp>=1.5','esp>=2','esp>=3','esp.isna()']:
    for dev in [True,False]:
        s=X.query(cond); s=s[(s.ano<2025)==dev]
        print(f"{cond:10s} {'dev  ' if dev else 'COFRE'} n={len(s):5d} R_alvo100={s.r100.mean():+.3f} R_alvoObst={s.robst.mean():+.3f} merc100={s[s.merc==True].r100.mean():+.3f} anos+={(s.groupby('ano').r100.mean()>0).mean():.2f}")
