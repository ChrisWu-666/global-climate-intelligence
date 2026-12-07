from pathlib import Path
import sys
import pandas as pd
import numpy as np
from experiment import analyze
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from scipy.stats import ttest_ind

def run(path):
    out=Path('outputs/real_experiment'); out.mkdir(parents=True,exist_ok=True)
    raw=pd.read_excel(path); d=raw.copy(); d['participant_id']=d.ResponseId; d['arm']=d.condName
    # Missing IDs cannot be checked for duplicate participants; exclude explicitly.
    d=d.dropna(subset=['participant_id','arm']); assert not d.participant_id.duplicated().any()
    d['belief']=d[[f'Belief{i}' for i in range(1,5)]].mean(axis=1).where(d[[f'Belief{i}' for i in range(1,5)]].notna().sum(axis=1)>=3)
    d['policy']=d[[f'Policy{i}' for i in range(1,10)]].mean(axis=1).where(d[[f'Policy{i}' for i in range(1,10)]].notna().sum(axis=1)>=5)
    outcomes=['belief','policy','SHAREcc','WEPTcc']
    r=analyze(d,'Control',outcomes); r.to_csv(out/'effects.csv',index=False)
    d.groupby('arm').size().rename('n').to_csv(out/'counts.csv'); d.groupby('arm')[outcomes].agg(lambda x:x.isna().mean()).to_csv(out/'missingness.csv')
    d['age_group']=pd.cut(d.Age,[17,35,59,100],labels=['18-35','36-59','60+'])
    groups=[]
    for age,g in d.groupby('age_group',observed=True):
        z=analyze(g,'Control',outcomes); z['age_group']=age; groups.append(z)
    pd.concat(groups).to_csv(out/'age_effects.csv',index=False)
    for name,g in r.groupby('outcome'):
        fig,ax=plt.subplots(figsize=(9,5)); ax.errorbar(g.effect,g.arm,xerr=[g.effect-g.ci_low,g.ci_high-g.effect],fmt='o'); ax.axvline(0,ls='--'); ax.set_title(name+' | unadjusted 95% CI'); fig.tight_layout(); fig.savefig(out/(name+'.png')); plt.close(fig)
    print('raw',len(raw),'retained',len(d),'countries',d.Country.nunique()); print(r.sort_values('holm_p').head(12).to_string(index=False)); print(d.groupby('arm')[outcomes].agg(lambda x:x.isna().mean()).to_string())
if __name__=='__main__': run(sys.argv[1])
