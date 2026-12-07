from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
from strategy import compare
ROOT=Path(__file__).resolve().parents[1]/'outputs'
def read(name): return pd.read_csv(ROOT/name)
st.set_page_config(page_title='Global Climate Intelligence',layout='wide')
st.title('Global Climate Intelligence | V8')
st.caption('UNDP survey aggregates and independent randomized experiment • exploratory portfolio')
page=st.sidebar.radio('Analysis',['Overview','Demographics','Segmentation','Experiments','Uplift','Strategy simulator','AI Data Analyst','Evidence workflow'])
k=read('country_kpis.csv'); e=read('real_experiment/effects.csv')
if page=='Overview':
    metric=st.selectbox('KPI',k.columns[1:]); a,b,c=st.columns(3); a.metric('Country labels',len(k)); b.metric('Available countries',k[metric].count()); c.metric('Unweighted mean',f'{k[metric].mean():.1f}%')
    st.plotly_chart(px.choropleth(k,locations='country',locationmode='country names',color=metric,hover_name='country'),use_container_width=True); st.caption('Map name matching may omit some countries; table retains all records.')
    st.dataframe(k.sort_values(metric,ascending=False),use_container_width=True)
elif page=='Demographics':
    d=read('age_gap.csv'); st.plotly_chart(px.bar(d,x='gap_pp',y='country',orientation='h'),use_container_width=True); st.caption('Complete country pairs only; not population weighted.')
    st.dataframe(read('age_statistics.csv')); ed=read('education_gap.csv'); st.dataframe(ed[ed.metric==st.selectbox('Education KPI',ed.metric.unique())])
elif page=='Segmentation':
    d=read('country_clusters.csv'); d['cluster']=d.cluster.astype(str); st.plotly_chart(px.scatter(d,x='pc1',y='pc2',color='cluster',hover_name='country'),use_container_width=True); st.dataframe(read('cluster_profiles.csv')); st.dataframe(read('model_evaluation.csv')); st.caption('Exploratory clusters; predictive generalization is weak.')
elif page=='Experiments':
    outcome=st.selectbox('Outcome',e.outcome.unique()); d=e[e.outcome==outcome].copy(); d['plus']=d.ci_high-d.effect; d['minus']=d.effect-d.ci_low; st.plotly_chart(px.scatter(d,x='effect',y='arm',error_x='plus',error_x_minus='minus',hover_data=['holm_p','n_treatment']),use_container_width=True); st.dataframe(d); st.dataframe(read('real_experiment/missingness.csv')); st.warning('Complete-case contrasts; intervals are not multiplicity-adjusted. Differential missingness limits causal interpretation.')
elif page=='Uplift':
    st.image(str(ROOT/'uplift/gain.png')); st.dataframe(read('uplift/evaluation.csv')); st.dataframe(read('uplift/sensitivity.csv')); st.warning('Observed-case ranking, not validated individual causal effects.')
elif page=='Strategy simulator':
    budget=st.number_input('Hypothetical budget',min_value=0.,value=50000.); cost=st.number_input('Hypothetical cost per contact',min_value=.01,value=5.); guard=st.slider('Minimum acceptable behavior effect (lower CI, score units)',-2.,0.,-.1)
    d=compare(e,budget,cost,guard); st.dataframe(d[['arm','effect','behavior_effect','behavior_lower','eligible','reach','scenario_increment']]); st.caption('Scenario assumes observed share contrast transfers to reached users. Not a causal forecast or deployment recommendation. Eligibility is an exploratory screen, not a formal joint test.')
    st.download_button('Download scenario CSV',d.to_csv(index=False),'scenario.csv')

elif page=='AI Data Analyst':
    from ai_analyst import local_sql, llm_sql, execute, report, NOTE, schema
    st.subheader('AI Data Analyst')
    mode=st.radio('Mode',['Local templates','LLM Text-to-SQL'])
    st.caption('Local mode uses predefined query templates, not a language model. LLM mode sends your question and aggregate schema to OpenAI.')
    model=st.text_input('API model',value='gpt-4o-mini') if mode!='Local templates' else ''
    q=st.text_input('Question',value='Which strategies improve sharing?')
    if st.button('Analyze'):
        try:
            sql=local_sql(q) if mode=='Local templates' else llm_sql(q,model)
            df=execute(sql); st.code(sql,language='sql'); st.dataframe(df)
            if len(df.columns)>1 and len(df)<=30 and pd.api.types.is_numeric_dtype(df.iloc[:,1]):
                st.plotly_chart(px.bar(df,x=df.columns[0],y=df.columns[1]),use_container_width=True)
            st.download_button('Download evidence report',report(df),'analysis.txt')
        except Exception as exc: st.error(str(exc))
    st.warning(NOTE)
    with st.expander('Available data schema'): st.code(schema())

else:
    from evidence import analyze
    st.subheader('Evidence workflow')
    q=st.text_input('Analysis question', 'Compare sharing and behavior')
    if st.button('Run evidence workflow'):
        try:
            result=analyze(q)
            for key,doc in result['evidence']: st.caption(key+': '+doc)
            for name,sql,df in result['results']:
                st.subheader(name); st.code(sql); st.dataframe(df)
            st.warning(result['note'])
        except Exception as exc: st.error(str(exc))
