"""Analyze a mapped participant-level experiment CSV; no fabricated production data."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.power import TTestIndPower
import matplotlib.pyplot as plt

def analyze(d, control, outcomes):
    if d.participant_id.isna().any() or d.participant_id.duplicated().any() or d.arm.isna().any():
        raise ValueError('Participant IDs must be unique and assignment present')
    if control not in set(d.arm): raise ValueError('Control not found')
    rows=[]
    for outcome in outcomes:
        y=pd.to_numeric(d[outcome],errors='raise')
        if np.isinf(y).any(): raise ValueError('Infinite outcome')
        for arm in sorted(set(d.arm)-{control}):
            a=y[d.arm==control].dropna(); b=y[d.arm==arm].dropna()
            if min(len(a),len(b))<2: continue
            va=a.var()/len(a); vb=b.var()/len(b); se=np.sqrt(va+vb)
            if not se: continue
            df=(va+vb)**2/(va**2/(len(a)-1)+vb**2/(len(b)-1))
            diff=b.mean()-a.mean(); margin=stats.t.ppf(.975,df)*se
            p=2*stats.t.sf(abs(diff/se),df)
            sd=np.sqrt((a.var()+b.var())/2)
            mde=TTestIndPower().solve_power(nobs1=len(a),ratio=len(b)/len(a),alpha=.05,power=.8)*sd
            rows.append(dict(outcome=outcome,arm=arm,n_control=len(a),n_treatment=len(b),mean_control=a.mean(),mean_treatment=b.mean(),effect=diff,ci_low=diff-margin,ci_high=diff+margin,p=p,mde_80=mde))
    r=pd.DataFrame(rows)
    if r.empty: raise ValueError('No estimable contrasts')
    r['holm_p']=multipletests(r.p,method='holm')[1]
    return r

def main():
    p=argparse.ArgumentParser(); p.add_argument('csv'); p.add_argument('--control',required=True); p.add_argument('--outcomes',nargs='+',required=True); p.add_argument('--outdir',default='outputs/experiment'); p.add_argument('--expected-equal',action='store_true',help='Only if protocol confirms equal assignment probabilities'); a=p.parse_args()
    d=pd.read_csv(a.csv,dtype={'participant_id':str,'arm':str}); r=analyze(d,a.control,a.outcomes); out=Path(a.outdir); out.mkdir(parents=True,exist_ok=True)
    r.to_csv(out/'effects.csv',index=False)
    counts=d.groupby('arm').size(); counts.rename('assigned_n').to_csv(out/'assignment_counts.csv')
    d.groupby('arm')[a.outcomes].agg(lambda x:x.isna().mean()).to_csv(out/'missingness.csv')
    if a.expected_equal: pd.DataFrame([{'p':stats.chisquare(counts).pvalue,'assumption':'equal allocation confirmed by caller'}]).to_csv(out/'srm.csv',index=False)
    for i,(name,g) in enumerate(r.groupby('outcome')):
        fig,ax=plt.subplots(figsize=(8,max(3,len(g)*.4))); ax.errorbar(g.effect,g.arm,xerr=[g.effect-g.ci_low,g.ci_high-g.effect],fmt='o'); ax.axvline(0,linestyle='--'); ax.set_title(name+' | unadjusted 95% CI'); fig.tight_layout(); fig.savefig(out/f'effect_{i}.png'); plt.close(fig)
if __name__=='__main__': main()
