import pandas as pd, numpy as np, os
B=pd.read_parquet('/tmp/base_ruda.parquet'); D='/home/claude/rudasys-repo/motor/dados/acao/'
B=B[B.classe_regra.isin(['A','B'])&B.inicio_caixa.notna()].copy()
out=[]
for s,g in B.groupby('simbolo'):
    f=D+s+'.parquet'
    if not os.path.exists(f): continue
    df=pd.read_parquet(f); df=df[df.index.notna()]; idx=df.index; c=df.close.values; o=df.open.values
    for r in g.itertuples():
        try: t=idx.get_loc(pd.Timestamp(r.date)); i0=idx.get_loc(pd.Timestamp(r.inicio_caixa))
        except KeyError: continue
        seg=c[i0:t]; N=len(seg); H=r.topo-r.fundo
        if N<5 or H<=0: continue
        x=np.arange(N); k=np.polyfit(x,seg,1)[0]
        drift=k*N/H
        half=N//2; m1=np.mean(seg[:half]); m2=np.mean(seg[half:])
        pos1=(m1-r.fundo)/H; pos2=(m2-r.fundo)/H
        # touches: bodies within 15% of top / bottom, counted as separate visits
        bt=np.maximum(o[i0:t],c[i0:t]); bb=np.minimum(o[i0:t],c[i0:t])
        nt=np.sum(np.diff(np.r_[0,(bt>=r.topo-0.15*H).astype(int)])==1)
        nb=np.sum(np.diff(np.r_[0,(bb<=r.fundo+0.15*H).astype(int)])==1)
        # time in middle band
        out.append((r.Index,drift,pos1,pos2,nt,nb))
X=pd.DataFrame(out,columns=['i','drift','pos1','pos2','vis_topo','vis_fundo']).set_index('i')
B=B.join(X,how='inner'); B.to_parquet('/tmp/base_drift.parquet')
B['dq']=pd.cut(B.drift,[-9,-0.25,0.25,0.5,0.75,1,9])
for cl in ['A','B']:
    print(cl); print(B[B.classe_regra==cl].groupby('dq',observed=True).agg(n=('r','size'),acerto=('r',lambda x:(x>0).mean()),R=('r','mean')).round(3))
B['vis']=np.minimum(B.vis_topo,B.vis_fundo).clip(0,4)
print(B.groupby(['classe_regra','vis']).agg(n=('r','size'),R=('r','mean')).round(3))
