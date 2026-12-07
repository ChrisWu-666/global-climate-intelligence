from pathlib import Path
import sqlite3,json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs'; OUT.mkdir(exist_ok=True)
raw=pd.read_excel(ROOT/'data/Peoples_Climate_Vote_Database_2024.xlsx',sheet_name='Sheet2')
d=raw.rename(columns={'CID':'country_id','QID':'question_id','RID':'response_id','EID':'education_id','AID':'age_id','Country':'country','Question Text':'question','Question Text (Short)':'question_short','Response':'response','Education':'education','Age':'age','Weighted Mean':'pct','Category':'category'})
keys=['country_id','question_id','response_id','education_id','age_id']
assert not d.duplicated(keys).any()
assert d.pct.dropna().between(0,100).all()
d['grain']='overall'; d.loc[d.age.ne('All Ages'),'grain']='age'; d.loc[d.education.ne('All Education'),'grain']='education'
assert not (d.age.ne('All Ages') & d.education.ne('All Education')).any()
quality={'rows':len(d),'columns':len(raw.columns),'country_labels':int(d.country.nunique()),'non_global_labels':int(d.loc[d.country.ne('Global'),'country'].nunique()),'questions':int(d.question_id.nunique()),'missing_pct':int(d.pct.isna().sum()),'duplicate_keys':int(d.duplicated(keys).sum())}
(OUT/'quality.json').write_text(json.dumps(quality,indent=2))
d.groupby('grain').pct.agg(['size','count']).to_csv(OUT/'quality_by_grain.csv')
with sqlite3.connect(OUT/'climate.sqlite') as con:
 for name,cols in {'dim_country':['country_id','country'],'dim_question':['question_id','question','question_short','category'],'dim_age':['age_id','age'],'dim_education':['education_id','education'],'dim_response':['question_id','response_id','response']}.items():
  d[cols].drop_duplicates().to_sql(name,con,if_exists='replace',index=False)
 d[keys+['pct','grain']].to_sql('fact_survey',con,if_exists='replace',index=False)
 con.execute('CREATE UNIQUE INDEX IF NOT EXISTS fact_key ON fact_survey(country_id,question_id,response_id,education_id,age_id)')
 con.executescript((ROOT/'sql/metrics.sql').read_text())
 for view in ['survey_detail','energy_support','age_gap']:
  pd.read_sql_query('SELECT * FROM '+view,con).to_csv(OUT/(view+'.csv'),index=False)
print(json.dumps(quality,indent=2))
