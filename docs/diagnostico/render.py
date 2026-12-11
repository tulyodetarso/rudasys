import sys, pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
B=pd.read_parquet(sys.argv[3] if len(sys.argv)>3 else '/tmp/base_ruda.parquet'); D='/home/claude/rudasys-repo/motor/dados/acao/'
def plot(ax,row,pre=None,post=15):
    df=pd.read_parquet(D+row.simbolo+'.parquet'); df=df[df.index.notna()]
    t=df.index.get_loc(pd.Timestamp(row.date)); i0=df.index.get_loc(pd.Timestamp(row.inicio_caixa)) if pd.notna(row.inicio_caixa) else t-60
    a=max(0,i0-25); b=min(len(df),t+post); w=df.iloc[a:b]
    for k,(d,r) in enumerate(w.iterrows()):
        c='g' if r.close>=r.open else 'r'; ax.vlines(k,r.low,r.high,color=c,lw=.6)
        ax.add_patch(Rectangle((k-.35,min(r.open,r.close)),.7,max(abs(r.close-r.open),1e-9),color=c))
    x0=i0-a; xt=t-a
    ax.add_patch(Rectangle((x0,row.fundo),xt-x0,row.topo-row.fundo,fill=False,ec='blue',lw=1.2))
    n=int(row.candles_caixinha) if pd.notna(row.candles_caixinha) else 5
    ax.add_patch(Rectangle((xt-n,row.caixinha_fundo),n,row.caixinha_topo-row.caixinha_fundo,fill=False,ec='orange',lw=1.2))
    ax.axhline(row.entrada,color='k',ls=':',lw=.7); ax.axhline(row.stop,color='red',ls='--',lw=.8)
    ax.axvline(xt,color='gray',lw=.5)
    ax.set_title(f"{row.simbolo} {str(row.date)[:10]} {row.classe_regra} {row.entrada_tipo} R={row.r:.2f}",fontsize=7); ax.tick_params(labelsize=5)
seed=int(sys.argv[1]); q=sys.argv[2]
S=B.query(q).sample(12,random_state=seed)
fig,axs=plt.subplots(4,3,figsize=(15,13))
for ax,(_,r) in zip(axs.flat,S.iterrows()):
    try: plot(ax,r)
    except Exception as e: ax.set_title(str(e)[:60],fontsize=6)
plt.tight_layout(); plt.savefig(f'/home/claude/diag/amostra_{seed}.png',dpi=80)
print(S[['simbolo','date','candles_caixa','f_altura_pct','candles_caixinha','entrada','stop','r']].to_string())
