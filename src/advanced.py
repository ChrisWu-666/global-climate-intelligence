from pathlib import Path
import sqlite3,json
import numpy as np,pandas as pd
from scipy.stats import wilcoxon, spearmanr
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.model_selection import KFold,cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1]; O=R/'outputs'
metrics={1:('awareness',['Daily','Weekly']),2:('more_worried',['More worried']),3:('next_generation_worry',['Extremely','Very']),4:('worse_weather',['Worse than usual']),5:('decision_impact',['A lot']),6:('government_performance',['Very well','Somewhat well']),7:('business_performance',['Very well','Somewhat well']),8:('government_impact',['Government']),9:('stronger_commitments',['Strengthen']),10:('rapid_transition',['Very quickly','Somewhat quickly']),11:('nature_protection',['A lot']),12:('weather_protection',['More protection']),13:('cooperation',['Yes - they should work together despite their disagreements']),14:('more_aid',['More help']),15:('more_education',['More'])}
with sqlite3.connect(O/'climate.sqlite') as con:
 d=pd.read_sql_query('select * from survey_detail',con)
 defs=pd.DataFrame([(q,n,r) for q,(n,rs) in metrics.items() for r in rs],columns=['question_id','metric','response'])
 defs.to_sql('metric_definition',con,if_exists='replace',index=False)
 con.executescript((R/'sql/advanced.sql').read_text())
 k=pd.read_sql_query('select * from kpi_detail',con)
 k.to_csv(O/'kpi_detail.csv',index=False)
 defs.to_csv(O/'metric_dictionary.csv',index=False)
 x=k.query("grain=='overall' and country!='Global'").pivot(index='country',columns='metric',values='value_pct')
 x.to_csv(O/'country_kpis.csv')
# Paired country comparisons; no respondent-level inference.
a=k.query("grain=='age' and country!='Global'").pivot(index=['country','metric'],columns='age',values='value_pct')
rows=[]; rng=np.random.default_rng(42)
for m,g in a.groupby(level='metric'):
 z=(g['18 to 35']-g['60 plus']).dropna().to_numpy(); n=len(z)
 if n<3: continue
 boot=rng.choice(z,(5000,n),replace=True).mean(axis=1)
 rows.append([m,n,z.mean(),*np.quantile(boot,[.025,.975]),wilcoxon(z).pvalue if np.any(z) else 1.0])
s=pd.DataFrame(rows,columns=['metric','n_countries','mean_gap_pp','ci_low','ci_high','p_value']); order=np.argsort(s.p_value.to_numpy()); adj=np.empty(len(s)); adj[order]=np.minimum(1,np.maximum.accumulate(s.p_value.to_numpy()[order]*(len(s)-np.arange(len(s)))));s['holm_p']=adj;s.to_csv(O/'age_statistics.csv',index=False)
# Education gaps: descriptive, matched countries only.
e=k.query("grain=='education' and country!='Global'").pivot(index=['country','metric'],columns='education',values='value_pct'); e['gap_pp']=e['20 or over']-e['Under 12'];e.reset_index().to_csv(O/'education_gap.csv',index=False)
# Complete-case country clustering; exclude global aggregate.
f=x.dropna(); scaler=StandardScaler(); Z=scaler.fit_transform(f); scores=[]
for n in range(2,min(7,len(f))):
 model=KMeans(n_clusters=n,n_init=20,random_state=42).fit(Z);scores.append((n,silhouette_score(Z,model.labels_)))
ks=pd.DataFrame(scores,columns=['k','silhouette']);ks.to_csv(O/'cluster_selection.csv',index=False);best=int(ks.loc[ks.silhouette.idxmax(),'k']); model=KMeans(n_clusters=best,n_init=20,random_state=42).fit(Z);pca=PCA(n_components=2); xy=pca.fit_transform(Z); clusters=pd.DataFrame({'country':f.index,'cluster':model.labels_,'pc1':xy[:,0],'pc2':xy[:,1]});clusters.to_csv(O/'country_clusters.csv',index=False);f.assign(cluster=model.labels_).groupby('cluster').mean().to_csv(O/'cluster_profiles.csv')
# Predict held-out country support using other survey metrics; association only.
y=f['rapid_transition']; X=f.drop(columns='rapid_transition'); cv=KFold(5,shuffle=True,random_state=42); results=[]
for name,est in [('mean_baseline',DummyRegressor()),('ridge',make_pipeline(StandardScaler(),Ridge(alpha=10))),('random_forest',RandomForestRegressor(n_estimators=200,min_samples_leaf=4,random_state=42))]:
 r=cross_validate(est,X,y,cv=cv,scoring={'mae':'neg_mean_absolute_error','r2':'r2'});results.append([name,-r['test_mae'].mean(),r['test_r2'].mean()])
res=pd.DataFrame(results,columns=['model','cv_mae_pp','cv_r2']);res.to_csv(O/'model_evaluation.csv',index=False)
corr=x.corr(method='spearman');corr.to_csv(O/'spearman_correlation.csv');
fig,ax=plt.subplots(figsize=(8,5));ax.scatter(xy[:,0],xy[:,1],c=model.labels_,cmap='tab10');ax.set(xlabel='PC1',ylabel='PC2',title='Country segmentation (complete cases)');fig.tight_layout();fig.savefig(O/'clusters.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(figsize=(10,8));im=ax.imshow(corr,vmin=-1,vmax=1,cmap='coolwarm');ax.set_xticks(range(len(corr)),corr.columns,rotation=90);ax.set_yticks(range(len(corr)),corr.index);fig.colorbar(im);fig.tight_layout();fig.savefig(O/'correlations.png',dpi=160);plt.close(fig)
summary={'complete_countries':len(f),'best_k':best,'silhouette':float(ks.silhouette.max()),'pca_variance':float(pca.explained_variance_ratio_.sum()),'metrics':len(metrics)};(O/'advanced_summary.json').write_text(json.dumps(summary,indent=2));print(summary);print(s.to_string(index=False));print(res.to_string(index=False))
