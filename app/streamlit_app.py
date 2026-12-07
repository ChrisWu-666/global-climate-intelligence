from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
from strategy import compare
ROOT=Path(__file__).resolve().parents[1]/'outputs'
def read(name): return pd.read_csv(ROOT/name)
st.set_page_config(page_title='Global Climate Intelligence',layout='wide')
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {background: #f7f9fc; color: #13233a;}
[data-testid="stSidebar"] {background: #0d2037;}
[data-testid="stSidebar"] * {color: #e8f1fa !important;}
[data-testid="stMetric"] {background: #fff; border: 1px solid #e1e8f0; border-radius: 12px; padding: 18px;}
.hero {background: linear-gradient(120deg,#102842,#0c5060); color: #fff; border-radius: 18px; padding: 38px 40px; margin-bottom: 24px;}
.hero .tag {font-size: 12px; font-weight: 750; letter-spacing: 0.13em; color: #80e8dd;}
.hero h1 {font-size: 35px; line-height: 1.15; color: white; margin: 12px 0;}
.hero p {color: #d8eaf0; max-width: 760px; font-size: 16px;}
.hero a {color: #8cf5eb !important; text-decoration: underline;}
.section-note {font-size: 14px; color: #526b83;}
</style>
""", unsafe_allow_html=True)
st.sidebar.markdown("### GLOBAL CLIMATE")
st.sidebar.caption("Analytics • Experiments • AI")
if 'jump_to' in st.session_state:
    st.session_state['current_page'] = st.session_state.pop('jump_to')
page=st.sidebar.radio('Explore the platform',['Project Guide','Overview','Demographics','Segmentation','Experiments','Uplift','Strategy simulator','AI Data Analyst','Evidence workflow'], key='current_page')
st.sidebar.divider()
st.sidebar.markdown("[GitHub source](https://github.com/ChrisWu-666/global-climate-intelligence)")
st.sidebar.caption("Independent research portfolio • observed effects are not causal rollout estimates")
k=read('country_kpis.csv'); e=read('real_experiment/effects.csv')
if page=='Project Guide':
    st.markdown("""
    <div class="hero">
      <div class="tag">DATA ANALYTICS · EXPERIMENTATION · MACHINE LEARNING</div>
      <h1>Global Climate Intelligence</h1>
      <p>From global climate attitudes to experimental evidence: an interactive analytics portfolio exploring country-level indicators, intervention comparisons, uplift ranking, and decision trade-offs.</p>
      <p><a href="https://github.com/ChrisWu-666/global-climate-intelligence" target="_blank">Explore the source on GitHub</a></p>
    </div>
    """, unsafe_allow_html=True)
    st.caption("UNDP People's Climate Vote 2024 and an independent climate intervention study. These datasets are not linked at participant level.")
    a,b,c,d=st.columns(4)
    a.metric("Survey countries",len(k))
    b.metric("Country KPIs",len(k.columns)-1)
    d_share=e[e.outcome=='SHAREcc']
    c.metric("Intervention arms",d_share.arm.nunique())
    d.metric("Experimental contrasts",len(e))
    st.divider()
    st.subheader("Key findings · A strategy is more than one metric")
    st.caption("Illustrative contrast: NegativeEmotions vs Control, among participants with observed outcomes.")
    share_row=e[(e.outcome=='SHAREcc') & (e.arm=='NegativeEmotions')].iloc[0]
    behavior_row=e[(e.outcome=='WEPTcc') & (e.arm=='NegativeEmotions')].iloc[0]
    missing=read('real_experiment/missingness.csv')
    control_missing=float(missing.loc[missing.arm=='Control','SHAREcc'].iloc[0])
    treatment_missing=float(missing.loc[missing.arm=='NegativeEmotions','SHAREcc'].iloc[0])
    k1,k2,k3=st.columns(3)
    k1.metric("Sharing rate difference",f"{share_row.effect*100:+.2f} pp",
              help="Difference between observed treatment and control sharing rates; not the all-assigned causal effect.")
    k2.metric("Behavior task score difference",f"{behavior_row.effect:+.2f} points",
              help="The outcome WEPTcc is a task score, not a conversion rate.")
    k3.metric("Sharing outcome missing",f"{treatment_missing*100:.1f}%",
              delta=f"{(treatment_missing-control_missing)*100:+.1f} pp vs control",delta_color="inverse")
    st.info("**Decision insight:** More observed sharing does not automatically imply better behavioral outcomes. Before choosing a strategy, check the behavior guardrail and examine differential missingness.")
    with st.expander("See data definition and statistical caveats",expanded=False):
        st.markdown(
            "**SHAREcc:** binary sharing outcome, measured as a rate among non-missing observations.  "
            "**WEPTcc:** behavioral-task score, compared in raw score points.  "
            "**Missingness:** percentages shown are fractions of records without SHAREcc.  "
            "Effects are complete-case comparisons and could be biased by differential missingness; "
            "the confidence intervals on the Experiments page are not adjusted for multiple comparisons."
        )
    st.divider()
    left,right=st.columns([1.65,1])
    with left:
        st.subheader("Experiment snapshot")
        sharing=d_share.sort_values('effect',ascending=False).head(6).copy()
        sharing['Difference (pp)']=sharing['effect']*100
        fig=px.bar(sharing.sort_values('Difference (pp)'),x='Difference (pp)',y='arm',orientation='h',
                   color='Difference (pp)',color_continuous_scale=['#b0d7dd','#137d8f'])
        fig.update_layout(coloraxis_showscale=False,plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)',
                          height=360,margin=dict(l=0,r=8,t=12,b=0),yaxis_title=None)
        st.plotly_chart(fig,use_container_width=True)
        st.caption("Sharing outcome (SHAREcc). Difference vs. control in percentage points among observed outcomes; not a validated all-participant causal effect.")
    with right:
        st.subheader("What the results mean")
        st.info("A strategy can raise sharing among observed respondents without improving the behavioral task outcome.")
        st.markdown("**Interpretation guardrails**")
        st.markdown("• Different missing-outcome rates can bias comparisons.\n\n• Confidence intervals shown elsewhere are unadjusted.\n\n• Uplift models are exploratory, not validated CATE estimates.")
    st.divider()
    st.subheader("Explore the analysis")
    x,y,z=st.columns(3)
    with x:
        st.markdown("#### 01 · Survey intelligence")
        st.write("15 KPIs, country comparisons, demographic gaps and segmentation.")
        if st.button("Open global overview",use_container_width=True):
            st.session_state['jump_to']='Overview'
            st.rerun()
    with y:
        st.markdown("#### 02 · Experiment evaluation")
        st.write("11 treatment arms, effect intervals, Holm correction and missingness checks.")
        if st.button("Open experiments",use_container_width=True):
            st.session_state['jump_to']='Experiments'
            st.rerun()
    with z:
        st.markdown("#### 03 · Decision & AI")
        st.write("Scenario analysis, read-only SQL queries and curated evidence workflows.")
        if st.button("Open AI analyst",use_container_width=True):
            st.session_state['jump_to']='AI Data Analyst'
            st.rerun()
    st.caption("Business-cost assumptions in the simulator are hypothetical. This is an independent portfolio, not a deployed intervention.")
    st.divider()
    info_tab,architecture_tab,tour_tab=st.tabs(["How to read this project","Technology & data flow","5-minute demo route"])
    with info_tab:
        st.markdown("""
        **Research questions**
        - How do attitudes differ across surveyed countries and demographic groups?
        - Which intervention arms differ from control on each measured outcome?
        - Do sharing gains come with behavioral trade-offs or missing-data risks?

        **What this portfolio demonstrates**  
        Data cleaning and SQL modeling, descriptive statistics, uncertainty and multiplicity handling,
        exploratory segmentation and uplift modeling, and a cautious link from metrics to decision-making.
        """)
    with architecture_tab:
        st.markdown("#### Analysis architecture")
        st.markdown("""
        **Source A** · UNDP aggregate survey percentages → **ETL & quality checks**
        → **SQLite KPI views** → 15 country indicators → Maps, age gaps and clustering

        **Source B** · Independent randomized intervention study → **Experiment checks**
        → treatment contrasts & missingness → exploratory uplift → Multi-metric scenario tool

        **Serving layer** · Published aggregate CSVs → Streamlit + Plotly → read-only SQL assistant
        and deterministic evidence workflow

        **Engineering** · GitHub, Python tests and Render Docker deployment
        """)
        st.warning("The two datasets have different observation units and are never merged as matched participant records. No source participant data are sent to the LLM interface.")
    with tour_tab:
        st.markdown("""
        **Suggested interview walkthrough (about five minutes)**

        **1. Overview** — Pick a KPI to compare the 72 surveyed countries and explain the aggregation level.

        **2. Experiments** — Select SHAREcc to review intervention differences and the Holm-adjusted p-values.

        **3. Strategy simulator** — Try a hypothetical budget, then explain why WEPTcc and missingness are guardrails.

        **4. AI Data Analyst** — Choose *Local templates* and ask: *Which strategies improve sharing?*
        Verify the generated SQL and results instead of presenting the assistant as an autonomous analyst.

        **5. Evidence workflow** — Compare sharing and behavior to demonstrate multi-query evidence.
        """)
        st.caption("The LLM Text-to-SQL option requires a configured API key; the local templates work without one.")
elif page=='Overview':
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
