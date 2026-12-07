import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
import matplotlib.pyplot as plt

def bounds(y):
    return y.fillna(0).mean(),y.fillna(1).mean()

def run(path):
    out=Path('outputs/uplift');out.mkdir(parents=True,exist_ok=True)
    d=pd.read_excel(path).dropna(subset=['ResponseId','condName']); assert d.ResponseId.is_unique
    d=d[d.condName.isin(['Control','NegativeEmotions'])].copy();d['t']=(d.condName=='NegativeEmotions').astype(int)
    assert set(d.SHAREcc.dropna().unique()) <= {0,1}
    a,b=bounds(d.loc[d.t==1,'SHAREcc']);c,e=bounds(d.loc[d.t==0,'SHAREcc'])
    pd.DataFrame([{'lower':a-e,'upper':b-c,'treatment_missing':d.loc[d.t==1,'SHAREcc'].isna().mean(),'control_missing':d.loc[d.t==0,'SHAREcc'].isna().mean()}]).to_csv(out/'sensitivity.csv',index=False)
    d=d.dropna(subset=['SHAREcc']); features=['Country','Age','Gender','Edu']; x=d[features].astype(str).fillna('missing'); y=d.SHAREcc.to_numpy();t=d.t.to_numpy()
    tr,te=train_test_split(np.arange(len(d)),test_size=.35,random_state=42,stratify=t)
    enc=OneHotEncoder(handle_unknown='ignore'); X=enc.fit_transform(x.iloc[tr]); Z=enc.transform(x.iloc[te]); models=[]
    for arm in [0,1]:
        m=RandomForestRegressor(n_estimators=100,min_samples_leaf=40,random_state=42,n_jobs=2);m.fit(X[t[tr]==arm],y[tr][t[tr]==arm]);models.append(m)
    score=models[1].predict(Z)-models[0].predict(Z)
    # S learner comparator
    from scipy.sparse import hstack
    m=RandomForestRegressor(n_estimators=100,min_samples_leaf=40,random_state=42,n_jobs=2);m.fit(hstack([X,t[tr,None]]).tocsr(),y[tr]);s=m.predict(hstack([Z,np.ones((len(te),1))]).tocsr())-m.predict(hstack([Z,np.zeros((len(te),1))]).tocsr())
    # Descriptive held-out ranking: observed-case propensity, not causal under differential missingness.
    p=t[te].mean(); pseudo=y[te]*(t[te]/p-(1-t[te])/(1-p)); f=np.arange(1,len(te)+1)/len(te); rows=[]
    fig,ax=plt.subplots()
    for name,pred in [('T learner',score),('S learner',s)]:
        order=np.argsort(-pred,kind='stable'); gain=np.cumsum(pseudo[order])/len(te); baseline=f*pseudo.mean(); area=np.trapezoid(np.r_[0,gain-baseline],np.r_[0,f]); rows.append({'model':name,'test_n':len(te),'observed_case_gain_area':area,'top20_observed_contrast':pseudo[order[:len(te)//5]].mean(),'overall_observed_contrast':pseudo.mean()});ax.plot(f,gain,label=name)
        bins=pd.qcut(pd.Series(pred).rank(method='first'),5,labels=False); q=pd.DataFrame({'bin':bins,'t':t[te],'y':y[te],'score':pred});q.groupby(['bin','t']).agg(n=('y','size'),mean=('y','mean'),predicted=('score','mean')).to_csv(out/(name[0]+'_quintiles.csv'))
    ax.plot(f,baseline,'--',label='Random ranking');ax.legend();ax.set(xlabel='Targeted fraction',ylabel='Observed-case cumulative gain',title='Held-out ranking (exploratory)');fig.tight_layout();fig.savefig(out/'gain.png');plt.close(fig)
    pd.DataFrame(rows).to_csv(out/'evaluation.csv',index=False);print(pd.DataFrame(rows));print('bounds',a-e,b-c)
if __name__=='__main__':run(sys.argv[1])
